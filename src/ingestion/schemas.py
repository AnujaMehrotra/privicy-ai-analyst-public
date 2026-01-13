# ingestion/schemas.py
CANONICAL_METADATA_FIELDS = {
    "doc_id",
    "doc_type",
    "source_format",
    "act_title",
    "part",
    "chapter",
    "section",
    "section_title",
    "subsection",
    "paragraph",
    "page_start",
    "page_end",
}

HEADING_LEVEL_MAP = {
    "part": "part",
    "Chapter": "chapter",
    "division": "division",
    "subdivision": "subdivision",
    "section": "section",
    "subsection": "subsection",
    "paragraph": "paragraph"
}

# Defines canonical order for headings
HEADING_ORDER = [
    "part",
    "chapter",
    "division",
    "subdivision",
    "section",
    "subsection",
    "paragraph"
]
