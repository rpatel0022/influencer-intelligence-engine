"""End-to-end matching pipeline: brief → ranked matches.

Orchestrates the full two-stage retrieval + re-ranking flow:
1. Encode brief into embedding space
2. Retrieve top-K candidates by cosine similarity
3. Compute 8 match features per candidate
4. Re-rank using trained XGBRanker
5. Return MatchResult objects ready for explanation
"""

from typing import Optional

import numpy as np

from src.data.schemas import BrandBrief, Influencer, MatchResult
from src.matching.candidate_generator import generate_candidates
from src.matching.embedder import (
    encode_brief,
    encode_influencers,
    load_embeddings,
    save_embeddings,
)
from src.matching.feature_engineer import compute_features
from src.matching.reranker import Reranker

EMBEDDINGS_FILE = "influencer_embeddings.npy"


class MatchingPipeline:
    """Full matching pipeline from brief to ranked results."""

    def __init__(self, influencers: list[Influencer], reranker: Optional[Reranker] = None):
        self.influencers = influencers
        self.reranker = reranker
        self.influencer_embeddings: Optional[np.ndarray] = None

    def ensure_embeddings(self, force_recompute: bool = False) -> np.ndarray:
        """Load or compute influencer embeddings."""
        if self.influencer_embeddings is not None and not force_recompute:
            return self.influencer_embeddings

        # Try loading from cache
        if not force_recompute:
            cached = load_embeddings(EMBEDDINGS_FILE)
            if cached is not None and len(cached) == len(self.influencers):
                self.influencer_embeddings = cached
                return cached

        # Compute fresh embeddings
        self.influencer_embeddings = encode_influencers(self.influencers)
        save_embeddings(self.influencer_embeddings, EMBEDDINGS_FILE)
        return self.influencer_embeddings

    def match(
        self,
        brief: BrandBrief,
        top_k_candidates: int = 100,
        top_n_results: int = 10,
        use_reranker: bool = True,
    ) -> list[MatchResult]:
        """Run the full matching pipeline.

        Args:
            brief: The brand campaign brief.
            top_k_candidates: Number of candidates from Stage 1 (embedding retrieval).
            top_n_results: Number of final results to return.
            use_reranker: Whether to apply the re-ranker (False = embedding-only baseline).

        Returns:
            List of MatchResult objects, sorted by final_score descending.
        """
        embeddings = self.ensure_embeddings()

        # Stage 1: Candidate generation via cosine similarity
        brief_embedding = encode_brief(brief)
        candidates = generate_candidates(
            brief_embedding=brief_embedding,
            influencer_embeddings=embeddings,
            influencers=self.influencers,
            top_k=top_k_candidates,
            min_followers=brief.min_followers,
            max_followers=brief.max_followers,
        )

        if not candidates:
            return []

        # Stage 2: Feature engineering
        results = []
        feature_vectors = []
        for influencer, sim_score in candidates:
            features = compute_features(brief, influencer, sim_score)
            feature_vectors.append(list(features.values()))

            result = MatchResult(
                influencer=influencer,
                brief=brief,
                content_similarity=features["content_similarity"],
                audience_overlap=features["audience_overlap"],
                engagement_score=features["engagement_score"],
                comment_quality=features["comment_quality"],
                brand_safety=features["brand_safety"],
                category_match=features["category_match"],
                reach_efficiency=features["reach_efficiency"],
                audience_freshness=features["audience_freshness"],
                final_score=sim_score,  # default to embedding score
            )
            results.append(result)

        # Stage 3: Re-ranking (if model available)
        if use_reranker and self.reranker and self.reranker.model is not None:
            feature_matrix = np.array(feature_vectors)
            rerank_scores = self.reranker.predict(feature_matrix)

            # Normalize scores to 0-1 range
            score_min = rerank_scores.min()
            score_max = rerank_scores.max()
            if score_max > score_min:
                normalized = (rerank_scores - score_min) / (score_max - score_min)
            else:
                normalized = np.ones_like(rerank_scores) * 0.5

            for result, score in zip(results, normalized):
                result.final_score = float(score)

        # Sort by final score and return top N
        results.sort(key=lambda r: r.final_score, reverse=True)
        return results[:top_n_results]

    def match_embedding_only(
        self,
        brief: BrandBrief,
        top_n_results: int = 10,
    ) -> list[MatchResult]:
        """Baseline: embedding similarity only (no re-ranker)."""
        return self.match(brief, top_n_results=top_n_results, use_reranker=False)
