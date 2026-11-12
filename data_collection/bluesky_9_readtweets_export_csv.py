#%%
import duckdb
import pandas as pd
import json

#%%

# read the table queries with pandas:
import sqlite3
outpath = "./"
db_fn = "bluesky_raw.db"  # SQLite database for the raw API responses
shortname = "blsk_1"
#%%
con2 = sqlite3.connect(db_fn)
df = pd.read_sql_query("SELECT * FROM queries", con2)

# %%

ttweets = []

irow =0
itweet = 0
ierror = 0
errors =[]
for row in df.iterrows():
    try:
        # print (row[1]['response'])
        # get time (seconds since epoch) and convert into datetime
        qtime = row[1]['query_time']
        # print(qtime)
        qtime = pd.to_datetime(qtime, unit='s')
        # print(qtime)
        jj = json.loads(row[1]['response'])
        filterword = row[1]['query_info']
        irow += 1
        if irow % 1000 == 0:
            print(irow, itweet, len(jj.get('posts',[])))
        # print(jj)
        for tweet in jj.get('posts',[]):
            # try:
            # print("--", itweet, tweet['author']['handle'], tweet['record']['text'])
            itweet += 1
            ttweets.append({
                'query_time': qtime,
                'filterword': filterword,
                'handle': tweet['author']['handle'],
                'displayName': tweet.get('author',{}).get('displayName',None),#tweet['author']['displayName'],
                'authorCreatedAt': tweet['author']['createdAt'],
                'text': tweet['record']['text'],
                'createdAt': tweet['record']['createdAt'],
                'likeCount': tweet['likeCount'],
                'repostCount': tweet['repostCount'],
                'replyCount': tweet['replyCount'],
            })

    except Exception as e:
        print(itweet, str(e))
        ierror += 1
        errors.append((itweet, str(e)))
# %%
dftweets = pd.DataFrame(ttweets)
print(df.shape, dftweets.shape)
dftweets.head(3)

# %%
dftweets = dftweets.drop_duplicates(subset=['handle','text'])
print(dftweets.shape)
# %%
# save as csv
# dftweets.to_csv(outpath + shortname + "_tweets_migration.csv")
dftweets.to_csv( shortname + "_tweets_migration.csv")
# %%
dftweets['filterword'].value_counts()
# %%