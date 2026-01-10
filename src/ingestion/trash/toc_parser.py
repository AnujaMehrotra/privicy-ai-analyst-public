# toc_visual_parser.py
import fitz
import re

SECTION_LINE_RE = re.compile(r'^(\d+[A-Z]?)[\s\.\-–]+(.+)$')  # captures section number + title
PART_RE = re.compile(r'^Part\s+[IVX]+—(.+)$', re.I)
DIVISION_RE = re.compile(r'^Division\s+[IVX]+—(.+)$', re.I)

def parse_visual_toc(pdf_path, toc_pages=5):
    """
    Extract a blueprint from the visual TOC pages of an Australian Act PDF.
    Args:
        pdf_path (str): Path to PDF
        toc_pages (int): Number of pages at start to scan
    Returns:
        blueprint (dict): section -> {section_title, part, division}
    """
    doc = fitz.open(pdf_path)
    blueprint = {}
    current_part = None
    current_division = None

    for page_num in range(min(toc_pages, len(doc))):
        page = doc[page_num]
        text = page.get_text("text")
        lines = text.splitlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect Part heading
            m = PART_RE.match(line)
            if m:
                current_part = m.group(0).strip()  # keep full string
                current_division = None
                continue

            # Detect Division heading
            m = DIVISION_RE.match(line)
            if m:
                current_division = m.group(0).strip()
                continue

            # Detect section line
            m = SECTION_LINE_RE.match(line)
            if m:
                section = m.group(1).strip()
                title = m.group(2).strip()
                blueprint[section] = {
                    "section": section,
                    "section_title": title,
                    "part": current_part,
                    "division": current_division
                }

    return blueprint
