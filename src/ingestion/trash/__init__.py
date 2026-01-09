"""
Document ingestion pipeline
"""

from .chunking import ChunkingPipeline
from .docx_processor import DOCXProcessor

__all__ = ['ChunkingPipeline', 'DOCXProcessor']