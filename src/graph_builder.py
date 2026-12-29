
import json
import re
from pathlib import Path

import networkx as nx

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data/processed/chunked_gst/chunk_records_gst.jsonl"
OUTPUT_DIR = BASE_DIR / "data/processed/graph"
GRAPH_FILE = OUTPUT_DIR / "gst_knowledge_graph.graphml"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

graph = nx.MultiDiGraph()

def add_node(node_id, node_type, **attributes):
    graph.add_node(
        node_id,
        node_type=node_type,
        **{key: str(value) for key, value in attributes.items()}
    )

def build_graph():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input: {INPUT_FILE}")

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        records = [json.loads(line) for line in file if line.strip()]

    for record in records:
        doc_id = record.get("document_id", "")
        doc_number = record.get("document_number", "")
        text = record.get("chunk_text", "")
        title = record.get("title", "")
        page = record.get("page_number", "")

        if not doc_id:
            continue

        add_node(
            doc_id,
            "Document",
            document_number=doc_number,
            title=title,
            source_url=record.get("source_url", "")
        )

        chunk_id = record.get("chunk_id", "")
        if chunk_id:
            add_node(chunk_id, "Chunk", page=page, text=text)
            graph.add_edge(doc_id, chunk_id, relation="HAS_CHUNK")

        # Extract notification and circular references
        references = re.findall(
            r"\b(?:Notification|Circular)\s*(?:No\.?\s*)?"
            r"([\d]+/[\d]+/[\d]{4}-[A-Z]+)",
            text,
            flags=re.IGNORECASE
        )

        for reference in set(references):
            ref_id = "REFERENCE_" + reference
            add_node(ref_id, "GST_Reference", reference=reference)
            graph.add_edge(
                doc_id,
                ref_id,
                relation="MENTIONS"
            )

        # Extract GST section references
        sections = re.findall(
            r"\bsection\s+(\d+[A-Z]?)",
            text,
            flags=re.IGNORECASE
        )

        for section in set(sections):
            section_id = "SECTION_" + section
            add_node(section_id, "GST_Section", section=section)
            graph.add_edge(
                doc_id,
                section_id,
                relation="REFERS_TO"
            )

    nx.write_graphml(graph, GRAPH_FILE)

    print("\nT14 GST KNOWLEDGE GRAPH")
    print("=" * 45)
    print("Documents:", sum(
        1 for _, data in graph.nodes(data=True)
        if data.get("node_type") == "Document"
    ))
    print("Chunks:", sum(
        1 for _, data in graph.nodes(data=True)
        if data.get("node_type") == "Chunk"
    ))
    print("Total nodes:", graph.number_of_nodes())
    print("Total relationships:", graph.number_of_edges())
    print("Saved to:", GRAPH_FILE)

if __name__ == "__main__":
    build_graph()
