"""GPT labels for the seeded Leiden communities.
Same prompt as the notebooks. One model for all networks, temperature 0.

Run in the folder that contains the *_leiden_seed1020.csv files:
    export OPENAI_API_KEY=...          # do not write the key in this file
    python3 label_communities.py 6 gpt-4o 300
        argument 1: number of communities per network (largest first)   default 6
        argument 2: model                                               default gpt-4o
        argument 3: nodes sent per community, most frequent first       default 0 = all nodes
    optional:  export LABEL_TPM=10000   # your tokens-per-minute limit for the model
The script waits between requests to stay below the limit. Run it again to resume.
Output: <network>_leiden_seed1020_labeled.csv (column "Topic") and labels_seed1020.csv
"""
import os, sys, re, ast, json, time, glob, urllib.request, urllib.error
import pandas as pd

TOP = int(sys.argv[1]) if len(sys.argv) > 1 else 6
MODEL = sys.argv[2] if len(sys.argv) > 2 else "gpt-4o"
MAXN = int(sys.argv[3]) if len(sys.argv) > 3 else 0
TPM = int(os.environ.get("LABEL_TPM", 10000))
KEY = os.environ["OPENAI_API_KEY"]
TAG = f"_{MODEL}_n{MAXN or 'all'}"

PROMPT = """
                You are an AI trained to summarize topics based on given nodes of a community in a graph. 
                Using the list of nodes provided, identify and summarize the primary topic or theme discussed by these nodes. 
                The summary should be concise and relevant to the listed nodes and consists of less than 5 words.

                Respond only with the summary and nothing else.

                Now summarize the topic for the following nodes:
                Nodes: {nodes}
                """

def est_tokens(text):                       # rough, on the safe side (measured: about 2.2 characters per token)
    return int(len(text) / 2.0) + 50

def summarize_topic(nodes):
    prompt = PROMPT.format(nodes=nodes)
    body = json.dumps({"model": MODEL, "temperature": 0, "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": prompt}]}).encode()
    for attempt in range(8):
        try:
            req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body,
                  headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.load(r)
            used = out.get("usage", {}).get("prompt_tokens", est_tokens(prompt))
            time.sleep(min(70, 60 * used / TPM * 1.1))          # let the per-minute token budget refill
            return out["choices"][0]["message"]["content"].strip(), out.get("model", MODEL), used
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            m = re.search(r'"message":\s*"(.*?)",\s*\n', msg, re.S)
            short = (m.group(1) if m else msg)[:300]
            if e.code == 429 and "Requested" in msg:
                req_tok = int(re.search(r"Requested (\d+)", msg).group(1)); lim = int(re.search(r"Limit (\d+)", msg).group(1))
                if req_tok > lim:
                    print(f"  SKIPPED: this request has {req_tok} tokens, the limit is {lim} per minute."); return None, MODEL, req_tok
                w = re.search(r"try again in ([\d.]+)(ms|s)", msg)
                wait = (float(w.group(1)) / (1000 if w.group(2) == "ms" else 1) if w else 20) + 3
                print(f"  rate limit, wait {wait:.0f}s"); time.sleep(wait); continue
            print(f"  HTTP {e.code}: {short}")
            if "insufficient_quota" in msg or e.code in (400, 401, 403, 404): sys.exit("  stopped: a retry will not help")
            time.sleep(20)
        except Exception as e:
            print("  error, retry:", str(e)[:200]); time.sleep(10)
    return None, MODEL, 0

rows = []
for f in sorted(glob.glob("*_leiden_seed1020.csv")):
    net = f.split("_leiden_")[0]
    out = f.replace(".csv", f"{TAG}_labeled.csv")
    df = pd.read_csv(out if os.path.exists(out) else f, index_col=0, keep_default_na=False)   # resume
    for i in df.index[:TOP]:
        nodes = df.at[i, "Nodes"]                       # text of the list [(hashtag, frequency), ...], most frequent first
        n_all = len(ast.literal_eval(nodes))
        if MAXN and n_all > MAXN: nodes = str(ast.literal_eval(nodes)[:MAXN])
        if df.at[i, "Topic"]:
            topic, used, tok = df.at[i, "Topic"], MODEL, ""
        else:
            topic, used, tok = summarize_topic(nodes)
            if topic: df.at[i, "Topic"] = topic; df.to_csv(out)
        rows.append({"network": net, "rank": int(df.at[i, "Community"]) + 1, "topic": topic or "", "nodes_in_community": n_all,
                     "nodes_sent": min(n_all, MAXN) if MAXN else n_all, "top5": df.at[i, "Top 5 Nodes"], "model": used})
        print(f"{net} #{int(df.at[i, 'Community']) + 1}: {topic or '(no label)'}   [{tok} tokens]")
    df.to_csv(out)
pd.DataFrame(rows).to_csv(f"labels_seed1020{TAG}.csv", index=False)
print(f"done -> labels_seed1020{TAG}.csv")
