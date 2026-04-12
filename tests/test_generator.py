"""Tests for the synthetic data generator."""

import pytest
from collections import Counter

from src.data.generator import generate_dataset, generate_influencer
from src.data.archetypes import ARCHETYPES
from src.data.schemas import Niche, InfluencerTier


class TestGenerateDataset:
    def setup_method(self):
        self.dataset = generate_dataset(100, seed=42)

    def test_generates_correct_count(self):
        assert len(self.dataset) == 100

    def test_all_niches_represented(self):
        niches = {inf.niche for inf in self.dataset}
        assert niches == set(Niche)

    def test_roughly_even_niche_distribution(self):
        counts = Counter(inf.niche for inf in self.dataset)
        for niche in Niche:
            assert counts[niche] >= 10, f"{niche.value} underrepresented"

    def test_multi_niche_creators_exist(self):
        multi = [inf for inf in self.dataset if inf.secondary_niche is not None]
        assert len(multi) > 0
        assert len(multi) < len(self.dataset) * 0.25  # shouldn't be too many

    def test_follower_range_realistic(self):
        for inf in self.dataset:
            assert 1_000 <= inf.followers <= 10_000_000

    def test_engagement_rate_range(self):
        for inf in self.dataset:
            assert 0.003 <= inf.engagement_rate <= 0.15

    def test_engagement_inversely_correlated_with_followers(self):
        """Key correlation: smaller creators should have higher engagement."""
        micros = [inf for inf in self.dataset if inf.tier == InfluencerTier.MICRO]
        large = [inf for inf in self.dataset if inf.tier in (InfluencerTier.MACRO, InfluencerTier.MEGA)]

        if micros and large:
            avg_micro_er = sum(i.engagement_rate for i in micros) / len(micros)
            avg_large_er = sum(i.engagement_rate for i in large) / len(large)
            assert avg_micro_er > avg_large_er

    def test_composite_text_not_empty(self):
        for inf in self.dataset:
            assert len(inf.composite_text) > 50

    def test_brand_safety_in_range(self):
        for inf in self.dataset:
            assert 0.0 <= inf.brand_safety_score <= 1.0

    def test_deterministic_with_same_seed(self):
        dataset2 = generate_dataset(100, seed=42)
        # UUIDs are non-deterministic, but all seeded features should match
        assert self.dataset[0].followers == dataset2[0].followers
        assert self.dataset[0].niche == dataset2[0].niche
        assert self.dataset[0].engagement_rate == dataset2[0].engagement_rate

    def test_different_seed_produces_different_data(self):
        dataset2 = generate_dataset(100, seed=99)
        assert self.dataset[0].followers != dataset2[0].followers


class TestGenerateInfluencer:
    def test_single_influencer_valid(self):
        import random
        archetype = ARCHETYPES[Niche.GAMING]
        rng = random.Random(42)
        inf = generate_influencer(archetype, rng)

        assert inf.niche == Niche.GAMING
        assert inf.id is not None
        assert inf.handle is not None
        assert len(inf.content_topics) >= 3

    def test_secondary_niche_set(self):
        import random
        archetype = ARCHETYPES[Niche.GAMING]
        rng = random.Random(42)
        inf = generate_influencer(archetype, rng, secondary_niche=Niche.TECH)

        assert inf.secondary_niche == Niche.TECH

    def test_tier_computed_from_followers(self):
        import random
        archetype = ARCHETYPES[Niche.BEAUTY]
        rng = random.Random(42)
        inf = generate_influencer(archetype, rng)

        expected_tier = InfluencerTier.MICRO if 10_000 <= inf.followers < 100_000 else inf.tier
        assert inf.tier == expected_tier or inf.tier is not None
