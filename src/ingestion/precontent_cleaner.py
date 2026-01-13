import re

from .models import Block

class PreContentCleaner:
    """
    Removes front matter and Table of Contents blocks for DOCX and PDF
    in a robust, auditable way.
    """

    TOC_STYLE_PREFIX = "toc"  # strong signal for DOCX

    def __init__(self, heading_classifier, source_format: str = "docx"):
        self.classifier = heading_classifier
        self.source_format = source_format.lower()

    def clean(self, blocks: list[Block], front_matter_pages: int = 3):
        removed_blocks = []

        first_heading_index = None
        if self.source_format == "docx":
            first_heading_index = self._find_first_structural_heading(blocks)

        for block in blocks:

            # PDF front matter: page-based ONLY
            if self.source_format == "pdf":
                if block.page_number is not None and block.page_number <= front_matter_pages:
                    removed_blocks.append(block)
                    continue

            # DOCX front matter: structure-based ONLY
            if self.source_format == "docx":
                if first_heading_index is None or block.index < first_heading_index:
                    removed_blocks.append(block)
                    continue

            # TOC detection (shared)
            if self._is_toc_block(block):
                removed_blocks.append(block)
                continue

            if block.role != "body":
                removed_blocks.append(block)
                continue

        cleaned_blocks = [b for b in blocks if b not in removed_blocks]

        return cleaned_blocks, removed_blocks


    def _find_first_structural_heading(self, blocks):
        for block in blocks:
            heading = self.classifier.classify(block)
            if heading and heading.level in {"part", "division", "section"}:
                return block.index
        return None

    def _is_toc_block(self, block):
        text = block.text.strip()
        if not text:
            return False

        if self.source_format == "docx":
            # Style-based strong signal
            if block.style and block.style.lower().startswith(self.TOC_STYLE_PREFIX):
                return True
                
        # Text heuristics (both DOCX & PDF)
        if re.search(r"\.{3,}\s*\d+$", text):
            return True
        if re.search(r"^\d+(\.\d+)*\s+\d+$", text):  # multi-level TOC like 1.1 5
            return True

        # Optional: for PDF, look for lines starting with 'Contents' or 'Table of Contents'
        if self.source_format == "pdf" and re.search(r"^contents\b", text, re.I):
            return True

        return False
