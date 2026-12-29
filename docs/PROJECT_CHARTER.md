# T14 – GST and Tax Notification Helper

## 1. Project Overview
The GST and Tax Notification Helper is an AI-powered assistant designed to help users understand GST rates, rules, notifications, and circulars using official government documents.

GST rates and rules may change through notifications and circulars. Users need accurate information about which rate applies to a particular HSN/SAC code on a specific date, along with the official document supporting that information.

## 2. Problem Statement
Finding the correct GST rate and identifying the notification that introduced or changed it can be difficult because information is spread across multiple official documents.

Our project aims to make this information easier to retrieve and understand while providing reliable evidence and citations.

## 3. Project Objectives
- Retrieve relevant information from official GST notifications and circulars.
- Answer questions about GST rates and rules.
- Identify the notification or circular supporting an answer.
- Track changes in GST rates over time.
- Provide document-based answers with verifiable citations.
- Abstain when sufficient supporting evidence is unavailable.

## 4. Target Users
- Accountants
- Small-business owners
- Commerce students

## 5. Data Sources
The project will use official GST notifications and circulars.

Before using a source, we will record its URL, applicable licence or terms of use, permissions, and restrictions.

## 6. Proposed Technology
- Programming language: Python
- Retrieval: RAG with hybrid retrieval (BM25 and dense retrieval)
- Knowledge graph: Neo4j
- Database: SQL
- Backend: FastAPI
- Agentic workflow: LangGraph
- Monitoring: Langfuse
- Evaluation: RAGAS

These are proposed technologies and may be refined during implementation.

## 7. Key Features
1. GST rate lookup using HSN/SAC codes.
2. Identification of supporting notifications.
3. Historical GST rate-change tracking.
4. Evidence-based answers with citations.
5. Knowledge-graph-based relationship retrieval.
6. Fallback or abstention when evidence is insufficient.

## 8. Scope and Limitations
The system will focus on retrieving and explaining information from official GST documents.

It will not provide personalized tax calculations or determine how much tax an individual business owes.

Every GST rate answer must include its effective date and supporting notification.

## 9. Project Risks
The main risk is providing an incorrect rate because of changes in notifications or effective dates.

To reduce this risk:
- Verify the source notification.
- Check the effective date.
- Provide supporting citations.
- Verify answer claims against retrieved evidence.
- Abstain when reliable evidence is unavailable.

## 10. Team Responsibilities

### Retrieval Engineer – Student 1
- Collect official GST documents.
- Verify source URLs and usage terms.
- Prepare `docs/DATA.md`.
- Profile a sample of 50 documents.
- Develop and improve the retrieval pipeline.

### Agentic Engineer – Student 2
- Prepare project architecture and cost estimation.
- Write ADR-001.
- Set up the GitHub repository.
- Develop the agentic workflow.

### Shared Responsibilities
- Integration
- Testing and evaluation
- Documentation
- Final project demonstration

## 11. Expected Outcome
A working GST and Tax Notification Helper that retrieves official GST information, understands relationships between notifications and HSN codes, and provides evidence-backed answers with citations.