# Influencer Intelligence Engine – Onboarding Guide

> AI-Powered Brand-Creator Matching System

---

## What This Application Does

The Influencer Intelligence Engine takes a brand campaign brief and returns ranked influencer recommendations with marketing-native explanations. It's a focused working version of the matching concept behind [soulmates.ai](https://soulmates.ai).

**The Problem It Solves:**

- Marketing managers manually review 200+ creators over 2-4 days to find 10-15 matches
- Decisions rely on surface metrics (follower count) rather than multi-dimensional fit
- Match rationale lives in someone's head — it's not auditable or explainable
- New team members can't replicate a senior strategist's judgment at scale

**Who This Demonstrates Value To:**

- **Julian B. (Director of AI Engineering)**: Clean recommendation system architecture, proper ranking objective, honest evaluation
- **Robert (Recruiter)**: "He built a working version of soulmates.ai on his own time"
- **Eric Ayzenberg (CEO)**: Deep understanding of their business — the explanations sound like what clients want to see

**What The Demo Shows:**

1. Enter a campaign brief (e.g., "Xbox RPG launch targeting core gamers")
2. System returns ranked creators with match scores across 8 dimensions
3. Each match includes a marketing-native explanation that sounds like a strategist wrote it
4. Transparency page shows data quality, model evaluation, and honest limitations

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                 INFLUENCER INTELLIGENCE ENGINE                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  INPUT: Brand Brief                                                 │
│  "Xbox RPG launch targeting core gamers on YouTube/Twitch"          │
│      │                                                              │
│      ▼                                                              │
│  ┌─────────────────────────────┐                                    │
│  │  Stage 1: Semantic Retrieval│  src/matching/embedder.py           │
│  │  - Encode brief → 768-dim  │  src/matching/candidate_generator.py│
│  │  - Cosine similarity       │                                    │
│  │  - Top-100 candidates      │                                    │
│  └───────────┬─────────────────┘                                    │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────────┐                                    │
│  │  Stage 2: Feature Eng.     │  src/matching/feature_engineer.py   │
│  │  - 8 match dimensions      │                                    │
│  │  - Per (brief, creator)    │                                    │
│  │  - Audience, engagement,   │                                    │
│  │    safety, category, etc.  │                                    │
│  └───────────┬─────────────────┘                                    │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────────┐                                    │
│  │  Stage 3: Re-Ranking       │  src/matching/reranker.py           │
│  │  - XGBRanker (rank:ndcg)   │                                    │
│  │  - Non-linear interactions │                                    │
│  │  - Top-10 final results    │                                    │
│  └───────────┬─────────────────┘                                    │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────────┐                                    │
│  │  Stage 4: Explainability   │  src/explainability/explainer.py    │
│  │  - Gemini generates match  │                                    │
│  │    explanations             │                                    │
│  │  - Template fallback       │                                    │
│  │  - "Strategist, not model" │                                    │
│  └───────────┬─────────────────┘                                    │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────────┐                                    │
│  │  OUTPUT: Ranked Matches     │  Streamlit UI (app/main.py)        │
│  │  - Match scores + features │                                    │
│  │  - Inline explanations     │                                    │
│  │  - Audience breakdowns     │                                    │
│  └─────────────────────────────┘                                    │
│                                                                     │
│  EVALUATION: src/evaluation/                                        │
│  - NDCG@K, Precision@K                                              │
│  - Embedding-only vs re-ranker comparison                           │
│  - Honest framing: validates correctness, not production perf.      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
influencer-intelligence-engine/
├── app/
│   └── main.py                 # Streamlit entry point (3-tab UI)
│
├── src/
│   ├── data/
│   │   ├── schemas.py          # Core dataclasses: Influencer, BrandBrief, MatchResult
│   │   ├── archetypes.py       # 6 niche definitions with cited benchmarks
│   │   ├── generator.py        # Synthetic data: 500 profiles, 5 correlated features
│   │   ├── briefs.py           # 10 realistic brand campaign briefs
│   │   └── store.py            # SQLite CRUD for influencer profiles
│   │
│   ├── matching/
│   │   ├── embedder.py         # Sentence transformer encoding (all-mpnet-base-v2)
│   │   ├── candidate_generator.py  # Cosine similarity top-K retrieval
│   │   ├── feature_engineer.py # 8 match dimensions per (brief, creator)
│   │   ├── reranker.py         # XGBRanker training + inference
│   │   └── pipeline.py         # End-to-end orchestration
│   │
│   ├── explainability/
│   │   └── explainer.py        # Gemini-powered + fallback explanations
│   │
│   └── evaluation/
│       ├── metrics.py          # NDCG@K, Precision@K
│       └── experiments.py      # Embedding vs re-ranker comparison
│
├── tests/
│   ├── test_generator.py       # Data generation tests (12 tests)
│   ├── test_matching.py        # Matching pipeline tests (12 tests)
│   └── test_evaluation.py      # Metrics tests (11 tests)
│
├── data/
│   ├── influencers.db          # SQLite database (500 profiles)
│   ├── embeddings/             # Cached .npy embedding files
│   └── reranker_model.json     # Trained XGBRanker model
│
├── docs/
│   ├── project_onboarding.md   # This file
│   ├── domain_knowledge.md     # Influencer marketing reference
│   ├── assumptions.md          # Every data parameter cited with sources
│   ├── limitations_reference.md # Production gap analysis
│   └── gaming_vertical.md      # Gaming-specific research
│
├── .streamlit/config.toml      # Streamlit theme config
├── train.py                    # One-command training pipeline
├── requirements.txt            # Python dependencies
└── README.md                   # Quick start + architecture overview
```

**~25 files total.** Each one has a clear purpose. No bloat.

---

## Data Layer

### Core Data Models (`src/data/schemas.py`)

Three dataclasses drive the entire system:

**Influencer** — A synthetic creator profile with 20+ fields:

```python
@dataclass
class Influencer:
    id: str
    handle: str                    # @ariaplays
    name: str                      # Aria Hall
    bio: str                       # Generated from archetype templates
    niche: Niche                   # gaming, beauty, fitness, food, tech, lifestyle
    secondary_niche: Optional[Niche]  # ~10% are multi-niche
    platform: Platform             # youtube, twitch, tiktok, instagram
    followers: int                 # 1K to 10M (lognormal distribution)
    engagement_rate: float         # 0.3% to 15% (inversely correlated with followers)
    avg_likes: int                 # Derived from followers × engagement_rate
    avg_comments: int              # Derived from likes × comment_to_like_ratio
    avg_shares: int                # Derived from likes × random(0.05-0.20)
    comment_to_like_ratio: float   # Niche-specific (tech = high, fitness = low)
    sponsored_content_ratio: float # Positively correlated with follower count
    posting_frequency: float       # Posts per week
    growth_rate_monthly: float     # Negatively correlated with follower count
    brand_safety_score: float      # 0-1 (gaming lower, food highest)
    audience: AudienceDemographics # Age, gender, geo breakdown
    content_topics: list[str]      # 3-5 topics from niche pool
    content_style: str             # e.g. "humor-driven commentary"
    tier: InfluencerTier           # Computed from followers (nano/micro/mid/macro/mega)
```

**Key property — `composite_text`:** This is what gets embedded. It mirrors the structure of brand briefs so that cosine similarity between an influencer's composite text and a brief's composite text is semantically meaningful:

```python
@property
def composite_text(self) -> str:
    return (
        f"Creator in {self.niche.value}. "
        f"Content style: {self.content_style}. "
        f"Topics: {topics}. "
        f"Platform: {self.platform.value}. "
        f"Audience: {self.audience.male:.0%} male, ..."
        f"Bio: {self.bio}"
    )
```

**BrandBrief** — A campaign brief from a brand (10 pre-built, or custom via UI):

```python
@dataclass
class BrandBrief:
    brand_name: str                    # "Xbox"
    campaign_description: str          # The detailed brief
    goal: CampaignGoal                # awareness, engagement, conversion
    target_niche: Niche
    target_audience_male_ratio: float  # 0-1
    preferred_platforms: list[Platform]
    tone: str                          # "authentic, knowledgeable"
    keywords: list[str]               # For embedding alignment
```

It has a matching `composite_text` property with the same structure as Influencer — this is critical for embedding similarity to work.

**MatchResult** — Connects a brief to an influencer with all 8 features + explanation:

```python
@dataclass
class MatchResult:
    influencer: Influencer
    brief: BrandBrief
    content_similarity: float      # From embeddings
    audience_overlap: float        # Age + gender fit
    engagement_score: float        # Normalized within niche
    comment_quality: float         # Deeper engagement signal
    brand_safety: float            # Risk score
    category_match: float          # Niche alignment
    reach_efficiency: float        # Size vs brief target
    audience_freshness: float      # Growth + sponsored saturation
    final_score: float             # From re-ranker
    explanation: Optional[str]     # Gemini or fallback text
```

### Niche Archetypes (`src/data/archetypes.py`)

Six niche archetypes define the distribution parameters for synthetic data generation. Every parameter is documented with its source.

**Structure per archetype:**

```python
NicheArchetype(
    niche=Niche.GAMING,
    primary_platforms=[Platform.YOUTUBE, Platform.TWITCH, ...],
    platform_weights=[0.35, 0.30, 0.25, 0.10],
    audience=AudienceProfile(
        male_mean=0.70,             # Source: Newzoo 2024
        age_18_24_mean=0.45,        # 45% of gaming audience is 18-24
        ...
    ),
    engagement=EngagementProfile(
        base_rate_mean=0.035,       # 3.5% for micro-tier gaming
        comment_to_like_ratio=0.045, # Tech is higher (people ask questions)
    ),
    content=ContentProfile(
        topics=["RPG gameplay", "FPS competitive", ...],  # Pool to sample from
        styles=["humor-driven commentary", "analytical deep-dives", ...],
        bio_templates=["Full-time {topic} content creator. {style} videos daily.", ...],
    ),
    brand_safety_mean=0.75,         # Gaming has more edgy content
    growth_rate_mean=0.03,
)
```

**The six niches:** Gaming, Beauty, Fitness, Food, Tech, Lifestyle

**Global tier multipliers** (applied across all niches):

| Multiplier | Nano | Micro | Mid | Macro | Mega |
|---|---|---|---|---|---|
| Engagement | 1.6× | 1.0× | 0.65× | 0.45× | 0.30× |
| Sponsored | 0.5× | 1.0× | 1.4× | 1.8× | 2.2× |
| Growth | 1.8× | 1.0× | 0.6× | 0.35× | 0.15× |

These encode the key industry correlations:
1. **Engagement ↔ size (inverse)** — nano creators get 60% more engagement than micro baseline
2. **Sponsored ↔ size (positive)** — mega creators have 2.2× more sponsored content
3. **Growth ↔ size (negative)** — harder to grow a 1M account by 3% than a 10K account

### Synthetic Data Generator (`src/data/generator.py`)

**Purpose:** Generate 500 realistic influencer profiles with correlated features.

**How it works:**

```
For each of 500 influencers:
  1. Pick primary niche (round-robin across 6 niches → even distribution)
  2. 10% chance of secondary niche (random different niche)
  3. Generate followers (lognormal: log_mean=10.5, log_std=1.8 → median ~36K)
  4. Determine tier from followers (nano/micro/mid/macro/mega)
  5. Generate engagement rate = base_rate × tier_multiplier (THE key correlation)
  6. Derive avg_likes, avg_comments, avg_shares from engagement rate
  7. Generate sponsored ratio = base × tier_sponsored_multiplier
  8. Generate growth rate = base × tier_growth_multiplier
  9. Generate audience demographics from niche archetype (Gaussian, normalized)
  10. Sample 3-5 content topics from niche pool
  11. Pick content style from niche styles
  12. Generate bio from niche templates
  13. Generate name and handle
```

**Validation (from `python -m src.data.generator`):**

```
Generated 500 influencers
Niche distribution: {gaming: 84, beauty: 84, fitness: 83, food: 83, tech: 83, lifestyle: 83}
Tier distribution: {micro: 247, mid: 112, nano: 103, mega: 24, macro: 14}
Avg micro engagement: 0.029 (2.9%)
Avg mega engagement: 0.009 (0.9%)
Multi-niche creators: 51 (10.2%)
```

The heavy micro/mid skew with few mega creators matches reality — 67% of influencers have <100K followers (HypeAuditor 2024).

### Brand Briefs (`src/data/briefs.py`)

10 pre-built campaign briefs designed to sound like real client requests. These are what Julian sees first in the demo.

| Brief | Brand | Niche | Goal | Platforms |
|---|---|---|---|---|
| Starfield DLC Launch | Xbox | Gaming | Awareness | YouTube, Twitch |
| VCT Watch Party | Riot Games | Gaming | Engagement | Twitch, YouTube, TikTok |
| Clean Beauty Edit | Sephora | Beauty | Conversion | Instagram, TikTok |
| Pegasus 42 Launch | Nike | Fitness | Conversion | Instagram, TikTok, YouTube |
| Weeknight Wins | HelloFresh | Food | Conversion | Instagram, TikTok |
| Z Fold 6 Launch | Samsung | Tech | Awareness | YouTube, TikTok |
| Summer Stays | Airbnb | Lifestyle | Awareness | Instagram, TikTok, YouTube |
| Legends Tour | Hot Wheels | Lifestyle (cross) | Engagement | YouTube, Instagram, TikTok |
| FC 26 Kickoff | EA Sports | Gaming | Engagement | YouTube, TikTok, Twitch |
| Percy Jackson S2 | Disney+ | Lifestyle (cross) | Awareness | TikTok, YouTube, Instagram |

**Design choice:** Each brief has a detailed `campaign_description` written in the voice of a marketing manager — not a data scientist. Example (Xbox):

> "We want creators who live and breathe RPGs — not just variety gamers who'll play it once. The content should feel like genuine excitement from someone whose audience trusts their RPG takes."

### SQLite Store (`src/data/store.py`)

Simple CRUD with no ORM. Stores influencer profiles in `data/influencers.db`.

**Key functions:**
- `save_many()` — Bulk insert from generator
- `load_all()` → `list[Influencer]` — Full round-trip back to dataclass objects
- `load_by_niche()` — Filter by niche
- `load_by_id()` — Single lookup

**Serialization:** Audience demographics and content topics are stored as JSON strings in SQLite and deserialized back to Python objects on load.

---

## Matching Engine

### Stage 1: Embedding Pipeline (`src/matching/embedder.py`)

**Model:** `all-mpnet-base-v2` from sentence-transformers
- 768-dimensional embeddings
- Best quality sentence transformer that runs on CPU
- 500 profiles encode in ~15 seconds

**How it works:**

1. Each influencer's `composite_text` is encoded into a 768-dim vector
2. Each brand brief's `composite_text` is encoded into the same space
3. All embeddings are L2-normalized (so cosine similarity = dot product)
4. Embeddings are cached as `.npy` files in `data/embeddings/`

**Why composite text matters:** The influencer and brief composite texts are structured identically:

```
Influencer: "Creator in gaming. Content style: humor-driven. Topics: RPG, esports.
             Platform: youtube. Audience: 70% male, 45% age 18-24. Bio: ..."
Brief:      "Brand campaign in gaming. Tone: authentic, enthusiastic. Topics: RPG, open world.
             Platform: youtube, twitch. Audience: 72% male, age 18-34. Campaign: ..."
```

This parallel structure means cosine similarity captures genuine semantic overlap — a gaming RPG brief lands close to gaming RPG creators in embedding space.

**Lazy loading:** The sentence-transformer model is loaded once and reused (module-level singleton). First call takes ~5 seconds, subsequent calls are instant.

### Stage 1b: Candidate Generator (`src/matching/candidate_generator.py`)

**Purpose:** Fast retrieval of top-K candidates by cosine similarity.

```python
def generate_candidates(brief_embedding, influencer_embeddings, influencers, top_k=100):
    scores = cosine_similarity_matrix(brief_embedding, influencer_embeddings)
    # Apply hard filters (min/max followers from brief)
    # Return top-K sorted by similarity
```

**Hard filters applied before ranking:**
- `min_followers` from brief (e.g., Xbox wants 50K+)
- `max_followers` from brief (e.g., Xbox caps at 2M)

**Output:** List of `(Influencer, similarity_score)` tuples. Typically 100 candidates passed to Stage 2.

### Stage 2: Feature Engineering (`src/matching/feature_engineer.py`)

For each (brief, influencer) pair, computes 8 match features:

| # | Feature | How It's Computed | Range |
|---|---------|-------------------|-------|
| 1 | **Content Similarity** | Cosine sim from embeddings (pass-through) | 0-1 |
| 2 | **Audience Overlap** | 60% age bucket overlap + 40% gender match | 0-1 |
| 3 | **Engagement Score** | Engagement rate / (2 × niche median) | 0-1 |
| 4 | **Comment Quality** | Comment-to-like ratio / 0.08 (8% = exceptional) | 0-1 |
| 5 | **Brand Safety** | Direct pass-through from profile | 0-1 |
| 6 | **Category Match** | Exact niche=1.0, secondary=0.7, brief secondary=0.5, else=0.1 | 0-1 |
| 7 | **Reach Efficiency** | Distance from brief's ideal follower midpoint | 0-1 |
| 8 | **Audience Freshness** | 50% growth rate + 50% (1 - sponsored saturation) | 0-1 |

**Audience overlap detail:** The age overlap computation maps brief's target age range against the influencer's age distribution buckets (18-24, 25-34, 35-44, 45+). It calculates what proportion of each bucket falls within the brief's target range, weighted by the influencer's actual audience in that bucket.

**Category match logic (important for re-ranker):**

```
influencer.niche == brief.target_niche           → 1.0 (exact match)
influencer.secondary_niche == brief.target_niche → 0.7 (secondary covers it)
influencer.niche in brief.secondary_niches       → 0.5 (reverse secondary)
else                                              → 0.1 (no match)
```

This is the most important feature — the re-ranker learns to weight it at 73% importance.

### Stage 3: Re-Ranker (`src/matching/reranker.py`)

**Model:** XGBRanker with `objective='rank:ndcg'`

**Why ranking objective matters:** Pointwise regression (predicting a score per item) doesn't care about relative ordering. NDCG ranking objective directly optimizes for "is the best item ranked first?" — which is exactly what we need.

**Hyperparameters:**

```python
XGBRanker(
    objective="rank:ndcg",
    n_estimators=200,
    max_depth=4,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    min_child_weight=5,
)
```

**Training labels (`generate_synthetic_labels`):**

Labels are derived from features with:
1. Weighted combination: `weights = [0.25, 0.15, 0.15, 0.05, 0.10, 0.20, 0.05, 0.05]`
2. Non-linear interaction: `content_similarity × category_match × 0.3`
3. Gaussian noise (±5%) to simulate real-world unpredictability
4. Normalized to 0-4 integer relevance scale

**IMPORTANT:** These labels are synthetic. The evaluation validates pipeline correctness, not production performance. This is stated explicitly in the UI and README.

**Learned feature importances:**

```
category_match:      73.2%   ← Dominant signal
content_similarity:   9.3%
comment_quality:      4.3%
engagement_score:     4.1%
audience_overlap:     2.9%
brand_safety:         2.8%
audience_freshness:   2.0%
reach_efficiency:     1.5%
```

Category match dominates because in our synthetic data, niche alignment is the strongest predictor. In production with real data, content similarity and audience overlap would likely contribute more.

### Pipeline Orchestration (`src/matching/pipeline.py`)

The `MatchingPipeline` class ties everything together:

```python
class MatchingPipeline:
    def match(self, brief, top_k_candidates=100, top_n_results=10, use_reranker=True):
        # 1. Ensure embeddings are loaded/computed
        embeddings = self.ensure_embeddings()

        # 2. Stage 1: Retrieve candidates
        brief_embedding = encode_brief(brief)
        candidates = generate_candidates(brief_embedding, embeddings, ...)

        # 3. Stage 2: Feature engineering
        for influencer, sim_score in candidates:
            features = compute_features(brief, influencer, sim_score)
            # Build MatchResult with all 8 features

        # 4. Stage 3: Re-rank (if model available)
        if use_reranker:
            scores = self.reranker.predict(feature_matrix)
            # Normalize to 0-1 and assign to final_score

        # 5. Sort and return top N
        return results[:top_n_results]
```

**Embedding caching:** Embeddings are computed once and cached as `data/embeddings/influencer_embeddings.npy`. If the cache exists and matches the influencer count, it's loaded from disk (~instant). If not, embeddings are recomputed (~15 seconds).

**Fallback mode:** If no re-ranker model is loaded, `use_reranker=False` — results are ranked by embedding similarity alone. This is the baseline for evaluation comparison.

---

## Explainability Layer (`src/explainability/explainer.py`)

### This Is The Star of The Demo

The match explanation is the most important output. When Julian enters a brief and reads the explanation, it must sound like a marketing strategist wrote it — not like a model dumped feature weights.

**Bad:** "This influencer matched because content_similarity was 0.87 and engagement_rate was 0.042"

**Good:** "@ariaplays's community-focused streams approach to esports commentary, speedruns, MMO raids aligns with Xbox's authentic campaign tone. Their audience skews 78% male with 58% in the 18-24 bracket, closely matching the campaign's target of 72% male, age 18-34. Their 4.1% engagement rate is 18% above the gaming niche median of 3.5%. Consideration: 23% sponsored content ratio is elevated — audience may show ad fatigue."

### Two Explanation Modes

**1. Gemini-powered (when `GEMINI_API_KEY` is set):**

The prompt is carefully engineered to produce marketing-native output:

```
- Lead with WHY the content style fits
- Cite actual demographic numbers
- Compare engagement to niche median
- End with ONE risk factor
- DO NOT use bullet points
- DO NOT reference numerical scores (0.87)
- DO NOT say "strong alignment" without specifics
```

Model: `gemini-2.0-flash` (free tier, 15 RPM)

**2. Template fallback (when no API key):**

A rules-based template system that still produces domain-fluent output using the same data:

```python
# Content alignment — references actual topics and style
f"@{handle}'s {style} approach to {topics} aligns with {brand}'s {tone} campaign tone."

# Audience fit — cites actual numbers
f"Their audience skews {male:.0%} male with {age_18_24:.0%} in the 18-24 bracket..."

# Performance context — compares to niche median
f"Their {er:.1%} engagement rate is {delta}% above the {niche} niche median of {median:.1%}."

# Risk factor — picks most relevant
if sponsored > 0.20: "sponsored content ratio is elevated"
elif brand_safety < 0.70: "brand safety score below threshold"
elif growth < 0.01: "plateauing audience"
elif platform not in brief.platforms: "platform mismatch"
```

The fallback is intentionally good enough that the demo works without a Gemini API key.

---

## Evaluation (`src/evaluation/`)

### Metrics (`metrics.py`)

Standard ranking evaluation:

- **NDCG@K** (Normalized Discounted Cumulative Gain) — Measures ranking quality. 1.0 = perfect ranking.
- **Precision@K** — What proportion of top-K results are relevant (relevance ≥ 2 on 0-4 scale)?

### Experiments (`experiments.py`)

One comparison: **embedding-only vs. re-ranker.**

For each of the 10 briefs:
1. Get top-10 results from embedding-only (cosine similarity)
2. Get top-10 results from full pipeline (with re-ranker)
3. Generate synthetic relevance labels from features
4. Compute NDCG@10 and Precision@10 for both

**Results:**

| Metric | Embedding-Only | Re-Ranker | Delta |
|--------|---------------|-----------|-------|
| Mean NDCG@10 | 0.9412 | 0.9604 | +0.0192 |
| Mean Precision@10 | 1.0000 | 1.0000 | +0.0000 |

**Why the delta is small:** Embedding retrieval is already strong for niche-aligned briefs (a gaming brief naturally retrieves gaming creators). The re-ranker's value shows most on cross-niche or ambiguous briefs (Hot Wheels, Disney+) where audience demographics and engagement quality differentiate candidates beyond content similarity.

**Honest framing:** The UI explicitly states: "These metrics validate pipeline correctness on synthetic data. They do not claim production-level performance."

---

## Streamlit UI (`app/main.py`)

### Three Tabs

**Tab 1: Campaign Brief**
- Dropdown to load any of 10 pre-built briefs
- Full form for custom briefs (brand, description, tone, niche, platforms, demographics, followers)
- Form validation (requires campaign description)
- Produces results + directs user to Matches tab

**Tab 2: Matched Creators**
- Ranked creator cards with avatar initials, colored badges (niche, platform, tier)
- Key metrics: followers, engagement rate, match score, safety score
- Expandable match analysis with:
  - AI-generated explanation (or template fallback)
  - Feature bars with numeric values (0-100%) and color coding (blue/yellow/red)
  - Audience snapshot (gender, age, geography, sponsored %)
- Top 3 results auto-expanded

**Tab 3: Transparency**
- **Architecture** — Styled pipeline diagram with design decision table
- **Data Quality** — 4 validation plots: engagement vs followers scatter, follower distribution histogram, tier breakdown bar chart, feature correlation heatmap
- **Evaluation** — Run button → NDCG/Precision comparison table + feature importance chart with context explaining the small delta
- **Limitations** — Expandable sections: synthetic data, evaluation gaps, production requirements, ethical considerations, "what I'd build next"

### Theming

Custom theme via `.streamlit/config.toml`:
- Primary color: `#4361ee` (blue)
- Clean white background with `#f8f9fa` secondary
- Sans-serif font
- Custom CSS for avatars, badges, feature bars, architecture cards

---

## Training Pipeline (`train.py`)

One command runs everything:

```bash
python train.py
```

**Steps:**

1. **Generate data** — 500 synthetic profiles → SQLite (or skip if DB exists)
2. **Compute embeddings** — all-mpnet-base-v2 → `data/embeddings/influencer_embeddings.npy`
3. **Generate training data** — For each of 10 briefs: top-100 candidates → features → synthetic labels
4. **Train XGBRanker** — 80/20 query-level split, prints feature importances
5. **Run evaluation** — Embedding vs re-ranker comparison, prints per-brief results

Total runtime: ~30 seconds on CPU.

---

## Testing

35 tests across 3 files:

**`test_generator.py` (12 tests):**
- Correct count, all niches represented, even distribution
- Multi-niche creators exist at ~10%
- Follower range realistic (1K-10M)
- Engagement rate inversely correlated with followers (THE key test)
- Deterministic with same seed
- Composite text not empty

**`test_matching.py` (12 tests):**
- Cosine similarity: identical=1.0, orthogonal=0.0, batch works
- Candidate generator: correct count, sorted descending, follower filter applied
- Feature engineer: all 8 features in 0-1 range, exact category match=1.0, different niche<0.5

**`test_evaluation.py` (11 tests):**
- DCG: perfect ranking > 0, empty = 0, k limits evaluation
- NDCG: perfect = 1.0, worst < 1.0, all zeros = 0.0, always in 0-1
- Precision: all relevant = 1.0, none = 0.0, partial = correct fraction

Run with: `python -m pytest tests/ -v`

---

## Tech Stack

| Component | Tool | Why |
|---|---|---|
| Language | Python 3.11+ | Matches Ayzenberg's stack |
| Embeddings | sentence-transformers (all-mpnet-base-v2) | Best quality, no GPU needed |
| Re-Ranker | XGBoost (XGBRanker) | One model, done well. NDCG ranking objective. |
| Explainability | Gemini 2.0 Flash (free tier) | Domain-fluent natural language explanations |
| Data | SQLite | Zero setup, portable |
| Evaluation | scikit-learn + custom NDCG | Standard ML evaluation |
| Visualization | matplotlib + seaborn | Clean charts |
| Frontend | Streamlit | Free, fast, runs locally |

---

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Generate data, compute embeddings, train model (~30 seconds)
python train.py

# Launch the demo
streamlit run app/main.py

# (Optional) Set Gemini API key for AI-powered explanations
export GEMINI_API_KEY=your_key_here
```

## How to Run Tests

```bash
python -m pytest tests/ -v
```

---

## Key Design Decisions

1. **One model, done well.** XGBRanker with NDCG objective. Not three models compared on synthetic data. The choice of ranking-specific objective over pointwise regression shows understanding of the problem structure.

2. **Two-stage retrieval.** Embedding similarity for fast candidate generation, learned re-ranker for precision. This is the standard production pattern (YouTube, Netflix, LinkedIn). We describe it on its merits, not by name-dropping.

3. **Gemini for explanations, not SHAP.** SHAP tells you feature weights. Gemini tells you why the match matters in marketing language. Julian's team builds tools for marketing people. The output needs to sound like a strategist.

4. **Documented assumptions over hidden magic.** Every data distribution is cited. Every correlation is explained. Every limitation is acknowledged. This signals maturity — we know what we don't know.

5. **Honest evaluation.** We don't claim "93% accuracy" on synthetic data. We say "the pipeline correctly implements the two-stage pattern and the re-ranker captures signal beyond embedding similarity." Then we describe what production validation would require.

6. **Composite text mirroring.** Influencer and brief composite texts are structured identically so embedding similarity is semantically meaningful. This is a subtle but critical design choice.

---

## What This Proves

### To Julian (Director of AI Engineering):
- Clean recommendation system architecture (two-stage retrieval + re-ranking)
- Proper use of XGBRanker with ranking objective
- Thoughtful feature engineering grounded in domain knowledge
- Honest limitations analysis (knows what production looks like)
- Code quality: typed, tested, not over-engineered

### To Robert (Recruiter):
- "He built a working version of soulmates.ai on his own time"
- Demo video walkthrough he can forward to Julian
- Shows initiative and genuine interest in Ayzenberg

### To Eric (CEO):
- Deep understanding of the influencer marketing business
- The explanations sound like what clients would want to see
- This person gets marketing, not just code
