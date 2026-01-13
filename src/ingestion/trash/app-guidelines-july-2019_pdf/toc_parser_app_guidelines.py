import fitz
import re

# Regex patterns for TOC lines
PART_RE = re.compile(r'Part\s+(\d+)\s*[\-–—]\s*(.+)', re.I)
CHAPTER_RE = re.compile(r'Chapter\s+([A-Z0-9]+)\s*[:\-–]\s*(.+)', re.I)

def parse_first_toc(pdf_path, toc_page=3):
    """
    Parse the first TOC page of the APP Guidelines PDF to build blueprint.
    
    Args:
        pdf_path (str): Path to PDF
        toc_page (int): 0-indexed page number containing first TOC
    
    Returns:
        dict: blueprint mapping part -> metadata (title + chapters)
              Example:
              {
                  "Part 1": {
                      "title": "Consideration of personal information privacy",
                      "chapters": {
                          "Chapter 1": "APP 1 — Open and transparent management of personal information",
                          ...
                      }
                  },
                  ...
              }
    """
    doc = fitz.open(pdf_path)
    if toc_page >= len(doc):
        raise ValueError(f"PDF has only {len(doc)} pages, toc_page={toc_page} is out of range")

    page = doc[toc_page]
    text = page.get_text("text")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    blueprint = {}
    current_part = None

    for line in lines:
        # Detect Part heading
        m = PART_RE.match(line)
        if m:
            part_id = f"Part {m.group(1)}"
            part_title = m.group(2).strip()
            current_part = part_id
            blueprint[current_part] = {"title": part_title, "chapters": {}}
            continue

        # Detect Chapter heading under current Part
        m = CHAPTER_RE.match(line)
        if m and current_part:
            chapter_id = f"Chapter {m.group(1)}"
            chapter_title = m.group(2).strip()
            blueprint[current_part]["chapters"][chapter_id] = chapter_title
            continue

    return blueprint
