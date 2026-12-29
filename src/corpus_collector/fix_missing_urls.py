
import csv
import shutil
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]

CSV_FILE = (
    PROJECT_DIR / "data" / "metadata" / "discovered_documents.csv"
)

# Corrected URLs for five documents.
# DOC-0069 is deliberately left unchanged for now.
URL_CORRECTIONS = {
    "122/41/2019-GST":
        "https://gstcouncil.gov.in/sites/default/files/2024-06/circular-cgst-122.pdf",

    "72/46/2018-GST":
        "https://cbic-gst.gov.in/pdf/Circular-72-46-EXPIRED-DRUGS.pdf",

    "15/15/2017-GST":
        "https://www.gstcouncil.gov.in/sites/default/files/2024-06/circularno-15-gst.pdf",

    "14/14/2017-GST":
        "https://gstcouncil.gov.in/sites/default/files/2024-06/circularno-14-gst.pdf",

    "1/1/2017":
        "https://gstcouncil.gov.in/sites/default/files/2024-06/circularno-1-on-proper-officer.pdf"
}


def main():
    backup_file = CSV_FILE.with_suffix(".before_url_fix.csv")

    shutil.copy2(CSV_FILE, backup_file)

    with open(
        CSV_FILE, "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        records = list(reader)

    updated = 0

    for record in records:
        number = record["document_number"].strip()

        if number in URL_CORRECTIONS:
            record["source_url"] = URL_CORRECTIONS[number]
            updated += 1
            print(f"[UPDATED] {number}")

    with open(
        CSV_FILE, "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print("\nURL UPDATE SUMMARY")
    print("------------------")
    print("Updated records:", updated)
    print("Backup:", backup_file)


if __name__ == "__main__":
    main()
