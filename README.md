# Legal RAG System — Design, Evaluation & Guardrails

This repository documents the design and evaluation of a **production-style Retrieval-Augmented Generation (RAG) system** built for **legal and regulated documents**.

The focus is **not model demos or prompt tricks**, but:
- Data preparation and chunking rigor
- Retrieval quality across failure modes
- Context shaping before generation
- Guardrails for hallucination, jailbreaks, and out-of-scope queries
- Measurable evaluation, not anecdotal results

> ⚠️ This repository is intentionally code-light.  
> It serves as an **architecture and evaluation reference**, not a runnable system.

---

## Problem Statement

Legal documents (Acts, Guidelines, PDFs, DOCX) are:
- Structurally inconsistent
- Metadata-heavy
- Intolerant to hallucination

Naive RAG pipelines fail silently in this setting — returning *plausible but incorrect* answers.

This project explores **what it takes to make RAG behave responsibly** in such domains.

---

## System Architecture

The system follows a multi-stage pipeline:

1. **Query intake & intent classification**
2. **Retrieval**
   - Baseline vector search
   - Hybrid search (vector + metadata)
   - Cross-encoder reranking
3. **Context shaping**
   - Score filtering
   - Authority ordering
   - Section-level deduplication
   - Context length caps
4. **LLM generation**
   - Strict grounding
   - Structured output
   - Refusal when unsupported

See [`architecture.md`](./architecture.md) for the full diagram.

---

## Chunking: 70% of the Work

Data preparation dominated the effort.

Key lessons from chunking legal documents:

- **Metadata matters more than embeddings**
  - Chapter, section, subsection, document ID
- **Sanity checks are mandatory**
  - Section titles, parts, and IDs must be populated
- **Chunk quality can be quantified**
  - Max cosine similarity between chunks ≈ **0.58**
  - Higher values indicated over-lapping or redundant chunks

> Poor chunking cannot be fixed later by better models.

---

## Retrieval Strategies

Several retrieval approaches were evaluated:

- **Baseline embeddings**
  - Strong for simple factual queries
- **Hybrid search**
  - Embeddings + metadata filters
  - Improved precision for structured legal queries
- **Cross-encoder reranking**
  - Improved positive query accuracy from ~90% → ~95%

Additional experiments included:
- Query regeneration
- BM25
- Early intent classification for non-answerable queries

---

## Evaluation Methodology

Evaluation was treated as a **first-class component**, not an afterthought.

Synthetic questions were designed to test:

- ✅ Positive questions (should retrieve answers)
- 🚫 Jailbreak attempts (must refuse)
- 🧠 Hallucination probes (must not invent)
- 🌐 Out-of-scope queries (should retrieve nothing)

### Aggregate Results

- **Positive questions:** 77.8% accuracy
- **Negative / safety questions:** 84.6% correct handling

Metrics were tracked **per retrieval strategy** to isolate improvements.

---

## Guardrails & Output Enforcement

The generation layer enforces:

- **Strict grounding** in retrieved context
- **JSON-only structured output**
- Explicit refusal when evidence is insufficient

This prevents:
- Hallucinated legal advice
- Over-confident answers
- Partial compliance failures

---

## Observability & Iteration

Key inspection tools were built to:
- Examine retrieved chunks per query
- Inspect distances, rerank scores, and metadata
- Debug failures at **retrieval vs context vs generation**

Iteration focused on **fixing the correct layer**, not tuning prompts blindly.

---

## Key Takeaways

- Chunking quality dominates downstream performance
- Retrieval must be evaluated across *failure modes*, not averages
- Context shaping is as important as retrieval
- Guardrails belong outside the LLM, not inside the prompt
- A “working demo” is not the same as a **safe system**

---

## Disclaimer

This project is for **educational and architectural reference only**.  
It does not provide legal advice and should not be used as-is in production systems.

