
from pathlib import Path
import re

PROJECT_DIR = Path(__file__).resolve().parent.parent

EXTRACTED_DIR = (
    PROJECT_DIR / "data" / "processed" / "extracted"
)

CLEANED_DIR = (
    PROJECT_DIR / "data" / "processed" / "cleaned"
)


def clean_text(text):
    """Clean extracted notification text."""

    # Normalize Windows and other line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around line breaks
    text = re.sub(r" *\n *", "\n", text)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def main():

    CLEANED_DIR.mkdir(parents=True, exist_ok=True)

    # Read extracted text files
    text_files = list(EXTRACTED_DIR.rglob("*.txt"))

    if not text_files:
        print("No extracted text files found.")
        return

    successful = 0
    failed = 0

    print(f"Total extracted files: {len(text_files)}")

    for file_path in text_files:

        try:
            original_text = file_path.read_text(
                encoding="utf-8"
            )

            cleaned = clean_text(original_text)

            output_path = (
                CLEANED_DIR / f"{file_path.stem}_cleaned.txt"
            )

            output_path.write_text(
                cleaned,
                encoding="utf-8"
            )

            successful += 1
            print(f"[SUCCESS] {file_path.name}")

        except Exception as error:
            failed += 1
            print(f"[FAILED] {file_path.name}: {error}")

    print("\nTEXT CLEANING SUMMARY")
    print("---------------------")
    print(f"Total files: {len(text_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Output folder: {CLEANED_DIR}")


if __name__ == "__main__":
    main()
