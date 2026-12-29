
import json
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models


PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "qdrant"

EMBEDDING_FILE = (
    PROJECT_DIR / "data" / "processed" /
    "chunked_gst" / "chunk_embeddings_gst.jsonl"
)

COLLECTION_NAME = "t14_notifications_gst"
VECTOR_SIZE = 384
BATCH_SIZE = 64


def get_client():
    DB_PATH.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(DB_PATH))


def create_collection(client):
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )
        print("New GST Qdrant collection created.")
    else:
        print("GST Qdrant collection already exists.")


def load_embedding_records():
    records = []

    with open(EMBEDDING_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def store_records(client, records):
    total_stored = 0

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]
        points = []

        for record in batch:
            unique_id = str(
                uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    record["chunk_id"]
                )
            )

            points.append(
                models.PointStruct(
                    id=unique_id,
                    vector=record["embedding"],
                    payload={
                        "chunk_id": record["chunk_id"],
                        "document_id": record["document_id"],
                        "chunk_text": record["chunk_text"],
                        "page_number": record["page_number"],
                        "document_number": record["document_number"],
                        "issue_date": record["issue_date"],
                        "effective_date": record["effective_date"],
                        "category": record["category"],
                        "title": record["title"],
                        "source_url": record["source_url"],
                        "local_filename": record["local_filename"]
                    }
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

        total_stored += len(points)
        print(f"Stored {total_stored}/{len(records)} embeddings")

    return total_stored


def search_chunks(client, query_embedding, limit=10):
    if hasattr(query_embedding, "tolist"):
        query_embedding = query_embedding.tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=limit,
        with_payload=True
    ).points

    return results


def main():
    client = get_client()

    try:
        create_collection(client)

        print("\nLoading GST-aware embeddings...")
        records = load_embedding_records()

        print("Total embedding records:", len(records))

        if not records:
            raise ValueError("No embedding records found.")

        if len(records) != len({
            record["chunk_id"] for record in records
        }):
            raise ValueError("Duplicate chunk IDs detected.")

        for record in records:
            if len(record["embedding"]) != VECTOR_SIZE:
                raise ValueError(
                    f"Invalid vector dimensions: {record['chunk_id']}"
                )

        total_stored = store_records(client, records)

        collection_count = client.count(
            collection_name=COLLECTION_NAME,
            exact=True
        ).count

        print("\nGST QDRANT STORAGE SUMMARY")
        print("--------------------------")
        print("Input records:", len(records))
        print("Successfully upserted:", total_stored)
        print("Collection points:", collection_count)
        print("Vector dimensions:", VECTOR_SIZE)
        print("Collection:", COLLECTION_NAME)

        if collection_count != len(records):
            print("WARNING: Collection count does not match input records.")
        else:
            print("Validation: PASSED")

    finally:
        client.close()


if __name__ == "__main__":
    main()
