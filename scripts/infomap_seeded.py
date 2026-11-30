"""Seeded Infomap run for the six sentiment hashtag networks.
The networks are the same as in leiden_seeded.py (unweighted graph, largest connected
component). Infomap is the implementation of igraph (community_infomap, default settings).
igraph uses the random number generator of Python, so random.seed() fixes the result.
usage: infomap_seeded.py <data_dir> <out_dir> <seed>
example: python3 scripts/infomap_seeded.py results/sentiment out 1020"""
import sys, os, ast, random, pandas as pd, networkx as nx, igraph as ig
from itertools import combinations
from collections import Counter
D, OUT, SEED = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(OUT, exist_ok=True)
SENT = {"pos": "Positive", "neg": "Negative"}
rows_sum = []
for cc in ["us", "gb", "de"]:
    d = pd.read_csv(f"{D}/sentiment_result_{cc.upper()}.csv", usecols=["hashtags", "sentiment"], low_memory=False)
    d["tags"] = d.hashtags.apply(ast.literal_eval)
    for s in ["pos", "neg"]:
        p = d[d.sentiment == SENT[s]]
        w = Counter(t for tags in p.tags for t in tags)          # node weight = hashtag frequency
        G = nx.Graph(); G.add_nodes_from(w.keys())
        for tags in p.tags:
            for a, b in combinations(sorted(tags), 2): G.add_edge(a, b)
        H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
        g = ig.Graph.TupleList(H.edges(), directed=False)
        random.seed(SEED)
        part = g.community_infomap()
        sizes = Counter(part.membership)
        newid = {old: new for new, (old, _) in enumerate(sorted(sizes.items(), key=lambda x: (-x[1], x[0])))}
        m = {n: newid[c] for n, c in zip(g.vs["name"], part.membership)}
        rows = []
        for c in range(len(sizes)):
            nodes = sorted(((n, w[n]) for n, k in m.items() if k == c), key=lambda x: (-x[1], x[0]))
            rows.append({"Community": c, "Nodes": nodes, "Top 5 Nodes": [n for n, _ in nodes[:5]]})
        pd.DataFrame(rows).to_csv(f"{OUT}/{cc}_{s}_infomap_seed{SEED}.csv")
        sz = sorted(sizes.values(), reverse=True); N = g.vcount()
        r = dict(network=f"{cc}_{s}", nodes=N, edges=g.ecount(), communities=len(sz), communities_10_nodes=sum(1 for x in sz if x >= 10),
                 share_largest_pct=round(100 * sz[0] / N, 1), share_top5_pct=round(100 * sum(sz[:5]) / N, 1), share_top10_pct=round(100 * sum(sz[:10]) / N, 1))
        rows_sum.append(r); print(r, flush=True)
pd.DataFrame(rows_sum).to_csv(f"{OUT}/infomap_summary_seed{SEED}.csv", index=False)
