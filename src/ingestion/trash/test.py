# main.py
from pathlib import Path
from .extract_text import extract_pages
from .clean_layout import remove_headers_footers
from .heading_logic import detect_font_levels
from .chunker import chunk_sections
from .writers import write_chunks
from .toc_extractor import extract_logical_toc, build_section_blueprint
from .toc_parser import parse_visual_toc

# Directories
CONFIG_DIR = Path(__file__).resolve().parent.parent.parent.parent
INPUT_DIR = CONFIG_DIR / "docs"
OUTPUT_DIR = CONFIG_DIR / "data"
base_name = "C2025C00378_pdf"
doc_id = base_name.split("_")[0]
doc_type = base_name.split("_")[1]
PDF_PATH = str(INPUT_DIR / f"{doc_id}.pdf")

def main():
    pages = extract_pages(PDF_PATH)
    pages = remove_headers_footers(pages)

    font_levels = detect_font_levels(pages)
    toc_items = extract_logical_toc(PDF_PATH)
    blueprint = parse_visual_toc(PDF_PATH, toc_pages=5)

    chunks, diagnostics = chunk_sections(pages, blueprint)
    # Print TOC keys vs first body headings
    print("TOC keys:", list(blueprint.keys())[:20])
    for page in pages[:5]:
        for b in page["blocks"][:5]:
            print("BODY:", b["text"])

    write_chunks(chunks, base_name)
    print(f"Created {len(chunks)} clean section chunks")

if __name__ == "__main__":
    main()


