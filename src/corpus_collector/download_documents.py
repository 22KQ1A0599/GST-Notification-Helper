
import csv
import requests

from pathlib import Path
from urllib.parse import urlparse, unquote


PROJECT_DIR = Path(__file__).resolve().parents[2]

METADATA_FILE = (
    PROJECT_DIR
    / "data"
    / "metadata"
    / "discovered_documents.csv"
)

PDF_FOLDER = PROJECT_DIR / "data" / "raw" / "pdf"

FAILED_FILE = (
    PROJECT_DIR
    / "data"
    / "metadata"
    / "download_failures.csv"
)


def get_filename(url, index):
    filename = Path(
        unquote(urlparse(url).path)
    ).name

    if not filename.lower().endswith(".pdf"):
        filename = f"document_{index}.pdf"

    return filename


def download_document(session, url, destination):
    response = session.get(
        url,
        timeout=60,
        stream=True
    )

    response.raise_for_status()

    # Verify PDF signature before saving
    first_chunk = next(
        response.iter_content(chunk_size=1024),
        b""
    )

    if not first_chunk.startswith(b"%PDF-"):
        raise ValueError("Downloaded content is not a valid PDF")

    with open(destination, "wb") as file:
        file.write(first_chunk)

        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                file.write(chunk)

    return destination.stat().st_size


def main():
    PDF_FOLDER.mkdir(parents=True, exist_ok=True)

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        documents = list(csv.DictReader(file))

    session = requests.Session()

    session.headers.update({
        "User-Agent": "T14-GST-Corpus-Research/1.0"
    })

    failed = []
    downloaded = 0
    skipped = 0

    print(f"Total documents: {len(documents)}")

    for index, document in enumerate(documents, start=1):
        url = document["source_url"].strip()

        if not url:
            continue

        filename = get_filename(url, index)
        destination = PDF_FOLDER / filename

        if destination.exists() and destination.stat().st_size > 0:
            print(f"[SKIP] {filename}")
            skipped += 1
            continue

        try:
            size = download_document(
                session,
                url,
                destination
            )

            print(f"[DOWNLOADED] {filename} ({size} bytes)")
            downloaded += 1

        except Exception as error:
            if destination.exists():
                destination.unlink()

            print(f"[FAILED] {url}: {error}")

            failed.append({
                "document_number": document["document_number"],
                "title": document["title"],
                "source_url": url,
                "error": str(error)
            })

    if failed:
        with open(
            FAILED_FILE,
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "document_number",
                    "title",
                    "source_url",
                    "error"
                ]
            )

            writer.writeheader()
            writer.writerows(failed)

    print("\nDOWNLOAD SUMMARY")
    print("-----------------------")
    print(f"Downloaded: {downloaded}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {len(failed)}")
    print(f"PDF folder: {PDF_FOLDER}")


if __name__ == "__main__":
    main()
