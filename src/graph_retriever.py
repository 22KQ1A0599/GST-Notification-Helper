
from pathlib import Path
import re
import math
import networkx as nx
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
GRAPH_FILE = BASE_DIR / "data/processed/graph/gst_knowledge_graph.graphml"

STOP_WORDS = {
    "what", "is", "the", "a", "an", "of", "to", "for",
    "in", "on", "and", "or", "does", "do", "can", "how",
    "which", "when", "with", "by", "from", "are", "be",
    "applicable", "apply"
}


def words(text):
    tokens = re.findall(r"[a-zA-Z0-9]+", str(text).lower())
    return [token for token in tokens if token not in STOP_WORDS]


def calculate_scores(query_words, documents):
    """
    BM25-style lexical scoring for comparing retrieved chunks.
    This is lexical reranking, not embedding-based semantic similarity.
    """

    total_docs = len(documents)

    if total_docs == 0:
        return {}

    document_lengths = [
        len(words(item["chunk_text"])) for item in documents
    ]

    average_length = sum(document_lengths) / max(total_docs, 1)

    document_frequency = Counter()

    for item in documents:
        document_frequency.update(set(words(item["chunk_text"])))

    scores = {}

    k1 = 1.5
    b = 0.75

    for index, item in enumerate(documents):

        tokens = words(item["chunk_text"])
        frequencies = Counter(tokens)
        doc_length = len(tokens)

        score = 0.0

        for term in query_words:

            frequency = frequencies.get(term, 0)

            if frequency == 0:
                continue

            df = document_frequency.get(term, 0)

            idf = math.log(
                1 + (total_docs - df + 0.5) / (df + 0.5)
            )

            denominator = frequency + k1 * (
                1 - b + b * doc_length / max(average_length, 1)
            )

            score += idf * (
                frequency * (k1 + 1) / denominator
            )

        # Reward chunks covering more of the question terms.
        matched_terms = set(query_words) & set(tokens)

        coverage = len(matched_terms) / max(len(set(query_words)), 1)

        score += coverage * 2

        # Small bonus for exact important query phrases.
        original_text = item["chunk_text"].lower()

        if "ropeway" in query_words and "ropeway" in original_text:
            score += 2

        if "construction" in query_words and "construction" in original_text:
            score += 0.5

        scores[index] = score

    return scores


def graph_search(query, top_k=5):

    if not GRAPH_FILE.exists():
        return [], "Graph not built yet. Run graph_builder.py first."

    try:
        graph = nx.read_graphml(GRAPH_FILE)
    except Exception as error:
        return [], f"Could not load knowledge graph: {error}"

    query_words = words(query)

    if not query_words:
        return [], "Please enter a meaningful GST question."

    # Step 1: Collect all document and chunk relationships.
    document_chunks = {}
    chunk_documents = {}

    for node_id, data in graph.nodes(data=True):

        if data.get("node_type") != "Chunk":
            continue

        parents = [
            source
            for source, target in graph.in_edges(node_id)
            if graph.nodes[source].get("node_type") == "Document"
        ]

        doc_id = parents[0] if parents else ""

        chunk_documents[node_id] = doc_id

        if doc_id:
            document_chunks.setdefault(doc_id, []).append(node_id)

    # Step 2: Find direct matching chunks.
    direct_results = []

    for node_id, data in graph.nodes(data=True):

        if data.get("node_type") != "Chunk":
            continue

        content = data.get("text", "")

        matched = set(query_words) & set(words(content))

        if not matched:
            continue

        direct_results.append({
            "document_id": chunk_documents.get(node_id, ""),
            "chunk_id": node_id,
            "page_number": data.get("page", ""),
            "chunk_text": content,
            "score": 0,
            "method": "Direct graph match"
        })

    # Step 3: Identify graph-connected documents.
    direct_docs = {
        item["document_id"]
        for item in direct_results
        if item["document_id"]
    }

    related_docs = set()

    for doc_id in direct_docs:

        for _, related_node in graph.out_edges(doc_id):

            node_type = graph.nodes[related_node].get("node_type")

            if node_type not in ("GST_Reference", "GST_Section"):
                continue

            for related_doc, _ in graph.in_edges(related_node):

                if (
                    related_doc != doc_id
                    and graph.nodes[related_doc].get("node_type")
                    == "Document"
                ):
                    related_docs.add(related_doc)

    # Step 4: Add graph-expanded candidate chunks.
    expanded_results = []

    direct_ids = {
        item["chunk_id"] for item in direct_results
    }

    for doc_id in related_docs:

        for chunk_id in document_chunks.get(doc_id, []):

            if chunk_id in direct_ids:
                continue

            data = graph.nodes[chunk_id]
            content = data.get("text", "")

            matched = set(query_words) & set(words(content))

            # Require at least two matching query terms.
            if len(matched) < 2:
                continue

            expanded_results.append({
                "document_id": doc_id,
                "chunk_id": chunk_id,
                "page_number": data.get("page", ""),
                "chunk_text": content,
                "score": 0,
                "method": "Graph-expanded match"
            })

    # Step 5: Combine candidates and rerank them.
    all_candidates = direct_results + expanded_results

    if not all_candidates:
        return [], None

    scores = calculate_scores(query_words, all_candidates)

    for index, item in enumerate(all_candidates):
        item["score"] = round(scores[index], 4)

    all_candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Step 6: Return the five highest-scoring chunks.
    results = all_candidates[:top_k]

    return results, None
