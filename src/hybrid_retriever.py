
from bm25_retriever import BM25Retriever, load_documents
from fastembed import TextEmbedding
from vector_store import get_client, search_chunks


EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"


def reciprocal_rank_fusion(bm25_results, dense_results, k=60):
    combined = {}

    # BM25 ranking
    for rank, record in enumerate(bm25_results, start=1):
        chunk_id = record["chunk_id"]

        if chunk_id not in combined:
            combined[chunk_id] = {
                "score": 0.0,
                "record": record
            }

        combined[chunk_id]["score"] += 1 / (k + rank)

    # Dense ranking
    for rank, result in enumerate(dense_results, start=1):
        payload = result.payload
        chunk_id = payload["chunk_id"]

        if chunk_id not in combined:
            combined[chunk_id] = {
                "score": 0.0,
                "record": payload
            }

        combined[chunk_id]["score"] += 1 / (k + rank)

    return sorted(
        combined.values(),
        key=lambda item: item["score"],
        reverse=True
    )


if __name__ == "__main__":
    query = "What is the procedure for GST registration?"

    records = load_documents()
    print("Total GST-aware chunks:", len(records))

    bm25 = BM25Retriever(records)
    bm25_results = bm25.search(query, top_k=10)

    embedding_model = TextEmbedding(
        model_name=EMBEDDING_MODEL
    )

    query_embedding = list(
        embedding_model.embed([query])
    )[0]

    client = get_client()

    try:
        dense_results = search_chunks(
            client,
            query_embedding,
            limit=10
        )

        hybrid_results = reciprocal_rank_fusion(
            bm25_results,
            dense_results
        )

        print("\nHYBRID RETRIEVAL RESULTS")
        print("=" * 60)

        for rank, result in enumerate(hybrid_results[:5], start=1):
            record = result["record"]

            print(f"\nRank: {rank}")
            print(f"RRF Score: {result['score']:.5f}")
            print(f"Document: {record.get('document_number')}")
            print(f"Page: {record.get('page_number')}")
            print(f"Title: {record.get('title')}")
            print(f"Chunk ID: {record.get('chunk_id')}")
            print(f"Text: {record.get('chunk_text', '')[:400]}")
            print(f"Source: {record.get('source_url')}")

    finally:
        client.close()
