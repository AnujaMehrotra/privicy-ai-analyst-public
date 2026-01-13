import re
from typing import List
from src.ingestion.models import Block, Heading

class PDFHeadingClassifier:
    """
    Stateful heading classifier for APP Guidelines.
    Tracks current Part / Chapter / Section to assign metadata to body blocks.
    """

    HEADER_RE = re.compile(r"^(Chapter [A-Z]|Part \d+|Version \d+\.\d+)", re.IGNORECASE)
    FOOTER_RE = re.compile(r"Office of the Australian Information Commissioner — APP Guidelines", re.IGNORECASE)
    PAGE_RE = re.compile(r"^Page\s*\d+", re.IGNORECASE)
    VERSION_RE = re.compile(r"Version \d+\.\d+", re.IGNORECASE)

    HEADING_PATTERNS = [
        (r"^Part\s+(\d+)\s*—?\s*(.+)$", "part"),            # Part 1 — Title
        (r"^Chapter\s+([A-Z0-9]+)\s*[:\-]?\s*(.+)$", "chapter"),  # Chapter A: Title
        (r"^([A-Z]\.\d+)\s+(.+)$", "section"),              # A.18 Title
        (r"^(\d+[A-Z]*)\s+(.+)$", "subsection"),            # 6A Title
    ]

    def classify_blocks(self, blocks: List[Block]) -> List[Block]:
        # Stateful current hierarchy
        current_part = current_chapter = current_section = current_subsection = None

        for block in blocks:
            text = block.text.strip()

            # Skip pure headers/footers/noise
            if self._is_noise(text):
                block.role = "noise"
                continue

            heading_detected = False
            for pattern, level in self.HEADING_PATTERNS:
                m = re.match(pattern, text)
                if m:
                    number, title = m.groups()
                    heading = Heading(level=level, title=title.strip(), number=number.strip(), raw_text=text)
                    block.role = "heading"
                    block.metadata[level] = title.strip()

                    # Update state
                    if level == "part":
                        current_part = title.strip()
                        current_chapter = current_section = current_subsection = None
                    elif level == "chapter":
                        current_chapter = title.strip()
                        current_section = current_subsection = None
                    elif level == "section":
                        current_section = title.strip()
                        current_subsection = None
                    elif level == "subsection":
                        current_subsection = title.strip()
                    heading_detected = True
                    break

            # Assign current hierarchy to body blocks
            if not heading_detected:
                block.role = "body"
                block.metadata["part"] = current_part
                block.metadata["chapter"] = current_chapter
                block.metadata["section"] = current_section
                block.metadata["subsection"] = current_subsection
                # Use first line as section_title for context
                block.metadata["section_title"] = current_section or current_subsection or current_chapter or current_part

        return blocks

    def _is_noise(self, text: str) -> bool:
        return bool(
            self.FOOTER_RE.search(text)
            or self.HEADER_RE.match(text)
            or self.PAGE_RE.match(text)
            or self.VERSION_RE.search(text)
        )