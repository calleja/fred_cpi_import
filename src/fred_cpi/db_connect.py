from datetime import date, datetime
import mysql.connector
import yaml
import os
from contextlib import contextmanager


#cli_dict = values that might be passed to this function from cli.py; If None, then call the get_config function
#cli_dict will contain values for the connection
@contextmanager
def connect(creds_dict: dict|None = None):
    #this funct no longer necessary; use mysql_attached instead
    #default yaml file path
    if creds_dict is None:
        print("please provide credentials")
        '''
        host = The host name or IP address of the MySQL server
        port = The TCP/IP port of the MySQL server. Must be an integer. Port 3306 is the default port for the classic MySQL protocol ( port ), which is used by the mysql client
        '''
    else:
        conn = mysql.connector.connect(host=creds_dict['HOST'], port=creds_dict['PORT'], user=creds_dict['DB_USER'], password=creds_dict['DB_PASSWORD'], database=creds_dict['DATABASE'])
    
    try:
        yield conn
    finally:
        conn.close()