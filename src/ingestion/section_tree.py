from pathlib import Path
from typing import List
from src.ingestion.models import Block, SectionNode, Heading
from src.ingestion.heading_classifier import HeadingClassifier
from src.ingestion.toc_detector import TOCDetector
from src.ingestion.front_matter import FrontMatterRemover
from src.ingestion.docx_docs.block_extractor import DOCXBlockExtractor
from src.ingestion.pdf_docs.block_extractor import PDFBlockExtractor

HEADING_ORDER = {
    "part": 1,
    "division": 2,
    "subdivision": 3,
    "section": 4,
}


class SectionTreeBuilder:
    """
    Builds a hierarchical section tree from blocks (DOCX).
    """
    def __init__(self):
        self.classifier = HeadingClassifier()

    def build(self, blocks: List[Block]) -> SectionNode:
        root = SectionNode(heading=None, parent=None)
        stack: List[SectionNode] = [root]

        for block in blocks:
            heading = self.classifier.classify(block)

            if heading:
                new_level = HEADING_ORDER[heading.level]  # Keep your docx HEADING_ORDER

                # Pop until a valid parent
                while len(stack) > 1:
                    top = stack[-1]
                    top_level = HEADING_ORDER[top.heading.level] if top.heading else 0
                    if top_level < new_level:
                        break
                    stack.pop()

                parent = stack[-1]
                node = SectionNode(heading=heading, parent=parent)
                parent.add_child(node)
                stack.append(node)
            else:
                # Add content to current section
                stack[-1].content_blocks.append(block)

        return root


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

if __name__ == "__main__":
    extractor = DOCXBlockExtractor()
    # Directories
    CONFIG_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = CONFIG_DIR.parent.parent.parent
    INPUT_DIR = PROJECT_ROOT / "docs"

    blocks = extractor.extract(str(INPUT_DIR / "C2025C00378.docx"))
    print(f"Total number of blocks before TOC removal: ({len(blocks)})")

    blocks = TOCDetector().remove_toc(blocks)
    print(f"Total number of blocks after TOC removal: ({len(blocks)})")

    blocks = FrontMatterRemover().remove(blocks)
    print(f"Total number of blocks after front matter removal: ({len(blocks)})")

    tree = SectionTreeBuilder().build(blocks)
    print_parts(tree)