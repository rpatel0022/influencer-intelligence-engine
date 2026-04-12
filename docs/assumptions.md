# Data Generation Assumptions

Every synthetic data parameter is documented here with its source. When exact data wasn't available, reasonable estimates are noted.

## Follower Distribution

- **Model:** Lognormal (log_mean=10.5, log_std=1.8)
- **Rationale:** Most creators are small; few are mega. 67% of Instagram influencers have <100K followers.
- **Source:** HypeAuditor 2024 State of Influencer Marketing Report
- **Range:** Clamped to 1K–10M followers

## Engagement Rate

- **Model:** Gaussian base rate × tier multiplier
- **Key assumption:** Engagement rate is inversely correlated with follower count
- **Tier multipliers:** Nano 1.6x, Micro 1.0x (baseline), Mid 0.65x, Macro 0.45x, Mega 0.30x
- **Source:** Later/Fohr 2024 Engagement Rate Benchmarks, HypeAuditor 2024

### Base Rates by Niche (Micro-tier)

| Niche | Mean | Std |
|-------|------|-----|
| Gaming | 3.5% | 1.2% |
| Beauty | 3.2% | 1.0% |
| Fitness | 3.0% | 1.0% |
| Food | 2.8% | 0.9% |
| Tech | 2.5% | 0.8% |
| Lifestyle | 2.8% | 0.9% |

## Audience Demographics

### Gender Split by Niche

| Niche | Male Mean | Source |
|-------|-----------|--------|
| Gaming | 70% | Newzoo Global Gamer Study 2024 |
| Beauty | 15% | Statista 2024 |
| Fitness | 55% | Statista 2024 |
| Food | 35% | HypeAuditor 2024 |
| Tech | 72% | Statista 2024 |
| Lifestyle | 40% | HypeAuditor 2024 |

### Age Distribution

Modeled as Gaussian per bucket (18-24, 25-34, 35-44, 45+) normalized to sum to 1.0. Gaming skews youngest (45% 18-24), Fitness skews 25-34 (40%).

## Sponsored Content Ratio

- **Assumption:** Larger creators have more sponsored content (they're more commercially established)
- **Tier multipliers:** Nano 0.5x, Micro 1.0x, Mid 1.4x, Macro 1.8x, Mega 2.2x
- **Source:** CreatorIQ 2024 — macro/mega creators have 2-3x more sponsored posts

## Growth Rate

- **Assumption:** Growth rate decreases with account size (law of large numbers — harder to grow a 1M account by 3% than a 10K account)
- **Tier multipliers:** Nano 1.8x, Micro 1.0x, Mid 0.6x, Macro 0.35x, Mega 0.15x
- **Base rate:** 2.2-3.0% monthly depending on niche

## Brand Safety

- **Model:** Gaussian, niche-dependent
- **Gaming has lower mean (0.75)** — more edgy/provocative content is normal in gaming culture
- **Food has highest mean (0.90)** — content is inherently brand-safe
- **Range:** Clamped to 0.3-1.0

## Comment-to-Like Ratio

- **Assumption:** Varies by niche based on content type
- **Tech has highest ratio (5.0%)** — people ask questions about specs/features
- **Fitness has lowest (3.0%)** — content is more visual/aspirational
- **Source:** HypeAuditor 2024 engagement quality benchmarks

## Multi-Niche Creators

- **Assumption:** ~10% of creators span two niches (e.g., gaming + tech, beauty + lifestyle)
- **Implementation:** Secondary niche adds one content topic from the secondary archetype
- **Rationale:** Based on informal observation of creator cross-posting patterns

## What These Assumptions Cannot Capture

1. **Temporal dynamics** — Engagement rates change seasonally and with algorithm updates
2. **Viral outliers** — A single viral post can skew metrics dramatically
3. **Platform migration** — Creators move between platforms over time
4. **Content quality variation** — A creator's best post and worst post differ enormously
5. **Network effects** — Collaborations and social graph influence reach
6. **Geographic nuance** — US-heavy sample doesn't capture regional markets
