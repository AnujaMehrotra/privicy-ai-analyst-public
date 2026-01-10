# toc_extractor.py
import fitz
import re

SECTION_RE = re.compile(r'^(\d+[A-Z]?)\s+(.*)')

def extract_logical_toc(pdf_path: str):
    doc = fitz.open(pdf_path)

    toc = doc.get_toc(simple=False)
    """
    toc is a list of:
    [level, title, page_number, ...]
    """

    structured = []

    for item in toc:
        level = item[0]
        title = item[1].strip()
        page = item[2]

        structured.append({
            "level": level,
            "title": title,
            "page": page
        })

    return structured

def build_section_blueprint(toc_items):
    blueprint = {}
    current_part = None
    current_division = None

    for item in toc_items:
        title = item["title"]
        level = item["level"]

        if level == 1:
            current_part = title
            current_division = None

        elif level == 2:
            current_division = title

        elif level >= 3:
            match = SECTION_RE.match(title)
            if not match:
                continue

            section = match.group(1)
            section_title = match.group(2)

            blueprint[section] = {
                "section": section,
                "section_title": section_title,
                "part": current_part,
                "division": current_division
            }

    return blueprint

