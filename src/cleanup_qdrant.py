
from pathlib import Path

from qdrant_client import QdrantClient, models

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "qdrant"

COLLECTION_NAME = "t14_notifications"

TEST_POINT_IDS = [
    1,
    2,
    3,
    4,
    "ff4436c1-bbf5-5794-8dc0-a2874fc32535"
]


def main():
    client = QdrantClient(path=str(DB_PATH))

    try:
        client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=models.PointIdsList(
                points=TEST_POINT_IDS
            ),
            wait=True
        )

        remaining = client.count(
            collection_name=COLLECTION_NAME,
            exact=True
        ).count

        print("\nQDRANT CLEANUP SUMMARY")
        print("----------------------")
        print("Test points targeted:", len(TEST_POINT_IDS))
        print("Remaining points:", remaining)

    finally:
        client.close()


if __name__ == "__main__":
    main()
