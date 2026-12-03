# Migration discourse on Bluesky: code, post IDs, and results

Code, post IDs, and result files for the manuscript

> **Different Borders, Different Meanings: Analyzing Country-Level Heterogeneity in Migration Discourse Online**
> Jisu Kim, Jiho Kwak, Egor Kotov, Tom Theile, *Under Review*

## Abstract

Migration is a prominent political topic, but its framing varies across country-referential contexts. This study examines migration-related discourse on Bluesky from 2023 to 2024 in posts referring to the United States, the United Kingdom, and Germany across three levels: thematic centrality, affective organization, and lexical framing. We use a large language model to identify the country discussed in each post, rather than infer the author's location, and combine semantic network analysis, sentiment classification, community detection, and dialectograms. Political actors and policy themes occupy central positions across three corpora, alongside references to US partisan politics and border enforcement, UK Brexit and asylum debates, and German far-right politics and refugee policy. Posts classified as negative outnumber those classified as positive across all three corpora. Negative-sentiment communities emphasize political conflict and governance, while positive-sentiment communities include mobility, culture, and community support. Lexical comparisons highlight economic and immigration-related associations of *worker* in US-referential posts, party-related associations of *alternative* in Germany-referential posts, and contrasting Brexit-related and migration-governance associations of *EU* in UK- and Germany-referential posts, respectively. These analyses characterize how thematic organization, affective tone, and lexical associations differ across country-referential migration discussions, without treating the patterns as representative national attitudes or sentiment as migration stance.

## Repository

The study compares migration-related posts on Bluesky (2023–2024) that refer to the United States (`US`), the United Kingdom (`GB`), and Germany (`DE`). This repository contains the data collection scripts, the analysis code, the LLM prompts, the list of post IDs, and the result files. It does not contain the post text or the account information.

## Contents

| Path | Content |
|---|---|
| `data_collection/` | Collection of the posts through the Bluesky API, export, post IDs, rehydration |
| `post_ids/` | List of the post IDs (post URIs) of the collected posts |
| `notebooks/` | Analysis notebooks in pipeline order (outputs removed) |
| `scripts/` | Community detection, community labels, and centrality from the result files |
| `prompts/` | The three LLM prompts (example posts removed) |
| `results/` | Result files: LLM annotations, sentiment labels, centrality, communities, dialectograms (no post text, no user information) |

## Pipeline

```mermaid
flowchart TD
    M["Model comparison"] -.-> E
    A["0 Data collection<br/>(Bluesky API)"] --> B["1 Period filter and deduplication"]
    B --> C["2 Translation to English"]
    C --> D["3 Regular-expression filters<br/>and text standardization"]
    D --> E["4 Country classification (LLM)"]
    E --> F["5 Hashtag generation (LLM)"]
    E --> I["7 Dialectograms:<br/>word embeddings, alignment,<br/>sense separation"]
    E --> J["8 Validation of the<br/>country classification"]
    F --> G["6 Co-occurrence networks<br/>and centrality"]
    G --> H["6.1 Sentiment-specific networks"]
    H --> K["6.2 Topic communities and labels<br/>(Leiden, LLM)"]
```

The numbers in the diagram are the step numbers in the table.

| Step | File | Purpose |
|---|---|---|
| 0 | `data_collection/collect_posts.py`, `data_collection/export_posts_csv.py` | Keyword search through the Bluesky API; export to CSV |
| – | `00_model_comparison` | Comparison of LLMs for the country classification |
| 1 | `01_period_filter_and_dedup` | Posts from 2023–2024; duplicates and empty posts removed |
| 2 | `02_translation` | Language identification and translation to English |
| 3 | `03_1_removing_posts`, `03_2_text_processing`, `03_3_validation_sampling` | Regular-expression filters, text standardization, validation sample |
| 4 | `04_1_classification` | Country classification with an LLM |
| 5 | `05_1_hashtag_generation` | Hashtags (semantic nodes) with an LLM |
| 6 | `06_network_analysis_{US,GB,DE}` | Co-occurrence networks and centrality rankings |
| 6.1 | `06_1_sentiment_network_{US,GB,DE}` | Sentiment classification and sentiment-specific networks |
| 6.2 | `scripts/leiden_seeded.py`, `scripts/label_communities.py` | Topic communities and community labels in the manuscript |
| 7 | `07_dialectogram_{US_GB,US_DE,GB_DE}`, `07_dialectogram_figures` | Word embeddings, alignment, sense-separation scores, figures |
| 8 | `08_validation_label_conversion`, `08_validation_examination` | Validation of the country classification |

## Models and settings

| Task | Model | Settings |
|---|---|---|
| Translation | `Helsinki-NLP/opus-mt-mul-en` | Language identification with `langdetect` (seed 0) |
| Country classification | OpenAI `gpt-4o-mini` | Temperature 0 |
| Hashtag generation | OpenAI `gpt-4o-mini` | Default temperature |
| Sentiment | `cardiffnlp/twitter-roberta-base-sentiment-latest` | Label with the highest score |
| Community detection | Leiden (`leidenalg` 0.12.0, `igraph` 1.0.0) | Modularity, largest connected component, seed 1020 |
| Community labels | OpenAI `gpt-4o` (`gpt-4o-2024-08-06`) | Temperature 0 |
| Word embeddings | GloVe (PyTorch implementation in the notebooks) | One model per corpus, aligned with orthogonal Procrustes |

## Data

The posts were collected through the public Bluesky API on 1 and 2 January 2025. To protect the rights of the post authors, the original data files are not provided in this repository.

Instead, `post_ids/post_ids.csv.gz` gives the post ID (post URI) of each of the 614,365 posts of the collection (posts from 2023–2024, duplicates removed). The columns are:

| Column | Content |
|---|---|
| `post_uri` | Post URI (`at://<account DID>/app.bsky.feed.post/<record key>`) |
| `after_filters` | 1 = the post passed the regular-expression filters (527,405 posts) |
| `final_corpus` | 1 = the post is in the final corpus (527,237 posts) |

With `data_collection/rehydrate_posts.py`, you can download the posts again from Bluesky. Posts that the authors deleted after the collection are not available. For more information, refer to the Data availability statement of the manuscript.

## Results

`results/` contains the stored results of the analysis. The files do not contain post text or user information. `results/README.md` gives the columns of each file.

`row_id` links the files in `results/annotations/` and `results/sentiment/`: rows with the same `row_id` refer to the same post.

| Folder | Content | Step |
|---|---|---|
| `results/annotations/` | Country labels and hashtags of the 290,095 posts of the analysis | 4, 5 |
| `results/sentiment/` | Cleaned hashtags and sentiment label of each post for the US, the UK, and Germany | 6, 6.1 |
| `results/centrality/` | Centrality rankings of the hashtags | 6 |
| `results/communities/` | Topic communities and their labels | 6.2 |
| `results/dialectogram/` | Sense-separation scores, aligned embeddings, and the input of the figures | 7 |

The scripts in `scripts/` use only the files in `results/sentiment/` and give the files in `results/centrality/` and `results/communities/` again:

| Script | Output |
|---|---|
| `scripts/centrality.py` | Centrality rankings and the correlations between the centrality measures |
| `scripts/leiden_seeded.py` | Topic communities (Leiden, seed 1020) |
| `scripts/infomap_seeded.py` | Infomap partitions (seed 1020) |
| `scripts/label_propagation.py` | Label Propagation partitions |
| `scripts/label_communities.py` | Community labels (OpenAI API key necessary) |

## Comments

If you find an error or have a comment, open a GitHub issue or send an email to the authors.

## Reference for the dialectogram method

Enggaard, T., Lohse, A., Pedersen, M. A., & Lehmann, S. (2024). Analyzing differences between discursive communities using dialectograms. *Scientific Reports*, 14, 22497.  https://doi.org/10.1038/s41598-024-72144-1
