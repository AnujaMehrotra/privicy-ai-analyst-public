import fitz  # PyMuPDF
from typing import List, Optional
from src.ingestion.models import Block

class PDFBlockExtractor:
    """
    Extracts atomic blocks from a PDF page, safely and robustly.
    Each block captures text, font-size/style, page number, and role.
    Designed for downstream processing with section tree, heading classifier, and chunker.
    """

    def extract_blocks(self, pdf_path: str) -> List[Block]:
        doc = fitz.open(pdf_path)
        blocks: List[Block] = []

        for page_idx in range(len(doc)):
            page = doc[page_idx]
            page_num = page_idx + 1

            page_dict = page.get_text("dict")
            if not isinstance(page_dict, dict):
                print(f"[WARN] Page {page_num} returned non-dict structure, skipping")
                continue

            page_blocks = page_dict.get("blocks", [])
            if not page_blocks:
                continue

            for b in page_blocks:
                lines = b.get("lines", [])
                if not lines:
                    continue

                text_chunks = []
                font_sizes = []

                # Iterate spans safely
                for line in lines:
                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        if text:
                            text_chunks.append(text)
                            font_sizes.append(span.get("size", 0))

                text = " ".join(text_chunks).strip()
                if not text:
                    continue

                # Heuristic style: largest font size in block
                font_size: Optional[float] = max(font_sizes) if font_sizes else None
                style = f"font_{int(font_size)}" if font_size else None

                # Build block
                blocks.append(Block(
                    index=len(blocks),
                    type="paragraph",
                    text=text,
                    style=style,
                    page_number=page_num,
                    role="body",
                    metadata={}
                ))

        print(f"[INFO] Extracted {len(blocks)} PDF blocks from {len(doc)} pages")
        return blocks
