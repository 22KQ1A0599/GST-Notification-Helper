
import json
from pathlib import Path

from fastembed import TextEmbedding


PROJECT_DIR = Path(__file__).resolve().parent.parent

# New GST-aware structured records
CHUNK_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "chunked_gst"
    / "chunk_records_gst.jsonl"
)

# Separate output file - old embeddings remain safe
EMBEDDING_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "chunked_gst"
    / "chunk_embeddings_gst.jsonl"
)

MODEL_NAME = "BAAI/bge-small-en-v1.5"
BATCH_SIZE = 32


def main():

    print("Loading GST-aware structured chunk records...")

    records = []

    with open(CHUNK_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    print(f"Total chunks loaded: {len(records)}")

    if not records:
        print("No chunks found.")
        return

    print(f"\nLoading embedding model: {MODEL_NAME}")

    model = TextEmbedding(model_name=MODEL_NAME)

    total_processed = 0
    vector_dimensions = None

    with open(EMBEDDING_FILE, "w", encoding="utf-8") as output:

        for start in range(0, len(records), BATCH_SIZE):

            batch = records[start:start + BATCH_SIZE]

            texts = [
                record["chunk_text"]
                for record in batch
            ]

            vectors = list(model.embed(texts))

            for record, vector in zip(batch, vectors):

                embedding = vector.tolist()

                if vector_dimensions is None:
                    vector_dimensions = len(embedding)

                result = {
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
                    "local_filename": record["local_filename"],
                    "embedding": embedding
                }

                output.write(
                    json.dumps(result, ensure_ascii=False) + "\n"
                )

                total_processed += 1

            print(
                f"Embedded {total_processed}/{len(records)} chunks"
            )

    print("\nGST-AWARE EMBEDDING SUMMARY")
    print("---------------------------")
    print("Total chunks:", len(records))
    print("Successfully embedded:", total_processed)
    print("Vector dimensions:", vector_dimensions)
    print("Model:", MODEL_NAME)
    print("Output:", EMBEDDING_FILE)


if __name__ == "__main__":
    main()
