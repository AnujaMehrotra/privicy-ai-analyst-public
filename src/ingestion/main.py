from typing import List
from pathlib import Path
import re

from src.ingestion.models import Block
from src.ingestion.docx_docs.block_extractor import DOCXBlockExtractor
from src.ingestion.pdf_docs.block_extractor import PDFBlockExtractor
from src.ingestion.toc_detector import TOCDetector
from src.ingestion.front_matter import FrontMatterRemover
from src.ingestion.heading_classifier import HeadingClassifier
from src.ingestion.section_tree import SectionTreeBuilder, print_tree
from src.ingestion.chunker import SectionChunker, save_chunks

################## Only parameter to change ##################
base_name = "C2025C00378_docx"
##############################################################

# Determine document type and extractor
doc_id, doc_type = base_name.split("_")
if doc_type == "pdf":
    extractor = PDFBlockExtractor()
elif doc_type == "docx":
    extractor = DOCXBlockExtractor()
else:
    raise ValueError(f"Unsupported document type: {doc_type}. Expected 'pdf' or 'docx'.")

# Directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
INPUT_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "data"

# Extract blocks
file_path = INPUT_DIR / f"{doc_id}.{doc_type}"
blocks: List[Block] = extractor.extract(str(file_path))
print(f"Total blocks: {len(blocks)}")

# Remove TOC and front matter
blocks = TOCDetector().remove_toc(blocks)
print(f"Blocks after TOC removal: {len(blocks)}")

blocks = FrontMatterRemover().remove(blocks)
print(f"Blocks after front matter removal: {len(blocks)}")

# Build section tree
tree = SectionTreeBuilder().build(blocks)
#print_tree(tree)
print("Finished building section tree")

# Count sections
def count_sections(node) -> int:
    return sum(
        1 if node.heading and node.heading.level == "section" else 0
        for node in [node] + node.children
    ) + sum(count_sections(c) for c in node.children)

print(f"Total sections: {count_sections(tree)}")
print("Finished counting sections")

# Chunking
chunker = SectionChunker()
chunks = chunker.chunk_tree(tree)
print(f"TOTAL CHUNKS: {len(chunks)}")

# Sample output for inspection
#for c in chunks[100:105]:
    #print("=" * 60)
    #print(c.metadata)
    #print(c.content[:300])

# Save chunks
save_chunks(chunks, base_name)
print("Saved the chunks")
