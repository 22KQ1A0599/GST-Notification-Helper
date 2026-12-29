
import csv
import re
import shutil
import requests

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from source_config import SOURCES


PROJECT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "metadata"
    / "discovered_documents.csv"
)

DATE_PATTERN = re.compile(r"^\d{2}[-/]\d{2}[-/]\d{4}$")


def discover_documents(source):
    print(f"\nChecking: {source['name']}")

    response = requests.get(
        source["url"],
        headers={"User-Agent": "T14-GST-Corpus-Research/1.0"},
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    discovered = []

    for table in soup.find_all("table"):
        for row in table.find_all("tr"):
            cells = row.find_all(["td", "th"], recursive=False)

            if len(cells) < 5:
                continue

            document_number = cells[0].get_text(" ", strip=True)

            # English PDF link is in the second column
            english_link = cells[1].find("a", href=True)

            if not english_link:
                continue

            # Find the date wherever it appears in the row
            issue_date = ""

            for cell in cells:
                cell_text = cell.get_text(" ", strip=True)

                if DATE_PATTERN.match(cell_text):
                    issue_date = cell_text
                    break

            # Subject is the last cell
            subject = cells[-1].get_text(" ", strip=True)

            if not subject:
                continue

            # Skip table headings
            if document_number.lower() in {
                "order no.",
                "circular no.",
                "document number"
            }:
                continue

            document_url = urljoin(
                source["url"],
                english_link["href"]
            )

            link_text = english_link.get_text(" ", strip=True)

            discovered.append({
                "title": subject,
                "document_number": document_number,
                "issue_date": issue_date,
                "category": source["category"],
                "source_organization": source["organization"],
                "source_url": document_url,
                "source_page": source["url"],
                "source_format": "PDF",
                "link_text": link_text,
                "verification_status": "Pending review"
            })

    return discovered


def save_results(documents):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "title",
        "document_number",
        "issue_date",
        "category",
        "source_organization",
        "source_url",
        "source_page",
        "source_format",
        "link_text",
        "verification_status"
    ]

    # Back up the existing CSV before modifying it
    if OUTPUT_FILE.exists():
        backup_file = OUTPUT_FILE.with_suffix(".csv.bak")

        if not backup_file.exists():
            shutil.copy2(OUTPUT_FILE, backup_file)
            print(f"Backup created: {backup_file}")

    # Preserve existing records and update matching URLs
    existing = {}

    if OUTPUT_FILE.exists():
        with open(
            OUTPUT_FILE,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            for row in csv.DictReader(file):
                if row.get("source_url"):
                    existing[row["source_url"]] = row

    for document in documents:
        existing[document["source_url"]] = document

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(existing.values())

    print(f"\nNewly discovered records: {len(documents)}")
    print(f"Unique catalogue records: {len(existing)}")
    print(f"Saved to: {OUTPUT_FILE}")


def main():
    all_documents = []

    for source in SOURCES:
        try:
            documents = discover_documents(source)
            all_documents.extend(documents)

            print(f"Found {len(documents)} records.")

        except requests.RequestException as error:
            print(f"Source request failed: {error}")

    if all_documents:
        save_results(all_documents)
    else:
        print("No documents discovered. Check the source or page structure.")


if __name__ == "__main__":
    main()
