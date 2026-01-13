from docx import Document
from typing import List
import sys
from pathlib import Path

from src.ingestion.models import Block  # updated Block class
from .heading_classifier import HeadingClassifier
from src.ingestion.precontent_cleaner import PreContentCleaner

def extract_blocks_from_docx(file_path: str) -> List[Block]:
    """
    Extracts atomic blocks from DOCX: paragraphs and tables.
    Returns a list of Block objects with index, type, text, and style.
    """
    doc = Document(file_path)
    blocks = []

    for idx, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            blocks.append(
                Block(
                    index=idx,
                    type="paragraph",
                    text=text,
                    style=para.style.name if para.style else None
                )
            )

    # Optional: handle tables if needed
    for t_idx, table in enumerate(doc.tables):
         blocks.append(Block(
            index=len(blocks),
            type="table",
            text="\n".join(cell.text.strip() for row in table.rows for cell in row.cells),
            style=None
        ))

    return blocks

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

    blocks = extract_blocks_from_docx(str(INPUT_DIR / f"{doc_id}.docx"))
    print(f"Extracted {len(blocks)} blocks:\n")
    
    blocks, removed_blocks = PreContentCleaner(HeadingClassifier(), source_format="docx").clean(blocks)

    # Print first 5 blocks for inspection
    for b in blocks[9:12]:
        print(f"Index: {b.index}, Type: {b.type}, Style: {b.style}")
        print(f"Text: {b.text[:100]}...\n")
