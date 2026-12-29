
import sys
import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from retrieval_pipeline import retrieve
from graph_retriever import graph_search


EVAL_FILE = BASE_DIR / "data/evaluation/retrieval_eval.json"
OUTPUT_DIR = BASE_DIR / "data/evaluation"

TOP_K = 5


def load_questions():
    with open(EVAL_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_document_id(item, graph_mode=False):

    if graph_mode:
        return item.get("document_id", "")

    record = item.get("record", item)
    return record.get("document_id", "")


def unique_documents(results, graph_mode=False):

    documents = []
    seen = set()

    for item in results:

        doc_id = get_document_id(item, graph_mode)

        if doc_id and doc_id not in seen:
            seen.add(doc_id)
            documents.append(doc_id)

        if len(documents) == TOP_K:
            break

    return documents


def calculate_metrics(questions, method):

    rows = []
    question_metrics = []

    for question in questions:

        qid = question["question_id"]
        query = question["query"]
        relevant_ids = set(question["relevant_document_ids"])

        if method == "Naive RAG":

            raw_results = retrieve(query, top_k=20)
            retrieved_ids = unique_documents(raw_results)

        else:

            raw_results, error = graph_search(query, top_k=20)

            if error:
                print(f"GraphRAG error for {qid}: {error}")
                raw_results = []

            retrieved_ids = unique_documents(
                raw_results,
                graph_mode=True
            )

        relevant_flags = [
            doc_id in relevant_ids for doc_id in retrieved_ids
        ]

        relevant_count = sum(relevant_flags)

        precision = relevant_count / TOP_K

        recall = (
            relevant_count / len(relevant_ids)
            if relevant_ids else 0
        )

        reciprocal_rank = 0

        for rank, is_relevant in enumerate(relevant_flags, start=1):
            if is_relevant:
                reciprocal_rank = 1 / rank
                break

        question_metrics.append({
            "precision": precision,
            "recall": recall,
            "rr": reciprocal_rank
        })

        for rank, doc_id in enumerate(retrieved_ids, start=1):

            rows.append({
                "method": method,
                "question_id": qid,
                "query": query,
                "rank": rank,
                "document_id": doc_id,
                "is_relevant": doc_id in relevant_ids
            })

        print(
            f"{method} | {qid} | "
            f"Relevant: {relevant_count}/{TOP_K}"
        )

    metrics_df = pd.DataFrame(question_metrics)

    summary = {
        "Method": method,
        "Precision@5": metrics_df["precision"].mean(),
        "Recall@5": metrics_df["recall"].mean(),
        "MRR": metrics_df["rr"].mean()
    }

    return summary, rows


def main():

    questions = load_questions()

    print(f"Total evaluation questions: {len(questions)}")
    print("Starting comparison...\n")

    naive_summary, naive_rows = calculate_metrics(
        questions,
        "Naive RAG"
    )

    print("\nNaive RAG evaluation completed.\n")

    graph_summary, graph_rows = calculate_metrics(
        questions,
        "GraphRAG"
    )

    comparison = pd.DataFrame([
        naive_summary,
        graph_summary
    ])

    results = pd.DataFrame(naive_rows + graph_rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    comparison.to_csv(
        OUTPUT_DIR / "rag_comparison_metrics.csv",
        index=False
    )

    results.to_csv(
        OUTPUT_DIR / "rag_comparison_results.csv",
        index=False
    )

    print("\n========== RAG COMPARISON ==========\n")
    print(comparison.to_string(index=False))

    print("\nSaved files:")
    print("data/evaluation/rag_comparison_metrics.csv")
    print("data/evaluation/rag_comparison_results.csv")


if __name__ == "__main__":
    main()
