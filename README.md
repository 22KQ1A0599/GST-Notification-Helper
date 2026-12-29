# GST Notification Helper

An AI-powered Retrieval-Augmented Generation (RAG) application that helps users search and understand GST notifications using Natural Language Processing, hybrid retrieval and knowledge graphs.

## Project Overview

The GST Notification Helper allows users to ask questions about GST notifications and receive answers based on relevant document content.

The system implements two retrieval approaches:

- **Naive RAG:** Uses keyword-based and semantic retrieval, hybrid search, Reciprocal Rank Fusion (RRF) and cross-encoder reranking.
- **GraphRAG:** Uses a knowledge graph to represent relationships between GST documents, chunks, references and sections.

A locally running Qwen 2.5 language model generates answers using the retrieved evidence.

## Key Features

- Search across GST notification documents.
- Keyword-based retrieval using BM25.
- Semantic retrieval using BGE embeddings.
- Hybrid retrieval using Reciprocal Rank Fusion.
- Cross-encoder reranking.
- Knowledge graph-based retrieval.
- Comparison of Naive RAG and GraphRAG.
- Interactive GST chatbot.
- Supporting document references.
- Retrieval evaluation using Precision@5, Recall@5 and MRR.
- Interactive knowledge graph visualization.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| LLM | Qwen 2.5 |
| LLM Runtime | Ollama |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Vector Database | Qdrant |
| Keyword Retrieval | BM25 |
| Hybrid Retrieval | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| Knowledge Graph | NetworkX |
| Graph Visualization | PyVis |
| Data Processing | PyMuPDF |

## Project Architecture

1. **Document Collection:** Collect GST notification PDF documents.
2. **Text Extraction:** Extract text from PDF documents.
3. **Text Cleaning:** Clean and preprocess extracted text.
4. **Chunking:** Divide documents into meaningful text chunks.
5. **Embedding Generation:** Generate vector embeddings using BGE.
6. **Vector Storage:** Store embeddings in Qdrant.
7. **Retrieval:** Retrieve relevant information using Naive RAG or GraphRAG.
8. **Reranking:** Improve the ranking of retrieved passages in the Naive RAG pipeline.
9. **Answer Generation:** Generate answers using Qwen 2.5 through Ollama.
10. **User Interface:** Display answers and supporting documents through Streamlit.

## Project Structure

```text
GST-Notification-Helper/
│
├── assets/
│   └── gst_mascot.png
│
├── data/
│   ├── raw/
│   │   └── pdf/
│   ├── processed/
│   │   └── graph/
│   └── evaluation/
│       ├── retrieval_eval.json
│       ├── rag_comparison_metrics.csv
│       └── rag_comparison_results.csv
│
├── src/
│   ├── app.py
│   ├── retrieval_pipeline.py
│   ├── graph_builder.py
│   ├── graph_retriever.py
│   ├── graph_visualizer.py
│   └── evaluate_comparison.py
│
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/22KQ1A0599/GST-Notification-Helper.git
cd GST-Notification-Helper
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama and download the Qwen model:

```bash
ollama pull qwen2.5:1.5b
```

Make sure the Ollama service is running.

### 5. Run the application

```bash
streamlit run src/app.py
```

Open the local Streamlit URL displayed in your terminal.

## Evaluation

The project compares retrieval performance using:

- **Precision@5:** Measures the proportion of relevant documents among the top five retrieved documents.
- **Recall@5:** Measures how many relevant documents are retrieved within the top five.
- **MRR:** Measures how highly the first relevant document is ranked.

The chatbot also displays retrieval and answer-generation times.

## Knowledge Graph

The knowledge graph represents GST documents, chunks, GST references and sections as connected entities.

The graph is built using NetworkX and visualized using PyVis. Louvain community detection is used to identify structural communities in the graph.

## Future Enhancements

- Improve answer evaluation using relevance and faithfulness assessment.
- Expand the GST evaluation dataset.
- Improve graph-based retrieval and relationship exploration.
- Support additional GST documents and updates.

## Author

**Bhargavi Suravarapu**

GitHub: [22KQ1A0599](https://github.com/22KQ1A0599)

---

*GST Notification Helper – Making GST information easier to search and understand.*