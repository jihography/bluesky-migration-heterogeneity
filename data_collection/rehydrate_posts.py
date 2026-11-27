#!/usr/bin/env python3
"""Download the posts of the post ID list again from Bluesky ("rehydration").

Usage:
    python3 rehydrate_posts.py ../post_ids/post_ids.csv.gz posts.jsonl
    python3 rehydrate_posts.py ../post_ids/post_ids.csv.gz posts.jsonl --only-final
    python3 rehydrate_posts.py ../post_ids/post_ids.csv.gz posts.jsonl --limit 100

The script uses the public Bluesky API (app.bsky.feed.getPosts, 25 URIs for each request).
No account is necessary. Only the Python standard library is necessary.

Output: one JSON object for each post that is still available (JSON Lines).
Posts that the authors deleted after the collection are not in the output.
If you run the script again with the same output file, it continues after the last request.

The output contains account information and post text. Obey the Bluesky terms and the
data protection rules that apply to you, and do not publish the output.
"""
import argparse
import csv
import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HOST = os.environ.get("BLUESKY_API_HOST", "https://public.api.bsky.app")
BATCH = 25


def read_uris(path, only_final):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if only_final and row.get("final_corpus") != "1":
                continue
            yield row["post_uri"]


def get_posts(uris):
    query = urllib.parse.urlencode([("uris", u) for u in uris])
    url = f"{HOST}/xrpc/app.bsky.feed.getPosts?{query}"
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.loads(r.read().decode("utf-8")).get("posts", [])
        except urllib.error.HTTPError as e:
            wait = 60 if e.code == 429 else 5 * (attempt + 1)
            print(f"  HTTP {e.code}; wait {wait} s", file=sys.stderr)
            time.sleep(wait)
        except Exception as e:
            print(f"  {e}; wait {5 * (attempt + 1)} s", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("The request failed 6 times. Start the script again later.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("post_ids")
    ap.add_argument("output")
    ap.add_argument("--only-final", action="store_true", help="only the posts of the final corpus")
    ap.add_argument("--limit", type=int, default=0, help="stop after this number of URIs (for a test)")
    ap.add_argument("--sleep", type=float, default=0.2, help="seconds between requests")
    a = ap.parse_args()

    uris = list(read_uris(a.post_ids, a.only_final))
    if a.limit:
        uris = uris[: a.limit]

    state = a.output + ".state"
    start = int(open(state).read()) if os.path.exists(state) else 0
    found = 0
    with open(a.output, "a", encoding="utf-8") as out:
        for i in range(start, len(uris), BATCH):
            posts = get_posts(uris[i : i + BATCH])
            for p in posts:
                out.write(json.dumps(p, ensure_ascii=False) + "\n")
            found += len(posts)
            with open(state, "w") as s:
                s.write(str(i + BATCH))
            if (i // BATCH) % 100 == 0:
                print(f"{min(i + BATCH, len(uris)):,} of {len(uris):,} URIs requested; "
                      f"{found:,} posts found in this run", flush=True)
            time.sleep(a.sleep)
    print(f"Done. {len(uris):,} URIs requested; {found:,} posts found in this run.")


if __name__ == "__main__":
    main()
