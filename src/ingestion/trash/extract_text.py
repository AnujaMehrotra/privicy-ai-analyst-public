# extract_text.py
import fitz

def extract_pages(pdf_path: str):
    doc = fitz.open(pdf_path)
    pages = []

    for page_number, page in enumerate(doc, start=1):
        height = page.rect.height
        text_dict = page.get_text("dict")

        blocks_out = []

        for block in text_dict["blocks"]:
            if block["type"] != 0:
                continue

            for line in block["lines"]:
                text = ""
                max_font = 0
                y_positions = []

                for span in line["spans"]:
                    text += span["text"]
                    max_font = max(max_font, span["size"])
                    y_positions.append(span["bbox"][1])

                text = text.strip()
                if not text:
                    continue

                blocks_out.append({
                    "text": text,
                    "font_size": round(max_font, 1),
                    "y": min(y_positions),
                    "page_height": height
                })

        pages.append({
            "page_number": page_number,
            "blocks": blocks_out
        })

    return pages
