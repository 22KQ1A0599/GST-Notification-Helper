
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

CLEANED_DIR = PROJECT_DIR / "data" / "processed" / "cleaned"

# Separate output folder: protects existing chunks
CHUNKED_DIR = PROJECT_DIR / "data" / "processed" / "chunked_gst"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def split_long_paragraph(paragraph):
    """Split a paragraph only when it exceeds the chunk limit."""

    words = paragraph.split()
    pieces = []

    start = 0

    while start < len(words):
        end = start + CHUNK_SIZE
        pieces.append(" ".join(words[start:end]))

        if end >= len(words):
            break

        start = end - CHUNK_OVERLAP

    return pieces


def get_pages(text):
    """Extract page numbers and page contents."""

    pattern = r"--- Page (\d+) ---"
    matches = list(re.finditer(pattern, text))

    if not matches:
        return [(1, text.strip())]

    pages = []

    for index, match in enumerate(matches):
        start = match.end()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        page_number = int(match.group(1))
        page_text = text[start:end].strip()

        if page_text:
            pages.append((page_number, page_text))

    return pages


def split_page_into_chunks(page_text, page_number):
    """Create chunks while preserving page and paragraph structure."""

    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", page_text)
        if p.strip()
    ]

    chunks = []
    current_paragraphs = []
    current_words = 0

    for paragraph in paragraphs:

        paragraph_words = len(paragraph.split())

        # Handle paragraphs larger than the chunk limit
        if paragraph_words > CHUNK_SIZE:

            if current_paragraphs:
                chunks.append(
                    (page_number, "\n\n".join(current_paragraphs))
                )
                current_paragraphs = []
                current_words = 0

            for piece in split_long_paragraph(paragraph):
                chunks.append((page_number, piece))

            continue

        # Start a new chunk if adding this paragraph exceeds limit
        if current_words + paragraph_words > CHUNK_SIZE:

            chunks.append(
                (page_number, "\n\n".join(current_paragraphs))
            )

            # Keep recent text as overlap
            overlap_paragraphs = []
            overlap_words = 0

            for previous in reversed(current_paragraphs):
                count = len(previous.split())

                if overlap_words + count > CHUNK_OVERLAP:
                    break

                overlap_paragraphs.insert(0, previous)
                overlap_words += count

            current_paragraphs = overlap_paragraphs
            current_words = overlap_words

        current_paragraphs.append(paragraph)
        current_words += paragraph_words

    if current_paragraphs:
        chunks.append(
            (page_number, "\n\n".join(current_paragraphs))
        )

    return chunks


def split_into_chunks(text):
    """Create page-aware chunks from a GST document."""

    pages = get_pages(text)
    all_chunks = []

    for page_number, page_text in pages:
        page_chunks = split_page_into_chunks(
            page_text,
            page_number
        )

        all_chunks.extend(page_chunks)

    return all_chunks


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

            with output_path.open("w", encoding="utf-8") as file:

                for index, (page_number, chunk) in enumerate(
                    chunks, start=1
                ):

                    file.write(f"\n--- Chunk {index} ---\n")
                    file.write(f"Source Page: {page_number}\n")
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

            print(f"[FAILED] {file_path.name}: {error}")

    print("\nGST-AWARE CHUNKING SUMMARY")
    print("--------------------------")
    print(f"Total files: {len(text_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total chunks: {total_chunks}")
    print(f"Maximum chunk size: {CHUNK_SIZE} words")
    print(f"Target overlap: {CHUNK_OVERLAP} words")
    print(f"Output folder: {CHUNKED_DIR}")


if __name__ == "__main__":
    main()
