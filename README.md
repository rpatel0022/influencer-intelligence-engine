# Influencer Intelligence Engine

AI-powered brand-creator matching system that takes a campaign brief and returns ranked influencer recommendations with marketing-native explanations.

Built as a focused demonstration of recommendation system architecture: two-stage retrieval (semantic embeddings → learned re-ranking), multi-dimensional feature engineering, and domain-fluent explainability.

<p align="center">
  <img src="screenshots/matched_creators.png" alt="Ranked creator matches with AI-generated match analysis" width="800"/>
</p>

## Quick Start

```bash
pip install -r requirements.txt
python train.py              # Generate data, compute embeddings, train model (~30s)
streamlit run app/main.py    # Launch at localhost:8501
```

Optional: set `GEMINI_API_KEY` for AI-powered match explanations (falls back to template-based explanations without it).

## How It Works

```
Brand Brief → Semantic Retrieval → Feature Engineering → Re-Ranking → Explanation
              (cosine similarity)   (8 dimensions)       (XGBRanker)   (Gemini/template)
```

1. **Semantic Retrieval** — Encodes briefs and creator profiles into the same embedding space (all-mpnet-base-v2). Cosine similarity retrieves top-100 candidates.

2. **Feature Engineering** — Computes 8 match dimensions per (brief, creator) pair: content similarity, audience overlap, engagement score, comment quality, brand safety, category match, reach efficiency, audience freshness.

3. **Re-Ranking** — XGBRanker with `rank:ndcg` objective learns non-linear feature interactions. Category match is the dominant signal (73% feature importance).

4. **Explainability** — Gemini generates marketing-native explanations that reference specific audience demographics, engagement benchmarks, and risk factors. Sounds like a strategist, not a model.

## Demo

**Enter a campaign brief** — select from 10 pre-built briefs or write your own.

<img src="screenshots/brief_input.png" alt="Campaign brief input with Xbox Starfield preset loaded" width="800"/>

**Get ranked matches** — each with an AI-generated explanation that reads like a strategist wrote it, not a model.

<img src="screenshots/matched_creators.png" alt="Top creator match with expanded match analysis" width="800"/>

**Inspect the data** — distribution validation, evaluation metrics, and honest limitations.

<img src="screenshots/model_transparency.png" alt="Data quality charts and distribution validation" width="800"/>

### Sample Match Explanation

**Xbox RPG Campaign → Top Match:**

> @ariaplays's community-focused streams approach to esports commentary, speedruns, MMO raids aligns with Xbox's authentic campaign tone. Their audience skews 78% male with 58% in the 18-24 bracket and 28% in 25-34, closely matching the campaign's target of 72% male, age 18-34. Their 4.1% engagement rate is 18% above the gaming niche median of 3.5%. Consideration: 23% sponsored content ratio is elevated — audience may show ad fatigue.

## Architecture

```
src/
├── data/
│   ├── schemas.py          # Influencer, BrandBrief, MatchResult dataclasses
│   ├── archetypes.py       # 6 niche definitions with cited benchmarks
│   ├── generator.py        # Synthetic data: 500 profiles, 5 correlated features
│   ├── briefs.py           # 10 realistic campaign briefs
│   └── store.py            # SQLite CRUD
├── matching/
│   ├── embedder.py         # Sentence transformer encoding
│   ├── candidate_generator.py  # Cosine similarity top-K
│   ├── feature_engineer.py # 8 match dimensions
│   ├── reranker.py         # XGBRanker training + inference
│   └── pipeline.py         # End-to-end orchestration
├── explainability/
│   └── explainer.py        # Gemini + fallback explanations
└── evaluation/
    ├── metrics.py           # NDCG@K, Precision@K
    └── experiments.py       # Embedding-only vs re-ranker comparison
```

## Key Design Decisions

- **One model, done well.** XGBRanker with NDCG ranking objective, not three models compared on synthetic data.
- **Two-stage retrieval.** Embedding similarity for candidate generation, learned re-ranker for precision. Standard production pattern.
- **Gemini for explanations, not SHAP.** Marketing people need to understand why a match matters, not what the feature weights are.
- **Documented assumptions.** Every data distribution is cited, every correlation explained. See `src/data/archetypes.py`.
- **Honest evaluation.** Pipeline validates correctness, not production performance. Limitations are documented, not hidden.

## Evaluation

The pipeline is validated with a sanity check: do the right creators surface for each brief?

| Campaign Brief | Top 5 Niches | Makes Sense? |
|----------------|-------------|--------------|
| Xbox — Starfield RPG Launch | 5/5 Gaming | Yes — RPG keywords match gaming creators |
| Sephora — Clean Beauty | 5/5 Beauty | Yes — beauty niche + female audience alignment |
| Nike — Running Community | 5/5 Fitness | Yes — fitness niche + engagement-heavy creators |
| HelloFresh — Weeknight Cooking | 5/5 Food | Yes — food niche + family demographic match |
| Samsung — Galaxy Unpacked | 5/5 Tech | Yes — tech niche + product launch keywords align |

The re-ranker improves on embedding-only retrieval by capturing non-linear feature interactions (e.g., a gaming creator with high engagement *and* low sponsored saturation ranks higher than one with just high content similarity).

*All evaluation is on synthetic data. This validates pipeline correctness — production validation would require real campaign outcome data, counterfactual evaluation, and temporal train/test splits. See the Transparency tab in the app for full details.*

## Limitations

- Synthetic data — distributions are cited but real data has more variance and edge cases
- Content representations use bio text and keywords, not actual post analysis
- Evaluation uses synthetic labels — offline NDCG doesn't predict online performance
- No counterfactual evaluation without real campaign outcome data

See the Transparency tab in the app for full limitations analysis and what production deployment would require.

## Tech Stack

Python 3.11+ · sentence-transformers · XGBoost · Streamlit · SQLite · Gemini (optional)
