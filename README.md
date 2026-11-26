# Migration discourse on Bluesky: analysis code

Code for the manuscript

> **Different Borders, Different Meanings: Analyzing Country-Level Heterogeneity in Migration Discourse on Bluesky**
> Jisu Kim, Jiho Kwak, Egor Kotov, Tom Theile

The study compares migration-related posts on Bluesky (2023–2024) that refer to the United States, the United Kingdom, and Germany. It uses three analyses: semantic co-occurrence networks of LLM-generated hashtags, sentiment-specific topic communities, and dialectograms of word embeddings.

This repository contains the analysis code. It does not contain the posts, the account information, or the data collection scripts (see [Data](#data)).

## Repository structure

```
notebooks/   Analysis notebooks, in the order of the pipeline (outputs removed)
scripts/     Scripts for the final community detection and community labels
prompts/     The three LLM prompts (example posts removed)
requirements.txt
RELEASE_CHECKLIST.md   Open items before a public release
```

## Pipeline

```mermaid
flowchart TD
    M["0 Model comparison"] -.-> E
    A["Collected posts"] --> B["1 Period filter and deduplication"]
    B --> C["2 Translation to English"]
    C --> D["3.1–3.2 Regular-expression filters<br/>and text standardization"]
    D --> E["4 Country classification (LLM)"]
    D --> J["3.3, 8 Validation of the<br/>country classification"]
    E --> J
    E --> F["5 Hashtag generation (LLM)"]
    E --> I["7–7.1 Dialectograms:<br/>word embeddings, alignment,<br/>sense separation, figures"]
    F --> G["6 Co-occurrence networks<br/>and centrality"]
    G --> H["6.1 Sentiment-specific networks"]
    H --> K["6.2–6.3 Topic communities and labels<br/>(Leiden, LLM)"]
```

The numbers in the diagram are the step numbers in the table. The pipeline starts from the collected posts (`bsky_migration_posts_0.csv`). File names in the "Input" and "Output" columns are the names in the original working folder.

| Step | File | Input | Output | Used for |
|---|---|---|---|---|
| – | `notebooks/00_model_comparison.ipynb` | annotated sample | accuracy for each model | Comparison of LLMs for the country classification |
| 1 | `notebooks/01_period_filter_and_dedup.ipynb` | `bsky_migration_posts_0.csv` | `bsky_migration_posts_1.csv` | Keeps posts from 2023–2024, removes duplicates and empty posts |
| 2 | `notebooks/02_translation.ipynb` | `bsky_migration_posts_1.csv` | `bsky_migration_posts_2.csv` | Language identification and translation to English |
| 3.1 | `notebooks/03_1_removing_posts.ipynb` | `bsky_migration_posts_2.csv` | `bsky_migration_posts_3_1.csv` | Regular-expression filters (Supplementary Table on regular expressions) |
| 3.2 | `notebooks/03_2_text_processing.ipynb` | `bsky_migration_posts_3_1.csv` | `bsky_migration_posts_3_2.csv` | Text standardization; final corpus |
| 3.3 | `notebooks/03_3_validation_sampling.ipynb` | `bsky_migration_posts_3_2.csv` | sample files for the coders | Part of the validation sample |
| 4 | `notebooks/04_1_classification.ipynb` | `bsky_migration_posts_3_2.csv` | `bsky_migration_posts_4.csv` | Country classification with an LLM |
| 5 | `notebooks/05_1_hashtag_generation.ipynb` | `bsky_migration_posts_4.csv` | `hashtags_generated_all.csv` | Hashtags (semantic nodes) with an LLM |
| 6 | `notebooks/06_network_analysis_{US,GB,DE}.ipynb` | `hashtags_generated_all.csv` | `{cc}_hashtag_cleaned.csv`, `{cc}_hashtag_network.json`, `{cc}_centrality.csv` | Country subsets, co-occurrence networks, centrality rankings, correlations between centrality measures |
| 6.1 | `notebooks/06_1_sentiment_network_{US,GB,DE}.ipynb` | `{cc}_hashtag_cleaned.csv` | `sentiment_result_{CC}.csv`, `{cc}_{pos,neg}.json` | Sentiment classification; sentiment-specific networks; first community detection runs |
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

The posts were collected through the public Bluesky API.

The data collection scripts are available from the authors on request. For the data, refer to the Data availability statement of the manuscript.

## Requirements

Python 3 and the packages in `requirements.txt`. The spaCy model `en_core_web_sm` and the NLTK resources `punkt`, `punkt_tab`, and `stopwords` are also necessary.

## Comments

If you find an error or have a comment, open a GitHub issue in this repository or send an email to the authors. We will use your comments to correct the repository.

## Reference for the dialectogram method

Enggaard, T., Lohse, A., Pedersen, M. A., & Lehmann, S. (2024). Analyzing differences between discursive communities using dialectograms. *Scientific Reports*, 14, 22497.
