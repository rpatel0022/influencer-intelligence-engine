---
title: "Influencer Engine Audit: UUID Reproducibility + Feature Scoring Fix"
date: 2026-04-14
category: logic-errors
tags: [feature-engineering, scoring, reproducibility, code-hygiene, audit]
project: influencer-intelligence-engine
---

## Context

Code audit of the Influencer Intelligence Engine surfaced 3 issues before external sharing. All 35 tests passed — these were logic and hygiene issues, not crashes.

## Fix 1 — UUID Reproducibility (Universal Pattern)

**File:** `src/data/generator.py`

**Problem:** `uuid.uuid4()` bypasses the seeded `random.Random` instance, making generated IDs non-deterministic even with `seed=42`.

**Root Cause:** `uuid.uuid4()` reads from OS entropy (`os.urandom`), not from Python's random module.

**Fix:**
```python
# Before
id=str(uuid.uuid4())

# After
id=str(uuid.UUID(int=rng.getrandbits(128)))
```

**Universal pattern documented at:** `~/.claude/learnings/debugging-patterns/uuid-reproducibility-python.md`

## Fix 2 — reach_efficiency Feature Scoring

**File:** `src/matching/feature_engineer.py`

**Problem:** Without a `max_followers` constraint, reach_efficiency scored `min(1.0, followers / 500_000)` — a 10M follower mega-creator got a perfect 1.0. Semantically wrong: bigger isn't always more cost-efficient in influencer marketing. Mid-tier creators (100K-500K) typically have the best reach-to-cost ratio.

**Root Cause:** Linear scaling assumed "more = better" when the domain relationship is bell-curved.

**Fix:**
```python
# Before — linear, bigger is always better
f_reach_efficiency = min(1.0, influencer.followers / 500_000)

# After — peaks at 250K, decays for both extremes
ideal = 250_000
ratio = influencer.followers / ideal
f_reach_efficiency = max(0.1, 1.0 - abs(1.0 - ratio) * 0.3)
```

**Prevention:** Before implementing any scoring function, define expected behavior at 3 points: minimum, maximum, and domain-representative midpoint. Ask: "Is more always better, or does it plateau/invert?"

## Fix 3 — Internal Reference Cleanup

**File:** `src/data/briefs.py`

**Problem:** Docstring referenced a specific person at the target company by name.

**Fix:** Removed the named reference. One-liner.

**Prevention:** Before sharing code externally, grep for internal names, emails, and company-specific terms:
```bash
grep -rn "Robert\|Julian\|Ayzenberg" --include="*.py" .
```

## Cross-Cutting Pattern

All three issues share a root: **the gap between technically correct and contextually correct.** The UUID was technically valid but wrong for a reproducibility context. The scoring was mathematically valid but wrong for the influencer marketing domain. The docstring was factually accurate but wrong for an external audience.

**Prevention framework:** Before implementing, define success criteria in the context it will be *used* — not just the context in which it is *written*.

## Cross-References

- `docs/project_onboarding.md:654` — where determinism requirement was originally stated
- `docs/project_onboarding.md:420-430` — re-ranker feature weight architecture
- `docs/limitations_reference.md:53` — scoring methodology context
