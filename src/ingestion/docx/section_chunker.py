from typing import List
import hashlib
from pathlib import Path
import json
from uuid import uuid4

from src.ingestion.models import Block, SectionNode, Chunk
from src.ingestion.schemas import HEADING_ORDER
from .heading_classifier import HeadingClassifier
from src.ingestion.precontent_cleaner import PreContentCleaner
from .block_extractor import extract_blocks_from_docx
from .section_node import SectionTreeBuilder

class SectionChunker:
    def __init__(self, max_chars=1500, min_chars=300, overlap=100):
        self.max_chars = max_chars
        self.min_chars = min_chars
        self.overlap = overlap

    def chunk_tree(self, root: "SectionNode", doc_id: str, doc_type: str, act_title: str, source_format: str) -> List[dict]:
        """
        Traverse the section tree and return canonical chunks as dicts
        """
        chunks = []
        self._traverse_node(root, lineage={}, chunks=chunks, doc_id=doc_id, doc_type=doc_type,
                            act_title=act_title, source_format=source_format)
        return chunks

    def _traverse_node(self, node: "SectionNode", lineage: dict, chunks: List[dict],
                       doc_id: str, doc_type: str, act_title: str, source_format: str):
        # Update lineage if node has a heading
        if node.heading:
            lineage = lineage.copy()
            level = node.heading.level
            lineage[level] = node.heading.number
            lineage[f"{level}_title"] = node.heading.title

        # Combine content blocks to text
        text = "\n\n".join(b.text.strip() for b in node.content_blocks if b.text.strip())

        # Chunk text
        chunks.extend(self._chunk_text(text, lineage, doc_id, doc_type, act_title, source_format))

        # Recurse into children
        for child in node.children:
            self._traverse_node(child, lineage, chunks, doc_id, doc_type, act_title, source_format)

    def _chunk_text(self, text: str, lineage: dict, doc_id: str, doc_type: str, act_title: str, source_format: str) -> List[dict]:
        chunks = []
        start = 0
        length = len(text)

        while start < length:
            end = min(start + self.max_chars, length)

            # Prefer paragraph boundary
            para_end = text.rfind("\n\n", start, end)
            if para_end != -1 and para_end > start + self.min_chars:
                end = para_end

            chunk_text = text[start:end].strip()
            if not chunk_text:
                break

            # Build canonical metadata
            metadata = {
                "doc_id": doc_id,
                "doc_type": doc_type,
                "act_title": act_title,
                "source_format": source_format,
            }
            for field in ["part", "division", "subdivision", "section", "subsection", "paragraph"]:
                metadata[field] = lineage.get(field) or ""
            # For section_title, prefer title, fallback to section number, else empty string
            metadata["section_title"] = lineage.get("section_title") or lineage.get("section") or ""

            # Chunk ID
            chunk_id = str(uuid4())

            chunks.append({
                "chunk_id": chunk_id,
                "content": chunk_text,
                "metadata": metadata
            })

            # Move start pointer with overlap
            new_start = end - self.overlap
            if new_start <= start:
                new_start = end
            start = new_start

        return chunks

def save_chunks(chunks: List[Chunk], base_name: str, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)

    # JSON output
    json_path = output_dir / f"{base_name}_chunks.json"
    json_chunks = [
        {"chunk_id": c.id, "content": c.content, "metadata": c.metadata}
        for c in chunks
    ]
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_chunks, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON: {json_path}")

    # Human-readable TXT
    txt_path = output_dir / f"{base_name}_chunks.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        for i, c in enumerate(chunks, 1):
            f.write(f"\n{'='*80}\n")
            f.write(f"CHUNK {i}\n")
            f.write(f"ID: {c.id}\n")
            f.write(f"Metadata: {json.dumps(c.metadata, indent=2)}\n")
            f.write(f"{'='*80}\n\n")
            f.write(c.content)
            f.write("\n\n")
    print(f"Saved TXT: {txt_path}")

# --------------------------
# Test / quick check
# --------------------------
if __name__ == "__main__":
    # Directories
    CONFIG_DIR = Path(__file__).resolve().parent.parent.parent.parent
    INPUT_DIR = CONFIG_DIR / "docs"
    OUTPUT_DIR = CONFIG_DIR / "data"
    base_name = "C2025C00378_docx"
    doc_id = base_name.split("_")[0]

    # 1️⃣ Extract blocks from DOCX
    blocks = extract_blocks_from_docx(str(INPUT_DIR / f"{doc_id}.docx"))
    print(f"Extracted {len(blocks)} blocks:\n")
    
    # 2️⃣ Remove front matter + TOC
    heading_classifier = HeadingClassifier()
    cleaner = PreContentCleaner(heading_classifier, source_format="docx")
    blocks, removed_blocks = cleaner.clean(blocks)
    print(f"After front matter + TOC removal: {len(blocks)} blocks remaining")

    # 3️⃣ Build section tree
    tree_builder = SectionTreeBuilder(heading_classifier)
    tree = tree_builder.build_tree(blocks)
    for node in tree.children[:5]:
        print(node.heading, len(node.content_blocks))

    # 4️⃣ Chunk the tree
    chunker = SectionChunker(max_chars=1500, min_chars=300, overlap=100)
    chunks = chunker.chunk_tree(
        root=tree,
        doc_id=doc_id,
        doc_type="act",
        act_title="Privacy Act 1988",
        source_format="docx"
    )

    print(f"Generated {len(chunks)} chunks")
    for i, c in enumerate(chunks[:5]):
        print("="*50)
        print(f"CHUNK {i+1} | ID: {c['chunk_id']}")
        print(f"Metadata: {c['metadata']}")
        print(c['content'][:200], "...\n")  # first 200 chars

    chunk_objects = [Chunk(id=c["chunk_id"], content=c["content"], metadata=c["metadata"]) for c in chunks]
    save_chunks(chunk_objects, base_name, OUTPUT_DIR)
