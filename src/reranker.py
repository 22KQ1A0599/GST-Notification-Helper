
from fastembed.rerank.cross_encoder import TextCrossEncoder

MODEL_NAME = "Xenova/ms-marco-MiniLM-L-6-v2"


def rerank_results(query, documents, top_k=5):
    if not documents:
        return []

    reranker = TextCrossEncoder(model_name=MODEL_NAME)

    scores = list(reranker.rerank(query, documents))

    ranked = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return ranked[:top_k]


def rerank_hybrid_results(query, hybrid_results, top_k=5):
    if not hybrid_results:
        return []

    documents = [
        item["record"]["chunk_text"]
        for item in hybrid_results
    ]

    reranker = TextCrossEncoder(model_name=MODEL_NAME)
    scores = list(reranker.rerank(query, documents))

    ranked_candidates = sorted(
        zip(hybrid_results, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        {
            "record": candidate["record"],
            "rerank_score": float(score),
            "rrf_score": float(candidate["score"])
        }
        for candidate, score in ranked_candidates[:top_k]
    ]
if __name__ == "__main__":
    from fastembed import TextEmbedding
    from bm25_retriever import BM25Retriever, load_documents
    from vector_store import get_client, search_chunks
    from hybrid_retriever import reciprocal_rank_fusion

    query = "What is the procedure for GST registration?"

    print("\nGST RERANKER RESULTS")
    print("=" * 60)

    # 1. BM25 retrieval
    records = load_documents()
    bm25 = BM25Retriever(records)
    bm25_results = bm25.search(query, top_k=10)

    # 2. Dense retrieval
    model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    query_embedding = list(model.embed([query]))[0]

    client = get_client()

    try:
        dense_results = search_chunks(
            client, query_embedding, limit=10
        )

        # 3. Hybrid retrieval
        hybrid_results = reciprocal_rank_fusion(
            bm25_results, dense_results
        )

        # 4. Reranking
        results = rerank_hybrid_results(
            query, hybrid_results, top_k=5
        )

        # 5. Display results
        for rank, item in enumerate(results, start=1):
            record = item["record"]

            print(f"\nRank: {rank}")
            print(f"Rerank Score: {item['rerank_score']:.4f}")
            print(f"RRF Score: {item['rrf_score']:.5f}")
            print(f"Document: {record['document_number']}")
            print(f"Page: {record['page_number']}")
            print(f"Chunk ID: {record['chunk_id']}")
            print(f"Text: {record['chunk_text'][:400]}")
            print(f"Source: {record['source_url']}")

    finally:
        client.close()