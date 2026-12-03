"""Label Propagation for the six sentiment hashtag networks.
Same steps as notebooks/06_1_sentiment_network_*.ipynb: unweighted graph, largest
connected component, networkx label_propagation_communities (semi-synchronous).
The algorithm has no random step, so the same input gives the same partition.
usage: label_propagation_from_results.py <data_dir> <out_dir>
example: python3 scripts/label_propagation_from_results.py results/sentiment out"""
import sys, os, ast, pandas as pd, networkx as nx
from itertools import combinations
from collections import Counter
from networkx.algorithms.community import label_propagation_communities

D, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
SENT = {"pos": "Positive", "neg": "Negative"}
summary = []
for cc in ["us", "gb", "de"]:
    d = pd.read_csv(f"{D}/sentiment_result_{cc.upper()}.csv", usecols=["hashtags", "sentiment"], dtype=str, keep_default_na=False)
    d["tags"] = d.hashtags.apply(ast.literal_eval)
    for s in ["pos", "neg"]:
        p = d[d.sentiment == SENT[s]]
        w = Counter(t for tags in p.tags for t in tags)          # node weight = hashtag frequency
        G = nx.Graph(); G.add_nodes_from(w.keys())              # node order as in the notebooks
        for tags in p.tags:
            for a, b in combinations(sorted(tags), 2): G.add_edge(a, b)
        H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
        part = {n: i for i, com in enumerate(label_propagation_communities(H)) for n in com}
        sizes = Counter(part.values())
        newid = {old: new for new, (old, _) in enumerate(sorted(sizes.items(), key=lambda x: x[1], reverse=True))}
        rows = []
        for c in range(len(sizes)):
            nodes = sorted(((n, w[n]) for n, k in part.items() if newid[k] == c), key=lambda x: (-x[1], x[0]))
            rows.append({"Community": c, "Nodes": nodes, "Top 5 Nodes": [n for n, _ in nodes[:5]]})
        pd.DataFrame(rows).to_csv(f"{OUT}/{cc}_{s}_label_propagation.csv")
        sz = sorted(sizes.values(), reverse=True); N = H.number_of_nodes()
        r = dict(network=f"{cc}_{s}", nodes=N, edges=H.number_of_edges(), communities=len(sz), communities_10_nodes=sum(1 for x in sz if x >= 10),
                 share_largest_pct=round(100 * sz[0] / N, 1), share_top5_pct=round(100 * sum(sz[:5]) / N, 1), share_top10_pct=round(100 * sum(sz[:10]) / N, 1))
        summary.append(r); print(r, flush=True)
pd.DataFrame(summary).to_csv(f"{OUT}/label_propagation_summary.csv", index=False)
