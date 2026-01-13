from langchain.text_splitter import RecursiveCharacterTextSplitter
import uuid
import re

# Optional: subsections like (1), (a), (i)
SUBSECTION_RE = re.compile(r'^\(\d+\)|^\([a-z]\)|^\([ivx]+\)', re.I)

# Regex for detecting headings in merged page text
PART_RE = re.compile(r'(Part\s+\d+)\s*[\-–—]\s*(.+)', re.I)
CHAPTER_RE = re.compile(r'(Chapter\s+[A-Z0-9]+)\s*[:\-–]\s*(.+)', re.I)
VERSION_RE = re.compile(r'^Version\s*\d+(\.\d+)?', re.I)


def make_chunk_id():
    return uuid.uuid4().hex


def chunk_body_pages(pages, blueprint):
    """
    Chunk the body pages of APP Guidelines PDF.

    Args:
        pages (list): list of dicts with page text and font info
                      e.g., [{"blocks": [{"text": "...", "font_size": ...}, ...]}, ...]
        blueprint (dict): output of parse_first_toc()

    Returns:
        list: chunks with metadata and text
    """
    chunks = []
    current_chunk = None
    current_part = None
    current_chapter = None

    for page_num, page in enumerate(pages):
        # Merge all blocks into a single text for regex matching
        page_text = " ".join([b["text"].strip() for b in page["blocks"] if b["text"].strip()])
        if not page_text:
            continue

        # --- Detect Part heading ---
        part_match = PART_RE.search(page_text)
        if part_match:
            part_id = part_match.group(1).strip()
            part_title = part_match.group(2).strip()
            if part_id in blueprint:
                current_part = part_id
                current_chapter = None
                # Close previous chunk
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = {
                    "id": make_chunk_id(),
                    "part": current_part,
                    "chapter": None,
                    "text": [],
                    "confidence": 1.0
                }

        # --- Detect Chapter heading ---
        chapter_match = None
        if current_part:
            for chapter_id, chapter_title in blueprint[current_part]["chapters"].items():
                # Regex partial match
                if re.search(rf'{chapter_id}\b', page_text, re.I):
                    chapter_match = (chapter_id, chapter_title)
                    break

        if chapter_match:
            current_chapter, chapter_title = chapter_match
            # Close previous chunk
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = {
                "id": make_chunk_id(),
                "part": current_part,
                "chapter": current_chapter,
                "text": [],
                "confidence": 1.0
            }

        # --- Split page text into lines and append to chunk ---
        if current_chunk:
            for line in page_text.splitlines():
                line = line.strip()
                if not line:
                    continue
                # Skip version/date lines
                if VERSION_RE.match(line):
                    continue
                # Optional: handle subsections
                if SUBSECTION_RE.match(line):
                    current_chunk["text"].append(f"\n{line}")
                else:
                    current_chunk["text"].append(line)

    # Append last chunk
    if current_chunk:
        chunks.append(current_chunk)

    return chunks

def split_chunks_with_metadata(chunks, chunk_size=1000, chunk_overlap=100):
    """
    Split each Part/Chapter chunk into smaller sub-chunks intelligently.

    Args:
        chunks (list): output of your chunk_body_pages()
        chunk_size (int): max number of characters per sub-chunk
        chunk_overlap (int): overlap in characters

    Returns:
        list: sub-chunks with metadata
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len
    )

    sub_chunks = []

    for chunk in chunks:
        # Merge text lines into single string
        text = "\n".join(chunk["text"])
        splits = splitter.split_text(text)
        for s in splits:
            sub_chunks.append({
                "id": make_chunk_id(),
                "part": chunk["part"],
                "chapter": chunk["chapter"],
                "text": s
            })

    return sub_chunks