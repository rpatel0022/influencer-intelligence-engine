"""Streamlit app — Influencer Intelligence Engine.

Three tabs:
1. Brand Brief Input — enter or select a campaign brief
2. Ranked Matches — results with inline explanations
3. Model Transparency — data quality, evaluation, limitations
"""

import uuid
import hashlib
import sys
from pathlib import Path

import streamlit as st

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.schemas import BrandBrief, CampaignGoal, Niche, Platform
from src.data.store import get_connection, init_db, load_all
from src.data.briefs import get_all_briefs, get_brief_by_id
from src.matching.pipeline import MatchingPipeline
from src.matching.reranker import Reranker
from src.explainability.explainer import generate_explanations_batch

st.set_page_config(
    page_title="Influencer Intelligence Engine",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Color palette ─────────────────────────────────────────────────────
NICHE_COLORS = {
    "gaming": "#e63946", "beauty": "#e91e9c", "fitness": "#2a9d8f",
    "food": "#e9c46a", "tech": "#264653", "lifestyle": "#f4a261",
}
PLATFORM_COLORS = {
    "youtube": "#FF0000", "twitch": "#9146FF",
    "tiktok": "#00F2EA", "instagram": "#E1306C",
}
TIER_COLORS = {
    "nano": "#2a9d8f", "micro": "#4361ee", "mid": "#e9c46a",
    "macro": "#f4a261", "mega": "#e63946",
}


# ── Custom CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }

    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0;
        line-height: 1.2;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #666;
        margin-bottom: 1.5rem;
    }

    /* Creator cards */
    .match-rank {
        font-size: 1.8rem;
        font-weight: 800;
        color: #4361ee;
        line-height: 1;
    }
    .creator-handle {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1a1a2e;
    }
    .creator-meta {
        font-size: 0.85rem;
        color: #555;
    }

    /* Avatar circle */
    .avatar {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1rem;
        color: white;
        margin-right: 8px;
        vertical-align: middle;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        margin-right: 4px;
    }
    .badge-niche { background: #eef0ff; color: #4361ee; }
    .badge-platform { background: #f0f0f0; color: #333; }
    .badge-tier-nano { background: #e6f7f5; color: #2a9d8f; }
    .badge-tier-micro { background: #eef0ff; color: #4361ee; }
    .badge-tier-mid { background: #fdf6e3; color: #b8860b; }
    .badge-tier-macro { background: #fef0e6; color: #d4730a; }
    .badge-tier-mega { background: #fde8ea; color: #e63946; }

    /* Explanation */
    .explanation-box {
        background: linear-gradient(135deg, #f8f9ff 0%, #f0f2ff 100%);
        border: 1px solid #dde1f5;
        border-radius: 10px;
        padding: 1.2rem 1.4rem;
        margin-top: 0.5rem;
        font-size: 0.92rem;
        line-height: 1.7;
        color: #2d2d3f;
    }

    /* Feature bars with values */
    .feature-row {
        display: flex;
        align-items: center;
        margin-bottom: 6px;
    }
    .feature-label {
        width: 130px;
        font-size: 0.78rem;
        color: #666;
        flex-shrink: 0;
    }
    .feature-bar-bg {
        flex: 1;
        height: 8px;
        background: #e8e8e8;
        border-radius: 4px;
        overflow: hidden;
        margin: 0 8px;
    }
    .feature-bar-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.3s;
    }
    .feature-value {
        width: 38px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #333;
        text-align: right;
    }

    /* Architecture */
    .arch-stage {
        background: #f8f9fa;
        border: 1px solid #e0e0e0;
        border-left: 4px solid #4361ee;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.5rem;
    }
    .arch-stage-num {
        font-size: 0.7rem;
        font-weight: 700;
        color: #4361ee;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    .arch-stage-title {
        font-size: 1rem;
        font-weight: 600;
        color: #1a1a2e;
        margin: 2px 0;
    }
    .arch-stage-desc {
        font-size: 0.85rem;
        color: #555;
    }
    .arch-arrow {
        text-align: center;
        color: #bbb;
        font-size: 1.2rem;
        margin: 2px 0;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 1.5rem; }
    .stTabs [data-baseweb="tab"] { font-size: 0.95rem; }

    /* Metrics */
    [data-testid="stMetricValue"] { font-size: 1.3rem; }
</style>
""", unsafe_allow_html=True)


# ── Data Loading (cached) ────────────────────────────────────────────

@st.cache_resource
def load_pipeline():
    conn = get_connection()
    init_db(conn)
    influencers = load_all(conn)
    conn.close()

    if not influencers:
        return None, []

    reranker = Reranker()
    try:
        reranker.load()
    except FileNotFoundError:
        reranker = None

    pipeline = MatchingPipeline(influencers, reranker)
    return pipeline, influencers


# ── Helpers ───────────────────────────────────────────────────────────

def _fmt_followers(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def _avatar_color(name: str) -> str:
    """Deterministic color from name."""
    colors = ["#4361ee", "#e63946", "#2a9d8f", "#e91e9c", "#264653",
              "#f4a261", "#7209b7", "#3a86a7", "#e76f51", "#06d6a0"]
    idx = int(hashlib.md5(name.encode()).hexdigest(), 16) % len(colors)
    return colors[idx]


def _initials(name: str) -> str:
    parts = name.split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return name[:2].upper()


def _feature_bar_color(value: float) -> str:
    if value >= 0.7:
        return "#4361ee"
    elif value >= 0.4:
        return "#e9c46a"
    return "#e63946"


# ── Main ──────────────────────────────────────────────────────────────

def main():
    pipeline, influencers = load_pipeline()

    if not influencers:
        st.error("No data found. Run `python train.py` first to generate data and train the model.")
        st.stop()

    # Sidebar
    with st.sidebar:
        st.markdown("## 🎯 Influencer Intelligence")
        st.caption("AI-powered brand-creator matching")
        st.divider()

        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Creators", len(influencers))
        with col_b:
            st.metric("Briefs", len(get_all_briefs()))

        st.divider()
        st.markdown("##### Pipeline")
        st.markdown("""
        1. **Retrieve** — Semantic search
        2. **Score** — 8 match dimensions
        3. **Re-rank** — XGBRanker
        4. **Explain** — AI analysis
        """)

        if pipeline.reranker is None:
            st.warning("Re-ranker not loaded. Embedding-only mode.")

        st.divider()
        st.caption("Built by Rushi Patel")

    # Tabs
    tab_brief, tab_matches, tab_transparency = st.tabs([
        "📋 Campaign Brief",
        "🎯 Matched Creators",
        "📊 Transparency",
    ])

    with tab_brief:
        render_brief_tab(pipeline)
    with tab_matches:
        render_matches_tab()
    with tab_transparency:
        render_transparency_tab(pipeline, influencers)


# ── Tab 1: Brief Input ───────────────────────────────────────────────

def render_brief_tab(pipeline):
    st.markdown('<p class="main-header">Campaign Brief</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Select a sample brief or build your own</p>', unsafe_allow_html=True)

    briefs = get_all_briefs()
    brief_options = {f"{b.brand_name} — {b.campaign_name}": b.id for b in briefs}

    selected = st.selectbox(
        "Load a sample brief",
        options=["— Custom Brief —"] + list(brief_options.keys()),
        key="brief_selector",
    )

    if selected != "— Custom Brief —":
        brief = get_brief_by_id(brief_options[selected])
        if brief:
            st.session_state["form_brief"] = brief

    brief = st.session_state.get("form_brief")

    with st.form("brief_form"):
        col_l, col_r = st.columns(2)
        with col_l:
            brand_name = st.text_input("Brand Name", value=brief.brand_name if brief else "")
            campaign_name = st.text_input("Campaign Name", value=brief.campaign_name if brief else "")
        with col_r:
            tone = st.text_input("Tone", value=brief.tone if brief else "",
                                 placeholder='e.g. "authentic, knowledgeable"')
            keywords = st.text_input("Keywords (comma-separated)",
                                     value=", ".join(brief.keywords) if brief else "")

        campaign_desc = st.text_area(
            "Campaign Description",
            value=brief.campaign_description if brief else "",
            height=90,
            placeholder="Describe what you're looking for — content style, audience, what success looks like.",
        )

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            goal = st.selectbox("Goal",
                                options=[g.value for g in CampaignGoal],
                                index=[g.value for g in CampaignGoal].index(brief.goal.value) if brief else 0)
        with c2:
            niche = st.selectbox("Niche",
                                 options=[n.value for n in Niche],
                                 index=[n.value for n in Niche].index(brief.target_niche.value) if brief else 0)
        with c3:
            platforms = st.multiselect(
                "Platforms",
                options=[p.value for p in Platform],
                default=[p.value for p in brief.preferred_platforms] if brief else ["instagram"],
            )
        with c4:
            n_results = st.slider("Results", 5, 25, 10)

        c5, c6, c7, c8 = st.columns(4)
        with c5:
            male_ratio = st.slider("% Male", 0, 100,
                                   value=int(brief.target_audience_male_ratio * 100) if brief else 50)
        with c6:
            age_min = st.number_input("Min Age", value=brief.target_audience_age_min if brief else 18,
                                      min_value=13, max_value=65)
        with c7:
            age_max = st.number_input("Max Age", value=brief.target_audience_age_max if brief else 45,
                                      min_value=13, max_value=65)
        with c8:
            min_followers = st.number_input("Min Followers", value=brief.min_followers if brief else 10000, step=5000)

        submitted = st.form_submit_button("🔍 Find Matching Creators", type="primary", use_container_width=True)

    if submitted:
        if not campaign_desc.strip():
            st.error("Please enter a campaign description.")
            return

        custom_brief = BrandBrief(
            id=f"custom-{uuid.uuid4().hex[:8]}",
            brand_name=brand_name or "Custom Brand",
            brand_description="",
            campaign_name=campaign_name or "Custom Campaign",
            campaign_description=campaign_desc,
            goal=CampaignGoal(goal),
            target_niche=Niche(niche),
            secondary_niches=[],
            target_audience_age_min=int(age_min),
            target_audience_age_max=int(age_max),
            target_audience_male_ratio=male_ratio / 100,
            preferred_platforms=[Platform(p) for p in platforms] if platforms else [Platform.INSTAGRAM],
            tone=tone or "authentic",
            budget_per_creator=None,
            min_followers=int(min_followers),
            max_followers=None,
            keywords=[k.strip() for k in keywords.split(",") if k.strip()],
        )

        with st.spinner("Matching creators..."):
            results = pipeline.match(custom_brief, top_n_results=n_results)
            results = generate_explanations_batch(results)
            st.session_state["match_results"] = results
            st.session_state["active_brief"] = custom_brief

        st.success(f"Found **{len(results)}** matches! Switch to the **🎯 Matched Creators** tab above.")


# ── Tab 2: Matches ───────────────────────────────────────────────────

def render_matches_tab():
    st.markdown('<p class="main-header">Matched Creators</p>', unsafe_allow_html=True)

    results = st.session_state.get("match_results")
    brief = st.session_state.get("active_brief")

    if not results:
        st.info("Submit a campaign brief first to see matched creators here.")
        return

    st.markdown(
        f'<p class="sub-header">Top {len(results)} matches for '
        f'<strong>{brief.brand_name} — {brief.campaign_name}</strong></p>',
        unsafe_allow_html=True,
    )

    for rank, match in enumerate(results, 1):
        _render_match_card(rank, match, len(results))


def _render_match_card(rank, match, total):
    inf = match.influencer
    color = _avatar_color(inf.name)
    initials = _initials(inf.name)
    secondary = f" + {inf.secondary_niche.value.title()}" if inf.secondary_niche else ""
    tier_class = f"badge-tier-{inf.tier.value}"

    with st.container():
        col_rank, col_info, col_metrics = st.columns([0.3, 2.5, 2])

        with col_rank:
            st.markdown(f'<p class="match-rank">#{rank}</p>', unsafe_allow_html=True)

        with col_info:
            # Avatar + handle + name
            st.markdown(
                f'<span class="avatar" style="background:{color}">{initials}</span>'
                f'<span class="creator-handle">@{inf.handle}</span> '
                f'<span style="color:#888">({inf.name})</span>',
                unsafe_allow_html=True,
            )
            # Badges
            st.markdown(
                f'<span class="badge badge-niche">{inf.niche.value.title()}{secondary}</span>'
                f'<span class="badge badge-platform">{inf.platform.value.title()}</span>'
                f'<span class="badge {tier_class}">{inf.tier.value.title()}-tier</span>',
                unsafe_allow_html=True,
            )
            st.caption(f"{inf.content_style} · {', '.join(inf.content_topics[:3])}")

        with col_metrics:
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Followers", _fmt_followers(inf.followers))
            with m2:
                st.metric("Eng. Rate", f"{inf.engagement_rate:.1%}")
            with m3:
                st.metric("Match", f"{match.final_score:.0%}")
            with m4:
                st.metric("Safety", f"{inf.brand_safety_score:.0%}")

        # Expandable analysis
        with st.expander("View Match Analysis", expanded=(rank <= 3)):
            _render_explanation(match)
            st.markdown("")  # spacer
            _render_feature_bars(match)
            st.markdown("")
            _render_audience_snapshot(inf)

        if rank < total:
            st.divider()


def _render_explanation(match):
    if match.explanation:
        st.markdown(f'<div class="explanation-box">{match.explanation}</div>', unsafe_allow_html=True)
    else:
        st.info("Set GEMINI_API_KEY environment variable for AI-powered match analysis.")


def _render_feature_bars(match):
    """Render feature bars with numeric values using custom HTML."""
    st.markdown("**Match Dimensions**")
    features = [
        ("Content Similarity", match.content_similarity),
        ("Audience Overlap", match.audience_overlap),
        ("Engagement Score", match.engagement_score),
        ("Comment Quality", match.comment_quality),
        ("Brand Safety", match.brand_safety),
        ("Category Match", match.category_match),
        ("Reach Efficiency", match.reach_efficiency),
        ("Audience Freshness", match.audience_freshness),
    ]

    # Render as two columns of custom HTML bars
    col_l, col_r = st.columns(2)
    for i, (name, value) in enumerate(features):
        pct = min(100, max(0, int(value * 100)))
        bar_color = _feature_bar_color(value)
        html = (
            f'<div class="feature-row">'
            f'<span class="feature-label">{name}</span>'
            f'<div class="feature-bar-bg">'
            f'<div class="feature-bar-fill" style="width:{pct}%;background:{bar_color}"></div>'
            f'</div>'
            f'<span class="feature-value">{pct}%</span>'
            f'</div>'
        )
        target = col_l if i < 4 else col_r
        with target:
            st.markdown(html, unsafe_allow_html=True)


def _render_audience_snapshot(inf):
    st.markdown("**Audience Snapshot**")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Male", f"{inf.audience.male:.0%}")
    with c2:
        st.metric("18-24", f"{inf.audience.age_18_24:.0%}")
    with c3:
        st.metric("25-34", f"{inf.audience.age_25_34:.0%}")
    with c4:
        st.metric("US", f"{inf.audience.us:.0%}")
    with c5:
        st.metric("Spon. %", f"{inf.sponsored_content_ratio:.0%}")


# ── Tab 3: Transparency ──────────────────────────────────────────────

def render_transparency_tab(pipeline, influencers):
    st.markdown('<p class="main-header">Model Transparency</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Architecture, data quality, evaluation, and honest limitations</p>',
        unsafe_allow_html=True,
    )

    tab_arch, tab_data, tab_eval, tab_limits = st.tabs([
        "Architecture", "Data Quality", "Evaluation", "Limitations"
    ])

    with tab_arch:
        _render_architecture()
    with tab_data:
        _render_data_quality(influencers)
    with tab_eval:
        _render_evaluation(pipeline)
    with tab_limits:
        _render_limitations()


def _render_architecture():
    st.markdown("### How It Works")
    st.markdown("""
    The engine uses a **two-stage retrieval + re-ranking** pattern — the same architecture
    used by YouTube, Netflix, and LinkedIn for recommendation at scale.
    """)

    stages = [
        ("Stage 1", "Semantic Retrieval",
         "Brief → embedding (all-mpnet-base-v2, 768-dim) → cosine similarity → top-100 candidates"),
        ("Stage 2", "Feature Engineering",
         "8 dimensions per (brief, creator) pair: content similarity, audience overlap, "
         "engagement score, comment quality, brand safety, category match, reach efficiency, audience freshness"),
        ("Stage 3", "Re-Ranking",
         "XGBRanker (objective: rank:ndcg) learns non-linear feature interactions → top-10 results"),
        ("Stage 4", "Explainability",
         "Gemini generates marketing-native match explanations — sounds like a strategist, not a model"),
    ]

    # Input block
    st.markdown(
        '<div class="arch-stage" style="border-left-color:#e63946">'
        '<span class="arch-stage-num" style="color:#e63946">Input</span>'
        '<div class="arch-stage-title">Brand Brief</div>'
        '<div class="arch-stage-desc">"Xbox RPG launch targeting core gamers on YouTube/Twitch"</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    for num, title, desc in stages:
        st.markdown('<div class="arch-arrow">▼</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="arch-stage">'
            f'<span class="arch-stage-num">{num}</span>'
            f'<div class="arch-stage-title">{title}</div>'
            f'<div class="arch-stage-desc">{desc}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("")
    st.markdown("### Key Design Decisions")
    st.markdown("""
    | Decision | Rationale |
    |----------|-----------|
    | **Two-stage retrieval** | Embedding similarity for fast candidate generation, learned re-ranker for precision. Standard production pattern. |
    | **XGBRanker with NDCG** | One model, done well. Ranking-specific objective over pointwise regression. |
    | **Gemini for explanations** | SHAP tells you feature weights. Gemini tells you *why the match matters* in marketing language. |
    | **Documented assumptions** | Every data distribution is cited. Every limitation acknowledged. |
    | **Honest evaluation** | Pipeline validates correctness, not "93% accuracy" on synthetic data. |
    """)


def _render_data_quality(influencers):
    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import seaborn as sns

    df = pd.DataFrame([{
        "niche": inf.niche.value,
        "platform": inf.platform.value,
        "followers": inf.followers,
        "engagement_rate": inf.engagement_rate,
        "tier": inf.tier.value,
        "sponsored_ratio": inf.sponsored_content_ratio,
        "growth_rate": inf.growth_rate_monthly,
        "brand_safety": inf.brand_safety_score,
        "comment_to_like": inf.comment_to_like_ratio,
    } for inf in influencers])

    st.markdown("### Dataset Overview")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Creators", len(influencers))
    with c2:
        st.metric("Niches", int(df["niche"].nunique()))
    with c3:
        st.metric("Platforms", int(df["platform"].nunique()))
    with c4:
        multi = sum(1 for i in influencers if i.secondary_niche)
        st.metric("Multi-Niche", f"{multi}")
    with c5:
        st.metric("Avg ER", f"{df['engagement_rate'].mean():.1%}")

    st.markdown("### Distribution Validation")
    st.caption("Plots validate that synthetic data follows documented industry benchmarks.")

    # Two rows of two charts
    col1, col2 = st.columns(2)

    with col1:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor("white")
        for niche_name in sorted(df["niche"].unique()):
            mask = df["niche"] == niche_name
            ax.scatter(
                np.log10(df[mask]["followers"]),
                df[mask]["engagement_rate"] * 100,
                alpha=0.5, s=20, label=niche_name.title(),
                color=NICHE_COLORS.get(niche_name, "#999"),
            )
        ax.set_xlabel("log₁₀(Followers)", fontsize=10)
        ax.set_ylabel("Engagement Rate (%)", fontsize=10)
        ax.set_title("Engagement vs. Follower Count", fontsize=12, fontweight="bold")
        ax.legend(fontsize=8, ncol=2)
        ax.grid(True, alpha=0.2)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("**Expected:** Inverse correlation — smaller creators have higher engagement (HypeAuditor 2024)")

    with col2:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor("white")
        ax.hist(np.log10(df["followers"]), bins=30, color="#4361ee", alpha=0.75, edgecolor="white")
        ax.axvline(np.log10(10_000), color="#e63946", ls="--", alpha=0.7, label="10K (micro)")
        ax.axvline(np.log10(100_000), color="#e9c46a", ls="--", alpha=0.7, label="100K (mid)")
        ax.axvline(np.log10(1_000_000), color="#2a9d8f", ls="--", alpha=0.7, label="1M (mega)")
        ax.set_xlabel("log₁₀(Followers)", fontsize=10)
        ax.set_ylabel("Count", fontsize=10)
        ax.set_title("Follower Distribution", fontsize=12, fontweight="bold")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.2)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("**Expected:** Lognormal — most creators are small, few are mega (HypeAuditor 2024)")

    col3, col4 = st.columns(2)

    with col3:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor("white")
        tier_order = ["nano", "micro", "mid", "macro", "mega"]
        tier_counts = df["tier"].value_counts().reindex(tier_order, fill_value=0)
        bar_colors = [TIER_COLORS[t] for t in tier_order]
        bars = ax.bar(
            [t.title() for t in tier_order], tier_counts.values,
            color=bar_colors, alpha=0.85, edgecolor="white",
        )
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 2, str(int(h)),
                    ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.set_ylabel("Count", fontsize=10)
        ax.set_title("Tier Distribution", fontsize=12, fontweight="bold")
        ax.grid(True, alpha=0.2, axis="y")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col4:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor("white")
        numeric_cols = ["followers", "engagement_rate", "sponsored_ratio",
                        "growth_rate", "brand_safety", "comment_to_like"]
        labels = ["Followers", "Eng Rate", "Spon %", "Growth", "Safety", "Cmt/Like"]
        corr = df[numeric_cols].corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                    ax=ax, square=True, linewidths=0.5,
                    xticklabels=labels, yticklabels=labels,
                    cbar_kws={"shrink": 0.8})
        ax.set_title("Feature Correlations", fontsize=12, fontweight="bold")
        ax.tick_params(labelsize=9)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("**Expected:** Engagement ↔ followers (negative), sponsored ↔ followers (positive)")


def _render_evaluation(pipeline):
    st.markdown("### Embedding-Only vs. Re-Ranker")
    st.info(
        "These metrics validate pipeline correctness on synthetic data. "
        "They do **not** claim production-level performance.",
        icon="ℹ️",
    )

    from src.evaluation.experiments import run_comparison

    briefs = get_all_briefs()

    if st.button("Run Evaluation", type="primary"):
        with st.spinner("Evaluating across all briefs..."):
            results = run_comparison(pipeline, briefs, k=10)
            st.session_state["eval_results"] = results

    results = st.session_state.get("eval_results")
    if not results:
        st.caption("Click **Run Evaluation** to compare embedding-only vs. re-ranker performance.")
        return

    agg = results["aggregate"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Embedding NDCG@10", f"{agg['embedding_only']['mean_ndcg@k']:.4f}")
    with c2:
        st.metric("Re-Ranker NDCG@10", f"{agg['reranker']['mean_ndcg@k']:.4f}",
                  delta=f"{agg['improvement']['ndcg_delta']:+.4f}")
    with c3:
        st.metric("Embedding P@10", f"{agg['embedding_only']['mean_precision@k']:.4f}")
    with c4:
        st.metric("Briefs Tested", agg["n_briefs"])

    st.caption(
        "The small NDCG delta is expected — embedding retrieval is already strong for niche-aligned briefs. "
        "The re-ranker's value shows most on **cross-niche or ambiguous briefs** (e.g., Hot Wheels, Disney+) "
        "where audience demographics and engagement quality matter more than content similarity alone."
    )

    # Per-brief table
    import pandas as pd
    rows = []
    for br in results["per_brief"]:
        rows.append({
            "Brand": br["brand"],
            "Campaign": br["campaign"],
            "Emb NDCG": round(br["embedding_only"]["ndcg@k"], 3),
            "RR NDCG": round(br["reranker"]["ndcg@k"], 3),
            "Δ": round(br["reranker"]["ndcg@k"] - br["embedding_only"]["ndcg@k"], 3),
            "Top Match": f"@{br['reranker']['top_match']}",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # Feature importances
    if pipeline.reranker and pipeline.reranker.feature_importances:
        st.markdown("### Feature Importance")
        st.caption("What the XGBRanker learned to prioritize when re-ranking candidates.")

        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fi = pipeline.reranker.feature_importances
        sorted_fi = dict(sorted(fi.items(), key=lambda x: x[1]))
        labels = [k.replace("_", " ").title() for k in sorted_fi.keys()]

        fig, ax = plt.subplots(figsize=(8, 3.5))
        fig.patch.set_facecolor("white")
        bars = ax.barh(labels, list(sorted_fi.values()), color="#4361ee", alpha=0.85, height=0.6)
        # Add value labels
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 0.005, bar.get_y() + bar.get_height() / 2,
                    f"{w:.1%}", va="center", fontsize=9, color="#333")
        ax.set_xlabel("Importance", fontsize=10)
        ax.set_xlim(0, max(sorted_fi.values()) * 1.15)
        ax.grid(True, alpha=0.2, axis="x")
        ax.tick_params(labelsize=9)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)


def _render_limitations():
    st.markdown("### Honest Limitations")
    st.markdown("""
    This project demonstrates the architecture and approach for AI-powered influencer matching.
    Below are the known limitations and what production deployment would require.
    """)

    with st.expander("Synthetic Data Limitations", expanded=True):
        st.markdown("""
        - **Distribution assumptions** — Based on published benchmarks (HypeAuditor, CreatorIQ, Newzoo).
          Real data has more variance and edge cases.
        - **Missing real-world noise** — Account age, content recency, viral outliers,
          platform algorithm changes, seasonal effects.
        - **Content as text proxy** — Bio text and topic keywords stand in for actual content analysis.
          Production systems analyze posts, images, video transcripts, and comment sentiment.
        """)

    with st.expander("Evaluation Gaps", expanded=True):
        st.markdown("""
        - **Synthetic labels** — Validates pipeline correctness, not real-world ranking quality.
        - **No counterfactual evaluation** — Can't measure "would this creator have performed well?"
          without real campaign outcome data.
        - **Offline ≠ online** — NDCG on cached data doesn't predict live recommendation quality.
        """)

    with st.expander("What Production Would Require"):
        st.markdown("""
        1. **Real social media data** via platform APIs (Instagram Graph, TikTok Research, YouTube Data)
        2. **Real content analysis** — NLP on posts, vision models on images/videos
        3. **Campaign outcome data** — CTR, conversion, EMV from real partnerships
        4. **Online A/B testing** — Compare with marketing manager preferences
        5. **Feedback loop** — Campaign outcomes → model retraining
        6. **Real-time features** — Engagement rates change daily
        7. **Identity resolution** — Same creator across platforms
        8. **Bias monitoring** — Ensure fair representation in recommendations
        """)

    with st.expander("Ethical Considerations"):
        st.markdown("""
        - Recommendation systems can create winner-take-all dynamics
        - Creator consent and data usage transparency
        - Algorithmic bias in demographic matching
        - Brand safety scoring can penalize important but controversial topics
        """)

    st.divider()
    st.markdown("### What I'd Build Next")
    cols = st.columns(2)
    with cols[0]:
        st.markdown("""
        **With Real Data:**
        - Content-aware embeddings (fine-tuned on actual posts)
        - Audience overlap detection across creators
        - Temporal modeling (recency, trends, seasonality)
        """)
    with cols[1]:
        st.markdown("""
        **At Scale:**
        - Predictive EMV per (brand, creator) pair
        - Campaign portfolio optimization
        - Continuous brand safety monitoring
        """)


if __name__ == "__main__":
    main()
