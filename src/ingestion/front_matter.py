from typing import List
from pathlib import Path
import re

from src.ingestion.models import Block
from src.ingestion.heading_classifier import HeadingClassifier

class FrontMatterRemover:
    """
    Removes publisher front-matter for DOCX.
    Everything before first Part/Division/Section heading.
    """
    def __init__(self):
        self.classifier = HeadingClassifier()

    def remove(self, blocks: List[Block]) -> List[Block]:
        start_index = self._find_first_structural_heading(blocks)
        if start_index is None:
            return blocks
        return [b for b in blocks if b.index >= start_index]

    def _find_first_structural_heading(self, blocks: List[Block]) -> int | None:
        for block in blocks:
            heading = self.classifier.classify(block)
            if heading and heading.level in {"part", "division", "section"}:
                return block.index
        return None

