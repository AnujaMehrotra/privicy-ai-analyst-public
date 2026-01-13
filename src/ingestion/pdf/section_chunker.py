from typing import List
import hashlib
from pathlib import Path
import json

from src.ingestion.models import Block, SectionNode, Chunk
from src.ingestion.schemas import HEADING_ORDER
from .heading_classifier import PDFHeadingClassifier
from src.ingestion.precontent_cleaner import PreContentCleaner
from .block_extractor import PDFBlockExtractor
from .section_node import SectionTreeBuilder

class SectionChunker:
    def __init__(self, max_chars=1500, min_chars=300, overlap=100):
        self.max_chars = max_chars
        self.min_chars = min_chars
        self.overlap = overlap

    def chunk_tree(self, root: SectionNode, doc_id: str, doc_type: str,
                act_title: str, source_format: str) -> List[Chunk]:
        chunks: List[Chunk] = []
        self._traverse_node(
            node=root,
            chunks=chunks,
            doc_id=doc_id,
            doc_type=doc_type,
            act_title=act_title,
            source_format=source_format,
        )
        return chunks

    def _traverse_node(
        self,
        node: SectionNode,
        chunks: list,
        doc_id: str,
        doc_type: str,
        act_title: str,
        source_format: str,
    ):
        # 1️⃣ Collect lineage for this node
        lineage = self._collect_lineage(node)

        # 2️⃣ Chunk this node’s content
        if node.content_blocks:
            text = "\n\n".join(b.text for b in node.content_blocks).strip()
            if text:
                node_chunks = self._chunk_text(
                    text=text,
                    lineage=lineage,
                    doc_id=doc_id,
                    doc_type=doc_type,
                    act_title=act_title,
                    source_format=source_format,
                )
                chunks.extend(node_chunks)

        # 3️⃣ Recurse
        for child in node.children:
            self._traverse_node(
                node=child,
                chunks=chunks,
                doc_id=doc_id,
                doc_type=doc_type,
                act_title=act_title,
                source_format=source_format,
            )

    def _collect_lineage(self, node: SectionNode) -> dict:
        """
        Walks up the tree and collects heading metadata.
        """
        lineage = {
            "part": "",
            "chapter": "",
            "section": "",
            "subsection": "",
            "paragraph": "",
            "section_title": "",
        }

        current = node
        while current:
            if current.heading:
                level = current.heading.level
                if level in lineage:
                    lineage[level] = current.heading.number or current.heading.title
                    if level == "section":
                        lineage["section_title"] = current.heading.title
            current = current.parent

        return lineage

    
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
            chunk_id = hashlib.md5((chunk_text[:50] + str(start)).encode()).hexdigest()[:16]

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
    json_path = output_dir / f"{base_name}.json"
    json_chunks = [
        {"chunk_id": c.id, "content": c.content, "metadata": c.metadata}
        for c in chunks
    ]
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_chunks, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON: {json_path}")

    # Human-readable TXT
    txt_path = output_dir / f"{base_name}.txt"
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

