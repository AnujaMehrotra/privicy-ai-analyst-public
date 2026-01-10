from pathlib import Path
import os
import fitz
from .toc_parser_app_guidelines import parse_first_toc
from .chunker import chunk_body_pages, split_chunks_with_metadata
from .export_chunks import export_subchunks_single_file


# Directories
CONFIG_DIR = Path(__file__).resolve().parent.parent.parent.parent
INPUT_DIR = CONFIG_DIR / "docs"
OUTPUT_DIR = CONFIG_DIR / "data"
base_name = "app-guidelines-july-2019_pdf"
doc_id = base_name.split("_")[0]
doc_type = base_name.split("_")[1]
pdf_path = str(INPUT_DIR / f"{doc_id}.pdf")
print(os.path.exists(pdf_path)) 

# 1️⃣ Blueprint from first TOC
blueprint = parse_first_toc(pdf_path, toc_page=3)

# 2️⃣ Extract body pages
doc = fitz.open(pdf_path)
pages = []
for page in doc[4:]:
    blocks = [{"text": b[4].strip(), "font_size": 12} for b in page.get_text("blocks") if b[4].strip()]
    if blocks:
        pages.append({"blocks": blocks})

# 3️⃣ Chunk by Part/Chapter (your strong metadata)
chunks = chunk_body_pages(pages, blueprint)
print(f"Number of chunks (Part/Chapter level): {len(chunks)}")

# 4️⃣ Intelligent sub-chunking
sub_chunks = split_chunks_with_metadata(chunks, chunk_size=1000, chunk_overlap=100)
print(f"Number of sub-chunks (sentence-aware): {len(sub_chunks)}")

# 5️⃣ Export single TXT and JSON
export_subchunks_single_file(sub_chunks, OUTPUT_DIR, base_name)