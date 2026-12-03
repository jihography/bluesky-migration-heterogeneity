# Result files

These files are the stored results of the analysis. They do not contain post text or user information.

`row_id` links the files of `annotations/` and `sentiment/`: rows with the same `row_id` refer to the same post. `row_id` is the row number in `annotations/post_annotations.csv`. It is not a post ID, and it does not link to `post_ids/`.

## annotations/

| File | Rows | Content |
|---|---|---|
| `post_annotations.csv` | 290,095 posts | Output of the two LLM steps for each post of the analysis |

| Column | Content |
|---|---|
| `row_id` | Row number |
| `createdyear` | Year of the post |
| `language_code` | Language of the original post |
| `country` | Country labels from the LLM (step 4), ISO codes |
| `hashtags` | Hashtags from the LLM (step 5), up to five for each post |

## sentiment/

| File | Rows | Content |
|---|---|---|
| `sentiment_result_US.csv` | 171,144 | Posts that refer to the United States |
| `sentiment_result_GB.csv` | 28,444 | Posts that refer to the United Kingdom |
| `sentiment_result_DE.csv` | 9,581 | Posts that refer to Germany |

| Column | Content |
|---|---|
| `row_id` | Row number in `post_annotations.csv` |
| `country` | Country labels of the post |
| `hashtags` | Cleaned hashtags, the nodes of the networks (step 6). The search keywords and the country names are removed, so they can differ from the hashtags of the same post in `post_annotations.csv` |
| `sentiment` | `Positive`, `Neutral`, or `Negative` (step 6.1) |
| `score` | Score of the sentiment label |

## centrality/

`{us,gb,de}_centrality.csv`: ranking of the hashtags for four centrality measures (betweenness, closeness, PageRank, eigenvector). `rank` starts at 0. For each measure, `..._id` is the hashtag at that rank and `..._value` is the standardized value.

To make the centrality files and the correlations between the measures again:

```
python3 scripts/centrality_from_results.py results/sentiment out
```

## communities/

| File | Content |
|---|---|
| `{us,gb,de}_{pos,neg}_leiden_seed1020.csv` | Topic communities of the six sentiment-specific networks (Leiden, seed 1020). `Community` 0 is the largest. `Nodes` gives each hashtag and its frequency |
| `labels_seed1020.csv` | Labels of the six largest communities of each network from the LLM (step 6.2). The manuscript uses the labels of the five largest communities, with edited capitalization |
| `network_summary_seed1020.csv` | Posts, nodes, edges, number of communities, and modularity of each network |
| `other_algorithms/{us,gb,de}_{pos,neg}_infomap_seed1020.csv` | Partitions of the same networks with Infomap (igraph, seed 1020), for the comparison of the algorithms in the Supplementary Information. `infomap_summary_seed1020.csv` gives the numbers of the comparison |
| `other_algorithms/{us,gb,de}_{pos,neg}_label_propagation.csv` | Partitions of the same networks with Label Propagation, for the comparison of the algorithms in the Supplementary Information. |

To make the community files again:

```
python3 scripts/leiden_seeded.py results/sentiment out 1020
```

With `leidenalg` 0.12.0 and `igraph` 1.0.0, the output files are identical to the files in this folder.

To make the Infomap files again:

```
python3 scripts/infomap_seeded.py results/sentiment out 1020
```

To make the Label Propagation files again (the algorithm has no random step):

```
python3 scripts/label_propagation_from_results.py results/sentiment out
```

## dialectogram/

| File | Content |
|---|---|
| `sense_of_separation_{us_gb,us_de,uk_de}.csv` | Sense-separation score of each focal word |
| `aligned_embeddings_{US_GB,US_DE,GB_DE}.pkl` | Aligned word embeddings of the two corpora (two dictionaries: word to vector with 300 dimensions) |
| `companion_{US_GB,US_DE,GB_DE}.pkl` | Word frequencies, parts of speech, and co-occurrence neighbours; input of `notebooks/07_dialectogram_figures.ipynb` |