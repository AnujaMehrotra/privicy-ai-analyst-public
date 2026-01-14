import re
from dataclasses import dataclass, field
from typing import Literal, Optional, List, Dict, Any

@dataclass
class Block:
    """
    Atomic unit extracted from DOCX.
    One block == one paragraph or one table.
    """
    index: int
    type: Literal["paragraph", "table"]
    text: str
    style: Optional[str] = None
    page_number: Optional[int] = None  # DOCX will keep None, PDF will set actual page
    role: Optional[str] = None
    metadata: Dict[str, Optional[str]] = field(default_factory=dict)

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

        # Fallback: look for first block that looks like "1 ", "1. ", "Clause 1", etc.
        if first_heading_index is None:
            for i, block in enumerate(blocks):
                txt = block.text.strip()
                if re.match(r'^(clause\s+)?\d+(\.\d+)*\b', txt, re.I) or \
                   re.match(r'^\d+\.\s', txt):
                    first_heading_index = i
                    print("Used fallback clause/section detection at index", i)
                    break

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
            
        cleaned_blocks = [b for b in blocks if b not in removed_blocks]

        return cleaned_blocks, removed_blocks


    def _find_first_structural_heading(self, blocks):
        print("Looking for first structural heading...")
        for block in blocks:
            heading = self.classifier.classify(block)
            if heading:
                print(f"  Found heading → level: {heading.level!r}, text: {block.text[:70]!r}")
                if heading.level in {"part", "division", "section"}:
                    print("   → MATCH! Returning index", block.index)
                    return block.index
            # Optional: also show top candidates
            elif len(block.text.strip()) > 20 and block.text.strip()[0].isdigit():
                print(f"  Possible missed heading? → {block.text[:70]!r}")
        print("→ No structural heading found at all")
        return None

    def _is_toc_block(self, block):
        text = block.text.strip()
        if not text: return False
        # Strong DOCX style signal — keep this
        if block.style and block.style.lower().startswith(self.TOC_STYLE_PREFIX): return True
        # Much stricter text patterns — require "contents" or many levels + dots + number
        lower_text = text.lower()
        # Title-like TOC headers
        if re.search(r"^(table of )?(contents|provisions)", lower_text): return True
        # Require at least dots AND page number, AND short line
        if len(text) < 80 and re.search(r"\.{3,}\s*\d{1,3}$", text):
            # Optional: require it starts with number or known TOC start
            if re.match(r"^\d+(\.\d+)*\s", text) or "preliminary" in lower_text: return True        
        if self.source_format == "docx":
            # Style-based strong signal
            if block.style and block.style.lower().startswith(self.TOC_STYLE_PREFIX): return True    
        # Text heuristics (both DOCX & PDF)
        if re.search(r"\.{3,}\s*\d+$", text): return True
        if re.search(r"^\d+(\.\d+)*\s+\d+$", text): return True # multi-level TOC like 1.1 5
        # Optional: for PDF, look for lines starting with 'Contents' or 'Table of Contents'
        if self.source_format == "pdf" and re.search(r"^contents\b", text, re.I): return True
        return False
