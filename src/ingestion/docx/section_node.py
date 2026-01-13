from typing import List, Optional
from dataclasses import dataclass, field
from pathlib import Path

from src.ingestion.models import Block, SectionNode, Chunk
from src.ingestion.schemas import HEADING_ORDER
from .heading_classifier import HeadingClassifier
from src.ingestion.precontent_cleaner import PreContentCleaner
from .block_extractor import extract_blocks_from_docx

class SectionTreeBuilder:
    def __init__(self, heading_classifier):
        self.classifier = heading_classifier

    def build_tree(self, blocks: List["Block"]) -> SectionNode:
        root = SectionNode(heading=None)
        stack = [root]  # keep track of current parent nodes

        for block in blocks:
            heading = self.classifier.classify(block)
            if heading:
                # Find the right parent for this heading
                parent = self._find_parent(stack, heading.level)
                node = SectionNode(heading=heading, parent=parent)
                parent.children.append(node)
                stack.append(node)
            else:
                # Attach content to the last node in stack
                stack[-1].content_blocks.append(block)

        return root

    def _find_parent(self, stack: List[SectionNode], new_level: str) -> SectionNode:
        """
        Traverse stack backwards to find the closest node whose heading is
        at a higher level than new_level according to HEADING_ORDER.
        """
        new_index = HEADING_ORDER.index(new_level)
        for node in reversed(stack):
            if node.heading is None:
                return node  # root
            node_index = HEADING_ORDER.index(node.heading.level)
            if node_index < new_index:
                # This node is the proper parent
                # Remove nodes above it from stack
                while stack[-1] != node:
                    stack.pop()
                return node
        return stack[0]  # fallback to root

def print_tree(node: SectionNode, indent: int = 0):
    prefix = "  " * indent

    if node.heading:
        h = node.heading
        print(f"{prefix}{h.level.upper()} {h.number} — {h.title}")
    else:
        print(f"{prefix}ROOT")

    for child in node.children:
        print_tree(child, indent + 1)

def print_parts(node: SectionNode):
    if node.heading and node.heading.level == "part":
        h = node.heading
        print(f"PART {h.number} — {h.title}")

    for child in node.children:
        print_parts(child)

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

    tree = SectionTreeBuilder(HeadingClassifier()).build_tree(blocks)
    print_parts(tree)