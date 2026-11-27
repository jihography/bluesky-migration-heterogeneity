#!/usr/bin/env python3
"""Extract the Bluesky post URIs from the database with the raw API responses.

Usage:
    python3 extract_post_uris.py bluesky_test_2025.db OUT_DIR
    python3 extract_post_uris.py bluesky_test_2025.db OUT_DIR bsky_migration_posts_1.csv

The database is opened read-only. Only the Python standard library is necessary.

Output files in OUT_DIR:
    post_uris_private.csv   One row for each unique post in the database:
                            uri, cid, did, handle, createdAt, text_sha256, filterword.
                            This file contains account handles. Do NOT publish it.
    post_ids_matched.csv    Only with the third argument (the corpus file):
                            index of the corpus row, uri, cid, match method.
                            This file has no handle and no text.

No post text is written to any output file.
"""
import csv
import hashlib
import json
import os
import sqlite3
import sys
from collections import defaultdict

csv.field_size_limit(10**9)


def norm_text(text):
    """Normalize line ends and outer spaces, so that a CSV round trip does not change the hash."""
    if text is None:
        return ""
    return str(text).replace("\r\n", "\n").replace("\r", "\n").strip()


def text_hash(text):
    return hashlib.sha256(norm_text(text).encode("utf-8")).hexdigest()


def read_database(db_path):
    """Return a dict uri -> post information. A post that is in many responses is kept one time."""
    con = sqlite3.connect("file:" + os.path.abspath(db_path) + "?mode=ro", uri=True)
    cur = con.cursor()
    cur.execute("SELECT query_info, response FROM queries")
    posts = {}
    n_rows = n_posts = n_errors = 0
    for query_info, response in cur:
        n_rows += 1
        if n_rows % 2000 == 0:
            print(f"  responses read: {n_rows:,}  posts: {n_posts:,}  unique: {len(posts):,}", flush=True)
        try:
            data = json.loads(response)
        except Exception:
            n_errors += 1
            continue
        if not isinstance(data, dict):
            continue
        for post in data.get("posts", []) or []:
            try:
                uri = post["uri"]
                author = post.get("author", {}) or {}
                record = post.get("record", {}) or {}
                n_posts += 1
                if uri in posts:
                    continue
                posts[uri] = {
                    "uri": uri,
                    "cid": post.get("cid", ""),
                    "did": author.get("did", ""),
                    "handle": author.get("handle", ""),
                    "createdAt": record.get("createdAt", ""),
                    "text_sha256": text_hash(record.get("text", "")),
                    "filterword": query_info if isinstance(query_info, str) else "",
                }
            except Exception:
                n_errors += 1
    con.close()
    print(f"Database: {n_rows:,} responses, {n_posts:,} posts, {len(posts):,} unique URIs, {n_errors:,} errors")
    return posts


def write_private(posts, out_dir):
    path = os.path.join(out_dir, "post_uris_private.csv")
    fields = ["uri", "cid", "did", "handle", "createdAt", "text_sha256", "filterword"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for p in posts.values():
            w.writerow(p)
    print(f"Wrote {path} ({len(posts):,} rows). This file contains handles. Do not publish it.")


def match_corpus(posts, corpus_path, out_dir):
    by_key = defaultdict(list)  # (handle, createdAt) -> posts
    for p in posts.values():
        by_key[(p["handle"], p["createdAt"])].append(p)

    out_path = os.path.join(out_dir, "post_ids_matched.csv")
    n = n_unique = n_text = n_ambiguous = n_missing = 0
    with open(corpus_path, encoding="utf-8-sig", newline="") as f, \
            open(out_path, "w", encoding="utf-8", newline="") as g:
        r = csv.DictReader(f)
        for col in ("index", "handle", "createdAt", "text"):
            if col not in r.fieldnames:
                sys.exit(f"Column '{col}' is not in {corpus_path}. Columns: {r.fieldnames}")
        w = csv.writer(g)
        w.writerow(["index", "uri", "cid", "match"])
        for row in r:
            n += 1
            cands = by_key.get((row["handle"], row["createdAt"]), [])
            if len(cands) == 1:
                p, how = cands[0], "handle+createdAt"
                n_unique += 1
            elif len(cands) > 1:
                h = text_hash(row["text"])
                same = [c for c in cands if c["text_sha256"] == h]
                if len(same) >= 1:
                    p, how = same[0], "handle+createdAt+text"
                    n_text += 1
                    if len(same) > 1:
                        n_ambiguous += 1
                else:
                    p, how = None, "ambiguous"
                    n_missing += 1
            else:
                p, how = None, "not found"
                n_missing += 1
            w.writerow([row["index"], p["uri"] if p else "", p["cid"] if p else "", how])
    matched = n_unique + n_text
    print(f"Corpus: {n:,} rows. Matched: {matched:,} ({100 * matched / max(n, 1):.2f} %).")
    print(f"  by handle+createdAt: {n_unique:,} | with text hash: {n_text:,} "
          f"(identical copies: {n_ambiguous:,}) | not matched: {n_missing:,}")
    print(f"Wrote {out_path} (no handle, no text).")


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    db_path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    posts = read_database(db_path)
    write_private(posts, out_dir)
    if len(sys.argv) == 4:
        match_corpus(posts, sys.argv[3], out_dir)


if __name__ == "__main__":
    main()
