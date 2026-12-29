
import csv
from pathlib import Path
from urllib.parse import urlparse, unquote

PROJECT_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_DIR / "data" / "metadata" / "discovered_documents.csv"
)

PDF_FOLDER = PROJECT_DIR / "data" / "raw" / "pdf"

OUTPUT_FILE = (
    PROJECT_DIR / "data" / "metadata" / "corpus_metadata.csv"
)


def get_filename(url, index):
    filename = Path(
        unquote(urlparse(url).path)
    ).name

    if not filename.lower().endswith(".pdf"):
        filename = f"document_{index}.pdf"

    return filename


def main():
    with open(
        INPUT_FILE, "r", encoding="utf-8-sig", newline=""
    ) as file:
        documents = list(csv.DictReader(file))

    filename_counts = {}

    for index, document in enumerate(documents, start=1):
        url = document["source_url"].strip()
        if url:
            filename = get_filename(url, index)
            filename_counts[filename] = (
                filename_counts.get(filename, 0) + 1
            )

    records = []
    matched = 0
    missing = 0
    collisions = 0

    for index, document in enumerate(documents, start=1):
        url = document["source_url"].strip()
        filename = get_filename(url, index) if url else ""

        pdf_path = PDF_FOLDER / filename

        if filename and filename_counts[filename] > 1:
            status = "Filename collision - review"
            collisions += 1
        elif filename and pdf_path.exists() and pdf_path.stat().st_size > 0:
            status = "Downloaded - pending verification"
            matched += 1
        else:
            status = "PDF missing"
            missing += 1

        records.append({
            "document_id": f"DOC-{index:04d}",
            "document_number": document["document_number"],
            "issue_date": document["issue_date"],
            "category": document["category"],
            "title": document["title"],
            "source_organization": document["source_organization"],
            "source_url": url,
            "local_filename": filename,
            "effective_date": "",
            "verification_status": status
        })

    fieldnames = [
        "document_id",
        "document_number",
        "issue_date",
        "category",
        "title",
        "source_organization",
        "source_url",
        "local_filename",
        "effective_date",
        "verification_status"
    ]

    with open(
        OUTPUT_FILE, "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print("\nCORPUS METADATA SUMMARY")
    print("----------------------")
    print("Catalogue records:", len(records))
    print("Matched PDFs:", matched)
    print("Missing PDFs:", missing)
    print("Filename collisions:", collisions)
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
