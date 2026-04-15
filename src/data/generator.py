"""Synthetic influencer data generator.

Generates 500 realistic influencer profiles with correlated features
based on industry benchmarks. Every correlation is intentional and documented.

Key correlations implemented:
1. Engagement rate ↔ follower count (inverse) — HypeAuditor 2024
2. Sponsored content ratio ↔ follower count (positive) — CreatorIQ 2024
3. Growth rate ↔ account size (negative) — law of large numbers
4. Comment-to-like ratio varies by niche — HypeAuditor 2024
5. Audience demographics cluster by niche — Newzoo, Statista 2024
"""

import random
import uuid
from typing import Optional

import numpy as np

from src.data.archetypes import (
    ARCHETYPES,
    FOLLOWER_LOG_MEAN,
    FOLLOWER_LOG_STD,
    TIER_ENGAGEMENT_MULTIPLIERS,
    TIER_GROWTH_MULTIPLIERS,
    TIER_SPONSORED_MULTIPLIERS,
    NicheArchetype,
)
from src.data.schemas import (
    AudienceDemographics,
    Influencer,
    Niche,
    Platform,
    tier_from_followers,
)


# Handle name pools — enough variety to feel real
FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Quinn", "Avery",
    "Charlie", "Dakota", "Sage", "Reese", "Phoenix", "Drew", "Kai", "Skyler",
    "Jamie", "Blake", "Hayden", "Rowan", "Finley", "Emery", "Lennon", "River",
    "Nico", "Zara", "Luna", "Maya", "Leo", "Milo", "Aria", "Nova", "Chloe",
    "Ethan", "Liam", "Noah", "Emma", "Olivia", "Ava", "Sophia", "Mason",
    "Lucas", "Aiden", "Jackson", "Marcus", "Priya", "Kenji", "Yuki", "Omar",
    "Fatima", "Wei", "Sana", "Dev", "Aaliyah", "Mateo", "Camila", "Diego",
    "Valentina", "Hassan", "Amara", "Nadia", "Ravi", "Yara", "Tao", "Leila",
]

LAST_NAMES = [
    "Chen", "Smith", "Garcia", "Kim", "Patel", "Johnson", "Williams", "Lee",
    "Martinez", "Brown", "Jones", "Davis", "Miller", "Wilson", "Moore", "Taylor",
    "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin", "Thompson",
    "Robinson", "Clark", "Lewis", "Walker", "Hall", "Young", "King", "Wright",
    "Lopez", "Hill", "Scott", "Green", "Adams", "Baker", "Nelson", "Carter",
    "Nguyen", "Park", "Sato", "Ali", "Singh", "Nakamura", "Okafor", "Santos",
    "Fernandez", "Costa", "Weber", "Muller", "Johansson", "Eriksson", "Shah",
]

HANDLE_PREFIXES = [
    "the", "its", "just", "hey", "real", "official", "iamthe", "daily",
    "simply", "", "", "", "",  # empty = no prefix (most common)
]

HANDLE_SUFFIXES = [
    "tv", "hq", "official", "daily", "vibes", "zone", "hub", "co",
    "", "", "", "", "", "",  # empty = no suffix (most common)
]


def _generate_handle(name: str, niche: Niche, rng: random.Random) -> str:
    """Generate a realistic social media handle."""
    first, last = name.split(" ", 1)
    style = rng.choice(["name", "name_niche", "creative", "name_numbers"])

    if style == "name":
        base = rng.choice([first.lower(), f"{first.lower()}{last.lower()}",
                           f"{first.lower()}_{last.lower()}", f"{first.lower()}.{last.lower()}"])
    elif style == "name_niche":
        niche_words = {"gaming": "plays", "beauty": "glam", "fitness": "fit",
                       "food": "eats", "tech": "tech", "lifestyle": "life"}
        word = niche_words.get(niche.value, "")
        base = f"{first.lower()}{word}"
    elif style == "creative":
        prefix = rng.choice(HANDLE_PREFIXES)
        suffix = rng.choice(HANDLE_SUFFIXES)
        base = f"{prefix}{first.lower()}{suffix}"
    else:
        base = f"{first.lower()}{rng.randint(1, 99)}"

    return base.replace(" ", "")


def _normalize_distribution(values: list[float]) -> list[float]:
    """Normalize a list of proportions to sum to 1.0."""
    total = sum(values)
    if total == 0:
        n = len(values)
        return [1.0 / n] * n
    return [v / total for v in values]


def _generate_audience(archetype: NicheArchetype, rng: random.Random) -> AudienceDemographics:
    """Generate audience demographics based on niche archetype."""
    ap = archetype.audience

    male = max(0.05, min(0.95, rng.gauss(ap.male_mean, ap.male_std)))
    age_18_24 = max(0.05, rng.gauss(ap.age_18_24_mean, ap.age_18_24_std))
    age_25_34 = max(0.05, rng.gauss(ap.age_25_34_mean, ap.age_25_34_std))
    age_35_44 = max(0.05, ap.age_35_44_mean + rng.gauss(0, 0.04))
    age_45_plus = max(0.03, ap.age_45_plus_mean + rng.gauss(0, 0.03))

    ages = _normalize_distribution([age_18_24, age_25_34, age_35_44, age_45_plus])

    us = max(0.05, min(0.80, rng.gauss(ap.us_mean, 0.08)))
    uk = max(0.02, min(0.30, rng.gauss(ap.uk_mean, 0.04)))
    if us + uk > 0.90:
        scale = 0.85 / (us + uk)
        us *= scale
        uk *= scale
    other_geo = 1.0 - us - uk

    return AudienceDemographics(
        age_18_24=ages[0],
        age_25_34=ages[1],
        age_35_44=ages[2],
        age_45_plus=ages[3],
        male=male,
        us=us,
        uk=uk,
        other_geo=other_geo,
    )


def _generate_bio(archetype: NicheArchetype, topics: list[str],
                  style: str, platform: Platform, followers: int,
                  rng: random.Random) -> str:
    """Generate a realistic bio from archetype templates."""
    template = rng.choice(archetype.content.bio_templates)

    freq_options = ["week", "Tuesday & Friday", "Mon/Wed/Fri", "day"]
    replacements = {
        "{topic}": topics[0] if topics else archetype.niche.value,
        "{topic2}": topics[1] if len(topics) > 1 else archetype.niche.value,
        "{style}": style,
        "{platform}": platform.value.capitalize(),
        "{followers}": f"{followers // 1000}" if followers >= 1000 else str(followers),
        "{freq}": rng.choice(freq_options),
        "{email}": "email in bio",
    }

    bio = template
    for key, val in replacements.items():
        bio = bio.replace(key, val)
    return bio


def generate_influencer(
    archetype: NicheArchetype,
    rng: random.Random,
    secondary_niche: Optional[Niche] = None,
) -> Influencer:
    """Generate a single synthetic influencer profile."""

    # Name and handle
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    handle = _generate_handle(name, archetype.niche, rng)

    # Platform — weighted by niche
    platform = rng.choices(
        archetype.primary_platforms,
        weights=archetype.platform_weights,
        k=1,
    )[0]

    # Followers — lognormal distribution
    followers = int(np.exp(rng.gauss(FOLLOWER_LOG_MEAN, FOLLOWER_LOG_STD)))
    followers = max(1_000, min(10_000_000, followers))  # clamp to realistic range
    tier = tier_from_followers(followers)

    # Engagement rate — base rate × tier multiplier (inverse correlation)
    tier_mult = TIER_ENGAGEMENT_MULTIPLIERS[tier.value]
    base_er = max(0.005, rng.gauss(
        archetype.engagement.base_rate_mean,
        archetype.engagement.base_rate_std,
    ))
    engagement_rate = base_er * tier_mult
    engagement_rate = max(0.003, min(0.15, engagement_rate))

    # Derived engagement metrics
    avg_likes = int(followers * engagement_rate * rng.uniform(0.85, 1.15))
    comment_to_like = max(0.01, rng.gauss(
        archetype.engagement.comment_to_like_ratio,
        archetype.engagement.comment_to_like_std,
    ))
    avg_comments = int(avg_likes * comment_to_like)
    avg_shares = int(avg_likes * rng.uniform(0.05, 0.20))

    # Sponsored content ratio — positively correlated with size
    spon_mult = TIER_SPONSORED_MULTIPLIERS[tier.value]
    sponsored_ratio = max(0.02, min(0.40, rng.gauss(
        archetype.content.sponsored_ratio_mean * spon_mult,
        archetype.content.sponsored_ratio_std,
    )))

    # Growth rate — negatively correlated with size
    growth_mult = TIER_GROWTH_MULTIPLIERS[tier.value]
    growth_rate = max(-0.01, rng.gauss(
        archetype.growth_rate_mean * growth_mult,
        archetype.growth_rate_std,
    ))

    # Posting frequency
    posting_freq = max(1.0, rng.gauss(
        archetype.content.posting_freq_mean,
        archetype.content.posting_freq_std,
    ))

    # Brand safety
    brand_safety = max(0.3, min(1.0, rng.gauss(
        archetype.brand_safety_mean,
        archetype.brand_safety_std,
    )))

    # Content topics and style
    n_topics = rng.randint(3, 5)
    topics = rng.sample(archetype.content.topics, min(n_topics, len(archetype.content.topics)))
    if secondary_niche:
        sec_arch = ARCHETYPES[secondary_niche]
        topics.append(rng.choice(sec_arch.content.topics))
    style = rng.choice(archetype.content.styles)

    # Bio
    bio = _generate_bio(archetype, topics, style, platform, followers, rng)

    # Audience
    audience = _generate_audience(archetype, rng)

    return Influencer(
        id=str(uuid.UUID(int=rng.getrandbits(128))),
        handle=handle,
        name=name,
        bio=bio,
        niche=archetype.niche,
        secondary_niche=secondary_niche,
        platform=platform,
        followers=followers,
        engagement_rate=round(engagement_rate, 4),
        avg_likes=avg_likes,
        avg_comments=max(1, avg_comments),
        avg_shares=max(0, avg_shares),
        comment_to_like_ratio=round(comment_to_like, 4),
        sponsored_content_ratio=round(sponsored_ratio, 4),
        posting_frequency=round(posting_freq, 1),
        growth_rate_monthly=round(growth_rate, 4),
        brand_safety_score=round(brand_safety, 3),
        audience=audience,
        content_topics=topics,
        content_style=style,
    )


def generate_dataset(
    n: int = 500,
    seed: int = 42,
    multi_niche_ratio: float = 0.10,
) -> list[Influencer]:
    """Generate a full synthetic dataset.

    Args:
        n: Number of influencers to generate.
        seed: Random seed for reproducibility.
        multi_niche_ratio: Proportion of creators who span two niches.

    Returns:
        List of Influencer objects with realistic, correlated features.
    """
    rng = random.Random(seed)
    np.random.seed(seed)

    niches = list(Niche)
    influencers: list[Influencer] = []

    for i in range(n):
        # Pick primary niche (roughly even distribution)
        primary_niche = niches[i % len(niches)]
        archetype = ARCHETYPES[primary_niche]

        # ~10% are multi-niche creators
        secondary = None
        if rng.random() < multi_niche_ratio:
            candidates = [n for n in niches if n != primary_niche]
            secondary = rng.choice(candidates)

        influencer = generate_influencer(archetype, rng, secondary)
        influencers.append(influencer)

    return influencers


if __name__ == "__main__":
    # Quick validation
    dataset = generate_dataset(500)
    print(f"Generated {len(dataset)} influencers")

    # Distribution check
    from collections import Counter
    niche_counts = Counter(i.niche.value for i in dataset)
    tier_counts = Counter(i.tier.value for i in dataset)
    platform_counts = Counter(i.platform.value for i in dataset)

    print(f"\nNiche distribution: {dict(niche_counts)}")
    print(f"Tier distribution: {dict(tier_counts)}")
    print(f"Platform distribution: {dict(platform_counts)}")

    # Engagement vs followers spot check
    micros = [i for i in dataset if i.tier.value == "micro"]
    megas = [i for i in dataset if i.tier.value == "mega"]
    if micros:
        avg_micro_er = sum(i.engagement_rate for i in micros) / len(micros)
        print(f"\nAvg micro engagement: {avg_micro_er:.3f}")
    if megas:
        avg_mega_er = sum(i.engagement_rate for i in megas) / len(megas)
        print(f"Avg mega engagement: {avg_mega_er:.3f}")
    print(f"Multi-niche creators: {sum(1 for i in dataset if i.secondary_niche)}")
