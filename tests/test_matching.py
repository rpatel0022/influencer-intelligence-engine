"""Tests for the matching pipeline components."""

import numpy as np
import pytest

from src.data.briefs import get_all_briefs
from src.data.generator import generate_dataset
from src.data.schemas import Niche
from src.matching.candidate_generator import cosine_similarity_matrix, generate_candidates
from src.matching.feature_engineer import compute_features


class TestCosineSimlarity:
    def test_identical_vectors(self):
        v = np.array([[1.0, 0.0, 0.0]])
        v_norm = v / np.linalg.norm(v)
        scores = cosine_similarity_matrix(v_norm, v_norm)
        assert abs(scores[0] - 1.0) < 1e-6

    def test_orthogonal_vectors(self):
        a = np.array([[1.0, 0.0]])
        b = np.array([[0.0, 1.0]])
        scores = cosine_similarity_matrix(a, b)
        assert abs(scores[0]) < 1e-6

    def test_batch_scoring(self):
        query = np.random.randn(1, 10)
        query = query / np.linalg.norm(query)
        corpus = np.random.randn(50, 10)
        corpus = corpus / np.linalg.norm(corpus, axis=1, keepdims=True)
        scores = cosine_similarity_matrix(query, corpus)
        assert scores.shape == (50,)
        assert all(-1.01 <= s <= 1.01 for s in scores)


class TestCandidateGenerator:
    def setup_method(self):
        self.influencers = generate_dataset(50, seed=42)
        dim = 10
        rng = np.random.RandomState(42)
        self.embeddings = rng.randn(50, dim)
        self.embeddings /= np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        self.query = rng.randn(1, dim)
        self.query /= np.linalg.norm(self.query)

    def test_returns_correct_count(self):
        results = generate_candidates(self.query, self.embeddings, self.influencers, top_k=10)
        assert len(results) <= 10

    def test_results_sorted_descending(self):
        results = generate_candidates(self.query, self.embeddings, self.influencers, top_k=20)
        scores = [s for _, s in results]
        assert scores == sorted(scores, reverse=True)

    def test_follower_filter_applied(self):
        results = generate_candidates(
            self.query, self.embeddings, self.influencers,
            top_k=50, min_followers=100_000,
        )
        for inf, _ in results:
            assert inf.followers >= 100_000


class TestFeatureEngineer:
    def test_features_in_range(self):
        dataset = generate_dataset(10, seed=42)
        brief = get_all_briefs()[0]  # Xbox brief
        inf = dataset[0]

        features = compute_features(brief, inf, content_similarity=0.75)

        for name, value in features.items():
            assert 0.0 <= value <= 1.0, f"{name} = {value} out of range"

    def test_category_match_exact(self):
        dataset = generate_dataset(50, seed=42)
        brief = get_all_briefs()[0]  # Xbox = gaming

        gaming_inf = next(inf for inf in dataset if inf.niche == Niche.GAMING)
        features = compute_features(brief, gaming_inf, 0.8)
        assert features["category_match"] == 1.0

    def test_category_match_different(self):
        dataset = generate_dataset(50, seed=42)
        brief = get_all_briefs()[0]  # Xbox = gaming

        beauty_inf = next(inf for inf in dataset if inf.niche == Niche.BEAUTY and inf.secondary_niche != Niche.GAMING)
        features = compute_features(brief, beauty_inf, 0.5)
        assert features["category_match"] < 0.5

    def test_eight_features_returned(self):
        dataset = generate_dataset(10, seed=42)
        brief = get_all_briefs()[0]
        features = compute_features(brief, dataset[0], 0.5)
        assert len(features) == 8
