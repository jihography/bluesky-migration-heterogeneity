# Open items before a public release

This file is for the authors. Remove it when the items are closed.

## Code that is not in the repository yet

- [ ] Data collection: the scripts in `data_collection/` are the versions of September 2024 from the project folder. Confirm that they are the versions of the final collection (January 2025). In `bluesky_8_tag-collection.py`, the exploratory part after the main loop has a syntax error (line 190) in the saved version.
- [ ] Benchmark of the six LLMs (Methods table): `notebooks/00_model_comparison.ipynb` has an OpenAI section and an Anthropic section, each with one model name in the saved version. The code for the Google model is not in the project folder.
- [ ] Comparison of Leiden, Infomap, and Label Propagation (Supplementary Information).
- [ ] Script that writes `companion_{pair}.pkl`, the input of `07_dialectogram_figures.ipynb`.
- [ ] Sampling code for the first part of the validation sample.

## Decisions

- [ ] License for the code.
- [ ] Derived data for a repository with a DOI (for example Zenodo): per-post labels without text and without account information, network edge lists without text, community partitions and labels, sense-separation tables, aligned embeddings.
- [ ] Post identifiers: the export script does not write the Bluesky post URI to the CSV files. The raw API responses in the SQLite database should contain it. Check if the database of the final collection is available.
- [ ] Corrected dialectogram implementation (`dialectogram_utils.py`): include it as an extra, or keep it out.

## Checks

- [ ] Revoke the API keys that were in the working notebooks.
- [ ] Confirm which run of the hashtag step feeds the networks in the manuscript (see README, note 9).
- [ ] Record the package versions of the original environment in `requirements.txt`.
