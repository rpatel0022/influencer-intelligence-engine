# Limitations & Production Gaps — Reference

> Use this to write the honest limitations.md for the demo project.
> A Director reading this should think: "This person knows what production actually looks like."

---

## What Breaks Going from Synthetic to Real Data

1. **Distribution mismatch** — Real data is wildly skewed. Engagement rates are bimodal (genuine engaged audiences vs inflated follower counts with low engagement). Synthetic data can't capture this.

2. **Missing features + sparsity** — ~60% of real profiles have parseable bios. Model trained on 100% populated synthetic data will break on real sparsity.

3. **Noisy labels** — In production, "good match" is ambiguous. Campaign success depends on creator match, creative brief, product, timing, AND budget. Attribution is genuinely hard.

4. **Selection bias** — Historical campaign data only shows outcomes for matches that were made (by human gut instinct). Model learns to replicate existing biases, not find optimal matches.

5. **Bot/fraud signal** — Synthetic data has no fraud. Real data is riddled with it: purchased followers, engagement pods, comment bots.

---

## Production Challenges

### Cold Start (Both Sides)
- New creators: no campaign history, no engagement decay curves. Bootstrap with content embeddings but you're guessing until 3-5 campaigns complete.
- New brands: no historical match data. Fall back to category-level priors, which is exactly the shallow matching the system should beat.
- Fix: structured onboarding collecting explicit preferences as hard constraints, not soft features.

### Data Freshness
- Influencer relevance decays fast. A fitness creator 6 months ago may have pivoted to lifestyle.
- Platform algorithm changes make features stale overnight.
- Seasonal effects are real (fashion creators spike during NYFW and holidays).
- Fix: feature timestamps, staleness checks, 24-48h re-ingestion pipelines.

### Feedback Loop Contamination
- Most dangerous issue. Only observe outcomes for matches you recommended → system converges on "safe" recommendations, stops exploring.
- Fix: 5-10% exploration budget, Thompson sampling or epsilon-greedy, log every scored-but-not-surfaced candidate for counterfactual evaluation.

### Feature Drift
- Platform API changes break features silently (Instagram deprecated public likes, then brought them back).
- "Engagement rate" on TikTok in 2024 means something different than 2022.

---

## Proper Evaluation with Real Data

### Offline (Necessary but Insufficient)
- NDCG/MAP measure how well model predicts historical outcomes, which reflect the OLD process.
- Holdout sets MUST be temporal (train months 1-6, test 7-8), not random splits.

### Counterfactual (The Right Framework)
- "If we used this model instead of existing process, would outcomes improve?"
- Requires inverse propensity scoring (IPS) or doubly robust estimators.
- Log full ranked list for every recommendation (not just top-K shown).

### Online Metrics That Matter
- Avoid: CTR on recommendations (curiosity ≠ intent), match volume (quantity ≠ quality)
- Track: campaign completion rate, brand rebooking rate, creator acceptance rate, downstream campaign ROI

---

## Ethical Considerations

1. **Demographic bias** — Historical data skews toward certain demographics. Model learns and amplifies this. Need fairness constraints and regular bias audits.

2. **Follower count bias** — Models favor larger creators (more data, more predictable). Creates rich-get-richer dynamic. If platform only recommends same 500 macro-creators, brands don't need the platform.

3. **Transparency** — Creators deserve to know why they are/aren't recommended. "The algorithm decided" is not acceptable.

4. **Consent** — Scraping public data ≠ consent to be in a matching marketplace. Need opt-in/out, visibility into data used, ability to correct inaccuracies.

5. **GDPR/CCPA** — EU/California creators need right-to-deletion support in training data pipeline.

---

## What I'd Build Next (6-Month Roadmap)

### Months 1-2: Data Foundation
- Real social media API ingestion (Instagram Graph, TikTok Research, YouTube Data)
- Fraud detection layer (anomaly detection on follower growth curves)
- Ground truth collection: partner with 5-10 brands for campaign outcome data

### Months 3-4: Model Iteration
- Retrain on real features. Use synthetic-to-real confidence divergence as learning signal.
- Human-in-the-loop evaluation: blinded comparison of model vs human expert recommendations
- Two-stage architecture at scale (FAISS/ScaNN for candidate retrieval)

### Months 5-6: Closed-Loop Learning
- Feedback loop: campaign outcomes → training data with attribution modeling
- Exploration mechanism: 10% of slots reserved for diverse uncertain candidates
- First real A/B test (model vs existing process)
- First bias audit with documented findings

---

## Infrastructure at Scale

| Component | What's Needed | Why |
|-----------|--------------|-----|
| Feature Store | Multiple refresh cadences (daily followers, weekly engagement, monthly demographics) | Avoid serving stale features |
| Model Serving | Auto-scaling, caching layer | Bursty demand (Monday mornings, end of quarter) |
| Monitoring | Prediction drift, feature drift, outcome trends | Catch degradation before clients notice |
| Retraining | Weekly/biweekly with automated validation (shadow mode 48-72h) | Models decay without fresh data |
| A/B Testing | Brand-level assignment, full decision logging | Measure real impact, not proxy metrics |
| Data Versioning | DVC or similar | Reproduce any training run, debug regressions |

---

## The Honest Summary

> "This demo proves the matching logic works in a controlled environment. The gap between this and production is not the algorithm — it's the data infrastructure, the feedback loops, the fraud detection, the fairness constraints, and the organizational work of getting real outcome data from brands. The model is maybe 20% of a production system. The other 80% is plumbing, monitoring, and earning trust from both sides of the marketplace."
