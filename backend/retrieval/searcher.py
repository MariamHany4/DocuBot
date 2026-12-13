
import pandas as pd

from backend.ingestion.vector_db import collection
from backend.core import bm25

def dense_search(query_embedding, top_k=10):

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["metadatas", "documents", "distances"]
    )

    return [
        {
            "id": results["ids"][0][i],
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "rank": results["distances"][0][i]
        }
        for i in range(len(results["ids"][0]))
    ]


def sparse_search(query, top_k=10):

    query_tokens = bm25.tokenize(query)
    if bm25.bm25_model is None:
        return []
    scores = bm25.bm25_model.get_scores(query_tokens)

    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for idx in top_indices:

        if scores[idx] <= 0:
            continue

        record = bm25.corpus_records[idx]

        results.append({
            "id": record["id"],
            "document": record["document"],
            "metadata": record["metadata"],
            "rank": float(scores[idx])
        })

    return results


def reciprocal_rank_fusion(dense_results, sparse_results, k=60):

    scores = {}
    chunks = {}

    for results in [dense_results, sparse_results]:

        for rank, chunk in enumerate(results, start=1):

            chunk_id = chunk["id"]

            scores[chunk_id] = (
                scores.get(chunk_id, 0) +
                1 / (k + rank)
            )

            chunks[chunk_id] = chunk

    final_results = []

    for chunk_id, score in sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    ):

        chunk = chunks[chunk_id].copy()
        chunk["rank"] = score

        final_results.append(chunk)

    return final_results


def hybrid_search(query, query_embedding, top_k=10):

    # Dense retrieval
    dense_results = dense_search(
        query_embedding,
        top_k
    )

    # Sparse retrieval
    sparse_results = sparse_search(
        query,
        top_k
    )

    # Reciprocal Rank Fusion
    final_results = reciprocal_rank_fusion(
        dense_results,
        sparse_results
    )

    return pd.DataFrame(final_results).head(
        top_k
    ).reset_index(drop=True)

