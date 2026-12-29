
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

CLEANED_DIR = (
    PROJECT_DIR / "data" / "processed" / "cleaned"
)

CHUNKED_DIR = (
    PROJECT_DIR / "data" / "processed" / "chunked"
)

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def split_into_chunks(text):
    """Split text into overlapping chunks."""

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):

        end = start + CHUNK_SIZE

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main():

    CHUNKED_DIR.mkdir(parents=True, exist_ok=True)

    text_files = list(CLEANED_DIR.glob("*_cleaned.txt"))

    if not text_files:
        print("No cleaned text files found.")
        return

    total_chunks = 0
    successful = 0
    failed = 0

    print(f"Total cleaned files: {len(text_files)}")

    for file_path in text_files:

        try:
            text = file_path.read_text(encoding="utf-8")

            chunks = split_into_chunks(text)

            output_path = (
                CHUNKED_DIR /
                f"{file_path.stem}_chunks.txt"
            )

            with output_path.open(
                "w", encoding="utf-8"
            ) as file:

                for index, chunk in enumerate(
                    chunks, start=1
                ):

                    file.write(
                        f"\n--- Chunk {index} ---\n"
                    )

                    file.write(chunk)
                    file.write("\n")

            total_chunks += len(chunks)
            successful += 1

            print(
                f"[SUCCESS] {file_path.name}: "
                f"{len(chunks)} chunks"
            )

        except Exception as error:

            failed += 1

            print(
                f"[FAILED] {file_path.name}: {error}"
            )

    print("\nCHUNKING SUMMARY")
    print("----------------")
    print(f"Total files: {len(text_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total chunks: {total_chunks}")
    print(f"Chunk size: {CHUNK_SIZE} words")
    print(f"Chunk overlap: {CHUNK_OVERLAP} words")
    print(f"Output folder: {CHUNKED_DIR}")


if __name__ == "__main__":
    main()
