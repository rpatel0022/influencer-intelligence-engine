"""Stage 3: XGBRanker re-ranker.

Takes the 8 engineered features and learns to rank influencers
for a given brief. Uses pairwise ranking (objective: rank:ndcg)
which directly optimizes for the ranking metric we care about.

Training labels are synthetic — generated from feature correlations
with added noise and non-linear interactions. The evaluation validates
pipeline correctness, not production performance.
"""

from pathlib import Path
from typing import Optional

import numpy as np
import xgboost as xgb

MODEL_DIR = Path(__file__).parent.parent.parent / "data"
MODEL_PATH = MODEL_DIR / "reranker_model.json"

# Feature names (must match feature_engineer.py output order)
FEATURE_NAMES = [
    "content_similarity",
    "audience_overlap",
    "engagement_score",
    "comment_quality",
    "brand_safety",
    "category_match",
    "reach_efficiency",
    "audience_freshness",
]


def generate_synthetic_labels(
    feature_matrix: np.ndarray,
    seed: int = 42,
) -> np.ndarray:
    """Generate synthetic relevance labels from features.

    Labels are derived from a weighted combination of features with:
    - Non-linear interactions (content_sim × category_match)
    - Added noise (real rankings are noisy)
    - Thresholded to 0-4 relevance scale (standard for NDCG)

    These labels are synthetic. The evaluation validates pipeline
    correctness, not production performance.
    """
    rng = np.random.RandomState(seed)

    # Weighted base score — content and category matter most
    weights = np.array([0.25, 0.15, 0.15, 0.05, 0.10, 0.20, 0.05, 0.05])
    base_scores = feature_matrix @ weights

    # Non-linear interaction: content_sim × category_match
    # A creator who matches both content AND category is disproportionately better
    interaction = feature_matrix[:, 0] * feature_matrix[:, 5] * 0.3
    scores = base_scores + interaction

    # Add noise (±15%) to simulate real-world unpredictability
    noise = rng.normal(0, 0.05, size=len(scores))
    scores = scores + noise

    # Normalize to 0-4 relevance scale
    scores = np.clip(scores, 0, None)
    if scores.max() > 0:
        scores = scores / scores.max() * 4.0

    # Round to integer relevance grades
    labels = np.round(scores).astype(int)
    labels = np.clip(labels, 0, 4)

    return labels


class Reranker:
    """XGBRanker wrapper for influencer re-ranking."""

    def __init__(self):
        self.model: Optional[xgb.XGBRanker] = None

    def train(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        group_sizes: list[int],
        val_features: Optional[np.ndarray] = None,
        val_labels: Optional[np.ndarray] = None,
        val_group_sizes: Optional[list[int]] = None,
    ) -> dict:
        """Train the re-ranker on labeled (brief, influencer) pairs.

        Args:
            features: shape (n_samples, 8) — feature matrix
            labels: shape (n_samples,) — relevance labels (0-4)
            group_sizes: list of ints — number of candidates per query/brief
            val_features: optional validation features
            val_labels: optional validation labels
            val_group_sizes: optional validation group sizes

        Returns:
            Dict with training info (best iteration, eval metric).
        """
        self.model = xgb.XGBRanker(
            objective="rank:ndcg",
            n_estimators=200,
            max_depth=4,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=5,
            random_state=42,
        )

        train_qid = np.repeat(range(len(group_sizes)), group_sizes)

        if val_features is not None and val_labels is not None and val_group_sizes is not None:
            val_qid = np.repeat(range(len(val_group_sizes)), val_group_sizes)
            self.model.fit(
                X=features, y=labels, qid=train_qid,
                eval_set=[(val_features, val_labels)],
                verbose=False,
                eval_qid=[val_qid],
            )
        else:
            self.model.fit(X=features, y=labels, qid=train_qid)

        return {"n_estimators": self.model.n_estimators, "max_depth": self.model.max_depth}

    def predict(self, features: np.ndarray) -> np.ndarray:
        """Score candidates. Higher = better match.

        Args:
            features: shape (n_candidates, 8)

        Returns:
            shape (n_candidates,) — ranking scores
        """
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first or load a saved model.")
        return self.model.predict(features)

    def save(self, path: Path = MODEL_PATH) -> None:
        """Save trained model to disk."""
        if self.model is None:
            raise RuntimeError("No model to save.")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.model.save_model(str(path))

    def load(self, path: Path = MODEL_PATH) -> None:
        """Load a trained model from disk."""
        if not path.exists():
            raise FileNotFoundError(f"No model found at {path}")
        self.model = xgb.XGBRanker()
        self.model.load_model(str(path))

    @property
    def feature_importances(self) -> dict[str, float]:
        """Feature importance from the trained model."""
        if self.model is None:
            return {}
        importances = self.model.feature_importances_
        return {name: float(imp) for name, imp in zip(FEATURE_NAMES, importances)}
