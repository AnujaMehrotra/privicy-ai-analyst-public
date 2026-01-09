from pathlib import Path
from .block_extractor import DOCXBlockExtractor
from typing import List
import re

from src.ingestion.models import Block
from src.ingestion.toc_detector import TOCDetector
from src.ingestion.front_matter import FrontMatterRemover
from src.ingestion.heading_classifier import HeadingClassifier
from src.ingestion.section_tree import SectionTreeBuilder, print_tree
from src.ingestion.chunker import SectionChunker, save_chunks

extractor = DOCXBlockExtractor()
# Directories
CONFIG_DIR = Path(__file__).resolve().parent.parent.parent.parent
INPUT_DIR = CONFIG_DIR / "docs"
OUTPUT_DIR = CONFIG_DIR / "data"
base_name = "C2025C00378_docx"
doc_id = base_name.split("_")[0]

blocks = extractor.extract(str(INPUT_DIR / f"{doc_id}.docx"))
blocks = TOCDetector().remove_toc(blocks)
blocks = FrontMatterRemover().remove(blocks)
tree = SectionTreeBuilder().build(blocks)
# print_tree(tree)
print("Finished building section tree")

def count_sections(node):
    count = 0
    if node.heading and node.heading.level == "section":
        count += 1
    for c in node.children:
        count += count_sections(c)
    return count

print(f"Total sections: {count_sections(tree)}")
print("Finished counting sections")

for part in tree.children[:5]:
    h = part.heading
    #print(f"{h.level.upper()} {h.number} — {h.title}")

def debug_content(node, depth=0):
    if node.content_blocks:
        print("  " * depth, 
              node.heading.level if node.heading else "ROOT",
              node.heading.number if node.heading else "",
              "CONTENT_BLOCKS:", len(node.content_blocks))
    for c in node.children:
        debug_content(c, depth + 1)

#debug_content(tree)
print("Fine till here")

chunker = SectionChunker()
chunks = chunker.chunk_tree(tree)
print("Chunks created")
print("TOTAL CHUNKS:", len(chunks))
for c in chunks[100:105]:
    print("=" * 60)
    print(c.metadata)
    print(c.content[:300])

save_chunks(chunks, base_name)
print("Saved the Chunks")