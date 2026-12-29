
from fastembed import TextEmbedding

from bm25_retriever import BM25Retriever, load_documents
from vector_store import get_client, search_chunks
from hybrid_retriever import reciprocal_rank_fusion
from reranker import rerank_hybrid_results


EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"


def retrieve(query, top_k=5):

    if not query or not query.strip():
        raise ValueError("Please provide a valid search query.")

    print("\nLoading GST-aware corpus...")

    records = load_documents()
    print("Total chunks loaded:", len(records))

    # BM25 retrieval
    print("\nRunning BM25 retrieval...")

    bm25 = BM25Retriever(records)
    bm25_results = bm25.search(query, top_k=10)

    print("BM25 results:", len(bm25_results))

    # Dense retrieval
    print("\nRunning dense retrieval...")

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

        print("Dense results:", len(dense_results))

        # Hybrid retrieval
        print("\nCombining BM25 and dense results using RRF...")

        hybrid_results = reciprocal_rank_fusion(
            bm25_results,
            dense_results
        )

        print("Hybrid candidates:", len(hybrid_results))

        # Cross-encoder reranking
        print("\nRunning cross-encoder reranker...")

        final_results = rerank_hybrid_results(
            query,
            hybrid_results,
            top_k=top_k
        )

        return final_results

    finally:
        client.close()


if __name__ == "__main__":

    query = (
        "What is the procedure for revocation "
        "of cancellation of GST registration?"
    )

    results = retrieve(query, top_k=5)

    print("\nFINAL T14 GST RETRIEVAL RESULTS")
    print("=" * 65)

    for rank, result in enumerate(results, start=1):
        record = result["record"]

        print(f"\nRank: {rank}")
        print(f"Reranker Score: {result['rerank_score']:.4f}")
        print(f"RRF Score: {result['rrf_score']:.5f}")
        print(f"Document: {record.get('document_number')}")
        print(f"Page: {record.get('page_number')}")
        print(f"Title: {record.get('title')}")
        print(f"Chunk ID: {record.get('chunk_id')}")
        print(f"Text: {record.get('chunk_text', '')[:500]}")
        print(f"Source: {record.get('source_url')}")
