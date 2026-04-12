"""Domain-fluent match explanations powered by Gemini.

THIS IS THE STAR OF THE DEMO. The explanation should sound like a
senior marketing strategist wrote it — not like a model dumped feature weights.

Each explanation references:
- WHY the content style fits the campaign
- Audience alignment specifics (demographics, not just "good match")
- Performance context with niche benchmarks
- Risk factors with nuance
- Platform relevance
"""

import os
from typing import Optional

from src.data.archetypes import ARCHETYPES
from src.data.schemas import MatchResult


def _build_prompt(match: MatchResult) -> str:
    """Build the Gemini prompt for generating a match explanation."""
    inf = match.influencer
    brief = match.brief
    archetype = ARCHETYPES.get(brief.target_niche)
    niche_median_er = archetype.engagement.base_rate_mean if archetype else 0.03

    return f"""You are a senior influencer marketing strategist writing an internal match assessment
for a brand partnership recommendation. Write in a professional but conversational tone —
like you'd present in a client meeting, not in a research paper.

BRAND BRIEF:
- Brand: {brief.brand_name}
- Campaign: {brief.campaign_name}
- Goal: {brief.goal.value}
- Description: {brief.campaign_description}
- Target audience: {brief.target_audience_male_ratio:.0%} male, age {brief.target_audience_age_min}-{brief.target_audience_age_max}
- Preferred platforms: {', '.join(p.value for p in brief.preferred_platforms)}
- Tone: {brief.tone}

CREATOR PROFILE:
- Handle: @{inf.handle} ({inf.name})
- Niche: {inf.niche.value}{f' + {inf.secondary_niche.value}' if inf.secondary_niche else ''}
- Platform: {inf.platform.value}
- Followers: {inf.followers:,}
- Engagement rate: {inf.engagement_rate:.1%} (niche median: {niche_median_er:.1%})
- Comment-to-like ratio: {inf.comment_to_like_ratio:.1%}
- Content style: {inf.content_style}
- Content topics: {', '.join(inf.content_topics)}
- Sponsored content ratio: {inf.sponsored_content_ratio:.0%}
- Monthly growth: {inf.growth_rate_monthly:.1%}
- Brand safety score: {inf.brand_safety_score:.0%}
- Audience: {inf.audience.male:.0%} male, {inf.audience.age_18_24:.0%} age 18-24, {inf.audience.age_25_34:.0%} age 25-34
- Audience geo: {inf.audience.us:.0%} US, {inf.audience.uk:.0%} UK

MATCH SCORES (0-1 scale):
- Content similarity: {match.content_similarity:.2f}
- Audience overlap: {match.audience_overlap:.2f}
- Engagement score: {match.engagement_score:.2f}
- Comment quality: {match.comment_quality:.2f}
- Brand safety: {match.brand_safety:.2f}
- Category match: {match.category_match:.2f}
- Reach efficiency: {match.reach_efficiency:.2f}
- Audience freshness: {match.audience_freshness:.2f}

INSTRUCTIONS:
Write a 3-4 sentence match assessment. Structure it as:
1. Lead with WHY this creator's content style and topics align with the campaign (be specific — reference actual topics)
2. One sentence on audience fit — cite actual demographic numbers, not vague "good match"
3. One sentence on performance context — compare their engagement rate to the niche median, note if it's above/below and by how much
4. End with ONE risk factor or consideration (sponsored saturation, brand safety, audience freshness, platform mismatch — pick the most relevant)

DO NOT:
- Use bullet points or headers
- Say "this creator" — use their handle or name
- Use phrases like "strong alignment" or "good fit" without specifics
- Reference the numerical scores (0.87, etc.) — translate them into marketing language
- Start with "Based on our analysis" or similar preamble

Write the assessment now:"""


def _call_gemini(prompt: str, api_key: str) -> str:
    """Call Gemini API for explanation generation."""
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


def generate_explanation(
    match: MatchResult,
    api_key: Optional[str] = None,
) -> str:
    """Generate a domain-fluent explanation for a match.

    Args:
        match: The MatchResult to explain.
        api_key: Gemini API key. Falls back to GEMINI_API_KEY env var.

    Returns:
        Marketing-native explanation string.
    """
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return _fallback_explanation(match)

    prompt = _build_prompt(match)
    try:
        return _call_gemini(prompt, key)
    except Exception as e:
        print(f"Gemini API error: {e}. Using fallback explanation.")
        return _fallback_explanation(match)


def _fallback_explanation(match: MatchResult) -> str:
    """Template-based fallback when Gemini is unavailable.

    Not as good as Gemini, but still domain-fluent — uses the same
    structure and references actual data points.
    """
    inf = match.influencer
    brief = match.brief
    archetype = ARCHETYPES.get(brief.target_niche)
    niche_median_er = archetype.engagement.base_rate_mean if archetype else 0.03

    # Content alignment
    topic_overlap = [t for t in inf.content_topics[:3]]
    topics_str = ", ".join(topic_overlap)
    content_line = (
        f"@{inf.handle}'s {inf.content_style} approach to {topics_str} "
        f"aligns with {brief.brand_name}'s {brief.tone.split(',')[0].strip()} campaign tone."
    )

    # Audience fit
    audience_line = (
        f"Their audience skews {inf.audience.male:.0%} male with "
        f"{inf.audience.age_18_24:.0%} in the 18-24 bracket and "
        f"{inf.audience.age_25_34:.0%} in 25-34, "
        f"{'closely matching' if match.audience_overlap > 0.6 else 'partially overlapping with'} "
        f"the campaign's target of {brief.target_audience_male_ratio:.0%} male, "
        f"age {brief.target_audience_age_min}-{brief.target_audience_age_max}."
    )

    # Performance context
    er_vs_median = inf.engagement_rate / niche_median_er if niche_median_er > 0 else 1.0
    if er_vs_median > 1.15:
        perf_qualifier = f"{(er_vs_median - 1) * 100:.0f}% above"
    elif er_vs_median < 0.85:
        perf_qualifier = f"{(1 - er_vs_median) * 100:.0f}% below"
    else:
        perf_qualifier = "in line with"
    perf_line = (
        f"Their {inf.engagement_rate:.1%} engagement rate is {perf_qualifier} "
        f"the {inf.niche.value} niche median of {niche_median_er:.1%}."
    )

    # Risk factor — pick the most relevant
    if inf.sponsored_content_ratio > 0.20:
        risk_line = (
            f"Consideration: {inf.sponsored_content_ratio:.0%} sponsored content ratio "
            f"is elevated — audience may show ad fatigue, which could reduce authentic engagement."
        )
    elif inf.brand_safety_score < 0.70:
        risk_line = (
            f"Consideration: Brand safety score of {inf.brand_safety_score:.0%} is below "
            f"the typical threshold — a manual content review is recommended before outreach."
        )
    elif inf.growth_rate_monthly < 0.01:
        risk_line = (
            f"Consideration: Monthly growth of {inf.growth_rate_monthly:.1%} suggests "
            f"a plateauing audience — reach may not expand significantly during the campaign window."
        )
    elif inf.platform not in brief.preferred_platforms:
        risk_line = (
            f"Consideration: @{inf.handle}'s primary platform is {inf.platform.value}, "
            f"which isn't in the brief's preferred platforms — cross-platform content may be needed."
        )
    else:
        risk_line = (
            f"Note: With {inf.followers:,} followers at {inf.tier.value}-tier, "
            f"cost-per-engagement should be benchmarked against similar creators in {inf.niche.value}."
        )

    return f"{content_line} {audience_line} {perf_line} {risk_line}"


def generate_explanations_batch(
    matches: list[MatchResult],
    api_key: Optional[str] = None,
) -> list[MatchResult]:
    """Generate explanations for a batch of matches.

    Modifies matches in place and returns them.
    """
    for match in matches:
        match.explanation = generate_explanation(match, api_key)
    return matches
