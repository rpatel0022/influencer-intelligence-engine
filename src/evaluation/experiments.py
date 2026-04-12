"""Experiments: embedding-only vs re-ranker comparison.

One clean comparison that validates:
1. The pipeline is correctly implemented
2. The re-ranker captures signal beyond embedding similarity

Framed honestly: "This validates pipeline correctness, not production performance."
"""

import numpy as np

from src.data.schemas import BrandBrief
from src.evaluation.metrics import ndcg_at_k, precision_at_k
from src.matching.pipeline import MatchingPipeline
from src.matching.reranker import generate_synthetic_labels


def run_comparison(
    pipeline: MatchingPipeline,
    briefs: list[BrandBrief],
    k: int = 10,
) -> dict:
    """Run embedding-only vs re-ranker comparison.

    For each brief:
    1. Get matches from embedding-only
    2. Get matches from full pipeline (with re-ranker)
    3. Compute synthetic relevance labels
    4. Calculate NDCG@K and Precision@K for both

    Returns:
        Dict with per-brief and aggregate metrics.
    """
    results = {
        "per_brief": [],
        "aggregate": {},
    }

    embedding_ndcgs = []
    reranker_ndcgs = []
    embedding_precisions = []
    reranker_precisions = []

    for brief in briefs:
        # Get results from both methods
        embedding_results = pipeline.match_embedding_only(brief, top_n_results=k)
        reranker_results = pipeline.match(brief, top_n_results=k, use_reranker=True)

        if not embedding_results:
            continue

        # Generate synthetic relevance labels for evaluation
        # Use the feature vectors to generate consistent labels
        emb_features = np.array([r.feature_vector for r in embedding_results])
        rr_features = np.array([r.feature_vector for r in reranker_results])

        emb_labels = generate_synthetic_labels(emb_features, seed=hash(brief.id) % 10000)
        rr_labels = generate_synthetic_labels(rr_features, seed=hash(brief.id) % 10000)

        # Compute metrics
        emb_ndcg = ndcg_at_k(emb_labels, k)
        rr_ndcg = ndcg_at_k(rr_labels, k)
        emb_prec = precision_at_k(emb_labels, k)
        rr_prec = precision_at_k(rr_labels, k)

        embedding_ndcgs.append(emb_ndcg)
        reranker_ndcgs.append(rr_ndcg)
        embedding_precisions.append(emb_prec)
        reranker_precisions.append(rr_prec)

        results["per_brief"].append({
            "brief_id": brief.id,
            "brand": brief.brand_name,
            "campaign": brief.campaign_name,
            "embedding_only": {
                "ndcg@k": round(emb_ndcg, 4),
                "precision@k": round(emb_prec, 4),
                "top_match": embedding_results[0].influencer.handle if embedding_results else None,
            },
            "reranker": {
                "ndcg@k": round(rr_ndcg, 4),
                "precision@k": round(rr_prec, 4),
                "top_match": reranker_results[0].influencer.handle if reranker_results else None,
            },
        })

    # Aggregate metrics
    results["aggregate"] = {
        "embedding_only": {
            "mean_ndcg@k": round(float(np.mean(embedding_ndcgs)), 4) if embedding_ndcgs else 0,
            "mean_precision@k": round(float(np.mean(embedding_precisions)), 4) if embedding_precisions else 0,
        },
        "reranker": {
            "mean_ndcg@k": round(float(np.mean(reranker_ndcgs)), 4) if reranker_ndcgs else 0,
            "mean_precision@k": round(float(np.mean(reranker_precisions)), 4) if reranker_precisions else 0,
        },
        "improvement": {
            "ndcg_delta": round(
                float(np.mean(reranker_ndcgs) - np.mean(embedding_ndcgs)), 4
            ) if embedding_ndcgs else 0,
            "precision_delta": round(
                float(np.mean(reranker_precisions) - np.mean(embedding_precisions)), 4
            ) if embedding_precisions else 0,
        },
        "k": k,
        "n_briefs": len(briefs),
    }

    return results


def print_comparison(results: dict) -> None:
    """Pretty-print the comparison results."""
    print("\n" + "=" * 70)
    print("EVALUATION: Embedding-Only vs Re-Ranker")
    print("=" * 70)
    print("\nNote: Evaluated on synthetic data. This validates pipeline correctness,")
    print("not production performance.\n")

    agg = results["aggregate"]
    k = agg["k"]

    print(f"{'Metric':<25} {'Embedding-Only':>15} {'Re-Ranker':>15} {'Delta':>10}")
    print("-" * 65)
    print(f"{'Mean NDCG@' + str(k):<25} {agg['embedding_only']['mean_ndcg@k']:>15.4f} "
          f"{agg['reranker']['mean_ndcg@k']:>15.4f} {agg['improvement']['ndcg_delta']:>+10.4f}")
    print(f"{'Mean Precision@' + str(k):<25} {agg['embedding_only']['mean_precision@k']:>15.4f} "
          f"{agg['reranker']['mean_precision@k']:>15.4f} {agg['improvement']['precision_delta']:>+10.4f}")

    print(f"\nPer-Brief Results (n={agg['n_briefs']}):")
    print("-" * 65)
    for brief_result in results["per_brief"]:
        brand = brief_result["brand"]
        emb = brief_result["embedding_only"]
        rr = brief_result["reranker"]
        print(f"  {brand:<20} NDCG: {emb['ndcg@k']:.3f} → {rr['ndcg@k']:.3f}  "
              f"P@{k}: {emb['precision@k']:.3f} → {rr['precision@k']:.3f}")
