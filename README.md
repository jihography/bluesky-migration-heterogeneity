# Migration discourse on Bluesky: analysis code

Code for the manuscript

> **Different Borders, Different Meanings: Analyzing Country-Level Heterogeneity in Migration Discourse on Bluesky**
> Jisu Kim, Jiho Kwak, Egor Kotov, Tom Theile

The study compares migration-related posts on Bluesky (2023–2024) that refer to the United States, the United Kingdom, and Germany. It uses three analyses: semantic co-occurrence networks of LLM-generated hashtags, sentiment-specific topic communities, and dialectograms of word embeddings.

This repository contains the code. It does not contain the posts or the account information (see [Data](#data)).

## Repository structure

```
data_collection/   Scripts that collect the posts through the Bluesky API
notebooks/   Analysis notebooks, in the order of the pipeline (outputs removed)
scripts/     Scripts for the final community detection and community labels
prompts/     The three LLM prompts (example posts removed)
requirements.txt
RELEASE_CHECKLIST.md   Open items before a public release
```

## Pipeline

File names in the "Input" and "Output" columns are the names in the original working folder.

| Step | File | Input | Output | Used for |
|---|---|---|---|---|
| 0 | `data_collection/bluesky_8_tag-collection.py` | Bluesky API (`app.bsky.feed.searchPosts`) | SQLite database with the raw API responses | Keyword search in time windows |
| 0.1 | `data_collection/bluesky_9_readtweets_export_csv.py` | SQLite database | `*_tweets_migration.csv` | Export of the post fields to CSV |
| – | `notebooks/00_model_comparison.ipynb` | annotated sample | accuracy for each model | Comparison of LLMs for the country classification |
| 1 | `notebooks/01_period_filter_and_dedup.ipynb` | `bsky_migration_posts_0.csv` | `bsky_migration_posts_1.csv` | Keeps posts from 2023–2024, removes duplicates and empty posts |
| 2 | `notebooks/02_translation.ipynb` | `bsky_migration_posts_1.csv` | `bsky_migration_posts_2.csv` | Language identification and translation to English |
| 3.1 | `notebooks/03_1_removing_posts.ipynb` | `bsky_migration_posts_2.csv` | `bsky_migration_posts_3_1.csv` | Regular-expression filters (Supplementary Table on regular expressions) |
| 3.2 | `notebooks/03_2_text_processing.ipynb` | `bsky_migration_posts_3_1.csv` | `bsky_migration_posts_3_2.csv` | Text standardization; final corpus |
| 3.3 | `notebooks/03_3_validation_sampling.ipynb` | `bsky_migration_posts_3_2.csv` | sample files for the coders | Part of the validation sample |
| 4 | `notebooks/04_1_classification.ipynb` | `bsky_migration_posts_3_2.csv` | `bsky_migration_posts_4.csv` | Country classification with an LLM |
| 5.1 | `notebooks/05_1_hashtag_generation.ipynb` | `bsky_migration_posts_4.csv` | `bsky_migration_posts_5_1.csv` | Hashtags (semantic nodes) with an LLM |
| 5.2 | `notebooks/05_2_splitting.ipynb` | `bsky_migration_posts_5_1.csv` | one file per country | Country-referential subsets |
| 6 | `notebooks/06_network_analysis_{US,GB,DE}.ipynb` | country subset | `{cc}_hashtag_cleaned.csv`, `{cc}_hashtag_network.json`, `{cc}_centrality.csv` | Co-occurrence networks, centrality rankings, correlations between centrality measures |
| 6.1 | `notebooks/06_1_sentiment_network_{US,GB,DE}.ipynb` | country subset (US) or `{cc}_hashtag_cleaned.csv` (GB, DE) | `sentiment_result_{CC}.csv`, `{cc}_{pos,neg}.json` | Sentiment classification; sentiment-specific networks; first community detection runs |
| 6.2 | `scripts/leiden_seeded.py` | `sentiment_result_{CC}.csv` | `{cc}_{pos,neg}_leiden_seed1020.csv` | Topic communities in the manuscript (Leiden, fixed seed) |
| 6.3 | `scripts/label_communities.py` | `{cc}_{pos,neg}_leiden_seed1020.csv` | `labels_seed1020.csv` | Community labels in the manuscript |
| 7 | `notebooks/07_dialectogram_{US_GB,US_DE,GB_DE}.ipynb` | classified posts | `aligned_embeddings_{pair}.pkl`, `sense_of_separation_{pair}.csv` | GloVe embeddings, alignment, sense-separation scores |
| 7.1 | `notebooks/07_dialectogram_figures.ipynb` | `aligned_embeddings_{pair}.pkl`, `companion_{pair}.pkl` | figures | Dialectogram figures |
| 8 | `notebooks/08_validation_label_conversion.ipynb`, `notebooks/08_validation_examination.ipynb` | validation files | metrics | Validation of the country classification |

Country codes: `US`, `GB` (United Kingdom), `DE` (Germany).

## Models and settings

| Task | Model | Settings |
|---|---|---|
| Translation | `Helsinki-NLP/opus-mt-mul-en` | Language identification with `langdetect` (seed 0) |
| Country classification | OpenAI `gpt-4o-mini` | Temperature 0, batches of 30 posts |
| Hashtag generation | OpenAI `gpt-4o-mini` | Default temperature, batches of 30 posts |
| Sentiment | `cardiffnlp/twitter-roberta-base-sentiment-latest` | Label with the highest score |
| Community detection | Leiden (`leidenalg` 0.12.0, `igraph` 1.0.0) | Modularity, unweighted graph, largest connected component, seed 1020 |
| Community labels | OpenAI `gpt-4o` (snapshot `gpt-4o-2024-08-06`) | Temperature 0 |
| Word embeddings | GloVe, implemented in PyTorch in the notebooks | One model per corpus, aligned with orthogonal Procrustes |

The OpenAI notebooks use the `openai` Python package before version 1.0 (`openai.ChatCompletion`). Set the key in the environment variable `OPENAI_API_KEY`.

## Data

The posts were collected through the public Bluesky API. The posts contain account handles and personal opinions on a political topic. Thus, the post text, the account information, and the database with the raw API responses are not in this repository.

The intermediate files that the notebooks write (for example the network JSON files) also contain post text. Do not add these files to the repository. The `.gitignore` file excludes data files.

The keywords, the collection period, and the filters are described in the manuscript and in `notebooks/03_1_removing_posts.ipynb`.

## Notes on reproducibility

1. **LLM steps.** The country labels, the hashtags, and the community labels come from OpenAI models. A new run does not give identical output, and the models can change or become unavailable. The hashtags were generated with the default temperature. All analyses after these steps use the stored LLM output.
2. **Community detection.** Leiden is a stochastic algorithm. The communities in the manuscript come from `scripts/leiden_seeded.py` with seed 1020. The Leiden cells in `notebooks/06_1_sentiment_network_*.ipynb` have no seed; their output is not used in the manuscript. With the same seed, a different version of `leidenalg` or `igraph`, or a different edge order, can give a different partition.
3. **Community labels.** The labels in the manuscript come from `scripts/label_communities.py` (one model, temperature 0, full node list of each community). The labels were generated with an earlier revision of this script that sent the same requests. The label cells in `notebooks/06_1_sentiment_network_*.ipynb` are from earlier runs.
4. **Algorithm named "infomap" in the 6.1 notebooks.** In `apply_community_detection`, the branch with the name `infomap` runs the Walktrap algorithm. The comparison of Leiden, Infomap, and Label Propagation in the Supplementary Information comes from a separate run (see `RELEASE_CHECKLIST.md`).
5. **Hashtag case.** `06_network_analysis_DE.ipynb` converts the hashtags to lowercase. The US and UK notebooks keep the original case.
6. **Text standardization.** The step that expands contractions in `03_2_text_processing.ipynb` changes "U.K." to "YOU.K." and "U.S." to "YOU.S.".
7. **Translation.** `02_translation.ipynb` translates posts with fewer than 512 characters. Longer posts keep their original text.
8. **Dialectograms.** The notebooks follow Enggaard et al. (2024) with these differences: the co-occurrence statistic uses all word pairs in a post, while GloVe uses a window of 5 words; GloVe is a custom PyTorch implementation; candidate translations are restricted to the same part of speech. In the US–GB and GB–DE notebooks, the two corpora have exchanged roles in the sense-separation step. This does not change the score. The figures in the manuscript use raw projections (`07_dialectogram_figures.ipynb`). The GloVe training in the notebooks has no fixed random seed. Thus, a new run does not give identical embeddings, and the results use the stored aligned embeddings.
9. **Collection scripts.** The scripts are interactive cell scripts (`#%%`). In the saved version of the keyword list, one keyword is active and the other keywords are comments. The export script writes the handle, the display name, the text, the timestamps, and the engagement counts; it does not write the post URI.
10. **File names.** Some notebooks read files that earlier runs of a step saved under other names (for example `hashtags_generated_all.csv` and `checkpoint_250121_classified_3.csv`).

## Differences between the country notebooks

The notebooks for the three countries have the same steps. These settings are different:

| Setting | US | GB | DE |
|---|---|---|---|
| Input of `06_network_analysis` | `us.csv` | `hashtags_generated_all.csv` | `hashtags_generated_all.csv` |
| Country filter (`country` contains) | `US` | `GB` | `DE` |
| Country names removed from the hashtags | united states, US, USA, america | united kingdom, great britain, UK | germany |
| Hashtag case | original | original | lowercase |
| Input of `06_1_sentiment_network` | `us.csv` | `gb_hashtag_cleaned.csv` | `de_hashtag_cleaned.csv` |

The 17 search keywords and five related forms (migrants, immigrants, refugees, asylum seeker, asylum seekers) are removed from the hashtags in all three notebooks.

The three dialectogram notebooks read the same file of classified posts and select the posts of each country with the `country` column. In the sense-separation step, `US_DE` uses the first corpus as corpus 1; `US_GB` and `GB_DE` use the second corpus as corpus 1 (see note 8).

## Changes for this release

The notebooks are the working notebooks of the project with these changes:

- All cell outputs are removed, because many outputs show post text.
- API keys are replaced by the environment variable `OPENAI_API_KEY`. One cell that held only a commented access token is removed.
- The example posts in the few-shot prompts are replaced by a notice, to reduce the risk of identifying the original authors. To run these prompts, add your own examples.
- Comments are translated to English.
- Exploratory cells at the end of the first notebook, which are not used in the manuscript, are removed.
- In the collection scripts, private file paths and one example account handle are replaced by placeholders.
- Files are renamed so that they sort in pipeline order.

No other code was changed.

## Requirements

Python 3 and the packages in `requirements.txt`. The spaCy model `en_core_web_sm` and the NLTK resources `punkt`, `punkt_tab`, and `stopwords` are also necessary.

## Reference for the dialectogram method

Enggaard, T., Lohse, A., Pedersen, M. A., & Lehmann, S. (2024). Analyzing differences between discursive communities using dialectograms. *Scientific Reports*, 14, 22497.
