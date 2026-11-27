# Open items before a public release

This file is for the authors. Remove it when the items are closed.

## Scope

This repository contains the data collection scripts, the analysis code, and the list of post IDs. The post text and the account information are not in the repository.

- [ ] Co-authors: confirm this scope (post IDs and collection scripts, as proposed by Tom).
- [ ] Confirm that the Data availability and Code availability statements in the manuscript agree with this scope.
- [ ] Decide if labels (country, sentiment, hashtags) are added to the post ID list. At this time, the list has only the post URI and two flags for the filter steps.
- [ ] Decide where the referees get access: public repository, or files uploaded to the submission system.
- [x] Version of the collection script: the script writes to `bluesky_test_2025.db`, and all 614,365 posts of the corpus match a post in this database.

## Code that is not in the repository yet

- [ ] Benchmark of the six LLMs (Methods table): `notebooks/00_model_comparison.ipynb` has an OpenAI section and an Anthropic section, each with one model name in the saved version. The code for the Google model is not in the project folder.
- [ ] Comparison of Leiden, Infomap, and Label Propagation (Supplementary Information).
- [ ] Script that writes `companion_{pair}.pkl`, the input of `07_dialectogram_figures.ipynb`.
- [ ] Sampling code for the first part of the validation sample.

## Decisions

- [ ] License for the code.
- [ ] Derived data for a repository with a DOI (for example Zenodo): per-post labels without text and without account information, network edge lists without text, community partitions and labels, sense-separation tables, aligned embeddings.
- [x] Post identifiers: the post URIs were extracted from the database of the final collection (`data_collection/extract_post_uris.py`, `post_ids/post_ids.csv.gz`).
- [ ] Corrected dialectogram implementation (`dialectogram_utils.py`): include it as an extra, or keep it out.

## Checks

- [ ] Revoke the API keys that were in the working notebooks.
- [x] Run of the hashtag step that feeds the networks in the manuscript: `hashtags_generated_all.csv` (first run). The country filter and the cleaning step of `06_network_analysis_*` on this file give the hashtags of the stored `sentiment_result_{US,GB,DE}.csv` files for all posts (`NOTES.md`, note 9).
- [ ] Record the package versions of the original environment in `requirements.txt`.
