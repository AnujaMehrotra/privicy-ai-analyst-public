from typing import List, Optional
from dataclasses import dataclass, field
from pathlib import Path

from src.ingestion.models import Block, Chunk, Heading, SectionNode
from src.ingestion.schemas import HEADING_ORDER
from .heading_classifier import PDFHeadingClassifier

from src.ingestion.precontent_cleaner import PreContentCleaner
from .block_extractor import PDFBlockExtractor

class SectionTreeBuilder:
    HEADING_ORDER = ["part", "chapter", "section", "subsection", "paragraph"]

    def __init__(self, heading_classifier=None):
        self.classifier = heading_classifier

    def build_tree(self, blocks: List[Block]) -> SectionNode:
        root = SectionNode(heading=None)  # dummy root
        stack = [root]

        for block in blocks:
            level = self._get_heading_level(block)
            number = self._get_heading_number(block)
            title = self._get_heading_title(block)

            if level:  # block is a heading
                parent = self._find_parent(stack, level)
                node = SectionNode(
                    heading=Heading(level=level, number=number, title=title, raw_text=block.text),
                    parent=parent
                )
                parent.add_child(node)

                # maintain stack: remove nodes of same or lower depth
                level_idx = self.HEADING_ORDER.index(level)
                stack = [n for n in stack if n.heading is None or self.HEADING_ORDER.index(n.heading.level) < level_idx]
                stack.append(node)

            else:  # regular content
                if stack:
                    stack[-1].content_blocks.append(block)

        return root

    def _get_heading_level(self, block: Block) -> Optional[str]:
        # Returns the first level in HEADING_ORDER that exists in metadata
        for level in self.HEADING_ORDER:
            if block.metadata.get(level):
                return level
        return None

    def _get_heading_number(self, block: Block) -> str:
        for level in self.HEADING_ORDER:
            num = block.metadata.get(level)
            if num:
                return num
        return ""

    def _get_heading_title(self, block: Block) -> str:
        return block.metadata.get("section_title") or block.text

    def _find_parent(self, stack: List[SectionNode], level: str) -> SectionNode:
        level_idx = self.HEADING_ORDER.index(level)
        # find nearest node in stack with higher hierarchy
        for node in reversed(stack):
            if node.heading is None:
                continue
            node_idx = self.HEADING_ORDER.index(node.heading.level)
            if node_idx < level_idx:
                return node
        return stack[0]  # fallback root
