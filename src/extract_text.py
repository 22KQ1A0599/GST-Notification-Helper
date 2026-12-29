
from pathlib import Path
import pymupdf

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_DIR / "data" / "raw" / "pdf"

PROCESSED_DIR = (
    PROJECT_DIR / "data" / "processed" / "extracted"
)


def extract_pdf_text(pdf_path):
    """Extract text from every page of a PDF."""

    extracted_pages = []

    with pymupdf.open(pdf_path) as document:

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text()

            extracted_pages.append(
                f"\n--- Page {page_number} ---\n{page_text}"
            )

    return "\n".join(extracted_pages)


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Find all PDFs inside the raw PDF folder
    pdf_files = list(RAW_DIR.rglob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in data/raw/pdf/")
        return

    successful = 0
    failed = 0
    empty_text = 0

    print(f"Total PDF files found: {len(pdf_files)}")

    for pdf_path in pdf_files:

        try:
            text = extract_pdf_text(pdf_path)

            output_path = (
                PROCESSED_DIR / f"{pdf_path.stem}.txt"
            )

            output_path.write_text(
                text,
                encoding="utf-8"
            )

            if not text.strip():
                empty_text += 1
                print(f"[WARNING] No text: {pdf_path.name}")
            else:
                successful += 1
                print(f"[SUCCESS] {pdf_path.name}")

        except Exception as error:
            failed += 1
            print(f"[FAILED] {pdf_path.name}: {error}")

    print("\nTEXT EXTRACTION SUMMARY")
    print("-----------------------")
    print(f"Total PDFs: {len(pdf_files)}")
    print(f"Successful: {successful}")
    print(f"Empty text: {empty_text}")
    print(f"Failed: {failed}")
    print(f"Output folder: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
