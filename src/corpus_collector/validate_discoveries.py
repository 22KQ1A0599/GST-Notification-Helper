
import csv
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse

PROJECT_DIR = Path(__file__).resolve().parents[2]

CSV_FILE = (
    PROJECT_DIR
    / "data"
    / "metadata"
    / "discovered_documents.csv"
)


def main():
    with open(CSV_FILE, "r", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    print("\nCORPUS DISCOVERY VALIDATION")
    print("-" * 40)

    print("Total records:", len(records))

    # Check missing important fields
    required_fields = [
        "title",
        "document_number",
        "issue_date",
        "source_url"
    ]

    for field in required_fields:
        missing = sum(
            1 for row in records
            if not row.get(field, "").strip()
        )
        print(f"Missing {field}: {missing}")

    # Count source domains
    domains = Counter(
        urlparse(row["source_url"]).netloc
        for row in records
        if row.get("source_url")
    )

    print("\nSource domains:")
    for domain, count in domains.items():
        print(f"{domain}: {count}")

    # Find repeated document numbers
    numbers = Counter(
        row["document_number"].strip().lower()
        for row in records
        if row.get("document_number", "").strip()
    )

    duplicates = {
        number: count
        for number, count in numbers.items()
        if count > 1
    }

    print("\nRepeated document numbers:", len(duplicates))

    for number, count in list(duplicates.items())[:10]:
        print(number, ":", count)

    # Display sample records
    print("\nFirst five records:")
    for row in records[:5]:
        print(
            row["document_number"],
            "|",
            row["issue_date"],
            "|",
            row["title"],
            "|",
            row["source_url"]
        )


if __name__ == "__main__":
    main()
