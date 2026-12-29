
import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

METADATA_FILE = (
    PROJECT_DIR
    / "data"
    / "metadata"
    / "notifications_metadata.csv"
)


def load_metadata():
    metadata = {}

    with open(METADATA_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            metadata[row["document_id"]] = row

    return metadata


def attach_metadata(document_id, chunk_id, chunk_text, metadata):
    document = metadata.get(document_id)

    if document is None:
        return None

    return {
        "document_id": document_id,
        "notification_number": document["notification_number"],
        "issue_date": document["issue_date"],
        "effective_date": document["effective_date"],
        "source_url": document["source_url"],
        "chunk_id": chunk_id,
        "chunk_text": chunk_text
    }


if __name__ == "__main__":
    metadata = load_metadata()

    sample = attach_metadata(
        "DOC-010",
        "DOC-010-CHUNK-001",
        "The e-invoicing threshold was reduced to 10 crore.",
        metadata
    )

    print("Document metadata:")
    print(sample)
