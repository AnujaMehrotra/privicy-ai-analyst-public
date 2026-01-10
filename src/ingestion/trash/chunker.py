# chunker.py
from .section_parser import parse_section_heading, make_chunk_id
from collections import defaultdict
import re

# Subsection detection regex (for preserving structure inside sections)
SUBSECTION_RE = re.compile(r'^\(\d+\)|^\([a-z]\)|^\([ivx]+\)', re.I)

# Diagnostics for auditing the pipeline
diagnostics = {
    "rejected_headings": [],
    "accepted_sections": [],
    "missing_from_toc": []
}

blueprint = {
    "1": {"section_title": "Short title", "part": "Part I—Preliminary", "division": None},
    "2": {"section_title": "Commencement", "part": "Part I—Preliminary", "division": None},
    "6": {"section_title": "Interpretation", "part": "Part II—Interpretation", "division": "Division 1—General definitions"},
}


def chunk_sections(pages, blueprint):
    """
    Create TOC-validated chunks from a PDF's page blocks.
    Args:
        pages (list): list of pages, each with 'blocks' containing 'text' and 'font_size'
        blueprint (dict): TOC mapping section number → metadata
    Returns:
        chunks (list): list of chunk dicts
        diagnostics (dict): logging info
    """
    chunks = []
    current = None

    for page in pages:
        for b in page["blocks"]:
            fs = b.get("font_size", 0)
            text = b.get("text", "").strip()
            if not text:
                continue

            # Step 1 — Parse section heading
            section, _ = parse_section_heading(text)

            # Step 2 — TOC validation
            #if section and section in blueprint:
            if section:
                # Close previous chunk
                if current:
                    chunks.append(current)

                meta = blueprint[section]
                current = {
                    "id": make_chunk_id(section, meta["section_title"]),
                    "section": section,
                    "section_title": meta["section_title"],
                    "part": meta["part"],
                    "division": meta["division"],
                    "confidence": 1.0,  # TOC-validated
                    "text": []
                }
                diagnostics["accepted_sections"].append(section)
                continue

            # Step 3 — Add body text to current section
            if current:
                content = text.strip()
                if SUBSECTION_RE.match(content):
                    current["confidence"] *= 0.98  # slightly lower confidence for structured content
                    current["text"].append("\n" + content)
                else:
                    current["text"].append(content)
            else:
                # Text before first valid section
                diagnostics["rejected_headings"].append(text)

    # Step 4 — Append last chunk
    if current:
        chunks.append(current)

    # Step 5 — Track TOC sections never found
    diagnostics["not_found_sections"] = list(set(blueprint.keys()) - set(diagnostics["accepted_sections"]))

    return chunks, diagnostics
