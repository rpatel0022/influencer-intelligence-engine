"""Stage 2: Feature engineering for the re-ranker.

Computes 8 match features for each (brand brief, influencer) pair.
These features capture different dimensions of match quality that
pure embedding similarity can't represent.
"""

import numpy as np
from src.data.archetypes import ARCHETYPES
from src.data.schemas import BrandBrief, Influencer, Niche


def _audience_age_overlap(brief: BrandBrief, influencer: Influencer) -> float:
    """Jensen-Shannon-inspired audience age overlap.

    Measures how well the influencer's audience age distribution
    matches the brand's target age range. Returns 0-1.
    """
    aud = influencer.audience

    # Map brief's age range to proportions
    age_buckets = {
        "18_24": aud.age_18_24,
        "25_34": aud.age_25_34,
        "35_44": aud.age_35_44,
        "45_plus": aud.age_45_plus,
    }

    # Which buckets fall within the brief's target range?
    target_min = brief.target_audience_age_min
    target_max = brief.target_audience_age_max

    overlap = 0.0
    bucket_ranges = {
        "18_24": (18, 24),
        "25_34": (25, 34),
        "35_44": (35, 44),
        "45_plus": (45, 65),
    }

    for bucket, (bmin, bmax) in bucket_ranges.items():
        # How much of this bucket overlaps with the target range?
        range_overlap = max(0, min(bmax, target_max) - max(bmin, target_min))
        range_total = bmax - bmin
        if range_total > 0:
            bucket_weight = range_overlap / range_total
            overlap += age_buckets[bucket] * bucket_weight

    return min(1.0, overlap)


def _audience_gender_match(brief: BrandBrief, influencer: Influencer) -> float:
    """How well the influencer's gender split matches the brief's target.

    Returns 0-1 where 1 = perfect match.
    """
    target_male = brief.target_audience_male_ratio
    actual_male = influencer.audience.male
    # 1 - absolute difference, clamped
    return max(0.0, 1.0 - abs(target_male - actual_male))


def _niche_engagement_median(niche: Niche) -> float:
    """Get the engagement rate median for a niche (micro-tier baseline)."""
    archetype = ARCHETYPES.get(niche)
    if archetype:
        return archetype.engagement.base_rate_mean
    return 0.03  # fallback


def compute_features(brief: BrandBrief, influencer: Influencer, content_similarity: float) -> dict[str, float]:
    """Compute the 8 match features for a (brief, influencer) pair.

    Args:
        brief: The brand's campaign brief.
        influencer: The candidate influencer.
        content_similarity: Pre-computed cosine similarity from embeddings.

    Returns:
        Dict with 8 named features, each in [0, 1] range.
    """
    niche_median_er = _niche_engagement_median(brief.target_niche)

    # 1. Content similarity (from embeddings) — already 0-1
    f_content_sim = max(0.0, min(1.0, content_similarity))

    # 2. Audience overlap — combined age + gender match
    age_overlap = _audience_age_overlap(brief, influencer)
    gender_match = _audience_gender_match(brief, influencer)
    f_audience_overlap = 0.6 * age_overlap + 0.4 * gender_match

    # 3. Engagement score — normalized within niche
    # Above median = good. Use ratio to median, capped at 2x.
    er_ratio = influencer.engagement_rate / niche_median_er if niche_median_er > 0 else 1.0
    f_engagement = min(1.0, er_ratio / 2.0)

    # 4. Comment quality — higher comment-to-like ratio = deeper engagement
    # Benchmark: 3-5% is typical, 8%+ is exceptional
    f_comment_quality = min(1.0, influencer.comment_to_like_ratio / 0.08)

    # 5. Brand safety — direct pass-through (already 0-1)
    f_brand_safety = influencer.brand_safety_score

    # 6. Category match — does niche align?
    if influencer.niche == brief.target_niche:
        f_category_match = 1.0
    elif influencer.secondary_niche == brief.target_niche:
        f_category_match = 0.7
    elif influencer.niche in brief.secondary_niches:
        f_category_match = 0.5
    elif influencer.secondary_niche and influencer.secondary_niche in brief.secondary_niches:
        f_category_match = 0.3
    else:
        f_category_match = 0.1

    # 7. Reach efficiency — followers relative to niche median
    # Not too small (won't move the needle), not too large (budget waste)
    # Sweet spot is brief's min-max range
    if brief.max_followers:
        ideal_mid = (brief.min_followers + brief.max_followers) / 2
        distance = abs(influencer.followers - ideal_mid) / ideal_mid
        f_reach_efficiency = max(0.1, 1.0 - distance * 0.5)
    else:
        # Without a target range, mid-tier creators (100K-500K) are most
        # cost-efficient. Score peaks at 250K and decays for very small
        # or very large accounts.
        ideal = 250_000
        ratio = influencer.followers / ideal
        f_reach_efficiency = max(0.1, 1.0 - abs(1.0 - ratio) * 0.3)

    # 8. Audience freshness — combines growth rate and sponsored saturation
    # High growth + low sponsored = fresh audience
    # Growth component: >3% monthly is excellent
    growth_score = min(1.0, max(0.0, influencer.growth_rate_monthly / 0.05))
    # Sponsored saturation: lower is better
    saturation_score = max(0.0, 1.0 - influencer.sponsored_content_ratio / 0.30)
    f_audience_freshness = 0.5 * growth_score + 0.5 * saturation_score

    return {
        "content_similarity": round(f_content_sim, 4),
        "audience_overlap": round(f_audience_overlap, 4),
        "engagement_score": round(f_engagement, 4),
        "comment_quality": round(f_comment_quality, 4),
        "brand_safety": round(f_brand_safety, 4),
        "category_match": round(f_category_match, 4),
        "reach_efficiency": round(f_reach_efficiency, 4),
        "audience_freshness": round(f_audience_freshness, 4),
    }


def compute_feature_matrix(
    brief: BrandBrief,
    candidates: list[tuple[Influencer, float]],
) -> tuple[np.ndarray, list[dict[str, float]]]:
    """Compute feature matrix for a list of candidates.

    Args:
        brief: The brand brief.
        candidates: List of (Influencer, content_similarity) tuples.

    Returns:
        Tuple of:
        - np.ndarray of shape (n_candidates, 8) — feature matrix
        - List of feature dicts for explainability
    """
    feature_dicts = []
    for influencer, sim in candidates:
        features = compute_features(brief, influencer, sim)
        feature_dicts.append(features)

    feature_names = [
        "content_similarity", "audience_overlap", "engagement_score",
        "comment_quality", "brand_safety", "category_match",
        "reach_efficiency", "audience_freshness",
    ]

    matrix = np.array([
        [fd[name] for name in feature_names]
        for fd in feature_dicts
    ])

    return matrix, feature_dicts
