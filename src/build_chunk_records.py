
import csv
import json
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

METADATA_FILE = (
    PROJECT_DIR / "data" / "metadata" / "corpus_metadata.csv"
)

# Read the new GST-aware chunks
CHUNK_FOLDER = (
    PROJECT_DIR / "data" / "processed" / "chunked_gst"
)

# Save records separately to protect the old records
OUTPUT_FILE = CHUNK_FOLDER / "chunk_records_gst.jsonl"


def read_chunks(file_path):
    text = file_path.read_text(encoding="utf-8")

    pattern = (
        r"--- Chunk (\d+) ---\s*"
        r"Source Page:\s*(\d+)\s*"
        r"(.*?)(?=--- Chunk \d+ ---|\Z)"
    )

    matches = re.findall(pattern, text, flags=re.DOTALL)

    return [
        (int(number), int(page_number), content.strip())
        for number, page_number, content in matches
        if content.strip()
    ]


def main():

    with open(
        METADATA_FILE, "r", encoding="utf-8-sig", newline=""
    ) as file:
        documents = list(csv.DictReader(file))

    total_chunks = 0
    matched_documents = 0
    missing_files = []
    missing_page_references = 0

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:

        for document in documents:

            filename = Path(document["local_filename"]).stem

            chunk_file = (
                CHUNK_FOLDER / f"{filename}_cleaned_chunks.txt"
                        )

            if not chunk_file.exists():
                missing_files.append(document["document_id"])
                continue

            chunks = read_chunks(chunk_file)

            if chunks:
                matched_documents += 1

            for number, page_number, chunk_text in chunks:

                record = {
                    "document_id": document["document_id"],
                    "chunk_id": (
                        f"{document['document_id']}-CHUNK-{number:03d}"
                    ),
                    "chunk_text": chunk_text,
                    "page_number": page_number,
                    "document_number": document["document_number"],
                    "issue_date": document["issue_date"],
                    "effective_date": document["effective_date"],
                    "category": document["category"],
                    "title": document["title"],
                    "source_url": document["source_url"],
                    "local_filename": document["local_filename"]
                }

                if not page_number:
                    missing_page_references += 1

                output.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

                total_chunks += 1

    print("\nGST-AWARE CHUNK RECORD SUMMARY")
    print("--------------------------------")
    print("Metadata documents:", len(documents))
    print("Documents with chunks:", matched_documents)
    print("Total structured chunks:", total_chunks)
    print("Missing chunk files:", len(missing_files))
    print("Missing page references:", missing_page_references)
    print("Output:", OUTPUT_FILE)

    if missing_files:
        print("Missing document IDs:", missing_files)


if __name__ == "__main__":
    main()
