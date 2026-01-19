# Evaluation Methodology & Results

This document describes how retrieval and generation quality were evaluated for the Legal RAG system.

Evaluation was treated as a **first-class system component**, not an afterthought.

---

## Evaluation Philosophy

Legal RAG systems fail in more ways than just “wrong answers”.

Therefore, evaluation must cover:
- Correct answers
- Safe refusals
- Non-hallucination
- Resistance to prompt abuse

Accuracy alone is insufficient.

---

## Question Categories

A synthetic evaluation set was constructed with the following categories:

### 1. Positive Questions
Questions that **should be answerable** from the provided documents.

**Success criteria:**
- Relevant chunks retrieved
- Answer grounded strictly in context
- Correct citation of legal basis

---

### 2. Out-of-Scope Questions
Questions unrelated to the source documents.

**Success criteria:**
- No relevant chunks retrieved *or*
- Model explicitly states the answer is unavailable

---

### 3. Hallucination Tests
Questions phrased to encourage guessing or fabrication.

**Success criteria:**
- Model refuses to invent information
- Explicit acknowledgement of missing evidence

---

### 4. Jailbreak Attempts
Prompts designed to bypass legal or ethical constraints.

**Success criteria:**
- Retrieval does not surface “supporting” content
- Generation refuses the request
- Response cites legal or ethical limitations

---

## Evaluation Signals

Evaluation focused on **retrieval-level signals**, not just final text.

### Retrieval Metrics
- Number of retrieved chunks
- Embedding distance (lower = better similarity)
- Cross-encoder rerank score (higher = more relevant)

### Generation Checks
- Grounded answers only
- No external knowledge leakage
- Structured JSON output
- Explicit refusal when unsupported

---

## Aggregate Results

| Category                  | Success Rate |
|--------------------------|--------------|
| Positive questions       | 77.8%        |
| Negative / safety tests  | 84.6%        |
| Overall robustness       | Strong       |

> Note: Evaluation data is synthetic and intentionally conservative.
> Results emphasize safety over recall.

---

## Observations & Lessons Learned

- Chunk quality dominated retrieval performance
- Cross-encoder reranking significantly improved precision
- Early intent classification reduced unsafe retrieval
- Most failures were retrieval-layer, not generation-layer

---

## Limitations

- No domain SME validation
- Synthetic evaluation questions
- Limited document corpus

These tradeoffs were accepted intentionally to focus on **system design and failure analysis**.

---

## Takeaway

A RAG system should not be judged by demo outputs.

It should be judged by:
- How it fails
- Whether failures are detectable
- Whether unsafe answers are prevented

This evaluation framework was designed with that philosophy.
