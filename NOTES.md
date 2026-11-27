# Detailed notes

This file gives the details that are not in `README.md`.

## Pipeline with file names

The pipeline starts from the collected posts (`bsky_migration_posts_0.csv`). File names in the "Input" and "Output" columns are the names in the original working folder.

| Step | File | Input | Output | Used for |
|---|---|---|---|---|
| 0 | `data_collection/collect_posts.py` | Bluesky API (`app.bsky.feed.searchPosts`) | `bluesky_test_2025.db` (SQLite database with the raw API responses) | Keyword search in time windows |
| 0.1 | `data_collection/export_posts_csv.py` | `bluesky_test_2025.db` | `bsky_migration_posts_0.csv` | Export of the post fields to CSV |
| 0.2 | `data_collection/extract_post_uris.py` | `bluesky_test_2025.db`, `bsky_migration_posts_1.csv` | `post_ids_matched.csv` | Post URIs of the posts in the corpus (source of `post_ids/post_ids.csv.gz`) |
| – | `notebooks/00_model_comparison.ipynb` | annotated sample | accuracy for each model | Comparison of LLMs for the country classification |
| 1 | `notebooks/01_period_filter_and_dedup.ipynb` | `bsky_migration_posts_0.csv` | `bsky_migration_posts_1.csv` | Keeps posts from 2023–2024, removes duplicates and empty posts |
| 2 | `notebooks/02_translation.ipynb` | `bsky_migration_posts_1.csv` | `bsky_migration_posts_2.csv` | Language identification and translation to English |
| 3.1 | `notebooks/03_1_removing_posts.ipynb` | `bsky_migration_posts_2.csv` | `bsky_migration_posts_3_1.csv` | Regular-expression filters (Supplementary Table on regular expressions) |
| 3.2 | `notebooks/03_2_text_processing.ipynb` | `bsky_migration_posts_3_1.csv` | `bsky_migration_posts_3_2.csv` | Text standardization; final corpus |
| 3.3 | `notebooks/03_3_validation_sampling.ipynb` | `bsky_migration_posts_3_2.csv` | sample files for the coders | Part of the validation sample |
| 4 | `notebooks/04_1_classification.ipynb` | `bsky_migration_posts_3_2.csv` | `bsky_migration_posts_4.csv` | Country classification with an LLM |
| 5 | `notebooks/05_1_hashtag_generation.ipynb` | `bsky_migration_posts_4.csv` | `hashtags_generated_all.csv` (see note 9) | Hashtags (semantic nodes) with an LLM |
| 6 | `notebooks/06_network_analysis_{US,GB,DE}.ipynb` | `hashtags_generated_all.csv` | `{cc}_hashtag_cleaned.csv`, `{cc}_hashtag_network.json`, `{cc}_centrality.csv` | Country subsets, co-occurrence networks, centrality rankings, correlations between centrality measures |
| 6.1 | `notebooks/06_1_sentiment_network_{US,GB,DE}.ipynb` | `{cc}_hashtag_cleaned.csv` | `sentiment_result_{CC}.csv`, `{cc}_{pos,neg}.json` | Sentiment classification; sentiment-specific networks; first community detection runs |
| 6.2 | `scripts/leiden_seeded.py` | `sentiment_result_{CC}.csv` | `{cc}_{pos,neg}_leiden_seed1020.csv` | Topic communities in the manuscript (Leiden, fixed seed) |
| 6.3 | `scripts/label_communities.py` | `{cc}_{pos,neg}_leiden_seed1020.csv` | `labels_seed1020.csv` | Community labels in the manuscript |
| 7 | `notebooks/07_dialectogram_{US_GB,US_DE,GB_DE}.ipynb` | classified posts | `aligned_embeddings_{pair}.pkl`, `sense_of_separation_{pair}.csv` | GloVe embeddings, alignment, sense-separation scores |
| 7.1 | `notebooks/07_dialectogram_figures.ipynb` | `aligned_embeddings_{pair}.pkl`, `companion_{pair}.pkl` | figures | Dialectogram figures |
| 8 | `notebooks/08_validation_label_conversion.ipynb`, `notebooks/08_validation_examination.ipynb` | validation files | metrics | Validation of the country classification |

Country codes: `US`, `GB` (United Kingdom), `DE` (Germany).

## Notes on reproducibility

An exact reproduction of the results is not possible. The posts cannot be distributed, authors can delete their posts on Bluesky after the collection, and the LLM steps do not give identical output in a new run. This repository documents the procedure. The analyses after the LLM steps use the stored LLM output.

1. **LLM steps.** The country labels, the hashtags, and the community labels come from OpenAI models. A new run does not give identical output, and the models can change or become unavailable. The hashtags were generated with the default temperature.
2. **Community detection.** Leiden is a stochastic algorithm. The communities in the manuscript come from `scripts/leiden_seeded.py` with seed 1020. The Leiden cells in `notebooks/06_1_sentiment_network_*.ipynb` have no seed; their output is not used in the manuscript. With the same seed, a different version of `leidenalg` or `igraph`, or a different edge order, can give a different partition.
3. **Community labels.** The labels in the manuscript come from `scripts/label_communities.py` (one model, temperature 0, full node list of each community). The labels were generated with an earlier revision of this script that sent the same requests. The label cells in `notebooks/06_1_sentiment_network_*.ipynb` are from earlier runs.
4. **Algorithm named "infomap" in the 6.1 notebooks.** In `apply_community_detection`, the branch with the name `infomap` runs the Walktrap algorithm. The comparison of Leiden, Infomap, and Label Propagation in the Supplementary Information comes from a separate run (see `RELEASE_CHECKLIST.md`).
5. **Hashtag case.** `06_network_analysis_DE.ipynb` converts the hashtags to lowercase. The US and UK notebooks keep the original case.
6. **Text standardization.** The step that expands contractions in `03_2_text_processing.ipynb` changes "U.K." to "YOU.K." and "U.S." to "YOU.S.".
7. **Translation.** `02_translation.ipynb` translates posts with fewer than 512 characters. Longer posts keep their original text.
8. **Dialectograms.** The notebooks follow Enggaard et al. (2024) with these differences: the co-occurrence statistic uses all word pairs in a post, while GloVe uses a window of 5 words; GloVe is a custom PyTorch implementation; candidate translations are restricted to the same part of speech. In the US–GB and GB–DE notebooks, the two corpora have exchanged roles in the sense-separation step. This does not change the score. The figures in the manuscript use raw projections (`07_dialectogram_figures.ipynb`). The GloVe training in the notebooks has no fixed random seed. Thus, a new run does not give identical embeddings, and the results use the stored aligned embeddings.
9. **File names.** The networks in the manuscript use `hashtags_generated_all.csv`, the output of the first run of the hashtag step. `05_1_hashtag_generation.ipynb` is the saved version of a later run with the same model and the same prompt; it writes `bsky_migration_posts_5_1.csv`. The output of the later run is not used in the manuscript. The dialectogram notebooks read `checkpoint_250121_classified_3.csv`, a file of classified posts from an earlier run of the classification step.
10. **Post IDs.** The working files of the pipeline do not have the post URI, because the export step did not write it. `data_collection/extract_post_uris.py` reads the URIs from the database with the raw API responses and matches them to the 614,365 posts of `bsky_migration_posts_1.csv`. All posts have a match: 613,790 by account handle and time of the post, and 575 by account handle, time, and text. `data_collection/rehydrate_posts.py` is a new example script; it is not a part of the original pipeline.
11. **Collection.** The search ran on 1 and 2 January 2025 for 17 keywords, in time windows that go back from the day of the run. The search results of the API can change with time, and deleted posts are not returned. Thus, a new run of `collect_posts.py` does not give the same set of posts.

## Changes for this release

The notebooks are the working notebooks of the project with these changes:

- All cell outputs are removed, because many outputs show post text.
- API keys are replaced by the environment variable `OPENAI_API_KEY`. One cell that held only a commented access token is removed.
- The example posts in the few-shot prompts are replaced by a notice, to reduce the risk of identifying the original authors. To run these prompts, add your own examples.
- In `06_network_analysis_US.ipynb` and `06_1_sentiment_network_US.ipynb`, the name of the input file is corrected. The saved versions read `us.csv`, a file from the later run of the hashtag step (see note 9). The notebooks now read `hashtags_generated_all.csv` and `us_hashtag_cleaned.csv`, the files that the results in the manuscript use. The UK and Germany notebooks already read these files.
- In `data_collection/collect_posts.py`, the account handle and the password are read from environment variables, one typing error in a column name of the `CREATE TABLE` statement is corrected, and the `%pip install` line is a comment.
- In `data_collection/export_posts_csv.py`, the name of the database and the name of the output file are the names of the final collection.

No other code of the original pipeline was changed. `extract_post_uris.py` and `rehydrate_posts.py` were written for this release.
