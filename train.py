"""Train the re-ranker model and generate embeddings.

Run this once before launching the Streamlit app:
    python train.py

Steps:
1. Generate synthetic data (if not already in DB)
2. Compute influencer embeddings
3. Generate training data for the re-ranker
4. Train XGBRanker
5. Save model to disk
6. Run evaluation comparison
"""

import numpy as np

from src.data.briefs import get_all_briefs
from src.data.generator import generate_dataset
from src.data.store import count, get_connection, init_db, save_many, load_all
from src.matching.candidate_generator import generate_candidates
from src.matching.embedder import encode_brief, encode_influencers, save_embeddings
from src.matching.feature_engineer import compute_feature_matrix
from src.matching.pipeline import MatchingPipeline
from src.matching.reranker import Reranker, generate_synthetic_labels
from src.evaluation.experiments import run_comparison, print_comparison


def main():
    print("=" * 60)
    print("INFLUENCER INTELLIGENCE ENGINE — Training Pipeline")
    print("=" * 60)

    # Step 1: Generate data
    conn = get_connection()
    init_db(conn)

    if count(conn) == 0:
        print("\n[1/5] Generating 500 synthetic influencer profiles...")
        dataset = generate_dataset(500)
        save_many(conn, dataset)
        print(f"  ✓ Stored {count(conn)} influencers in SQLite")
    else:
        print(f"\n[1/5] Found {count(conn)} existing influencers in DB")

    influencers = load_all(conn)
    conn.close()

    # Step 2: Compute embeddings
    print("\n[2/5] Computing influencer embeddings (this may take a moment on first run)...")
    embeddings = encode_influencers(influencers)
    save_embeddings(embeddings, "influencer_embeddings.npy")
    print(f"  ✓ Computed and cached {embeddings.shape[0]} embeddings (dim={embeddings.shape[1]})")

    # Step 3: Generate training data
    print("\n[3/5] Generating training data for re-ranker...")
    briefs = get_all_briefs()

    all_features = []
    all_labels = []
    group_sizes = []

    for brief in briefs:
        brief_embedding = encode_brief(brief)
        candidates = generate_candidates(
            brief_embedding=brief_embedding,
            influencer_embeddings=embeddings,
            influencers=influencers,
            top_k=100,
            min_followers=brief.min_followers,
            max_followers=brief.max_followers,
        )

        if not candidates:
            continue

        feature_matrix, _ = compute_feature_matrix(brief, candidates)
        labels = generate_synthetic_labels(feature_matrix, seed=hash(brief.id) % 10000)

        all_features.append(feature_matrix)
        all_labels.append(labels)
        group_sizes.append(len(candidates))

    X = np.vstack(all_features)
    y = np.concatenate(all_labels)
    print(f"  ✓ Generated {len(X)} training samples across {len(group_sizes)} queries")
    print(f"  Label distribution: {dict(zip(*np.unique(y, return_counts=True)))}")

    # Step 4: Train re-ranker
    print("\n[4/5] Training XGBRanker...")

    # 80/20 split by queries
    n_train = int(len(group_sizes) * 0.8)
    train_sizes = group_sizes[:n_train]
    val_sizes = group_sizes[n_train:]

    train_end = sum(train_sizes)
    X_train, X_val = X[:train_end], X[train_end:]
    y_train, y_val = y[:train_end], y[train_end:]

    reranker = Reranker()
    info = reranker.train(
        features=X_train,
        labels=y_train,
        group_sizes=train_sizes,
        val_features=X_val,
        val_labels=y_val,
        val_group_sizes=val_sizes,
    )
    reranker.save()
    print(f"  ✓ Model trained (n_estimators={info['n_estimators']}, max_depth={info['max_depth']})")
    print(f"  Feature importances: {reranker.feature_importances}")

    # Step 5: Evaluation
    print("\n[5/5] Running evaluation...")
    pipeline = MatchingPipeline(influencers, reranker)
    pipeline.influencer_embeddings = embeddings

    results = run_comparison(pipeline, briefs, k=10)
    print_comparison(results)

    print("\n" + "=" * 60)
    print("Training complete! Run the app with: streamlit run app/main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
