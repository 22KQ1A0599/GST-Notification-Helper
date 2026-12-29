
# T14 – GST and Tax Notification Helper
# Data Sources and Documentation

## 1. Purpose

This document describes the official data sources, document collection,
metadata, processing workflow, licensing considerations, and verification
status for the T14 GST and Tax Notification Helper project.

The project uses official GST-related documents issued or published by
the Government of India, primarily through the Central Board of Indirect
Taxes and Customs (CBIC).

The collected documents are processed into searchable text chunks and
used by the project's hybrid retrieval system.

---

## 2. Official Data Sources

The project identifies the following official CBIC pages as its primary
data sources.

| Source Name | Official URL | Document Types | Status |
|---|---|---|---|
| CBIC Central Tax Notifications | https://cbic-gst.gov.in/hindi/central-tax-notifications.html | Central Tax Notifications | Official source identified |
| CBIC GST Circulars and Orders | https://cbic-gst.gov.in/hindi/circulars.html | GST Circulars, Orders, Guidelines and related documents | Official source identified |

### Source Description

**1. Central Tax Notifications**

This page provides Central Tax notifications issued under GST legislation.
Notifications may introduce amendments, changes to rules, exemptions,
procedural requirements, and other statutory provisions.

**2. GST Circulars and Orders**

This page provides GST circulars, orders, guidelines, and related
administrative documents. Circulars may clarify the interpretation and
implementation of GST provisions.

### Source Selection Policy

- Prefer original documents hosted on official government websites.
- Preserve the original document URL.
- Record the notification or circular number.
- Record the issue date and document title.
- Do not treat third-party copies as verified official documents.
- Verify document contents before using them as authoritative evidence.

---

## 3. Licence and Permissions

### CBIC Website Terms

| Field | Details |
|---|---|
| Website | Central Board of Indirect Taxes and Customs |
| Terms URL | https://cbic-gst.gov.in/terms.html |
| Review date | 28 December 2026 |
| Hyperlinking | CBIC states that direct links to information hosted on its website are permitted without prior permission. |
| Reproduction | No general reproduction permission is established by the hyperlinking policy. |
| Redistribution | Not confirmed. |
| Automated collection | Permission for automated collection and processing must not be assumed. |
| Status | Partially reviewed; further permission verification required. |

### Project Usage Policy

Until the applicable permissions are confirmed:

- Use official documents for internal academic research and development.
- Preserve the original source URL and acknowledge the source.
- Do not publicly redistribute the complete downloaded documents.
- Do not claim that CBIC has endorsed this project.
- Check third-party copyright restrictions where applicable.
- Obtain clarification or permission where required before public redistribution.

**Important:** Permission to link to a document does not automatically grant
permission to reproduce, redistribute, or commercially use its contents.

---

## 4. Data Collection Plan

### Collection Objective

The target corpus is 800+ official GST notifications and circulars.

The collection process aims to include documents covering:

- GST notifications
- GST circulars
- GST orders
- GST guidelines
- Amendments and clarifications
- GST registration and cancellation
- Refund procedures
- Input Tax Credit (ITC)
- GST rates and exemptions
- Compliance and filing procedures

### Current Collection Status

| Metric | Current Status |
|---|---:|
| Target documents | 800+ |
| Downloaded PDF documents | 228 |
| Successfully extracted documents | 228 |
| Successfully cleaned documents | 228 |
| Documents with structured chunks | 228 |
| Structured text chunks | 530 |
| Generated chunk embeddings | 530 |
| Qdrant vector records | 530 |
| Missing chunk files | 0 |
| Failed text extractions | 0 |

**Note:** The current collection contains 228 PDFs. The project has not yet
reached its target of 800+ documents.

These figures represent processing results, not proof that every document
has been manually verified against its official source.

---

## 5. Data Directory Structure

The collected and processed data is organized as follows:

```text
data/
├── README.md
├── metadata/
│   ├── notifications_metadata.csv
│   ├── discovered_documents.csv
│   ├── corpus_metadata.csv
│   └── download_failures.csv
│
├── raw/
│   ├── pdf/
│   └── html/
│
├── processed/
│   ├── extracted/
│   ├── cleaned/
│   └── chunked/
│       ├── individual chunk files
│       ├── chunk_records.jsonl
│       └── chunk_embeddings.jsonl
│
└── qdrant/
```

### Directory Description

| Directory | Purpose |
|---|---|
| metadata/ | Stores document information, source URLs and collection records. |
| raw/pdf/ | Stores the downloaded original PDF documents. |
| raw/html/ | Stores HTML source material, where collected. |
| processed/extracted/ | Stores text extracted from PDF documents. |
| processed/cleaned/ | Stores normalized and cleaned text. |
| processed/chunked/ | Stores individual chunks and structured chunk records. |
| processed/chunked/chunk_embeddings.jsonl | Stores chunk metadata and generated embedding vectors. |
| qdrant/ | Stores the local Qdrant vector database. |

---

## 6. Document Metadata

The project maintains document-level metadata in:

`data/metadata/corpus_metadata.csv`

The current metadata fields are:

| Field | Description |
|---|---|
| document_id | Unique document identifier, such as DOC-0001. |
| document_number | Official notification or circular number. |
| issue_date | Date on which the document was issued. |
| category | Document category. |
| title | Document title or subject. |
| source_organization | Government organization responsible for the source. |
| source_url | Original source URL. |
| local_filename | Downloaded PDF filename. |
| effective_date | Date from which the relevant provision takes effect, if verified. |
| verification_status | Current document verification status. |

### Verification Rules

- Issue dates must be checked against the original document.
- Effective dates must be extracted from the relevant provision.
- Issue date and effective date must not be treated as interchangeable.
- Missing information must remain blank or be marked as pending.
- Document numbers and titles must be compared with the PDF contents.
- Downloaded documents must not automatically be marked as verified.

---

## 7. Document Profiling

A sample of 50 documents will be profiled to understand the characteristics
of the collected corpus.

The profiling process will record:

- Page count
- Whether the PDF contains selectable text or scanned images
- Presence of tables
- Presence of figures or diagrams
- Language
- Extraction quality
- Document structure

### Document Profiling Template

| Document ID | Document Number | Issue Date | File Type | Page Count | Scanned? | Tables | Figures | Language |
|---|---|---|---|---|---|---|---|---|
| DOC-0001 | Pending verification | Pending | PDF | Pending | Pending | Pending | Pending | Pending |
| DOC-0002 | Pending verification | Pending | PDF | Pending | Pending | Pending | Pending | Pending |
| DOC-0003 | Pending verification | Pending | PDF | Pending | Pending | Pending | Pending | Pending |

The table will be expanded to 50 actual document records after inspection.

No profiling value should be marked as verified without inspecting the
corresponding original PDF.

---

## 8. Data Processing Workflow

The project follows this processing pipeline:

### Step 1: Document Discovery

Identify GST notifications, circulars and orders from official sources.

Output:
`data/metadata/discovered_documents.csv`

### Step 2: Document Download

Download the discovered PDF documents and preserve their source URLs.

Output:
`data/raw/pdf/`

### Step 3: Text Extraction

Extract text from the downloaded PDF files using PyMuPDF.

Script:
`src/extract_text.py`

Output:
`data/processed/extracted/`

### Step 4: Text Cleaning

Normalize whitespace and remove unnecessary formatting inconsistencies.

Script:
`src/clean_text.py`

Output:
`data/processed/cleaned/`

### Step 5: Text Chunking

Split cleaned documents into smaller text segments for retrieval.

Current configuration:

- Chunk size: 800 words
- Chunk overlap: 150 words

Script:
`src/chunk_text.py`

Output:
`data/processed/chunked/`

### Step 6: Structured Chunk Creation

Attach document metadata to each text chunk.

Script:
`src/build_chunk_records.py`

Output:
`data/processed/chunked/chunk_records.jsonl`

### Step 7: Embedding Generation

Generate vector embeddings using:

`BAAI/bge-small-en-v1.5`

Embedding dimensions: 384

Script:
`src/embeddings.py`

Output:
`data/processed/chunked/chunk_embeddings.jsonl`

### Step 8: Vector Storage

Store the generated vectors and metadata in a local Qdrant collection.

Collection name:

`t14_notifications`

Script:
`src/vector_store.py`

### Step 9: Retrieval

The retrieval system combines:

1. BM25 keyword retrieval
2. Dense vector retrieval
3. Reciprocal Rank Fusion (RRF)
4. Cross-encoder reranking

The integrated retrieval script is:

`src/retrieval_pipeline.py`

---

## 9. Data Quality and Verification

The following checks are required before documents are used as authoritative
evidence:

| Check | Purpose | Status |
|---|---|---|
| Source URL validation | Confirm the document originates from an official source. | Pending |
| Document number validation | Compare metadata with the original PDF. | Pending |
| Issue date validation | Verify the date printed in the document. | Pending |
| Effective date validation | Identify and verify the applicable effective date. | Pending |
| Text extraction validation | Check extracted text against the original PDF. | Pending |
| Duplicate detection | Identify duplicate documents and versions. | Pending |
| Amendment verification | Identify documents that amend or supersede earlier provisions. | Pending |

A successfully downloaded or processed PDF is not automatically an
authoritatively verified document.

---

## 10. Personal Data and Privacy

The project focuses on public GST legal and administrative documents.

The following practices will be followed:

- Avoid collecting unnecessary personal information.
- Do not expose sensitive information in application logs or traces.
- Do not include private taxpayer information in evaluation datasets.
- Do not publish restricted documents or information.
- Store only information necessary for project functionality.
- Preserve source attribution for official documents.

---

## 11. Reproducibility

The project maintains the following information to support reproducibility:

- Original document URLs
- Document metadata
- Downloaded PDF files
- Text extraction scripts
- Cleaning and chunking scripts
- Embedding model details
- Vector database configuration
- Retrieval implementation

The processing scripts are maintained under the `src/` directory.

The corpus metadata and processing outputs are maintained under the `data/`
directory.

---

## 12. Known Limitations and Future Work

The following limitations remain:

1. The current corpus contains 228 PDFs, below the target of 800+ documents.
2. Source and document verification is not yet complete.
3. Effective dates have not yet been populated and verified.
4. Document profiling of 50 samples is still pending.
5. Current chunking is word-based and does not yet fully preserve legal
   sections, tables, and document structure.
6. The retrieval pipeline requires evaluation using manually judged
   question-document relevance data.
7. The project still needs answer generation with source citations and
   safeguards against unsupported GST claims.
8. The knowledge graph and structured rate database remain future
   integration tasks.

---

## 13. Verification Status

**Document status:** Initial data documentation updated.

**Current collection:** 228 PDF documents.

**Processed corpus:** 530 structured text chunks and 530 embeddings.

**Retrieval:** BM25, dense retrieval, hybrid retrieval and reranking
implemented.

**Source permissions:** Partially reviewed; reproduction and redistribution
rights require further verification.

**Document verification:** Pending.

**Effective-date verification:** Pending.

**Next activity:** Complete document verification and retrieval evaluation.
