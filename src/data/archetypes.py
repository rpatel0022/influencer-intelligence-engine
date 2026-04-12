"""Niche archetype definitions with documented, cited assumptions.

Every distribution parameter is based on published industry benchmarks.
When exact data wasn't available, reasonable estimates are noted.

Sources:
- HypeAuditor 2024-2025 State of Influencer Marketing Report
- CreatorIQ Benchmark Reports 2024
- Newzoo Global Gamer Study 2024
- Statista Influencer Marketing Reports
- Later/Fohr Engagement Rate Benchmarks 2024
"""

from dataclasses import dataclass
from src.data.schemas import Niche, Platform


@dataclass
class AudienceProfile:
    """Typical audience demographics for a niche."""
    male_mean: float       # mean male ratio
    male_std: float
    age_18_24_mean: float
    age_18_24_std: float
    age_25_34_mean: float
    age_25_34_std: float
    age_35_44_mean: float
    age_45_plus_mean: float
    us_mean: float         # US audience share
    uk_mean: float


@dataclass
class EngagementProfile:
    """Engagement rate parameters by niche.

    Engagement follows a lognormal distribution, inversely correlated
    with follower count. These are BASE rates for micro-tier (10K-100K);
    the generator applies tier-based multipliers.

    Source: HypeAuditor 2024, Later/Fohr 2024 benchmarks.
    """
    base_rate_mean: float      # for micro-tier, as decimal
    base_rate_std: float
    comment_to_like_ratio: float  # niche-specific
    comment_to_like_std: float


@dataclass
class ContentProfile:
    """Content characteristics for a niche."""
    topics: list[str]          # pool of content topics to sample from
    styles: list[str]          # pool of content styles
    bio_templates: list[str]   # templates for synthetic bios
    sponsored_ratio_mean: float  # typical sponsored content %
    sponsored_ratio_std: float
    posting_freq_mean: float   # posts per week
    posting_freq_std: float


@dataclass
class NicheArchetype:
    """Complete archetype definition for a niche."""
    niche: Niche
    primary_platforms: list[Platform]
    platform_weights: list[float]    # probability of each platform
    audience: AudienceProfile
    engagement: EngagementProfile
    content: ContentProfile
    brand_safety_mean: float         # 0-1
    brand_safety_std: float
    growth_rate_mean: float          # monthly growth rate
    growth_rate_std: float


# ── Follower Distribution (shared across niches) ──────────────────────
# Follower counts follow a lognormal distribution.
# Most creators are small; few are mega.
# Source: HypeAuditor 2024 — 67% of Instagram influencers have <100K followers.
FOLLOWER_LOG_MEAN = 10.5   # exp(10.5) ≈ 36K (median in micro range)
FOLLOWER_LOG_STD = 1.8     # wide spread to cover nano through mega

# Tier-based engagement multipliers (engagement inversely correlates with size)
# Source: Later/Fohr 2024, HypeAuditor benchmarks
TIER_ENGAGEMENT_MULTIPLIERS = {
    "nano":  1.6,   # nano creators get ~60% more engagement than micro baseline
    "micro": 1.0,   # baseline
    "mid":   0.65,  # mid-tier gets ~65% of micro rate
    "macro": 0.45,  # macro gets ~45%
    "mega":  0.30,  # mega gets ~30%
}

# Tier-based sponsored content multipliers (larger = more sponsored)
# Source: CreatorIQ 2024 — macro/mega creators have 2-3x more sponsored posts
TIER_SPONSORED_MULTIPLIERS = {
    "nano":  0.5,
    "micro": 1.0,
    "mid":   1.4,
    "macro": 1.8,
    "mega":  2.2,
}

# Growth rate decreases with size (law of large numbers)
TIER_GROWTH_MULTIPLIERS = {
    "nano":  1.8,
    "micro": 1.0,
    "mid":   0.6,
    "macro": 0.35,
    "mega":  0.15,
}


# ── Niche Archetype Definitions ───────────────────────────────────────

ARCHETYPES: dict[Niche, NicheArchetype] = {

    # ── GAMING ────────────────────────────────────────────────────────
    # Source: Newzoo 2024 — gaming audience is 70% male, 55% under 25
    # Source: StreamHatchet 2024 — Twitch dominates live, YouTube for VOD
    Niche.GAMING: NicheArchetype(
        niche=Niche.GAMING,
        primary_platforms=[Platform.YOUTUBE, Platform.TWITCH, Platform.TIKTOK, Platform.INSTAGRAM],
        platform_weights=[0.35, 0.30, 0.25, 0.10],
        audience=AudienceProfile(
            male_mean=0.70, male_std=0.08,
            age_18_24_mean=0.45, age_18_24_std=0.08,
            age_25_34_mean=0.30, age_25_34_std=0.06,
            age_35_44_mean=0.15,
            age_45_plus_mean=0.10,
            us_mean=0.40, uk_mean=0.10,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.035, base_rate_std=0.012,
            comment_to_like_ratio=0.045, comment_to_like_std=0.015,
        ),
        content=ContentProfile(
            topics=[
                "RPG gameplay", "FPS competitive", "game reviews", "esports commentary",
                "speedruns", "retro gaming", "indie games", "game development",
                "live streaming highlights", "gaming setups", "console news",
                "battle royale", "MMO raids", "strategy guides", "gaming humor",
            ],
            styles=[
                "humor-driven commentary", "analytical deep-dives", "high-energy hype",
                "chill vibes", "educational walkthroughs", "rage/reaction content",
                "cinematic montages", "community-focused streams",
            ],
            bio_templates=[
                "Full-time {topic} content creator. {style} videos daily.",
                "{platform} streamer | {topic} enthusiast | {followers}K community",
                "Pro {topic} player turned content creator. Collabs: DM",
                "Your source for {topic}. New videos every {freq}.",
                "{topic} + {topic2} | Building the best gaming community on {platform}",
            ],
            sponsored_ratio_mean=0.12, sponsored_ratio_std=0.05,
            posting_freq_mean=4.5, posting_freq_std=1.5,
        ),
        brand_safety_mean=0.75, brand_safety_std=0.12,  # gaming has more edgy content
        growth_rate_mean=0.03, growth_rate_std=0.015,
    ),

    # ── BEAUTY ────────────────────────────────────────────────────────
    # Source: Statista 2024 — beauty audience is 85% female, 60% age 18-34
    # Source: HypeAuditor — Instagram dominates beauty, TikTok growing fast
    Niche.BEAUTY: NicheArchetype(
        niche=Niche.BEAUTY,
        primary_platforms=[Platform.INSTAGRAM, Platform.TIKTOK, Platform.YOUTUBE],
        platform_weights=[0.45, 0.35, 0.20],
        audience=AudienceProfile(
            male_mean=0.15, male_std=0.06,
            age_18_24_mean=0.35, age_18_24_std=0.07,
            age_25_34_mean=0.35, age_25_34_std=0.07,
            age_35_44_mean=0.20,
            age_45_plus_mean=0.10,
            us_mean=0.35, uk_mean=0.12,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.032, base_rate_std=0.010,
            comment_to_like_ratio=0.035, comment_to_like_std=0.012,
        ),
        content=ContentProfile(
            topics=[
                "skincare routines", "makeup tutorials", "product reviews",
                "drugstore dupes", "clean beauty", "K-beauty", "nail art",
                "hair styling", "fragrance reviews", "beauty hacks",
                "get ready with me", "transformation videos", "beauty hauls",
            ],
            styles=[
                "tutorial-focused", "review and comparison", "aesthetic minimalist",
                "bold and experimental", "natural/clean beauty advocate",
                "luxury beauty", "budget-friendly finds",
            ],
            bio_templates=[
                "Beauty creator | {topic} obsessed | Collabs: {email}",
                "{topic} tutorials & honest reviews | {platform}",
                "Helping you find your {topic} | {followers}K beauty lovers",
                "{style} beauty content | New posts {freq}",
                "Licensed esthetician sharing {topic} tips | {platform}",
            ],
            sponsored_ratio_mean=0.18, sponsored_ratio_std=0.06,
            posting_freq_mean=5.0, posting_freq_std=1.2,
        ),
        brand_safety_mean=0.88, brand_safety_std=0.07,
        growth_rate_mean=0.025, growth_rate_std=0.012,
    ),

    # ── FITNESS ───────────────────────────────────────────────────────
    # Source: Statista 2024 — fitness audience is 55% male, skews 25-34
    Niche.FITNESS: NicheArchetype(
        niche=Niche.FITNESS,
        primary_platforms=[Platform.INSTAGRAM, Platform.YOUTUBE, Platform.TIKTOK],
        platform_weights=[0.40, 0.30, 0.30],
        audience=AudienceProfile(
            male_mean=0.55, male_std=0.10,
            age_18_24_mean=0.30, age_18_24_std=0.07,
            age_25_34_mean=0.40, age_25_34_std=0.07,
            age_35_44_mean=0.20,
            age_45_plus_mean=0.10,
            us_mean=0.38, uk_mean=0.10,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.030, base_rate_std=0.010,
            comment_to_like_ratio=0.030, comment_to_like_std=0.010,
        ),
        content=ContentProfile(
            topics=[
                "strength training", "HIIT workouts", "yoga", "CrossFit",
                "running", "bodybuilding", "meal prep", "supplements",
                "transformation journeys", "home workouts", "mobility",
                "calisthenics", "marathon training", "gym motivation",
            ],
            styles=[
                "motivational", "educational form-focused", "raw and real",
                "aesthetic/physique", "science-based", "community challenges",
                "day-in-the-life athlete",
            ],
            bio_templates=[
                "Certified PT | {topic} content | Train with me",
                "{topic} athlete | {style} content | {platform}",
                "Helping you get stronger with {topic} | {followers}K fam",
                "{topic} + {topic2} | No shortcuts | {platform}",
                "NASM Certified | {topic} specialist | DM for coaching",
            ],
            sponsored_ratio_mean=0.15, sponsored_ratio_std=0.05,
            posting_freq_mean=5.5, posting_freq_std=1.3,
        ),
        brand_safety_mean=0.85, brand_safety_std=0.08,
        growth_rate_mean=0.028, growth_rate_std=0.013,
    ),

    # ── FOOD ──────────────────────────────────────────────────────────
    # Source: HypeAuditor 2024 — food audience is 65% female, broad age range
    Niche.FOOD: NicheArchetype(
        niche=Niche.FOOD,
        primary_platforms=[Platform.INSTAGRAM, Platform.TIKTOK, Platform.YOUTUBE],
        platform_weights=[0.40, 0.35, 0.25],
        audience=AudienceProfile(
            male_mean=0.35, male_std=0.08,
            age_18_24_mean=0.25, age_18_24_std=0.06,
            age_25_34_mean=0.35, age_25_34_std=0.07,
            age_35_44_mean=0.25,
            age_45_plus_mean=0.15,
            us_mean=0.35, uk_mean=0.10,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.028, base_rate_std=0.009,
            comment_to_like_ratio=0.040, comment_to_like_std=0.012,
        ),
        content=ContentProfile(
            topics=[
                "recipe videos", "restaurant reviews", "meal prep",
                "baking", "street food", "healthy cooking", "comfort food",
                "food photography", "kitchen gadgets", "cultural cuisine",
                "budget meals", "gourmet at home", "food challenges",
            ],
            styles=[
                "aesthetic overhead shots", "quick recipe format",
                "storytelling through food", "comfort and nostalgia",
                "educational culinary", "entertaining food challenges",
                "farm-to-table narrative",
            ],
            bio_templates=[
                "Home cook sharing {topic} | {style} | {platform}",
                "Chef | {topic} recipes | New content {freq}",
                "{topic} + {topic2} | Feeding {followers}K foodies",
                "Food photographer & recipe developer | {topic}",
                "Making {topic} accessible | Cookbook author | {platform}",
            ],
            sponsored_ratio_mean=0.14, sponsored_ratio_std=0.05,
            posting_freq_mean=4.0, posting_freq_std=1.2,
        ),
        brand_safety_mean=0.90, brand_safety_std=0.05,
        growth_rate_mean=0.022, growth_rate_std=0.010,
    ),

    # ── TECH ──────────────────────────────────────────────────────────
    # Source: Statista 2024 — tech audience is 72% male, skews 25-44
    Niche.TECH: NicheArchetype(
        niche=Niche.TECH,
        primary_platforms=[Platform.YOUTUBE, Platform.TIKTOK, Platform.INSTAGRAM],
        platform_weights=[0.50, 0.30, 0.20],
        audience=AudienceProfile(
            male_mean=0.72, male_std=0.08,
            age_18_24_mean=0.25, age_18_24_std=0.06,
            age_25_34_mean=0.35, age_25_34_std=0.07,
            age_35_44_mean=0.25,
            age_45_plus_mean=0.15,
            us_mean=0.40, uk_mean=0.12,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.025, base_rate_std=0.008,
            comment_to_like_ratio=0.050, comment_to_like_std=0.015,
            # tech has higher comment ratios — people ask questions
        ),
        content=ContentProfile(
            topics=[
                "phone reviews", "laptop comparisons", "smart home",
                "AI tools", "coding tutorials", "gadget unboxings",
                "PC builds", "productivity setups", "app reviews",
                "tech news", "camera gear", "electric vehicles",
            ],
            styles=[
                "detailed reviews", "comparison format", "minimalist aesthetic",
                "enthusiast deep-dives", "quick tips", "cinematic production",
                "budget vs premium",
            ],
            bio_templates=[
                "Tech reviewer | {topic} focus | {platform}",
                "{topic} + {topic2} | Honest reviews | {followers}K techies",
                "Software engineer by day, {topic} creator by night",
                "Making {topic} simple | New video every {freq}",
                "Your {topic} source | Unbiased reviews | {platform}",
            ],
            sponsored_ratio_mean=0.20, sponsored_ratio_std=0.06,
            posting_freq_mean=3.5, posting_freq_std=1.0,
        ),
        brand_safety_mean=0.87, brand_safety_std=0.06,
        growth_rate_mean=0.025, growth_rate_std=0.012,
    ),

    # ── LIFESTYLE ─────────────────────────────────────────────────────
    # Source: HypeAuditor 2024 — lifestyle is broadest niche, 60% female
    Niche.LIFESTYLE: NicheArchetype(
        niche=Niche.LIFESTYLE,
        primary_platforms=[Platform.INSTAGRAM, Platform.TIKTOK, Platform.YOUTUBE],
        platform_weights=[0.45, 0.35, 0.20],
        audience=AudienceProfile(
            male_mean=0.40, male_std=0.10,
            age_18_24_mean=0.30, age_18_24_std=0.07,
            age_25_34_mean=0.35, age_25_34_std=0.07,
            age_35_44_mean=0.22,
            age_45_plus_mean=0.13,
            us_mean=0.35, uk_mean=0.12,
        ),
        engagement=EngagementProfile(
            base_rate_mean=0.028, base_rate_std=0.009,
            comment_to_like_ratio=0.035, comment_to_like_std=0.012,
        ),
        content=ContentProfile(
            topics=[
                "daily vlogs", "fashion", "travel", "home decor",
                "minimalism", "self-improvement", "relationships",
                "morning routines", "apartment tours", "thrifting",
                "sustainability", "journaling", "college life",
            ],
            styles=[
                "aesthetic and curated", "raw and unfiltered", "aspirational",
                "relatable everyday", "minimalist", "storytelling-driven",
                "cozy and warm",
            ],
            bio_templates=[
                "Living my best life | {topic} + {topic2} | {platform}",
                "{style} content | {topic} enthusiast | {followers}K fam",
                "Documenting the journey | {topic} | New posts {freq}",
                "{topic} creator | Coffee addict | {platform}",
                "Curating a life I love | {topic} + {topic2}",
            ],
            sponsored_ratio_mean=0.16, sponsored_ratio_std=0.06,
            posting_freq_mean=4.5, posting_freq_std=1.3,
        ),
        brand_safety_mean=0.85, brand_safety_std=0.08,
        growth_rate_mean=0.024, growth_rate_std=0.011,
    ),
}
