import pandas as pd
import sys
from fred_cpi import basic_get_request as bg
from fred_cpi import ssh_connector as sshc
from fred_cpi import fetch_credentials as fc
from fred_cpi import db_connect as dbc

'''
step 1: calculate the first day of the month 12 months ago
step 2: call the fred api with the result from step 1
step 3: convert the response to a dataframe
step 4: backfill the dataframe
step 5: insert the dataframe into the database
step 6: orchestrate another backfill within mysql server to capture any futher nulls
'''

def calc_twelve():
    from datetime import date, timedelta
    #calculate the first day of the month 12 months ago

    twelve_months_ago = date.today() - timedelta(days = 365)
    new_twelve = twelve_months_ago.replace(day=1)
    new_twelve_str = new_twelve.strftime('%Y-%m-%d')
    return new_twelve_str


def convert_to_df(response):
    ''' convert response to dataframe, primed for db ingestion'''
    return_value = response.json()

    obs = return_value['observations']

    values = pd.to_numeric([o['value'] for o in obs], errors='coerce')  # "." -> NaN

    df = pd.DataFrame({
        'date':  pd.to_datetime([o['date'] for o in obs]),
        'index_value': pd.Series(values, dtype='float64'),
    })
    df.fillna(None, inplace=True)

    return df

''' before initiating the backfill, I should query the db and grab historical values'''
#backfill_na will need to be run twice: a df version and a db version
def backfill_df(df):
    
    import duckdb
    conn = duckdb.connect()

    conn.register('df', df)

    #find/replace index_value that are null with the previous value

    final_df = conn.execute(
    '''
    select date, 
    coalesce(index_value, lag(index_value) over(order by date)) as index_value_best
    from df
    '''
    ).df()

    return final_df

def mysql_injection(staged_df: pd.DataFrame, conn):
    """Upsert the staged CPI rows into MySQL table `cpi`.

    staged_df: output of backfill_df (columns date, index_value_best), one row per month.
    conn:      an open mysql.connector connection, owned by main() (so the SSH tunnel, if any, is
               opened once per run). This function commits but does not close the connection.
    Called by: main (step 1 of 2 against MySQL), before backfill_mysql.
    """
    cursor = conn.cursor()
    sql = """
    INSERT INTO cpi (`date`, index_value)
    VALUES (%s, %s)
    ON DUPLICATE KEY UPDATE
    index_value = VALUES(index_value)
    """
    try:
        cursor.executemany(sql, staged_df.values.tolist())
        conn.commit()
    finally:
        cursor.close()

def backfill_mysql(conn):
    """Second-pass null fill inside MySQL: any cpi.index_value still NULL (e.g. the first month of the
    pulled window, where backfill_df had no earlier value in the DataFrame) takes the previous month's
    value from the table itself. Table name `cpi` is hard coded.

    conn:      the same open connection main() passed to mysql_injection, so it sees those committed rows.
    Called by: main (step 2 of 2 against MySQL).
    """
    sql = """
    UPDATE cpi AS t
    JOIN (
        SELECT
            `date`,
            LAG(index_value) OVER (ORDER BY `date`) AS prev_index_value
        FROM cpi
    ) AS s
        ON t.`date` = s.`date`
    SET t.index_value = s.prev_index_value
    WHERE t.index_value IS NULL
    AND s.prev_index_value IS NOT NULL
    """
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        conn.commit()
    finally:
        cursor.close()

#CONTROLLERSHIP PORTION

def main():
    """Entry point (`fred-cpi` script; run daily by cron on the droplet).

    Flow and how the variables relate:
      calc_twelve()  -> start date -> bg.data_params['observation_start'] -> FRED response
      response       -> convert_to_df -> df (raw, may hold NaN) -> backfill_df -> df1 (NaNs filled)
      cfg            = fc.config_dict() (secrets.yaml: VM_* for SSH, DB_*/HOST/PORT/DATABASE for MySQL)
      port           = yielded by ssh_tunnel: the tunnel's local port on the Mac (FRED_USE_TUNNEL=1),
                       or cfg['PORT'] on the droplet; it replaces cfg['PORT'] before connecting
      conn           = one MySQL connection, shared by mysql_injection(df1, conn) and backfill_mysql(conn)
    The API call and DataFrame work happen BEFORE the tunnel opens, so a slow or failing FRED request
    never holds an SSH session. The tunnel and connection both close when the `with` blocks end.
    """
    bg.data_params['observation_start'] = calc_twelve()
    response = bg.get_with_backoff(bg.SERIES_DATA_BASE, bg.data_params)
    df = convert_to_df(response)
    df1 = backfill_df(df)

    cfg = fc.config_dict()
    with sshc.ssh_tunnel(cfg) as port:
        cfg['PORT'] = port
        with dbc.connect(cfg) as conn:
            #inject cpi data after first backfill (there can still be nulls)
            mysql_injection(df1, conn)
            backfill_mysql(conn)

if __name__ == "__main__":
    sys.exit(main())