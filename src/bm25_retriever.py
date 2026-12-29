
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi


BASE_DIR = Path(__file__).resolve().parent.parent

CHUNK_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunked_gst"
    / "chunk_records_gst.jsonl"
)


def tokenize(text):
    return re.findall(r"\b[\w.₹/-]+\b", text.lower())


def load_documents():
    documents = []

    with open(CHUNK_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                documents.append(json.loads(line))

    return documents


class BM25Retriever:

    def __init__(self, records):
        if not records:
            raise ValueError("No documents provided to BM25.")

        self.records = records

        tokenized_documents = [
            tokenize(record["chunk_text"])
            for record in records
        ]

        self.bm25 = BM25Okapi(tokenized_documents)

    def search(self, query, top_k=10):
        tokenized_query = tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)

        ranked_results = sorted(
            enumerate(scores),
            key=lambda item: item[1],
            reverse=True
        )

        results = []

        for index, score in ranked_results[:top_k]:
            record = dict(self.records[index])
            record["score"] = float(score)
            results.append(record)

        return results


if __name__ == "__main__":
    records = load_documents()

    print("Total GST-aware chunks:", len(records))

    retriever = BM25Retriever(records)

    query = "What is the procedure for GST registration?"
    results = retriever.search(query, top_k=5)

    print("\nGST-AWARE BM25 RESULTS")
    print("=" * 60)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print(f"Score: {result['score']:.4f}")
        print(f"Document: {result['document_number']}")
        print(f"Page: {result['page_number']}")
        print(f"Title: {result['title']}")
        print(f"Chunk ID: {result['chunk_id']}")
        print(f"Text: {result['chunk_text'][:400]}")
        print(f"Source: {result['source_url']}")
