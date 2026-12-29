
import json
import csv
from pathlib import Path

from retrieval_pipeline import retrieve

EVALUATION_FILE = Path("data/evaluation/retrieval_eval.json")
REPORT_FILE = Path("data/evaluation/retrieval_results.csv")

TOP_K = 5


def main():
    with open(EVALUATION_FILE, "r", encoding="utf-8-sig") as file:
        questions = json.load(file)

    total_precision = 0
    total_recall = 0
    total_rr = 0

    report_rows = []

    print("\nT14 RETRIEVAL EVALUATION REPORT")
    print("=" * 70)

    for question in questions:
        query_id = question["question_id"]
        query = question["query"]
        relevant_ids = set(question["relevant_document_ids"])

        print(f"\nQuestion: {query_id}")
        print(f"Query: {query}")

        results = retrieve(query, top_k=TOP_K)

        retrieved_ids = []
        unique_results = []

        # Keep only the first occurrence of each document
        for result in results:
            record = result.get("record", {})
            doc_id = record.get("document_id")

            if doc_id and doc_id not in retrieved_ids:
                retrieved_ids.append(doc_id)
                unique_results.append(result)

        relevant_count = len(set(retrieved_ids[:TOP_K]) & relevant_ids)

        precision = relevant_count / TOP_K
        recall = relevant_count / len(relevant_ids) if relevant_ids else 0

        rr = 0
        for rank, doc_id in enumerate(retrieved_ids[:TOP_K], start=1):
                rr = 1 / rank
                break

        total_precision += precision
        total_recall += recall
        total_rr += rr

        print("Expected:", sorted(relevant_ids))
        print("Retrieved:", retrieved_ids)
        print(f"Precision@{TOP_K}: {precision:.4f}")
        print(f"Recall@{TOP_K}: {recall:.4f}")
        print(f"Reciprocal Rank: {rr:.4f}")

        # Save individual retrieved document rankings
        for rank, result in enumerate(unique_results[:TOP_K], start=1):
            record = result.get("record", {})
            doc_id = record.get("document_id")

            report_rows.append({
                "question_id": query_id,
                "query": query,
                "rank": rank,
                "document_id": doc_id,
                "document_number": record.get("document_number", ""),
                "title": record.get("title", ""),
                "relevant_document_ids": "; ".join(sorted(relevant_ids)),
                "is_relevant": doc_id in relevant_ids,
                "rerank_score": result.get("rerank_score", "")
            })

    count = len(questions)

    if count == 0:
        print("No evaluation questions found.")
        return

    avg_precision = total_precision / count
    avg_recall = total_recall / count
    mrr = total_rr / count

    print("\n" + "=" * 70)
    print("FINAL EVALUATION METRICS")
    print("=" * 70)
    print("Total questions:", count)
    print(f"Average Precision@{TOP_K}: {avg_precision:.4f}")
    print(f"Average Recall@{TOP_K}: {avg_recall:.4f}")
    print(f"Mean Reciprocal Rank: {mrr:.4f}")

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_FILE, "w", newline="", encoding="utf-8-sig") as file:
        if report_rows:
            writer = csv.DictWriter(
                file,
                fieldnames=report_rows[0].keys()
            )
            writer.writeheader()
            writer.writerows(report_rows)

    print("\nDetailed report saved to:", REPORT_FILE)


if __name__ == "__main__":
    main()
