"""
Configuration for document ingestion pipeline
"""

from pathlib import Path
from typing import List, Dict, Any
from src.constants import CHUNK_SIZE, CHUNK_OVERLAP, MAX_TABLE_ROWS, MIN_CHUNK_LENGTH

# Directories
CONFIG_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CONFIG_DIR.parent.parent

INPUT_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "data"

# Content to exclude (case-insensitive patterns)
EXCLUDE_PATTERNS = [
    # Table of contents indicators
    r"table of contents",
    r"contents\s*$",
    r"^\s*\d+\s+\.{3,}",  # "1 ........ 5" pattern
    
    # Headers/footers
    r"page \d+ of \d+",
    r"^\s*\d+\s*$",  # Standalone page numbers
    r"copyright \d{4}",
    r"all rights reserved",
    
    # Amendment history
    r"amendment history",
    r"version history",
    r"revision history",
    r"amended by",
    r"repealed by",
    
    # Navigation
    r"click here",
    r"see section",
    r"go to",
    r"back to top",
    r"return to",
    
    # Boilerplate
    r"this document is",
    r"for official use",
    r"^\s*\[?\d+\]?\s*$",  # Footnote numbers alone
    r"this is a compilation",
    r"compilation date",
    r"uncommenced amendments",
    r"editorial changes",
    r"application, saving and transitional",
    r"for more information",
    r"the register for the compiled law",
    
    # Table of contents patterns (improve)
    r"^\d+\s+\w+.*\d+$",  # "1 Short title 1"
    r"^[A-Z\d]+\s+[\w\s]+\s+\d+$",  # "2A Objects of this Act 1"
]

# Heading patterns (to identify structure)
HEADING_PATTERNS = [
    r"^part\s+[IVX\d]+",     
    r"^division\s+\d+",
    r"^section\s+\d+",
    r"^schedule\s+\d+",
    r"^chapter\s+\d+",
    r"^app\s+\d+",
    r"^\d+[A-Z]?\s+[A-Z]",        
]

# Document type metadata templates
METADATA_TEMPLATES = {
    "legislation": {
        "jurisdiction": "AU",
        "doc_type": "legislation"
    },
    "regulation": {
        "jurisdiction": "AU",
        "doc_type": "regulation"
    },
    "guideline": {
        "jurisdiction": "AU",
        "doc_type": "guideline"
    }
}