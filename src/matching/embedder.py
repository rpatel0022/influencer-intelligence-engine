"""Embedding pipeline using sentence-transformers.

Encodes influencer profiles and brand briefs into the same embedding space
using composite text representations. This enables semantic similarity
matching between what a brand wants and what a creator produces.

Model: all-mpnet-base-v2 (best quality sentence transformer, no GPU needed)
"""

import numpy as np
from pathlib import Path
from typing import Optional

from src.data.schemas import BrandBrief, Influencer

EMBEDDINGS_DIR = Path(__file__).parent.parent.parent / "data" / "embeddings"
MODEL_NAME = "all-mpnet-base-v2"

# Lazy-loaded model singleton
_model = None


def _get_model():
    """Lazy load the sentence transformer model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def encode_texts(texts: list[str], batch_size: int = 64) -> np.ndarray:
    """Encode a list of texts into normalized embeddings.

    Returns:
        np.ndarray of shape (len(texts), 768) — L2-normalized.
    """
    model = _get_model()
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=len(texts) > 100,
        normalize_embeddings=True,
    )
    return embeddings


def encode_influencers(influencers: list[Influencer]) -> np.ndarray:
    """Encode influencer profiles using their composite text."""
    texts = [inf.composite_text for inf in influencers]
    return encode_texts(texts)


def encode_brief(brief: BrandBrief) -> np.ndarray:
    """Encode a single brand brief. Returns shape (1, 768)."""
    return encode_texts([brief.composite_text])


def save_embeddings(embeddings: np.ndarray, filename: str) -> Path:
    """Save embeddings to disk as .npy file."""
    EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)
    path = EMBEDDINGS_DIR / filename
    np.save(str(path), embeddings)
    return path


def load_embeddings(filename: str) -> Optional[np.ndarray]:
    """Load embeddings from disk. Returns None if file doesn't exist."""
    path = EMBEDDINGS_DIR / filename
    if path.exists():
        return np.load(str(path))
    return None
