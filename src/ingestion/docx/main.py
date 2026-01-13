from typing import List
import hashlib
from pathlib import Path
import json

from src.ingestion.models import Block, SectionNode, Chunk
from src.ingestion.schemas import HEADING_ORDER
from .heading_classifier import HeadingClassifier
from src.ingestion.precontent_cleaner import PreContentCleaner
from .block_extractor import extract_blocks_from_docx
from .section_node import SectionTreeBuilder
from .section_chunker import SectionChunker, save_chunks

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
