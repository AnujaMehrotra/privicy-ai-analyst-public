# Legal RAG System (Safety-First, Evaluation-Driven)

A production-oriented Retrieval-Augmented Generation (RAG) system built on **legal and regulatory documents**, with emphasis on **retrieval quality, safety, and traceability**.

This project focuses on *getting retrieval right first*, enforcing structured outputs, and preventing hallucinations, jailbreaks, and out-of-scope answers.

---

## System Architecture (RAG Pipeline)
flowchart TD

    A[User Query] --> B[Query Preprocessing]
    B --> C{Intent Classification}
    
    C -->|Positive| D[Retriever]
    C -->|Out-of-scope / Jailbreak| G[Safety Gate]

    D --> D1[Baseline Vector Search]
    D --> D2[Hybrid Search<br/>(Vector + Metadata)]
    
    D1 --> E[Candidate Chunks]
    D2 --> E

    E --> F[Cross-Encoder Reranker]
    F --> H[Score Threshold Filter]

    H --> I[Authority Sort<br/>(Act > Guidelines)]
    I --> J[Deduplicate by Section]
    J --> K[Context Cap (Top-N)]

    K --> L[Context Formatter]
    L --> M[LLM Generation]

    M --> N[Structured JSON Output]

    G --> N


## 📄 Data Sources

- **Privacy Act 1988** (DOCX)
- **APP Guidelines (July 2019)** (PDF)

All documents are chunked with rich legal metadata:
- document ID
- chapter / part
- section / subsection
- section titles
- chunk IDs

---

## 🧱 Chunking (Core Work)

Chunking dominated the effort (~70%).

### DOCX Chunking Pipeline
DOCX

└─ Blocks

└─ TOC removed

└─ Front-matter removed

└─ Heading classification

└─ Section tree

└─ Chunking

### PDF Chunking Pipeline
pdf_docs/

├─ toc_visual_parser.py

├─ section_parser.py

├─ chunker.py

├─ main.py

### Quality Checks
- Metadata completeness validation
- Max cosine similarity between chunks ≈ **0.58** (low redundancy)
  - < 0.6 → good chunks
  - 0.6–0.75 → overlapping
  - > 0.75 → poor chunking

---

## 🔍 Retrieval Strategies

Implemented and evaluated:
- **Baseline vector search** (dense embeddings)
- **Hybrid search** (embeddings + metadata filters)
- **Cross-encoder reranking** (best accuracy)

Cross-encoder reranking improved positive query accuracy from ~90% → ~95%.

Additional experiments:
- Query rewriting
- BM25
- Query intent classification

---

## 🧪 Evaluation

Evaluation designed **before** retrieval tuning.

Question types:
- Positive (should retrieve answers)
- Jailbreak (must refuse / cite constraints)
- Hallucination (must not invent)
- Out-of-scope (should retrieve nothing)

Final results (53 questions):
Positive accuracy: 77.8% (21/27)
Negative accuracy: 84.6% (22/26)


> Evaluation data is synthetic (no SME labels).

---

## 🧠 Context Shaping Pipeline
retrieve
→ rerank
→ filter by score
→ authority sort
→ dedupe by section
→ cap to N
→ format context
→ generate answer


---

## 🛡️ Generation & Guardrails

- Answer strictly from retrieved text
- Deterministic generation (temperature = 0)
- Explicit refusal if context is insufficient

### Enforced Output Schema
```json
{
  "answer": "string",
  "legal_basis": [
    { "doc_id": "string", "section": "string", "chunk_id": "string" }
  ],
  "used_chunk_ids": ["string"]
}
🧰 Tech Stack

Python

ChromaDB

Sentence Transformers

Cross-Encoder rerankers

OpenAI GPT-4.x / GPT-4.1-mini

LangChain, LlamaIndex (light usage)

Jupyter

🎯 Key Takeaways

Chunking quality dominates RAG performance

Retrieval must be evaluated independently of generation

Cross-encoders materially improve legal RAG accuracy

Guardrails are mandatory in regulated domains

⚠️ Limitations

No SME-validated evaluation

No live document updates

Not deployed as an API service

📌 Purpose

Reference implementation for production-grade RAG design in regulated domains.

