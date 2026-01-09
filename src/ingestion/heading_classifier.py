import re
from typing import Optional
from src.ingestion.models import Block, Heading

class HeadingClassifier:
    """
    Classifies blocks into legal document headings.
    """

    PART_RE = re.compile(r"^Part\s+([IVX\d]+)\s*[—\-]\s*(.+?)(?:\s+\d+)?$", re.IGNORECASE)
    DIVISION_RE = re.compile(r"^Division\s+(\d+)\s*[—\-]\s*(.+?)(?:\s+\d+)?$", re.IGNORECASE)
    SUBDIVISION_RE = re.compile(r"^Subdivision\s+([A-Z])\s*[—\-]\s*(.+?)(?:\s+\d+)?$", re.IGNORECASE)
    SECTION_RE = re.compile(r"^(\d+[A-Z]?)\s+(.+?)(?:\s+\d+)?$")

    def classify(self, block: Block) -> Optional[Heading]:
        text = block.text.strip()
        if not text:
            return None

        if block.type != "paragraph":
            return None

        # Ignore subsection markers
        if re.match(r"^\(\w+\)$", text):
            return None

        # Ignore standalone numbers
        if re.match(r"^\d+[A-Z]?$", text):
            return None

        # PART
        m = self.PART_RE.match(text)
        if m:
            return Heading(level="part", number=m.group(1), title=m.group(2).strip(), raw_text=text)
        # DIVISION
        m = self.DIVISION_RE.match(text)
        if m:
            return Heading(level="division", number=m.group(1), title=m.group(2).strip(), raw_text=text)
        # SUBDIVISION
        m = self.SUBDIVISION_RE.match(text)
        if m:
            return Heading(level="subdivision", number=m.group(1), title=m.group(2).strip(), raw_text=text)
        # SECTION
        m = self.SECTION_RE.match(text)
        if m:
            return Heading(level="section", number=m.group(1), title=m.group(2).strip(), raw_text=text)

        return None


