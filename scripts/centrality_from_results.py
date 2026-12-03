"""Centrality measures of the three country co-occurrence networks, and their correlations.
Same steps as notebooks/06_network_analysis_*.ipynb: nodes are the cleaned hashtags,
edge weight is the number of posts with both hashtags; betweenness and closeness use
the distance 1/weight, PageRank and eigenvector use the weight; each measure is
standardized (z-score). The measures have no random step.
usage: centrality_from_results.py <data_dir> <out_dir> [--skip-slow]
example: python3 scripts/centrality_from_results.py results/sentiment out
--skip-slow computes only PageRank and eigenvector centrality (the measure of Table 1).
Betweenness and closeness of the US network can take many hours.
Output: {us,gb,de}_centrality.csv (same columns as results/centrality/) and
centrality_correlations.csv (Spearman correlations between the measures).
Posts without hashtags give one node without a name ('' in the output); the files in
results/centrality/ have one such row for each of these posts."""
import sys, os, ast, time
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np, pandas as pd, networkx as nx
from scipy.stats import spearmanr

D, OUT = sys.argv[1], sys.argv[2]
SKIP_SLOW = "--skip-slow" in sys.argv[3:]
os.makedirs(OUT, exist_ok=True)
MEASURES = ["betweenness", "closeness", "pagerank", "eigenvector"]
NAMES = {"betweenness": "Betweenness", "closeness": "Closeness", "pagerank": "PageRank", "eigenvector": "Eigenvector"}
PAIRS = [("closeness", "betweenness"), ("closeness", "pagerank"), ("closeness", "eigenvector"),
         ("betweenness", "pagerank"), ("betweenness", "eigenvector"), ("pagerank", "eigenvector")]

def build(cc):
    d = pd.read_csv(f"{D}/sentiment_result_{cc.upper()}.csv", usecols=["hashtags"], dtype=str, keep_default_na=False)
    tags = d["hashtags"].apply(ast.literal_eval)
    counts = Counter(t for x in tags for t in x)
    G = nx.Graph()
    G.add_nodes_from(counts.keys())
    if (tags.apply(len) == 0).any(): G.add_node("")         # posts without hashtags (one node)
    edges = defaultdict(int)
    for x in tags:
        for a, b in combinations(sorted(x), 2): edges[(a, b)] += 1
    for (a, b), v in edges.items(): G.add_edge(a, b, weight=v)
    for u, v, e in G.edges(data=True): e["distance"] = 1 / e["weight"]
    return G

def zscore(c):
    v = np.array(list(c.values())); m, s = v.mean(), v.std()
    return {k: (x - m) / s for k, x in c.items()}

corr_rows = []
for cc in ["us", "gb", "de"]:
    G = build(cc)
    print(f"{cc}: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges", flush=True)
    res = {}
    for m in MEASURES:
        if SKIP_SLOW and m in ("betweenness", "closeness"): continue
        t0 = time.time()
        if m == "betweenness": c = nx.betweenness_centrality(G, weight="distance")
        elif m == "closeness": c = nx.closeness_centrality(G, distance="distance")
        elif m == "pagerank": c = nx.pagerank(G, weight="weight")
        else: c = nx.eigenvector_centrality(G, weight="weight")
        res[m] = zscore(c); print(f"   {m} done in {time.time() - t0:.0f} s", flush=True)
    cols = {}
    for m in MEASURES:
        if m not in res: continue
        ranked = sorted(res[m].items(), key=lambda x: (-x[1], x[0]))
        cols[f"standardized_{m}_id"] = [k for k, _ in ranked]
        cols[f"standardized_{m}_value"] = [v for _, v in ranked]
    pd.DataFrame(cols).to_csv(f"{OUT}/{cc}_centrality.csv", index_label="rank")
    for a, b in PAIRS:
        if a in res and b in res:
            keys = list(res[a])
            rho = spearmanr([res[a][k] for k in keys], [res[b][k] for k in keys]).correlation
            corr_rows.append(dict(country=cc.upper(), pair=f"{NAMES[a]}--{NAMES[b]}", spearman=round(rho, 4)))
if corr_rows:
    t = pd.DataFrame(corr_rows).pivot(index="pair", columns="country", values="spearman")
    order = [f"{NAMES[a]}--{NAMES[b]}" for a, b in PAIRS]
    t = t.reindex([p for p in order if p in t.index])[[c for c in ["US", "GB", "DE"] if c in t.columns]]
    t.to_csv(f"{OUT}/centrality_correlations.csv"); print(t.round(2).to_string())
