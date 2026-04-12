"""Core data models for the Influencer Intelligence Engine.

Uses dataclasses with __slots__ for clean, typed domain objects.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Platform(Enum):
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    YOUTUBE = "youtube"
    TWITCH = "twitch"


class Niche(Enum):
    GAMING = "gaming"
    BEAUTY = "beauty"
    FITNESS = "fitness"
    FOOD = "food"
    TECH = "tech"
    LIFESTYLE = "lifestyle"


class CampaignGoal(Enum):
    AWARENESS = "awareness"
    ENGAGEMENT = "engagement"
    CONVERSION = "conversion"


class InfluencerTier(Enum):
    NANO = "nano"          # 1K-10K
    MICRO = "micro"        # 10K-100K
    MID = "mid"            # 100K-500K
    MACRO = "macro"        # 500K-1M
    MEGA = "mega"          # 1M+


def tier_from_followers(followers: int) -> InfluencerTier:
    if followers < 10_000:
        return InfluencerTier.NANO
    elif followers < 100_000:
        return InfluencerTier.MICRO
    elif followers < 500_000:
        return InfluencerTier.MID
    elif followers < 1_000_000:
        return InfluencerTier.MACRO
    else:
        return InfluencerTier.MEGA


@dataclass
class AudienceDemographics:
    """Audience breakdown for an influencer."""
    age_18_24: float  # proportion (0-1)
    age_25_34: float
    age_35_44: float
    age_45_plus: float
    male: float       # proportion (0-1), female = 1 - male
    us: float         # geographic: US proportion
    uk: float
    other_geo: float  # remaining = 1 - us - uk


@dataclass
class Influencer:
    """A synthetic influencer profile."""
    id: str
    handle: str
    name: str
    bio: str
    niche: Niche
    secondary_niche: Optional[Niche]  # ~10% of creators are multi-niche
    platform: Platform
    followers: int
    engagement_rate: float           # as decimal (0.042 = 4.2%)
    avg_likes: int
    avg_comments: int
    avg_shares: int
    comment_to_like_ratio: float
    sponsored_content_ratio: float   # proportion of posts that are sponsored
    posting_frequency: float         # posts per week
    growth_rate_monthly: float       # month-over-month follower growth
    brand_safety_score: float        # 0-1 (1 = safest)
    audience: AudienceDemographics
    content_topics: list[str]        # 3-5 content themes
    content_style: str               # e.g. "humor-driven", "educational", "cinematic"
    tier: InfluencerTier = field(init=False)

    def __post_init__(self):
        self.tier = tier_from_followers(self.followers)

    @property
    def composite_text(self) -> str:
        """Structured text for embedding — mirrors brand brief format."""
        topics = ", ".join(self.content_topics)
        secondary = f" and {self.secondary_niche.value}" if self.secondary_niche else ""
        return (
            f"Creator in {self.niche.value}{secondary}. "
            f"Content style: {self.content_style}. "
            f"Topics: {topics}. "
            f"Platform: {self.platform.value}. "
            f"Audience: {self.audience.male:.0%} male, "
            f"{self.audience.age_18_24:.0%} age 18-24, "
            f"{self.audience.age_25_34:.0%} age 25-34. "
            f"Bio: {self.bio}"
        )


@dataclass
class BrandBrief:
    """A campaign brief from a brand."""
    id: str
    brand_name: str
    brand_description: str
    campaign_name: str
    campaign_description: str
    goal: CampaignGoal
    target_niche: Niche
    secondary_niches: list[Niche]
    target_audience_age_min: int
    target_audience_age_max: int
    target_audience_male_ratio: float  # 0-1
    preferred_platforms: list[Platform]
    tone: str                          # e.g. "authentic, edgy, humor-driven"
    budget_per_creator: Optional[float]
    min_followers: int
    max_followers: Optional[int]
    keywords: list[str]                # brand-specific keywords for matching

    @property
    def composite_text(self) -> str:
        """Structured text for embedding — mirrors influencer profile format."""
        niches = self.target_niche.value
        if self.secondary_niches:
            niches += ", " + ", ".join(n.value for n in self.secondary_niches)
        platforms = ", ".join(p.value for p in self.preferred_platforms)
        keywords = ", ".join(self.keywords)
        return (
            f"Brand campaign in {niches}. "
            f"Tone: {self.tone}. "
            f"Topics: {keywords}. "
            f"Platform: {platforms}. "
            f"Audience: {self.target_audience_male_ratio:.0%} male, "
            f"age {self.target_audience_age_min}-{self.target_audience_age_max}. "
            f"Campaign: {self.campaign_description}"
        )


@dataclass
class MatchResult:
    """A scored match between a brand brief and an influencer."""
    influencer: Influencer
    brief: BrandBrief

    # Stage 1: embedding similarity
    content_similarity: float

    # Stage 2: engineered features
    audience_overlap: float
    engagement_score: float       # normalized within niche
    comment_quality: float
    brand_safety: float
    category_match: float
    reach_efficiency: float
    audience_freshness: float

    # Final score from re-ranker
    final_score: float

    # Explanation (generated by Gemini)
    explanation: Optional[str] = None

    @property
    def feature_vector(self) -> list[float]:
        """The 8 features used by the re-ranker."""
        return [
            self.content_similarity,
            self.audience_overlap,
            self.engagement_score,
            self.comment_quality,
            self.brand_safety,
            self.category_match,
            self.reach_efficiency,
            self.audience_freshness,
        ]
