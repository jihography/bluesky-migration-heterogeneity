# Open items before a public release

This file is for the authors. Remove it when the items are closed.

## Code that is not in the repository yet

- [ ] Data collection scripts (Bluesky API).
- [ ] Benchmark of the six LLMs on 200 annotated posts (Methods table).
- [ ] Comparison of Leiden, Infomap, and Label Propagation (Supplementary Information).
- [ ] Script that writes `companion_{pair}.pkl`, the input of `07_dialectogram_figures.ipynb`.
- [ ] Sampling code for the first part of the validation sample.

## Decisions

- [ ] License for the code.
- [ ] Derived data for a repository with a DOI (for example Zenodo): per-post labels without text and without account information, network edge lists without text, community partitions and labels, sense-separation tables, aligned embeddings.
- [ ] Post identifiers: the working files have no Bluesky post URI. Check if the raw collection has them.
- [ ] Corrected dialectogram implementation (`dialectogram_utils.py`): include it as an extra, or keep it out.

## Checks

- [ ] Revoke the API keys that were in the working notebooks.
- [ ] Confirm which run of the hashtag step feeds the networks in the manuscript (see README, note 9).
- [ ] Record the package versions of the original environment in `requirements.txt`.
