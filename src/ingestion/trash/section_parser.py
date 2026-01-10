import hashlib

def parse_section_heading(text):
    """
    Example:
    '20M Use or disclosure of credit reporting information that is'
    """
    parts = text.split(" ", 1)
    section = parts[0]
    title = parts[1] if len(parts) > 1 else ""

    return section, title


def make_chunk_id(section, title):
    raw = f"{section}:{title}".encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:16]
