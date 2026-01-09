"""
Utility functions for document processing
"""

import re
import hashlib
from typing import List, Dict, Any, Optional
from .config import EXCLUDE_PATTERNS, HEADING_PATTERNS  


def should_exclude_content(text: str) -> bool:
    """
    Filter based on content quality, not pattern matching
    """
    text_stripped = text.strip()
    text_lower = text_stripped.lower()
    
    # Too short
    if len(text_stripped) < 10:
        return True
    
    # Content quality checks
    word_count = len(text_stripped.split())
    has_punctuation = any(p in text_stripped for p in '.,:;')
    
    # Very short without punctuation = header/TOC entry
    if word_count < 15 and not has_punctuation:
        return True
    
    # Ends with isolated number (page reference)
    if re.search(r'\s\d+$', text_stripped):
        return True
    
    # Compilation boilerplate (keep minimal)
    boilerplate_phrases = [
        "compilation no", "about this compilation",
        "uncommenced amendments", "modifications",
        "self-repealing provisions"
    ]
    if any(phrase in text_lower for phrase in boilerplate_phrases):
        return True
    
    return False


def extract_section_info(text: str) -> Optional[Dict[str, Optional[str]]]:
    """
    Extract section information from heading text
    
    Args:
        text: Heading text
        
    Returns:
        Dict with section info or None
    """
    # APP pattern (Australian Privacy Principles)
    app_match = re.match(r"APP\s+(\d+)", text, re.IGNORECASE)
    if app_match:
        return {
            "section": f"APP {app_match.group(1)}",
            "subsection": None
        }
    
    # Section pattern with subsection (e.g., "6.1 Use or disclosure")
    section_match = re.match(r"(\d+)\.(\d+)\s+(.*)", text)
    if section_match:
        return {
            "section": section_match.group(1),
            "subsection": f"{section_match.group(1)}.{section_match.group(2)}",
            "title": section_match.group(3).strip()
        }
    
    # Simple section (e.g., "Section 5")
    simple_match = re.match(r"(?:Section|PART)\s+(\d+)", text, re.IGNORECASE)
    if simple_match:
        return {
            "section": simple_match.group(1),
            "subsection": None
        }
    
    return None


def is_heading(text: str, style_name: Optional[str] = None) -> bool:
    """
    Determine if text is a heading
    
    Args:
        text: Text content
        style_name: Style name from document (if available)
        
    Returns:
        True if this is a heading
    """
    # Check style name first
    if style_name and "heading" in style_name.lower():
        return True
    
    # Check heading patterns
    for pattern in HEADING_PATTERNS:
        if re.match(pattern, text.strip(), re.IGNORECASE):
            return True
    
    return False


def clean_text(text: str) -> str:
    """
    Clean text content
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text
    """
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    # Remove multiple newlines
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def generate_chunk_id(content: str, source: str, index: int) -> str:
    """
    Generate unique ID for chunk
    
    Args:
        content: Chunk content
        source: Source document name
        index: Chunk index
        
    Returns:
        Unique chunk ID
    """
    hash_input = f"{source}_{content}_{index}"
    hash_obj = hashlib.md5(hash_input.encode())
    return f"{hash_obj.hexdigest()[:12]}_{index}"


def merge_metadata(base_metadata: Dict[str, Any], additional: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge metadata dictionaries
    
    Args:
        base_metadata: Base metadata template
        additional: Additional metadata to merge
        
    Returns:
        Merged metadata
    """
    merged = base_metadata.copy()
    merged.update({k: v for k, v in additional.items() if v is not None})
    return merged