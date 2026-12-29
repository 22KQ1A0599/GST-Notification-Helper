
import json
import uuid
from pathlib import Path

from qdrant_client import QdrantClient

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "data" / "qdrant"

EMBEDDING_FILE = (
    PROJECT_DIR / "data" / "processed"
    / "chunked" / "chunk_embeddings.jsonl"
)

COLLECTION_NAME = "t14_notifications"


def main():
    expected_ids = set()

    with open(EMBEDDING_FILE, "r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            point_id = str(
                uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    record["chunk_id"]
                )
            )

            expected_ids.add(point_id)

    client = QdrantClient(path=str(DB_PATH))

    try:
        points, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=1000,
            with_payload=True,
            with_vectors=False
        )

        stored_ids = {str(point.id) for point in points}

        extra_points = stored_ids - expected_ids
        missing_points = expected_ids - stored_ids

        print("\nQDRANT AUDIT SUMMARY")
        print("--------------------")
        print("Expected points:", len(expected_ids))
        print("Stored points:", len(stored_ids))
        print("Extra points:", len(extra_points))
        print("Missing points:", len(missing_points))

        if extra_points:
            print("\nEXTRA POINT DETAILS")

            for point in points:
                if str(point.id) in extra_points:
                    print("Qdrant Point ID:", point.id)
                    print(
                        "Document ID:",
                        point.payload.get("document_id")
                    )
                    print(
                        "Text:",
                        point.payload.get("chunk_text", "")[:100]
                    )
                    print("--------------------")

    finally:
        client.close()


if __name__ == "__main__":
    main()
