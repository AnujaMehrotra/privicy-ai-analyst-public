from pathlib import Path
from typing import List, Optional
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
import re

from src.ingestion.C2025C00378_docx.models import Block


class DOCXBlockExtractor:
    """
    Extracts raw blocks from a DOCX document.
    Captures headings, paragraphs, tables, and list items.
    """

    HEADING_RE = re.compile(r"^(PART|DIVISION|SUBDIVISION|SECTION|[A-Z][A-Z\s]+)$")

    def extract(self, file_path: str) -> List[Block]:
        doc = Document(file_path)
        blocks: List[Block] = []
        index = 0

        prev_text: Optional[str] = None  # For detecting heading before table

        for element in doc.element.body:
            # Paragraph
            if element.tag.endswith("p"):
                para = Paragraph(element, doc)
                text = para.text.strip() if para.text else ""
                if not text:
                    continue

                # Determine block type
                if self._looks_like_heading(text):
                    block_type = "heading"
                elif text.startswith(("-", "*")) or text[:3].isdigit() or text[:3].isalpha():
                    block_type = "list"
                else:
                    block_type = "paragraph"

                blocks.append(
                    Block(
                        index=index,
                        type=block_type,
                        text=text,
                        style=para.style.name if para.style else None,
                    )
                )
                prev_text = text
                index += 1

            # Table
            elif element.tag.endswith("tbl"):
                table = Table(element, doc)
                table_text = self._extract_table_text(table)

                # Optional: add previous line as heading if it looks like one
                if prev_text and self._looks_like_heading(prev_text):
                    # Check if already added as heading to avoid duplicates
                    if not (blocks and blocks[-1].text == prev_text and blocks[-1].type == "heading"):
                        blocks.append(
                            Block(
                                index=index,
                                type="heading",
                                text=prev_text,
                                style=None
                            )
                        )
                        index += 1

                blocks.append(
                    Block(
                        index=index,
                        type="table",
                        text=table_text,
                        style=None
                    )
                )
                index += 1

        print(f"Extracted {len(blocks)} blocks from DOCX (headings, paragraphs, lists, tables)")
        return blocks

    def _extract_table_text(self, table: Table) -> str:
        """
        Extract table as plain text, row by row.
        """
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows.append(" | ".join(cells))
        return "\n".join(rows)

    def _looks_like_heading(self, text: str) -> bool:
        """
        Determines if a paragraph looks like a heading.
        Heuristic: all caps or legal section keywords.
        """
        text = text.strip()
        if not text:
            return False
        if text.isupper():
            return True
        if self.HEADING_RE.match(text):
            return True
        return False

if __name__ == "__main__":
    extractor = DOCXBlockExtractor()
    # Directories
    CONFIG_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = CONFIG_DIR.parent.parent.parent
    INPUT_DIR = PROJECT_ROOT / "docs"
    OUTPUT_DIR = PROJECT_ROOT / "data"

    #docx_files = list(INPUT_DIR.glob("*.docx"))
    blocks = extractor.extract(str(INPUT_DIR / "C2025C00378.docx"))

    for b in blocks[:20]:
        print(f"[{b.index}] {b.type.upper()} | {b.style}")
        print(b.text)
        print("-" * 40)