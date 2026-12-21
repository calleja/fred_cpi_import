import requests
from dotenv import load_dotenv
from fred_cpi import paths
load_dotenv(paths.ENV_FILE)
import os
import random 
import time

'''
api_key
file_type: 
series_id
realtime_start: YYYY-MM-DD formatted string, optional; The real-time period marks when facts were true or when information was known until it changed. Economic data sources, releases, series, and observations are all assigned a real-time period. Sources, releases, and series can change their names, and observation data values can be revised. 
realtime_end: YYYY-MM-DD formatted string, optional; default is today's date

api_key
file_type
series_id
realtime_start: The start of the real-time period
realtime_end
limit
offset
sort_order: One of the following strings: 'asc', 'desc'.
observation_start: The start of the observation period.
observation_end
units: One of the following values: 'lin', 'chg', 'ch1', 'pch', 'pc1', 'pca', 'cch', 'cca', 'log' ('lin' = levels)
frequency
aggregation_method
output_type
vintage_dates
'''
SERIES_META_BASE = "https://api.stlouisfed.org/fred/series"
SERIES_DATA_BASE = "https://api.stlouisfed.org/fred/series/observations"
HEADERS = {"api_key": os.environ['API_KEY']}
#base/fixed params, but will need to add dates to this dict
meta_params = {"api_key": os.environ['API_KEY'],'file_type': 'json', 'series_id': 'CUUR0000SAF11'}
data_params = {"api_key": os.environ['API_KEY'],'file_type': 'json', 'series_id': 'CUUR0000SAF11','units':'lin'}
MAX_RETRIES = 5

RETRY_STATUS = {500, 502, 503, 504}

def get_with_backoff(base,params):
    #params are built in iter_pages()
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            #, headers=HEADERS
            resp = requests.get(base, params=params, timeout=(10, 60))
        except (requests.Timeout, requests.ConnectionError) as exc:
            if attempt == MAX_RETRIES: raise
            time.sleep(min(2 ** attempt, 60) + random.random()); continue
        if resp.status_code == 429:
            time.sleep(int(resp.headers.get("Retry-After", "5"))); continue
        if resp.status_code in RETRY_STATUS and attempt < MAX_RETRIES:
            time.sleep(min(2 ** attempt, 60) + random.random()); continue
        resp.raise_for_status()
        return resp
    raise RuntimeError(f"still failing after {MAX_RETRIES} attempts")