# T14 – GST Notification Dataset

## 1. Purpose
This folder stores the sample GST notification dataset used to develop and test the T14 GST and Tax Notification Helper.

## 2. Initial Dataset
- Document count: 25
- Document category: Central Tax notifications
- Source: Central Board of Indirect Taxes and Customs (CBIC)
- Period covered: February 2022 – December 2022
- Language: English

## 3. Folder Structure
- `metadata/` – Structured metadata for notifications.
- `raw/` – Original notification documents (to be added after source-permission verification).
- `processed/` – Extracted and cleaned text for retrieval.

## 4. Metadata
The file `metadata/notifications_metadata.csv` records:
- Document ID
- Notification number
- Issue date
- Document type
- Subject
- Effective date
- Source URL

## 5. Data Processing Plan
1. Verify the official source.
2. Extract text from each notification.
3. Clean the extracted text.
4. Preserve notification numbers, dates, rules and legal references.
5. Split documents into meaningful chunks.
6. Attach metadata to every chunk.

## 6. Usage Restrictions
Official source links are recorded for traceability. Reproduction and redistribution permissions have not yet been established. Do not redistribute downloaded source documents until permissions are verified.

## 7. Dataset Status
Initial sample metadata prepared. Document extraction and processing are pending.