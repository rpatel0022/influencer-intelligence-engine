"""Pre-built brand briefs for demo purposes.

These are designed to sound like real client requests — the kind of brief
a marketing manager at Xbox or Riot would actually write. Julian sees
these first in the demo, so they need to feel authentic.
"""

from src.data.schemas import BrandBrief, CampaignGoal, Niche, Platform


SAMPLE_BRIEFS: list[BrandBrief] = [

    # ── GAMING BRIEFS ─────────────────────────────────────────────────

    BrandBrief(
        id="brief-xbox-rpg",
        brand_name="Xbox",
        brand_description="Microsoft's gaming division, home to Xbox Series X|S consoles and Xbox Game Pass subscription service.",
        campaign_name="Starfield: Shattered Space Launch",
        campaign_description=(
            "Drive awareness and pre-orders for the Starfield: Shattered Space DLC expansion. "
            "We want creators who live and breathe RPGs — not just variety gamers who'll play it once. "
            "The content should feel like genuine excitement from someone whose audience trusts their RPG takes. "
            "Ideal creators have a history with Bethesda-style open world games."
        ),
        goal=CampaignGoal.AWARENESS,
        target_niche=Niche.GAMING,
        secondary_niches=[],
        target_audience_age_min=18,
        target_audience_age_max=34,
        target_audience_male_ratio=0.72,
        preferred_platforms=[Platform.YOUTUBE, Platform.TWITCH],
        tone="authentic, knowledgeable, enthusiastic but not hype-bro",
        budget_per_creator=15_000.0,
        min_followers=50_000,
        max_followers=2_000_000,
        keywords=["RPG", "open world", "Bethesda", "space exploration", "character builds", "lore deep-dives"],
    ),

    BrandBrief(
        id="brief-riot-valorant",
        brand_name="Riot Games",
        brand_description="Developer of League of Legends, Valorant, and other competitive multiplayer titles.",
        campaign_name="Valorant Champions Tour Watch Party",
        campaign_description=(
            "Amplify viewership for VCT Americas finals. We need creators who can break down plays, "
            "build hype around team storylines, and drive their communities to tune in live. "
            "Priority: creators with existing esports commentary credibility — not just FPS streamers. "
            "Content should educate casual fans on why this tournament matters."
        ),
        goal=CampaignGoal.ENGAGEMENT,
        target_niche=Niche.GAMING,
        secondary_niches=[],
        target_audience_age_min=16,
        target_audience_age_max=28,
        target_audience_male_ratio=0.75,
        preferred_platforms=[Platform.TWITCH, Platform.YOUTUBE, Platform.TIKTOK],
        tone="competitive, hype, community-driven, analytical",
        budget_per_creator=8_000.0,
        min_followers=25_000,
        max_followers=1_500_000,
        keywords=["FPS competitive", "esports", "Valorant", "tournament", "team plays", "pro analysis"],
    ),

    # ── BEAUTY BRIEF ──────────────────────────────────────────────────

    BrandBrief(
        id="brief-sephora-clean",
        brand_name="Sephora",
        brand_description="Leading prestige beauty retailer with 2,700+ stores worldwide, known for curating emerging and established beauty brands.",
        campaign_name="Clean Beauty Edit — Spring Drop",
        campaign_description=(
            "Launch Sephora's curated Clean Beauty collection for spring. "
            "Looking for creators who genuinely advocate for clean/sustainable beauty — not someone who'll "
            "shill anything for a check. Their audience should care about ingredients, not just aesthetics. "
            "Bonus: creators who can speak to the science behind clean formulations, not just 'it's natural so it's better.'"
        ),
        goal=CampaignGoal.CONVERSION,
        target_niche=Niche.BEAUTY,
        secondary_niches=[Niche.LIFESTYLE],
        target_audience_age_min=22,
        target_audience_age_max=38,
        target_audience_male_ratio=0.12,
        preferred_platforms=[Platform.INSTAGRAM, Platform.TIKTOK],
        tone="educational, ingredient-savvy, aspirational but accessible",
        budget_per_creator=5_000.0,
        min_followers=20_000,
        max_followers=800_000,
        keywords=["clean beauty", "skincare routines", "ingredient analysis", "sustainable beauty", "product reviews"],
    ),

    # ── FITNESS BRIEF ─────────────────────────────────────────────────

    BrandBrief(
        id="brief-nike-running",
        brand_name="Nike",
        brand_description="Global athletic brand. Running division focused on performance footwear and the Nike Run Club ecosystem.",
        campaign_name="Pegasus 42 Launch — Every Run Counts",
        campaign_description=(
            "Drive trial and consideration for the new Pegasus 42 among recreational runners. "
            "NOT looking for ultramarathon elites — we want relatable runners whose audience is "
            "'I run 3x a week and want a good shoe.' Content should show the shoe in real training, "
            "not posed studio shots. Authenticity over production value."
        ),
        goal=CampaignGoal.CONVERSION,
        target_niche=Niche.FITNESS,
        secondary_niches=[Niche.LIFESTYLE],
        target_audience_age_min=25,
        target_audience_age_max=40,
        target_audience_male_ratio=0.48,
        preferred_platforms=[Platform.INSTAGRAM, Platform.TIKTOK, Platform.YOUTUBE],
        tone="relatable, motivational but not preachy, real runner energy",
        budget_per_creator=6_000.0,
        min_followers=15_000,
        max_followers=500_000,
        keywords=["running", "marathon training", "daily runs", "running shoes", "race recap", "running community"],
    ),

    # ── FOOD BRIEF ────────────────────────────────────────────────────

    BrandBrief(
        id="brief-hellofresh-weeknight",
        brand_name="HelloFresh",
        brand_description="Meal kit delivery service making home cooking accessible with pre-portioned ingredients and step-by-step recipes.",
        campaign_name="Weeknight Wins — Back to School",
        campaign_description=(
            "Drive subscriptions among busy parents during back-to-school season. "
            "We need creators whose content is 'real kitchen, real family' — not food stylists "
            "with perfect overhead shots. The message: HelloFresh turns a chaotic Tuesday dinner "
            "into something your family actually enjoys. Show the mess, show the kids, show the win."
        ),
        goal=CampaignGoal.CONVERSION,
        target_niche=Niche.FOOD,
        secondary_niches=[Niche.LIFESTYLE],
        target_audience_age_min=28,
        target_audience_age_max=45,
        target_audience_male_ratio=0.35,
        preferred_platforms=[Platform.INSTAGRAM, Platform.TIKTOK],
        tone="warm, chaotic-relatable, family-first, humor welcome",
        budget_per_creator=4_000.0,
        min_followers=10_000,
        max_followers=400_000,
        keywords=["meal prep", "family dinners", "weeknight cooking", "easy recipes", "budget meals", "cooking with kids"],
    ),

    # ── TECH BRIEF ────────────────────────────────────────────────────

    BrandBrief(
        id="brief-samsung-fold",
        brand_name="Samsung",
        brand_description="Global technology leader. Mobile division focused on Galaxy smartphone and foldable device ecosystem.",
        campaign_name="Galaxy Z Fold 6 — Unfold Your Workflow",
        campaign_description=(
            "Position the Z Fold 6 as the ultimate productivity device for creative professionals and power users. "
            "We need tech creators who can showcase real multitasking workflows — not just spec comparisons. "
            "The content should answer: 'How does a foldable actually change how you work day to day?' "
            "Priority: creators whose audience is considering premium devices ($1,500+ price point)."
        ),
        goal=CampaignGoal.AWARENESS,
        target_niche=Niche.TECH,
        secondary_niches=[],
        target_audience_age_min=25,
        target_audience_age_max=44,
        target_audience_male_ratio=0.68,
        preferred_platforms=[Platform.YOUTUBE, Platform.TIKTOK],
        tone="informed, practical, premium but not elitist",
        budget_per_creator=12_000.0,
        min_followers=75_000,
        max_followers=3_000_000,
        keywords=["phone reviews", "productivity setups", "tech workflows", "foldable phones", "app reviews", "gadget unboxings"],
    ),

    # ── LIFESTYLE BRIEF ───────────────────────────────────────────────

    BrandBrief(
        id="brief-airbnb-summer",
        brand_name="Airbnb",
        brand_description="Online marketplace for short-term rentals and travel experiences, connecting travelers with unique stays worldwide.",
        campaign_name="Summer Stays — Live Like a Local",
        campaign_description=(
            "Inspire summer travel bookings by showcasing unique Airbnb stays in unexpected destinations. "
            "We want creators who make you feel the place — not just 'look at this pretty house.' "
            "Show the neighborhood, the local coffee spot, the sunset from the balcony. "
            "The pitch: an Airbnb isn't a hotel alternative, it's how you actually experience a place."
        ),
        goal=CampaignGoal.AWARENESS,
        target_niche=Niche.LIFESTYLE,
        secondary_niches=[Niche.FOOD],
        target_audience_age_min=22,
        target_audience_age_max=38,
        target_audience_male_ratio=0.42,
        preferred_platforms=[Platform.INSTAGRAM, Platform.TIKTOK, Platform.YOUTUBE],
        tone="wanderlust, authentic, storytelling-driven, warm",
        budget_per_creator=7_500.0,
        min_followers=30_000,
        max_followers=1_000_000,
        keywords=["travel", "apartment tours", "daily vlogs", "hidden gems", "local experiences", "weekend getaways"],
    ),

    # ── CROSS-NICHE BRIEF ─────────────────────────────────────────────

    BrandBrief(
        id="brief-mattel-hotwheels",
        brand_name="Mattel — Hot Wheels",
        brand_description="Iconic die-cast toy car brand targeting collectors and the next generation of car enthusiasts.",
        campaign_name="Hot Wheels Legends Tour — Nostalgia Meets Next Gen",
        campaign_description=(
            "Promote the Hot Wheels Legends Tour by reaching millennial dads who grew up with Hot Wheels "
            "and now share the hobby with their kids. We need creators who bridge nostalgia and modern collecting — "
            "toy collectors, car enthusiasts, or family-oriented lifestyle creators. "
            "The content should spark that 'I remember these!' moment and drive event attendance."
        ),
        goal=CampaignGoal.ENGAGEMENT,
        target_niche=Niche.LIFESTYLE,
        secondary_niches=[Niche.GAMING, Niche.TECH],
        target_audience_age_min=28,
        target_audience_age_max=42,
        target_audience_male_ratio=0.70,
        preferred_platforms=[Platform.YOUTUBE, Platform.INSTAGRAM, Platform.TIKTOK],
        tone="nostalgic, fun, dad-energy, collector passion",
        budget_per_creator=5_000.0,
        min_followers=15_000,
        max_followers=500_000,
        keywords=["toys", "collecting", "nostalgia", "dad life", "car culture", "family activities", "unboxing"],
    ),

    # ── EA SPORTS BRIEF ───────────────────────────────────────────────

    BrandBrief(
        id="brief-ea-fc",
        brand_name="EA Sports",
        brand_description="Leading sports video game publisher, home to EA Sports FC (formerly FIFA), Madden, and NHL franchises.",
        campaign_name="EA Sports FC 26 — Community Kickoff",
        campaign_description=(
            "Build pre-launch community excitement for EA Sports FC 26. Target the hardcore Ultimate Team community — "
            "creators who grind FUT, debate team of the year, and have opinions on gameplay mechanics. "
            "NOT looking for casual sports channels. We want the creators whose comment sections are full of "
            "'what's your squad?' and 'try this formation.' Content should seed debate and speculation."
        ),
        goal=CampaignGoal.ENGAGEMENT,
        target_niche=Niche.GAMING,
        secondary_niches=[],
        target_audience_age_min=16,
        target_audience_age_max=30,
        target_audience_male_ratio=0.82,
        preferred_platforms=[Platform.YOUTUBE, Platform.TIKTOK, Platform.TWITCH],
        tone="passionate, community-insider, debate-sparking, authentic gamer",
        budget_per_creator=6_000.0,
        min_followers=20_000,
        max_followers=1_000_000,
        keywords=["sports games", "FPS competitive", "strategy guides", "game reviews", "esports commentary", "gaming humor"],
    ),

    # ── DISNEY+ BRIEF ─────────────────────────────────────────────────

    BrandBrief(
        id="brief-disney-series",
        brand_name="Disney+",
        brand_description="Disney's streaming platform featuring original series, Marvel, Star Wars, Pixar, and National Geographic content.",
        campaign_name="Percy Jackson Season 2 — Fan Creators Unite",
        campaign_description=(
            "Drive tune-in for Percy Jackson Season 2 by activating the BookTok/BookTube community "
            "and family entertainment creators. We want creators who LOVE the source material and can speak "
            "to book-to-screen adaptation authentically. Secondary: family lifestyle creators whose audiences "
            "include parents looking for quality co-viewing content with their 8-14 year olds."
        ),
        goal=CampaignGoal.AWARENESS,
        target_niche=Niche.LIFESTYLE,
        secondary_niches=[Niche.GAMING],
        target_audience_age_min=18,
        target_audience_age_max=40,
        target_audience_male_ratio=0.40,
        preferred_platforms=[Platform.TIKTOK, Platform.YOUTUBE, Platform.INSTAGRAM],
        tone="fan-first, enthusiastic, family-friendly, lore-loving",
        budget_per_creator=8_000.0,
        min_followers=25_000,
        max_followers=1_500_000,
        keywords=["daily vlogs", "fashion", "self-improvement", "morning routines", "college life", "home decor"],
    ),
]


def get_brief_by_id(brief_id: str) -> BrandBrief | None:
    """Look up a brief by its ID."""
    for brief in SAMPLE_BRIEFS:
        if brief.id == brief_id:
            return brief
    return None


def get_all_briefs() -> list[BrandBrief]:
    return SAMPLE_BRIEFS
