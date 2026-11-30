"""Seeded Leiden rerun for the six sentiment hashtag networks.
Same steps as the notebooks (unweighted graph, largest connected component,
leidenalg ModularityVertexPartition), with a fixed seed.
usage: leiden_seeded.py <data_dir> <out_dir> <seed>
example: python3 scripts/leiden_seeded.py results/sentiment out 1020
If <data_dir> also has the partitions of the first runs ({cc}_{pos,neg}_leiden.csv),
the script compares the new communities with them."""
import sys, os, ast, json, pandas as pd, networkx as nx, igraph as ig, leidenalg
from itertools import combinations
from collections import Counter
D, OUT, SEED = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(OUT, exist_ok=True)
SENT = {"pos": "Positive", "neg": "Negative"}
summary = {"seed": SEED, "leidenalg": leidenalg.__version__, "igraph": ig.__version__, "networks": {}}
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
        part = leidenalg.find_partition(g, leidenalg.ModularityVertexPartition, seed=SEED)
        sizes = Counter(part.membership)
        newid = {old: new for new, (old, _) in enumerate(sorted(sizes.items(), key=lambda x: x[1], reverse=True))}
        m = {n: newid[c] for n, c in zip(g.vs["name"], part.membership)}
        rows = []
        for c in range(len(sizes)):
            nodes = sorted(((n, w[n]) for n, k in m.items() if k == c), key=lambda x: x[1], reverse=True)
            rows.append({"Community": c, "Nodes": nodes, "Top 5 Nodes": [n for n, _ in nodes[:5]], "Topic": ""})
        pd.DataFrame(rows).to_csv(f"{OUT}/{cc}_{s}_leiden_seed{SEED}.csv")
        # comparison with the stored partition
        stored = []
        if os.path.exists(f"{D}/{cc}_{s}_leiden.csv"):
            l = pd.read_csv(f"{D}/{cc}_{s}_leiden.csv", index_col=0, keep_default_na=False)
            stored = [(r["Topic"], set(n for n, _ in ast.literal_eval(r["Nodes"]))) for _, r in l.iterrows()]
        N = g.vcount(); info = []
        print(f"\n===== {cc}_{s}: posts {len(p)}, nodes {N}, edges {g.ecount()}, communities {len(sizes)}, modularity {part.modularity:.4f}")
        for r in rows[:6]:
            S = set(n for n, _ in r["Nodes"])
            j, t, rk = max((len(S & T) / len(S | T), t, i + 1) for i, (t, T) in enumerate(stored)) if stored else (None, None, None)
            print(f"  #{r['Community']+1} n={len(S)} ({100*len(S)/N:.1f}%)" + (f" | closest stored: '{t}' (stored rank {rk}, Jaccard {j:.2f})" if stored else ""))
            print("     " + ", ".join(f"{n} ({x})" for n, x in r["Nodes"][:14]))
            info.append(dict(rank=r["Community"] + 1, n=len(S), share=round(100 * len(S) / N, 1), top=[n for n, _ in r["Nodes"][:30]], closest_stored=t, stored_rank=rk, jaccard=round(j, 2) if stored else None))
        summary["networks"][f"{cc}_{s}"] = dict(posts=len(p), nodes=N, edges=g.ecount(), n_comm=len(sizes), modularity=part.modularity, top=info)
json.dump(summary, open(f"{OUT}/summary_seed{SEED}.json", "w"), indent=1, ensure_ascii=False)
