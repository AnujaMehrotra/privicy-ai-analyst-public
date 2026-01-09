# toc_detector.py
import re
from typing import List
from pathlib import Path

from src.ingestion.models import Block

class TOCDetector:
    """
    Detects and removes Table of Contents blocks
    for both DOCX and PDF.
    """

    TOC_STYLE_PREFIX = "toc"

    def remove_toc(self, blocks: List[Block]) -> List[Block]:
        return [b for b in blocks if not self._is_toc_block(b)]

    def _is_toc_block(self, block: Block) -> bool:
        # 1. DOCX: style-based detection (strong signal)
        if block.style:
            if block.style.lower().startswith(self.TOC_STYLE_PREFIX):
                return True

        # 2. PDF / fallback: text-based heuristics
        return self._looks_like_toc_line(block.text)

    def _looks_like_toc_line(self, text: str) -> bool:
        text = text.strip()
        if not text:
            return False

        # "Section 1 ........ 5"
        if re.search(r"\.{3,}\s*\d+$", text):
            return True

        # "Section 1 5"
        if re.search(r"\s+\d+$", text):
            return True

        return False
