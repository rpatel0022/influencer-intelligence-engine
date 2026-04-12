"""Evaluation metrics for the matching pipeline.

Implements NDCG@K and Precision@K — standard ranking evaluation metrics.
These validate that the pipeline is correctly implemented and that the
re-ranker captures signal beyond embedding similarity.
"""

import numpy as np


def dcg_at_k(relevance_scores: np.ndarray, k: int) -> float:
    """Discounted Cumulative Gain at K.

    DCG = Σ (2^rel_i - 1) / log2(i + 2) for i in 0..k-1
    """
    relevance_scores = np.array(relevance_scores[:k], dtype=float)
    if len(relevance_scores) == 0:
        return 0.0
    discounts = np.log2(np.arange(len(relevance_scores)) + 2)
    return float(np.sum((2**relevance_scores - 1) / discounts))


def ndcg_at_k(relevance_scores: np.ndarray, k: int) -> float:
    """Normalized Discounted Cumulative Gain at K.

    NDCG = DCG@K / Ideal_DCG@K

    Returns 0-1 where 1 = perfect ranking.
    """
    actual_dcg = dcg_at_k(relevance_scores, k)
    ideal_order = np.sort(relevance_scores)[::-1]
    ideal_dcg = dcg_at_k(ideal_order, k)
    if ideal_dcg == 0:
        return 0.0
    return actual_dcg / ideal_dcg


def precision_at_k(relevance_scores: np.ndarray, k: int, threshold: int = 2) -> float:
    """Precision at K.

    What proportion of the top-K results have relevance >= threshold?
    Default threshold=2 means "relevant" on a 0-4 scale.
    """
    top_k = relevance_scores[:k]
    if len(top_k) == 0:
        return 0.0
    return float(np.sum(top_k >= threshold) / len(top_k))


def mean_ndcg(
    all_relevance_scores: list[np.ndarray],
    k: int,
) -> float:
    """Mean NDCG@K across multiple queries."""
    if not all_relevance_scores:
        return 0.0
    ndcgs = [ndcg_at_k(scores, k) for scores in all_relevance_scores]
    return float(np.mean(ndcgs))


def mean_precision(
    all_relevance_scores: list[np.ndarray],
    k: int,
    threshold: int = 2,
) -> float:
    """Mean Precision@K across multiple queries."""
    if not all_relevance_scores:
        return 0.0
    precisions = [precision_at_k(scores, k, threshold) for scores in all_relevance_scores]
    return float(np.mean(precisions))
