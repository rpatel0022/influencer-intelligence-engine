"""SQLite storage for influencer profiles.

Simple CRUD — no ORM, just clean SQL. The database is portable
and can be inspected with any SQLite browser.
"""

import json
import sqlite3
from pathlib import Path
from typing import Optional

from src.data.schemas import (
    AudienceDemographics,
    Influencer,
    Niche,
    Platform,
)

DEFAULT_DB_PATH = Path(__file__).parent.parent.parent / "data" / "influencers.db"


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables if they don't exist."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS influencers (
            id TEXT PRIMARY KEY,
            handle TEXT NOT NULL,
            name TEXT NOT NULL,
            bio TEXT,
            niche TEXT NOT NULL,
            secondary_niche TEXT,
            platform TEXT NOT NULL,
            followers INTEGER NOT NULL,
            engagement_rate REAL NOT NULL,
            avg_likes INTEGER,
            avg_comments INTEGER,
            avg_shares INTEGER,
            comment_to_like_ratio REAL,
            sponsored_content_ratio REAL,
            posting_frequency REAL,
            growth_rate_monthly REAL,
            brand_safety_score REAL,
            audience_json TEXT,
            content_topics_json TEXT,
            content_style TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_influencers_niche ON influencers(niche);
        CREATE INDEX IF NOT EXISTS idx_influencers_platform ON influencers(platform);
        CREATE INDEX IF NOT EXISTS idx_influencers_followers ON influencers(followers);
    """)
    conn.commit()


def save_influencer(conn: sqlite3.Connection, inf: Influencer) -> None:
    """Insert or replace a single influencer."""
    audience_dict = {
        "age_18_24": inf.audience.age_18_24,
        "age_25_34": inf.audience.age_25_34,
        "age_35_44": inf.audience.age_35_44,
        "age_45_plus": inf.audience.age_45_plus,
        "male": inf.audience.male,
        "us": inf.audience.us,
        "uk": inf.audience.uk,
        "other_geo": inf.audience.other_geo,
    }

    conn.execute("""
        INSERT OR REPLACE INTO influencers
        (id, handle, name, bio, niche, secondary_niche, platform,
         followers, engagement_rate, avg_likes, avg_comments, avg_shares,
         comment_to_like_ratio, sponsored_content_ratio, posting_frequency,
         growth_rate_monthly, brand_safety_score, audience_json,
         content_topics_json, content_style)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        inf.id, inf.handle, inf.name, inf.bio,
        inf.niche.value, inf.secondary_niche.value if inf.secondary_niche else None,
        inf.platform.value, inf.followers, inf.engagement_rate,
        inf.avg_likes, inf.avg_comments, inf.avg_shares,
        inf.comment_to_like_ratio, inf.sponsored_content_ratio,
        inf.posting_frequency, inf.growth_rate_monthly,
        inf.brand_safety_score, json.dumps(audience_dict),
        json.dumps(inf.content_topics), inf.content_style,
    ))


def save_many(conn: sqlite3.Connection, influencers: list[Influencer]) -> None:
    """Bulk insert influencers."""
    for inf in influencers:
        save_influencer(conn, inf)
    conn.commit()


def _row_to_influencer(row: sqlite3.Row) -> Influencer:
    """Convert a database row back to an Influencer object."""
    audience_data = json.loads(row["audience_json"])
    audience = AudienceDemographics(**audience_data)
    topics = json.loads(row["content_topics_json"])

    return Influencer(
        id=row["id"],
        handle=row["handle"],
        name=row["name"],
        bio=row["bio"],
        niche=Niche(row["niche"]),
        secondary_niche=Niche(row["secondary_niche"]) if row["secondary_niche"] else None,
        platform=Platform(row["platform"]),
        followers=row["followers"],
        engagement_rate=row["engagement_rate"],
        avg_likes=row["avg_likes"],
        avg_comments=row["avg_comments"],
        avg_shares=row["avg_shares"],
        comment_to_like_ratio=row["comment_to_like_ratio"],
        sponsored_content_ratio=row["sponsored_content_ratio"],
        posting_frequency=row["posting_frequency"],
        growth_rate_monthly=row["growth_rate_monthly"],
        brand_safety_score=row["brand_safety_score"],
        audience=audience,
        content_topics=topics,
        content_style=row["content_style"],
    )


def load_all(conn: sqlite3.Connection) -> list[Influencer]:
    """Load all influencers from the database."""
    rows = conn.execute("SELECT * FROM influencers").fetchall()
    return [_row_to_influencer(row) for row in rows]


def load_by_niche(conn: sqlite3.Connection, niche: Niche) -> list[Influencer]:
    """Load influencers filtered by niche."""
    rows = conn.execute(
        "SELECT * FROM influencers WHERE niche = ?", (niche.value,)
    ).fetchall()
    return [_row_to_influencer(row) for row in rows]


def load_by_id(conn: sqlite3.Connection, influencer_id: str) -> Optional[Influencer]:
    """Load a single influencer by ID."""
    row = conn.execute(
        "SELECT * FROM influencers WHERE id = ?", (influencer_id,)
    ).fetchone()
    return _row_to_influencer(row) if row else None


def count(conn: sqlite3.Connection) -> int:
    """Return total number of influencers."""
    return conn.execute("SELECT COUNT(*) FROM influencers").fetchone()[0]


def clear(conn: sqlite3.Connection) -> None:
    """Delete all influencers (for regeneration)."""
    conn.execute("DELETE FROM influencers")
    conn.commit()
