from pathlib import Path
from typing import List, Optional
import re
import pdfplumber
import json

from src.ingestion.models import Block

DISCARD_JSON_PATH = Path(__file__).resolve().parent.parent / "discard.json"

class PDFBlockExtractor:
    """
    Extracts raw blocks from a PDF document.
    Captures headings, paragraphs, tables, and list items as separate blocks.
    Optionally skips pages using discard.json
    """

    HEADING_RE = re.compile(r"^(PART|DIVISION|SUBDIVISION|SECTION|[A-Z][A-Z\s]+)$")

    def __init__(self):
        # Load the discard file
        if DISCARD_JSON_PATH.exists():
            print("Discard Path exist")
            with open(DISCARD_JSON_PATH, "r", encoding="utf-8") as f:
                self.discard_data = json.load(f)
        else:
            self.discard_data = {}

    def extract(self, file_path: str) -> List[Block]:
        blocks: List[Block] = []
        index = 0
        file_name = Path(file_path).name
        
        # Pages to skip
        skip_pages = set()
        if file_name in self.discard_data:
            print("DISCARD FILE EXISTS")
            d = self.discard_data[file_name]
            for key in ["front_matter_pages", "toc_pages", "any_other_pages"]:
                skip_pages.update(d.get(key, []))

        with pdfplumber.open(file_path) as pdf:
            for page_number, page in enumerate(pdf.pages, 1):
                page_text_lines = page.extract_text().split("\n") if page.extract_text() else []
                
                # Track previous line for heading detection
                prev_line: Optional[str] = None
                prev_line_index: Optional[int] = None

                # --- Extract tables first ---
                for table_number, table in enumerate(page.extract_tables(), 1):
                    # Before table: check if previous line is heading
                    if prev_line and self._looks_like_heading(prev_line):
                        blocks.append(
                            Block(
                                index=index,
                                type="heading",
                                text=prev_line.strip(),
                                style=f"page{page_number}-line{prev_line_index}"
                            )
                        )
                        index += 1

                    # Table block
                    table_text = "\n".join(["\t".join(cell or "" for cell in row) for row in table])
                    blocks.append(
                        Block(
                            index=index,
                            type="table",
                            text=table_text,
                            style=f"page{page_number}-table{table_number}"
                        )
                    )
                    index += 1

                # --- Extract text lines ---
                for line_number, line in enumerate(page_text_lines, 1):
                    text = line.strip()
                    if not text:
                        continue

                    # Skip if we already added it as heading above a table
                    if blocks and blocks[-1].text == text:
                        prev_line = text
                        prev_line_index = line_number
                        continue

                    # Detect simple numbered or bullet lists
                    if text.startswith(("-", "*")) or text[:3].isdigit() or text[:3].isalpha():
                        block_type = "list"
                    elif self._looks_like_heading(text):
                        block_type = "heading"
                    else:
                        block_type = "paragraph"

                    blocks.append(
                        Block(
                            index=index,
                            type=block_type,
                            text=text,
                            style=f"page{page_number}-line{line_number}"
                        )
                    )
                    index += 1
                    prev_line = text
                    prev_line_index = line_number

        print(f"Extracted {len(blocks)} blocks from PDF (headings, paragraphs, lists, tables)")
        return blocks

    def _looks_like_heading(self, text: str) -> bool:
        """
        Determines if a line looks like a heading.
        Simple heuristic: all caps, or matches legal section keywords.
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
    # Directories
    CONFIG_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = CONFIG_DIR.parent.parent.parent
    INPUT_DIR = PROJECT_ROOT / "docs"
    OUTPUT_DIR = PROJECT_ROOT / "data"

    extractor = PDFBlockExtractor()
    pdf_path = str(INPUT_DIR / "C2025C00378.pdf")
    blocks = extractor.extract(pdf_path)

    for b in blocks[:2]:
        print(f"[{b.index}] {b.type.upper()} | {b.style}")
        print(b.text)
        print("-" * 40)

    print(f"Total number of blocks: ({len(blocks)})")