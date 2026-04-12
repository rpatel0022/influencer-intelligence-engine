"""Tests for evaluation metrics."""

import numpy as np
import pytest

from src.evaluation.metrics import dcg_at_k, ndcg_at_k, precision_at_k


class TestDCG:
    def test_perfect_ranking(self):
        relevance = np.array([4, 3, 2, 1, 0])
        dcg = dcg_at_k(relevance, k=5)
        assert dcg > 0

    def test_empty_returns_zero(self):
        assert dcg_at_k(np.array([]), k=5) == 0.0

    def test_k_limits_evaluation(self):
        relevance = np.array([4, 3, 2, 1, 0])
        dcg_2 = dcg_at_k(relevance, k=2)
        dcg_5 = dcg_at_k(relevance, k=5)
        assert dcg_2 < dcg_5


class TestNDCG:
    def test_perfect_ranking_equals_one(self):
        relevance = np.array([4, 3, 2, 1, 0])
        assert abs(ndcg_at_k(relevance, k=5) - 1.0) < 1e-6

    def test_worst_ranking_below_one(self):
        relevance = np.array([0, 1, 2, 3, 4])  # reversed
        assert ndcg_at_k(relevance, k=5) < 1.0

    def test_all_zeros_returns_zero(self):
        relevance = np.array([0, 0, 0])
        assert ndcg_at_k(relevance, k=3) == 0.0

    def test_in_zero_one_range(self):
        relevance = np.array([2, 0, 3, 1, 4])
        ndcg = ndcg_at_k(relevance, k=5)
        assert 0.0 <= ndcg <= 1.0


class TestPrecision:
    def test_all_relevant(self):
        relevance = np.array([4, 3, 2, 3, 4])
        assert precision_at_k(relevance, k=5, threshold=2) == 1.0

    def test_none_relevant(self):
        relevance = np.array([0, 1, 0, 1, 0])
        assert precision_at_k(relevance, k=5, threshold=2) == 0.0

    def test_partial_relevant(self):
        relevance = np.array([3, 0, 2, 1, 4])
        # threshold=2: positions 0, 2, 4 are relevant → 3/5 = 0.6
        assert abs(precision_at_k(relevance, k=5, threshold=2) - 0.6) < 1e-6

    def test_empty_returns_zero(self):
        assert precision_at_k(np.array([]), k=5) == 0.0
