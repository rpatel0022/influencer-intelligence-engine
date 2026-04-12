"""Stage 1: Candidate generation via cosine similarity.

Takes a brand brief embedding and finds the top-K most similar
influencer profiles from the embedding space. This is the fast
retrieval step — the re-ranker refines these candidates.
"""

import numpy as np

from src.data.schemas import Influencer


def cosine_similarity_matrix(query: np.ndarray, corpus: np.ndarray) -> np.ndarray:
    """Compute cosine similarity between query and corpus.

    Both inputs should be L2-normalized (which they are from the embedder).
    With normalized vectors, cosine similarity = dot product.

    Args:
        query: shape (1, dim) or (dim,)
        corpus: shape (n, dim)

    Returns:
        shape (n,) — similarity scores
    """
    if query.ndim == 1:
        query = query.reshape(1, -1)
    return (corpus @ query.T).flatten()


def generate_candidates(
    brief_embedding: np.ndarray,
    influencer_embeddings: np.ndarray,
    influencers: list[Influencer],
    top_k: int = 100,
    min_followers: int = 0,
    max_followers: int | None = None,
) -> list[tuple[Influencer, float]]:
    """Retrieve top-K candidates by cosine similarity.

    Args:
        brief_embedding: The encoded brand brief, shape (1, dim).
        influencer_embeddings: All influencer embeddings, shape (n, dim).
        influencers: Corresponding Influencer objects (same order as embeddings).
        top_k: Number of candidates to return.
        min_followers: Minimum follower filter from brief.
        max_followers: Maximum follower filter from brief.

    Returns:
        List of (Influencer, similarity_score) tuples, sorted by similarity descending.
    """
    scores = cosine_similarity_matrix(brief_embedding, influencer_embeddings)

    # Apply hard filters before ranking
    mask = np.ones(len(influencers), dtype=bool)
    for i, inf in enumerate(influencers):
        if inf.followers < min_followers:
            mask[i] = False
        if max_followers and inf.followers > max_followers:
            mask[i] = False

    # Zero out filtered candidates
    filtered_scores = scores * mask

    # Get top-K indices
    top_indices = np.argsort(filtered_scores)[::-1][:top_k]

    results = []
    for idx in top_indices:
        if filtered_scores[idx] > 0:
            results.append((influencers[idx], float(filtered_scores[idx])))

    return results
