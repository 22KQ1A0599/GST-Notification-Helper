from fastembed import TextEmbedding
from vector_store import get_client, search_chunks

# Load the same embedding model used for our documents
model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

# Test query
query = "What is the procedure for GST registration?"

# Convert query into a 384-dimensional vector
query_vector = list(model.embed([query]))[0]

# Connect to Qdrant
client = get_client()

try:
    results = search_chunks(
        client,
        query_vector,
        limit=5
    )

    print("\nDENSE RETRIEVAL RESULTS")
    print("=" * 60)

    for rank, result in enumerate(results, start=1):
        payload = result.payload

        print(f"\nRank: {rank}")
        print(f"Score: {result.score:.4f}")
        print(f"Document: {payload.get('document_number')}")
        print(f"Title: {payload.get('title')}")
        print(f"Text: {payload.get('chunk_text')[:500]}")
        print(f"Source: {payload.get('source_url')}")

finally:
    client.close()