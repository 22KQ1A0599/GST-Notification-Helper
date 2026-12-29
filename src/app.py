
import sys
import re
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from retrieval_pipeline import retrieve
from graph_retriever import graph_search
from llm_answer import generate_gst_answer


st.set_page_config(
    page_title="GST Notification Helper",
    page_icon="📑",
    layout="wide"
)


# ================= CUSTOM T14 THEME =================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #f0f4ff 0%,
        #f8f5ff 50%,
        #eefaff 100%
    );
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Main title */
h1 {
    color: #312e81 !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

/* Section headings */
h2, h3 {
    color: #4338ca !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #172554 0%,
        #312e81 55%,
        #4c1d95 100%
    );
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Sidebar radio buttons */
[data-testid="stSidebar"] label {
    padding: 8px;
    border-radius: 9px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(
        90deg,
        #4f46e5,
        #9333ea
    );
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1.4rem;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(79,70,229,0.25);
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(
        90deg,
        #3730a3,
        #7e22ce
    );
    transform: translateY(-2px);
}

/* Input fields */
.stTextInput input {
    border: 1px solid #c7d2fe;
    border-radius: 10px;
    background-color: white;
}

/* Select boxes */
.stSelectbox > div > div {
    border-radius: 10px;
    border: 1px solid #c7d2fe;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #ddd6fe;
    border-left: 5px solid #6366f1;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 5px 15px rgba(49,46,129,0.08);
}

[data-testid="stMetricValue"] {
    color: #4f46e5;
    font-weight: 800;
}

/* Evidence expanders */
[data-testid="stExpander"] {
    background: white;
    border: 1px solid #c7d2fe;
    border-radius: 12px;
    margin-bottom: 10px;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #c7d2fe;
    border-radius: 12px;
    overflow: hidden;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Divider */
hr {
    border-color: #c4b5fd;
}

/* Captions */
.stCaption {
    color: #64748b;
}

</style>
""", unsafe_allow_html=True)

# ==================================================


st.title("GST & Tax Notification Helper")
st.caption("Evidence-based GST notification search using Naive RAG and GraphRAG")


# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select section",
    ["Overview", "Naive RAG", "GraphRAG", "Evaluation", "GST Chatbot"]
)


# Dataset paths
metadata_file = BASE_DIR / "data/metadata/corpus_metadata.csv"
eval_file = BASE_DIR / "data/evaluation/retrieval_results.csv"


def get_dataset_count():
    if metadata_file.exists():
        return len(pd.read_csv(metadata_file))
    return 0


def get_chunk_count():
    file = BASE_DIR / "data/processed/chunked_gst/chunk_records_gst.jsonl"

    if file.exists():
        with open(file, encoding="utf-8") as f:
            return sum(1 for line in f if line.strip())

    return 0


# Extract text from either retrieval format
def get_chunk_text(item, graph_mode=False):
    if graph_mode:
        return item.get("chunk_text", "")

    record = item.get("record", item)
    return record.get("chunk_text", "")


# Relevance filtering for LLM evidence

def filter_answer_evidence(query, results, graph_mode=False):

    stop_words = {
        "what", "is", "the", "a", "an", "of", "to", "for",
        "in", "on", "and", "or", "does", "do", "can", "how",
        "which", "when", "with", "by", "from", "are", "be",
        "under", "this", "that", "it", "applicable", "explain",
        "please", "tell", "me", "about"
    }

    generic_words = {
        "gst", "rate", "rates", "tax", "applicable",
        "service", "services", "construction", "contract",
        "government", "entity", "provided", "work", "works"
    }

    query_words = set(
        re.findall(r"[a-zA-Z0-9]+", query.lower())
    ) - stop_words

    # Keep specific subject terms such as ropeway, GSTR-3B, etc.
    anchor_words = query_words - generic_words

    relevant_results = []

    for item in results:

        content = get_chunk_text(item, graph_mode).lower()

        content_words = set(
            re.findall(r"[a-zA-Z0-9]+", content)
        )

        matched_words = query_words.intersection(content_words)

        # Require the main subject of the question to appear.
        if anchor_words and not anchor_words.intersection(content_words):
            continue

        if len(matched_words) >= 1:
            relevant_results.append(item)

    return relevant_results



# Display retrieved results
def show_results(results, graph_mode=False):

    if not results:
        st.warning("No relevant evidence was retrieved.")
        return

    for i, item in enumerate(results, 1):

        if graph_mode:
            doc_id = item.get("document_id", "")
            page = item.get("page_number", "")
            content = item.get("chunk_text", "")
            method = item.get("method", "")

        else:
            record = item.get("record", item)
            doc_id = record.get("document_id", "")
            page = record.get("page_number", "")
            content = record.get("chunk_text", "")
            method = "Naive RAG retrieval"

        with st.expander(
            f"Evidence {i} | {doc_id} | Page {page}"
        ):
            st.write("Retrieval method:", method)
            st.write(content)



# Overview
if page == "Overview":

    st.markdown("""
    <div style="
        background: linear-gradient(120deg,#312e81,#6366f1,#9333ea);
        padding: 35px;
        border-radius: 20px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(79,70,229,0.25);
    ">
        <h1 style="color:white !important;font-size:36px;">
            GST Intelligence Assistant
        </h1>
        <p style="font-size:17px;color:#ede9fe;">
            Intelligent GST notification search, retrieval and
            AI-powered question answering using Naive RAG and GraphRAG.
        </p>
        <span style="
            background:#ffffff30;
            padding:8px 15px;
            border-radius:20px;
            font-size:13px;
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Project Statistics")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(" PDF Documents", get_dataset_count())
    c2.metric(" GST Chunks", get_chunk_count())
    c3.metric("Evaluation Questions", 31)
    c4.metric("Retrieval Methods", 2)

    st.divider()

    st.subheader(" Project Overview")

    st.write("""
    T14 GST and Tax Notification Helper is an AI-powered
    document question-answering system that helps users retrieve
    relevant information from GST notifications and circulars.

    It combines keyword-based retrieval, dense vector search,
    hybrid retrieval, reranking, knowledge graph relationships
    and a local Qwen language model to generate evidence-based answers.
    """)

    st.subheader(" Technology Stack")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style="background:#dbeafe;padding:20px;border-radius:15px;
        border-left:5px solid #2563eb;min-height:130px;">
        <h3 style="color:#1e40af;"> Retrieval</h3>
        <p style="color:#1e3a8a;">BM25, BGE-small, Qdrant, Hybrid RRF and Cross-encoder.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="background:#ede9fe;padding:20px;border-radius:15px;
        border-left:5px solid #7c3aed;min-height:130px;">
        <h3 style="color:#5b21b6;"> GraphRAG</h3>
        <p style="color:#4c1d95;">NetworkX, GST document nodes, chunks and relationships.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style="background:#dcfce7;padding:20px;border-radius:15px;
        border-left:5px solid #16a34a;min-height:130px;">
        <h3 style="color:#166534;"> Generation</h3>
        <p style="color:#14532d;">Ollama, Qwen 2.5 and Streamlit interface.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("Project Workflow")

    steps = st.columns(5)

    workflow = [
        ("📄", "GST PDFs", "Document collection"),
        ("✂️", "Chunking", "GST-aware splitting"),
        ("🔢", "Embeddings", "BGE-small vectors"),
        ("🔍", "Retrieval", "Naive RAG / GraphRAG"),
        ("🤖", "Answer", "Qwen generation")
    ]

    for col, (emoji, title, description) in zip(steps, workflow):
        with col:
            st.markdown(f"""
            <div style="
                background:white;
                padding:15px 8px;
                border-radius:13px;
                text-align:center;
                border:1px solid #c7d2fe;
                min-height:135px;
            ">
                <div style="font-size:27px;">{emoji}</div>
                <b style="color:#4338ca;">{title}</b>
                <p style="font-size:12px;color:#64748b;">
                    {description}
                </p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    st.info(
        "This demonstrates evidence-based GST document retrieval "
        "and question answering using local AI."
    )


# Naive RAG
elif page == "Naive RAG":

    st.header("Naive RAG Retrieval")

    query = st.text_input("Enter a GST question")

    if st.button("Retrieve with Naive RAG") and query.strip():

        with st.spinner("Searching GST documents..."):
            results = retrieve(query, top_k=5)

        st.success(f"Retrieved {len(results)} evidence chunks.")
        show_results(results)


# GraphRAG
elif page == "GraphRAG":

    st.header("GraphRAG Retrieval")

    query = st.text_input("Enter a GST question", key="graph_query")

    if st.button("Search Knowledge Graph") and query.strip():

        with st.spinner("Searching graph connections..."):
            results, error = graph_search(query, top_k=5)

        if error:
            st.error(error)

        else:
            st.success(
                f"Retrieved {len(results)} graph evidence chunks."
            )
            show_results(results, graph_mode=True)



# Evaluation
elif page == "Evaluation":

    st.header("RAG Performance Evaluation")

    comparison_file = (
        BASE_DIR / "data/evaluation/rag_comparison_metrics.csv"
    )

    results_file = (
        BASE_DIR / "data/evaluation/rag_comparison_results.csv"
    )

    if comparison_file.exists():

        comparison = pd.read_csv(comparison_file)

        st.subheader("Naive RAG vs GraphRAG")

        st.dataframe(
            comparison.style.format({
                "Precision@5": "{:.4f}",
                "Recall@5": "{:.4f}",
                "MRR": "{:.4f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Performance Metrics")

        chart_data = comparison.set_index("Method")[
            ["Precision@5", "Recall@5", "MRR"]
        ]

        st.bar_chart(chart_data)

        st.subheader("Metric Explanation")

        st.write("""
        - **Precision@5:** Proportion of the top five retrieved
          documents that are relevant.
        - **Recall@5:** Proportion of expected relevant documents
          retrieved in the top five.
        - **MRR:** Measures how highly the first relevant document
          is ranked.
        """)

        st.subheader("Evaluation Summary")

        naive = comparison[
            comparison["Method"] == "Naive RAG"
        ]

        graph = comparison[
            comparison["Method"] == "GraphRAG"
        ]

        if not naive.empty and not graph.empty:

            naive_mrr = naive.iloc[0]["MRR"]
            graph_mrr = graph.iloc[0]["MRR"]

            if graph_mrr > naive_mrr:
                st.success(
                    f"GraphRAG achieved a higher MRR "
                    f"({graph_mrr:.4f}) than Naive RAG "
                    f"({naive_mrr:.4f})."
                )

            elif naive_mrr > graph_mrr:
                st.info(
                    f"Naive RAG achieved a higher MRR "
                    f"({naive_mrr:.4f}) than GraphRAG "
                    f"({graph_mrr:.4f})."
                )

            else:
                st.info("Both methods achieved the same MRR.")

        if results_file.exists():

            st.subheader("Detailed Retrieval Results")

            detailed_results = pd.read_csv(results_file)

            selected_method = st.selectbox(
                "Select retrieval method",
                ["Naive RAG", "GraphRAG"]
            )

            filtered_results = detailed_results[
                detailed_results["method"] == selected_method
            ]

            st.dataframe(
                filtered_results,
                use_container_width=True,
                hide_index=True
            )

    else:

        st.warning(
            "Comparison results not found. "
            "Run python src/evaluate_comparison.py first."
        )






# GST Chatbot
elif page == "GST Chatbot":
    st.header(" GST Assistant")

    chat_col, mascot_col = st.columns([3, 1])

    with chat_col:
        st.markdown("### Ask your GST question")
        mode = st.selectbox(
            "Choose retrieval method",
            ["Naive RAG", "GraphRAG"]
        )

        query = st.text_input(
            "Enter your GST question",
            placeholder="Example: What is the procedure for GST registration cancellation?"
        )

        if st.button("✨ Generate Answer") and query.strip():

            with st.spinner("Retrieving GST evidence..."):
                if mode == "Naive RAG":
                    results = retrieve(query, top_k=5)
                    graph_mode = False
                else:
                    results, error = graph_search(query, top_k=5)
                    graph_mode = True
                    if error:
                        st.error(error)
                        results = []

            if results:
                answer_evidence = filter_answer_evidence(
                    query, results, graph_mode=graph_mode
                )

                st.subheader("💬 Answer")

                if answer_evidence:
                    with st.spinner("Qwen is generating your answer..."):
                        answer = generate_gst_answer(
                            query, answer_evidence
                        )

                    st.success(answer)
                    st.caption(
                        f"Generated using {len(answer_evidence)} "
                        f"relevant chunks out of {len(results)} retrieved chunks."
                    )
                else:
                    st.warning(
                        "No sufficiently relevant evidence was found."
                    )

                st.divider()
                st.subheader(" Supporting GST Documents")
                show_results(results, graph_mode=graph_mode)

            else:
                st.warning("No supporting evidence was retrieved.")

    with mascot_col:
        st.markdown("<br><br>", unsafe_allow_html=True)

        mascot_file = BASE_DIR / "assets" / "gst_mascot.png"

        if mascot_file.exists():
            st.image(str(mascot_file), width=240)
            st.markdown(
                "<div style='text-align:center;color:#6366f1;"
                "font-weight:bold;'>Your GST Assistant </div>",
                unsafe_allow_html=True
            )
        else:
            st.warning("Mascot image not found in assets folder.")