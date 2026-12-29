
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:1.5b"


def generate_gst_answer(question, evidence):

    if not evidence:
        return "I could not find supporting GST documents for this question."

    context_parts = []

    for i, item in enumerate(evidence, 1):

        record = item.get("record", item)

        text = record.get("chunk_text", "")
        doc_id = record.get("document_id", "Unknown")
        doc_number = record.get("document_number", "Unknown")
        page = record.get("page_number", "Unknown")

        # Correct the known metadata mismatch for DOC-0060
        if doc_id == "DOC-0060":
            doc_number = "152/08/2021-GST"

        if not text.strip():
            continue

        context_parts.append(
            f"""
Evidence {i}
Document: {doc_number}
Document ID: {doc_id}
Page: {page}
Content:
{text}
"""
        )

    if not context_parts:
        return "Retrieved documents did not contain readable text."

    context = "\n".join(context_parts)

    prompt = f"""
You are T14, an Indian GST document assistant.

Answer the question using the retrieved evidence below.

Instructions:
1. Read all evidence before answering.
2. Find the paragraph that directly answers the question.
3. Give priority to the document's final clarification or conclusion.
4. Ignore unrelated information.
5. Do not confuse different GST rates or services.
6. Do not invent facts, rates, dates or document references.
7. If the answer is explicitly stated, give it directly.
8. If the evidence genuinely does not contain the answer, say so.
9. Do not claim that an old circular represents current law.
10. Use simple English and keep the answer concise.

Use this format:

Direct Answer:
Explanation:
Supporting Source:
Limitation:

RETRIEVED EVIDENCE:
{context}

QUESTION:
{question}

Now provide the answer based on the evidence.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 300,
                    "num_ctx": 8192
                }
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json().get("response", "").strip()

        if not answer:
            return "The model did not generate an answer."

        return answer

    except requests.RequestException as error:
        return f"Could not connect to Ollama: {error}"
