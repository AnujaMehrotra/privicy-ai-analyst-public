from pathlib import Path
import hashlib
from typing import List
import json

from src.ingestion.models import SectionNode, Chunk
from .section_tree import HEADING_ORDER

# Directories
CONFIG_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CONFIG_DIR.parent.parent

INPUT_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "data"

class SectionChunker:
    """
    Produces chunks from section nodes only.
    Handles content before first heading without breaking metadata.
    """

    def __init__(self, max_chars=1500, min_chars=300, overlap=100):
        self.max_chars = max_chars
        self.min_chars = min_chars
        self.overlap = overlap

    def chunk_tree(self, root: SectionNode) -> list:
        chunks = []

        for node in self._iter_content_nodes(root):
            chunks.extend(self._chunk_node(node))

        return chunks

    def _iter_content_nodes(self, node: SectionNode):
        if node.content_blocks:
            yield node
        for child in node.children:
            yield from self._iter_content_nodes(child)

    def _chunk_node(self, node: SectionNode):
        text = self._blocks_to_text(node.content_blocks)
        if not text:
            return []

        chunks = []
        start = 0
        length = len(text)

        while start < length:
            end = min(start + self.max_chars, length)

            # End at paragraph boundary if possible
            para_end = text.rfind("\n\n", start, end)
            if para_end != -1 and para_end > start + self.min_chars:
                end = para_end

            chunk_text = text[start:end].strip()
            if not chunk_text:
                break

            # Use proper metadata only if node has a real heading
            metadata = self._build_metadata(node) if node.heading else {
                "section": None,
                "section_title": None,
            }

            chunk_id = self._make_id(node, chunk_text, len(chunks))

            chunks.append(
                Chunk(
                    id=chunk_id,
                    content=chunk_text,
                    metadata=metadata
                )
            )

            # Overlap handling to prevent infinite loop
            new_start = end - self.overlap
            if new_start <= start:
                new_start = end
            start = new_start

        return chunks

    def _blocks_to_text(self, blocks):
        return "\n\n".join(b.text.strip() for b in blocks if b.text.strip())

    def _build_metadata(self, node: SectionNode):
        lineage = self._collect_lineage(node)
        metadata = {
            "section": node.heading.number,
            "section_title": node.heading.title,
        }
        for level, heading in lineage.items():
            metadata[level] = heading.number
            metadata[f"{level}_title"] = heading.title
        return metadata

    def _collect_lineage(self, node: SectionNode):
        lineage = {}
        current = node.parent
        while current and current.heading:
            lineage[current.heading.level] = current.heading
            current = current.parent
        return lineage

    def _make_id(self, node: SectionNode, text: str, index: int):
        base = f"{node.heading.number if node.heading else 'pre'}-{index}-{text[:50]}"
        return hashlib.md5(base.encode()).hexdigest()[:16]


def save_chunks(chunks: List[Chunk], base_name):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # JSON output
    json_path = OUTPUT_DIR / f"{base_name}_chunks.json"
    # Convert chunks to dicts
    json_chunks = [
        {"chunk_id": c.id, "content": c.content, "metadata": c.metadata}
        for c in chunks
    ]
    
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_chunks, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON: {json_path}")

    # Human-readable TXT
    txt_path = OUTPUT_DIR / f"{base_name}_chunks.txt"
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
