# Influencer Intelligence Engine — Project Plan (v2)

> **Goal:** Build a demo that makes Rushi's candidacy undeniable for an AI Engineer role at Ayzenberg
> **Timeline:** 4 weeks (April 14 – May 10, 2026)
> **Cost:** $0 (all free tools, runs locally)
> **Audience:** Robert (recruiter) → Julian B. (Director of AI Engineering) → Eric Ayzenberg (CEO)
> **Philosophy:** Build less, build it exceptionally well. Domain fluency over technical breadth.

---

## Why This Project

Ayzenberg's core AI product is **soulmates.ai** — a platform that matches brands with influencers using psychometric profiling, semantic analysis, and social speech processing. This project builds a focused working version of that concept.

**What EfficiencyMate already proved:** Multi-agent orchestration, vision AI, embeddings/clustering, SSE, full-stack (Next.js + FastAPI), analytics dashboards.

**What this project adds (NEW skills):**
- Recommendation systems (two-stage: candidate generation → learned re-ranking)
- Multi-dimensional matching with domain-fluent explainability
- Synthetic data generation with documented real-world assumptions
- Honest evaluation with clear limitations analysis
- Deep marketing/influencer domain understanding

---

## The ONE Thing This Demo Must Nail

**The match explanation.**

When Julian enters a brand brief and reads the output, it must sound like a marketing strategist wrote it — not like a model dumped feature weights.

Bad: "This influencer matched because content_similarity was 0.87 and engagement_rate was 0.042"

Good: "This gaming creator's humor-driven RPG content aligns with Xbox's 'authentic gamer' positioning. Their audience skews 68% male, 18-24, matching the campaign target. Their 4.2% engagement rate is above the gaming niche median of 3.5%. Risk: 22% sponsored content ratio is above niche median of 15%, which may reduce perceived authenticity with this audience."

**Everything else is infrastructure to produce this moment.**

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│              INFLUENCER INTELLIGENCE ENGINE                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  STAGE 1: DATA LAYER                                            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Synthetic Data Generator                                │    │
│  │  - 500 influencer profiles across 6 niches               │    │
│  │  - Correlated features based on industry benchmarks      │    │
│  │  - Documented assumptions with citations                 │    │
│  │  - SQLite storage                                        │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                      │
│                          ▼                                      │
│  STAGE 2: PROFILE ENGINE                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Multi-View Embedding Pipeline                           │    │
│  │  - Composite text: bio + style + topics + audience       │    │
│  │  - sentence-transformers (all-mpnet-base-v2)             │    │
│  │  - Brand brief → same embedding space                    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                      │
│                          ▼                                      │
│  STAGE 3: MATCHING ENGINE                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Two-Stage: Retrieval + Re-Ranking                       │    │
│  │  3a. Cosine similarity → top-100 candidates              │    │
│  │  3b. Feature enrichment (8 dimensions)                   │    │
│  │  3c. XGBRanker (objective: rank:ndcg)                    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                      │
│                          ▼                                      │
│  STAGE 4: EXPLAINABILITY                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Domain-Fluent Match Explanations                        │    │
│  │  - Gemini generates marketing-native explanations        │    │
│  │  - Fed with: match features, brand brief, influencer     │    │
│  │    profile, niche benchmarks                             │    │
│  │  - Output sounds like a strategist, not a model          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                      │
│                          ▼                                      │
│  STAGE 5: EVALUATION + LIMITATIONS                              │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Honest Assessment                                       │    │
│  │  - One comparison: embedding-only vs re-ranker           │    │
│  │  - NDCG@10, Precision@K                                  │    │
│  │  - Framed as: "pipeline works correctly" not "proves     │    │
│  │    it works in production"                               │    │
│  │  - Detailed limitations + production gaps writeup        │    │
│  │  - "What I'd build next with real data" roadmap          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                      │
│                          ▼                                      │
│  STAGE 6: UI (Streamlit, 2-3 pages)                             │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Page 1: Brand Brief Input                               │    │
│  │  Page 2: Ranked Matches + Inline Explanations            │    │
│  │  Page 3: Model Transparency + Data Quality               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Component | Tool | Why |
|---|---|---|
| Language | Python 3.11+ | Matches Ayzenberg's stack |
| Embeddings | sentence-transformers (`all-mpnet-base-v2`) | Best quality, no GPU needed |
| Re-Ranker | XGBoost (XGBRanker) | One model, done well. NDCG ranking objective. |
| Explainability | Gemini 2.5 Flash (free tier) | Domain-fluent natural language explanations |
| Data | SQLite | Zero setup, portable |
| Evaluation | scikit-learn + custom NDCG | Standard ML evaluation |
| Visualization | matplotlib + seaborn | Clean charts |
| Frontend | Streamlit | Free, fast, runs locally |

### Dependencies
```
sentence-transformers>=2.2.0
scikit-learn>=1.3.0
xgboost>=2.0.0
streamlit>=1.28.0
matplotlib>=3.8.0
seaborn>=0.13.0
pandas>=2.1.0
numpy>=1.24.0
google-generativeai>=0.3.0
```

---

## Project Structure

```
influencer-intelligence-engine/
├── README.md
├── requirements.txt
│
├── data/
│   ├── influencers.db                 # SQLite database
│   └── embeddings/                    # Cached embeddings (simple .npy files)
│
├── src/
│   ├── __init__.py
│   │
│   ├── data/
│   │   ├── __init__.py
│   │   ├── archetypes.py              # Niche definitions with documented assumptions
│   │   ├── generator.py               # Synthetic data generator
│   │   ├── schemas.py                 # Dataclasses: Influencer, BrandBrief, MatchResult
│   │   └── store.py                   # SQLite CRUD
│   │
│   ├── matching/
│   │   ├── __init__.py
│   │   ├── embedder.py                # Sentence transformer: encode profiles + briefs
│   │   ├── candidate_generator.py     # Cosine similarity top-K retrieval
│   │   ├── feature_engineer.py        # 8 match features per (brand, influencer) pair
│   │   ├── reranker.py                # XGBRanker training + inference
│   │   └── pipeline.py                # End-to-end: brief → ranked matches
│   │
│   ├── explainability/
│   │   ├── __init__.py
│   │   └── explainer.py               # Gemini-powered domain-fluent explanations
│   │
│   └── evaluation/
│       ├── __init__.py
│       ├── metrics.py                 # NDCG@K, Precision@K
│       └── experiments.py             # Embedding-only vs re-ranker comparison
│
├── app/
│   ├── main.py                        # Streamlit entry
│   ├── page_brief.py                  # Brand brief input
│   ├── page_matches.py                # Results + explanations
│   └── page_transparency.py           # Model performance + data quality
│
├── docs/
│   ├── assumptions.md                 # Data generation assumptions with citations
│   ├── limitations.md                 # Honest limitations + production gaps
│   └── domain_glossary.md             # Marketing terminology reference
│
└── tests/
    ├── test_generator.py
    ├── test_matching.py
    └── test_evaluation.py
```

**~20 files total.** Each one has a clear purpose. No bloat.

---

## 4-Week Build Plan

### Week 1: Foundation + Domain Knowledge (April 14-20)

**Goal:** Rock-solid data layer + deep domain understanding. Everything downstream depends on this being right.

**Day 1-2: Domain immersion**
- Read Ayzenberg case studies, ION blog posts, soulmates.ai materials
- Study how gaming brands (Xbox, Riot) actually run influencer campaigns
- Document key terminology in `domain_glossary.md`
- Write realistic brand briefs (8-10) that sound like real client requests:
  - Xbox RPG launch targeting core gamers
  - Riot Games Valorant tournament promotion
  - EA Sports FIFA community engagement
  - Mattel/Hot Wheels nostalgia campaign targeting millennial dads
  - Disney+ series launch targeting family-oriented creators
- These briefs are critical — they're what Julian sees first in the demo

**Day 3-4: Data schemas + archetype definitions**
- Define dataclasses: `Influencer`, `BrandBrief`, `MatchResult`
- Define 6 niche archetypes with CITED assumptions:
  - Gaming, Beauty, Fitness, Food, Tech, Lifestyle
  - Each with distributions based on published benchmarks (HypeAuditor, CreatorIQ reports)
- Document every assumption in `assumptions.md`:
  - "Engagement rates follow lognormal distribution, inversely correlated with follower count (source: HypeAuditor 2025 benchmark report)"
  - "Gaming audiences skew 70% male, 18-24 (source: Newzoo Global Gamer Study)"
- Key correlations to implement:
  1. Engagement rate ↔ follower count (inverse)
  2. Sponsored content ratio ↔ follower count (positive)
  3. Growth rate ↔ account size (negative)
  4. Comment-to-like ratio varies by niche
  5. Audience demographics cluster by niche

**Day 5: Synthetic data generator + validation**
- Build generator: 500 profiles with realistic distributions
- Lognormal follower distribution
- 10% multi-niche creators (blend two archetypes)
- SQLite storage
- Validation: generate correlation plots, verify patterns hold
  - Scatter: engagement vs log(followers) colored by niche
  - Histogram: follower distribution
  - Heatmap: correlation matrix across features
  - Bar: niche breakdown

**Day 6-7: Buffer + data iteration**
- Review generated data: does it feel real?
- Refine distributions if patterns look off
- Generate synthetic campaign history (past brand partnerships + outcomes)
- Write sample queries against the data to make sure it's queryable
- Start on brand brief schema if not done

### Week 2: Core Intelligence (April 21-27)

**Goal:** The matching engine works end-to-end. Brief in → ranked matches out.

**Day 8-9: Embedding pipeline**
- Build `embedder.py`:
  - Composite text: mirror structure between influencer profiles and brand briefs
  - `all-mpnet-base-v2` (best quality, 500 profiles = instant)
  - Normalize embeddings
- Test: "Does a gaming brand brief rank gaming influencers highest by cosine similarity?"
- Save embeddings as .npy files (simple, no over-engineering)

**Day 10-11: Feature engineering + candidate generation**
- Build `candidate_generator.py`: cosine similarity → top-100
- Build `feature_engineer.py`: for each (brand, influencer) pair, compute:
  1. `content_similarity` — cosine sim from embeddings
  2. `audience_overlap` — Jensen-Shannon divergence (brand target vs influencer audience)
  3. `engagement_rate` — normalized within niche (above/below median)
  4. `comment_quality` — comment-to-like ratio
  5. `brand_safety` — safety score
  6. `category_match` — niche alignment
  7. `reach_efficiency` — followers / niche median
  8. `audience_freshness` — growth rate + sponsored saturation combined

**Day 12-13: XGBRanker re-ranker**
- Generate training labels:
  - Campaign performance scores for (brand, influencer) pairs
  - Labels correlate with features BUT with noise and non-linear interactions
  - Be explicit: "These labels are synthetic. The evaluation validates pipeline correctness, not production performance."
- Build `reranker.py`:
  - XGBRanker, objective='rank:ndcg'
  - Train/val split (80/20)
  - n_estimators=200, max_depth=4, learning_rate=0.1
- Build `pipeline.py`: end-to-end flow

**Day 14: Integration testing**
- Run full pipeline on all 8-10 brand briefs
- Sanity check: do the top matches make sense?
- Does the Xbox brief return gaming influencers? Does the Sephora brief return beauty creators?
- Fix any issues with feature scaling, ranking, etc.

### Week 3: Explainability + UI (April 28 – May 4)

**Goal:** The demo looks polished and the explanations are the star of the show.

**Day 15-17: Domain-fluent explanations (THE CRITICAL PIECE)**
- Build `explainer.py`:
  - Input: influencer profile + brand brief + match features + niche benchmarks
  - Gemini generates marketing-native explanation
  - Prompt engineering is critical here — spend time on this
  - The explanation should reference:
    - WHY the content style fits
    - Audience alignment specifics (demographics, not just "good match")
    - Performance context ("4.2% engagement is above the gaming niche median of 3.5%")
    - Risk factors with nuance ("22% sponsored ratio suggests audience may be showing fatigue")
    - Platform relevance ("Twitch presence aligns with Xbox's live-streaming launch strategy")
  - Test with all 8-10 brand briefs
  - Iterate on prompt until output sounds like a senior strategist wrote it
  - Cache generated explanations (Gemini free tier = 15 RPM)

**Day 18-19: Streamlit UI**
- Page 1: Brand Brief Input
  - Brand name, description, target audience
  - Campaign goals (awareness, engagement, conversion)
  - Niche preference, tone
  - Pre-filled example briefs (Xbox, Riot, etc.) for quick demo
- Page 2: Ranked Matches
  - Influencer cards: name, niche, platform, followers, engagement rate, match score
  - Expand → full Gemini explanation
  - Visual: match score breakdown (simple bar chart per influencer)
- Page 3: Model Transparency
  - Data quality: correlation plots, distribution charts
  - One comparison: embedding-only vs re-ranker (NDCG@10)
  - Link to limitations.md content

**Day 20-21: UI polish + iteration**
- Make it look clean — Streamlit theming, consistent colors
- Test the full flow end-to-end multiple times
- Fix UX issues (loading states, edge cases, empty results)
- Have someone else try it (fresh eyes)

### Week 4: Polish + Delivery (May 5-10)

**Goal:** Everything is tight, honest, and ready to show Robert.

**Day 22-23: Evaluation + limitations**
- Build `metrics.py`: NDCG@K, Precision@K
- Build `experiments.py`: one comparison (embedding-only vs re-ranker)
- Frame results honestly: "This validates the pipeline is correctly implemented and that the re-ranker captures signal beyond embedding similarity. Production validation would require..."
- Write `limitations.md`:
  - Synthetic data limitations (distribution assumptions, missing real-world noise)
  - Cold start problem (new influencers, new brands)
  - Feature drift (engagement rates change over time)
  - Platform API limitations
  - Evaluation gaps (offline metrics don't guarantee online performance)
  - What counterfactual evaluation would look like
  - Ethical considerations (bias in recommendations, creator consent)
- Write "What I'd Build Next" section:
  - Real data integration (social media APIs)
  - Online A/B testing framework
  - Feedback loop (campaign outcomes → model retraining)
  - Real-time feature updates
  - Multi-platform influencer identity resolution

**Day 24-25: Testing + README**
- Write tests for core modules
- Write README.md:
  - What this is (1 paragraph)
  - How to run (3 commands)
  - Architecture diagram
  - Sample results screenshot
  - Key design decisions (brief, not defensive)
  - Limitations (link to limitations.md)
- Code cleanup: consistent style, type hints on public functions, remove dead code

**Day 26: Demo recording**
- Record 3-5 minute video
- Script (flexible, not second-by-second):
  1. Brief intro: what this project does and why
  2. Enter a brand brief (Xbox RPG campaign)
  3. Show ranked results — call out why top matches make sense
  4. Expand a match → show the domain-fluent explanation
  5. Show model transparency page
  6. Close: "Here's what I'd build next with real data"
- Keep it conversational, not scripted. Show you understand the domain.

**Day 27-28: Buffer**
- Final polish
- Fix anything that broke
- Practice talking through the demo verbally (for when you show Robert/Julian)
- Prepare to send to Robert

---

## Key Design Decisions (Why We Built It This Way)

1. **One model, done well.** XGBRanker with NDCG objective. Not three models compared on synthetic data. The choice of ranking-specific objective over pointwise regression shows understanding of the problem structure.

2. **Two-stage retrieval.** Embedding similarity for fast candidate generation, learned re-ranker for precision. This is the standard production pattern. We don't name-drop "YouTube/Netflix" — we describe it on its merits.

3. **Gemini for explanations, not SHAP.** SHAP tells you feature weights. Gemini tells you why the match matters in marketing language. Julian's team builds tools for marketing people. The output needs to sound like a strategist, not a model.

4. **Documented assumptions over hidden magic.** Every data distribution is cited. Every correlation is explained. Every limitation is acknowledged. This signals maturity — we know what we don't know.

5. **Honest evaluation.** We don't claim "93% accuracy" on synthetic data. We say "the pipeline correctly implements the two-stage pattern and the re-ranker captures signal beyond embedding similarity. Here's what production validation would require."

---

## What This Proves to Each Audience

### Julian (Director of AI Engineering):
- Clean recommendation system architecture
- Proper use of XGBRanker with ranking objective
- Thoughtful feature engineering with domain knowledge
- Honest limitations analysis (knows what production looks like)
- Code quality: typed, tested, documented, not over-engineered

### Robert (Recruiter):
- "He built a working version of soulmates.ai on his own time"
- 3-minute demo video he can forward to Julian
- Shows initiative and genuine interest in Ayzenberg

### Eric (CEO):
- Deep understanding of their business and clients
- The explanations sound like what clients would want to see
- This person gets marketing, not just code

---

## Risk Mitigation

| Risk | Mitigation |
|---|---|
| Gemini rate limits (15 RPM) | Generate explanations once per match, cache results. Core matching works without Gemini. |
| Synthetic data looks fake | Document every assumption with citations. Show correlation validation plots. |
| Scope creep | Plan has 2 days of buffer. Each stage is independently demoable. |
| Demo doesn't impress | The match explanations are the star — spend disproportionate time on prompt engineering. |
| Julian already has a better system | We're not competing with soulmates.ai. We're proving Rushi can contribute to building it. |
