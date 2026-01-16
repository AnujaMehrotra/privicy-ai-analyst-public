DOCX
 └─ Blocks
     └─ TOC removed
         └─ Front-matter removed   ← NEW
             └─ Heading classification
                 └─ Section tree
                     └─ Chunking


pdf_docs/
├─ toc_visual_parser.py
├─ section_parser.py
├─ chunker.py
├─ main.py

Query
  ↓
Query normalization
  ↓
Metadata filter
  ↓
Stage 1 retrieval (cheap, wide)
  ↓
Stage 2 reranking (expensive, narrow)
  ↓
Final context set

Context shaping pipeline
retrieve
 → rerank
   → filter by score
     → authority sort
       → dedupe by section
         → cap to N
           → format context
             → generate answer

