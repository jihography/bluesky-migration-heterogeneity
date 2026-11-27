# Data collection for the manuscript (keyword search through the Bluesky API).
#
# This is an interactive cell script (cells start with "#%%"). It is the code of the
# final collection (1 to 2 January 2025) with these changes for the release:
#   - the account handle and the password are read from the environment variables
#     BLUESKY_HANDLE and BLUESKY_APP_PASSWORD;
#   - one typing error in a column name of the CREATE TABLE statement is corrected;
#   - the "%pip install" line is a comment.
# The parts after the main loop are the original experiments (comments).
#
# This file does the collection based on a search query

# Raw data is stored in a sqlite database
# The data is then processed in the next file
# export_posts_csv.py


#%%
# %pip install lexrpc
# %%
from lexrpc import Client
import json
import os
# %%
import sqlite3
from datetime import datetime
from datetime import timedelta
# import requests
import json
import pandas as pd
import time
import random
import urllib.parse
#%%

# location for the raw data:
db_fn = "./bluesky_test_2025.db"
connection = sqlite3.connect(db_fn)
conn = connection
cursor = connection.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS queries (
                        pk_queries integer primary key autoincrement,
                        status_code varchar(10),
                        query_url varchar(5000),
                        query_headers varchar(5000),
                        query_info json,
                        query_country varchar(30),
                        query_time varchar(50),
                        response json,
                        comment varchar(100)
                        );''')

def save_query(
    query_string, query_headers="", query_info="", response="", status_code='900',country=None
):
    """Save the URL, Headers, response and time to the database"""

    cursor.execute(
        """INSERT INTO queries 
        (status_code,query_url,query_headers,query_info, query_country,query_time,response)
        VALUES (?,?,?,?,?,?,?)""",

        (
            status_code,
            query_string,
            query_headers,
            query_info,
            country,
            datetime.now().timestamp(),
            response,
        ),
    )

    # print(cursor.lastrowid)

    connection.commit()

    return cursor.lastrowid




#%%

client = Client()
session = client.com.atproto.server.createSession({
    'identifier': os.environ["BLUESKY_HANDLE"], # <-- user handle, e.g. name.bsky.social
    'password': os.environ["BLUESKY_APP_PASSWORD"], # <-- app password
})
print('Logged in as', session['did'])
#%%
session

filterlist= [
    'asylum',
    'border',
    'border control',
    'illegal immigrants',
    'immigrant',
    'immigration',
    'immigration policies',
    'migrant',
    'migrant population',
    'migration',
    'migration crisis',
    'refugee housing',
    'refugee rights',
    'refugee support',
    'refugee',
    'solidarity with migrants',
    'temporary worker'
    ]


step_days = 4
n_errors = 0
startdate = (datetime.now() - timedelta(days=0))
# print as YYYY-MM-DD
print(startdate.strftime("%Y-%m-%d"))

#%% #- timedelta(days=1000)

for filter in filterlist:
    print("--------------------------------")
    print("Filter: ", filter)

    step_days = 4
    startdate_current = datetime.now()

    while (datetime.now() - startdate_current).days < 2000:
        #
        enddate_current = startdate_current
        startdate_current = startdate_current - timedelta(days=step_days)
        print()
        print(step_days, "days from ", startdate_current," to ", enddate_current)
        i = -100
        i_stop = 100000
        while ((i < i_stop-100)):
            i+=100
                
            for attempt in range(10):
                try:
                    timeline = client.app.bsky.feed.searchPosts(
                        q=filter, limit=100,cursor=str(i),
                        since=f"{startdate_current.strftime('%Y-%m-%d')}T04:00:00+00:00",
                        until=f"{enddate_current.strftime('%Y-%m-%d')}T04:00:00+00:00",
                    )
                    save_query(filter, query_headers="", query_info=filter, response=json.dumps(timeline), status_code='900',country=None)
                    nposts = len(timeline["posts"])
                    print(i,datetime.now(),"OK!!!",len(timeline["posts"]), 'n_errors:', n_errors, "attempt: ", attempt, "nposts:", nposts)
                    # if nposts < 91:
                    if "cursor" in timeline:
                        # there are more available
                        pass
                    else:
                        i_stop = i
                        if i > 6000:
                            step_days = round(step_days*0.25)
                        elif i > 2000:
                            step_days = round(step_days*0.5)
                        elif i < 50:
                            step_days = round(step_days*8)
                        elif i < 300:
                            step_days = round(step_days*2)
                        if step_days < 1:
                            step_days = 1
                except Exception as e:
                    print(i,datetime.now(),"Error!!! r1", str(e), 'n_errors:', n_errors, "attempt: ", attempt)
                    # print(timeline)
                    time.sleep(10)
                else:
                    break
            else:
                print("----------------------------", 'n_errors:', n_errors, "attempt: ", attempt)
                break
            time.sleep(2.4)
# # %%

# filter_current = f"{filter}+since%3A{startdate_current.strftime('%Y-%m-%d')}T04:00:00+00:00+until%3A{enddate_current.strftime('%Y-%m-%d')}T04:00:00+00:00"
# timeline = client.app.bsky.feed.searchPosts(
#                     q=filter_current, limit=100,cursor=i,
# )
#                 #     since=startdate_current.strftime("%Y-%m-%d"),
#                 #     until=enddate_current.strftime("%Y-%m-%d")
#                 # )
# #%% 
# filter_current
# # %%
# timeline = client.app.bsky.feed.searchPosts(
#             q=filter,  limit=100,cursor=0,
#             until=f"{enddate_current.strftime('%Y-%m-%d')}T04:00:00+00:00",
#             since=f"{startdate_current.strftime('%Y-%m-%d')}T04:00:00+00:00"
# )

# #YYYY-MM-DDTHH:MM:SSZ
# #%%
# timeline
# #%%
# len(timeline["posts"])
# # %%
# # print utc timestamp:
# print(datetime.now().timestamp())
# # %%
