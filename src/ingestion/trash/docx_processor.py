"""
Reads DOCX files, filters junk, preserves structure (sections/tables), creates intelligent chunks with metadata.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from docx import Document  
from docx.table import Table  
from docx.text.paragraph import Paragraph  

from .utils import *
from .config import METADATA_TEMPLATES
from src.constants import CHUNK_SIZE, CHUNK_OVERLAP, MAX_TABLE_ROWS, MIN_CHUNK_LENGTH  


class DOCXProcessor:
    """
    Process DOCX files with intelligent structure preservation
    """
    
    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        doc_type: str = "legislation"
    ):
        """
        Args:
            chunk_size: Target chunk size in characters
            chunk_overlap: Overlap between chunks
            doc_type: Document type for metadata template
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.base_metadata = METADATA_TEMPLATES.get(doc_type, {})
    
    def process(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Process DOCX file and return chunks
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            List of chunk dictionaries
        """
        doc = Document(file_path)
        chunks = []
        
        # State tracking
        current_section = None
        current_subsection = None
        current_title = None
        current_chunk_text = []
        current_chunk_size = 0
        chunk_index = 0
        
        source_name = self._extract_source_name(file_path)
        print(f"\nProcessing: {source_name}")
        print(f"Total elements: {len(list(doc.element.body))}")
        
        for element in doc.element.body:
            # Process paragraphs
            if element.tag.endswith('p'):
                para = Paragraph(element, doc)
                text = para.text.strip()
                
                # Skip excluded content
                if should_exclude_content(text):
                    continue

                # Check if this is a heading
                style_name = para.style.name if para.style is not None else None
                if is_heading(text, style_name):
                    # Save current chunk before new section
                    if current_chunk_text:
                        chunk = self._create_chunk(
                            content=current_chunk_text,
                            source=source_name,
                            section=current_section,
                            subsection=current_subsection,
                            title=current_title,
                            chunk_index=chunk_index
                        )
                        chunks.append(chunk)
                        chunk_index += 1
                        current_chunk_text = []
                        current_chunk_size = 0
                    
                    # Update section info
                    section_info = extract_section_info(text)
                    if section_info:
                        current_section = section_info.get("section")
                        current_subsection = section_info.get("subsection")
                        current_title = section_info.get("title", text)
                    else:
                        current_title = text
                    
                    print(f"  Section: {current_section or 'N/A'} - {current_title}")
                    continue
                
                # Regular content
                text = clean_text(text)
                if not text:
                    continue
                
                text_size = len(text)
                
                # Check if we need to create a new chunk
                if current_chunk_size + text_size > self.chunk_size and current_chunk_text:
                    chunk = self._create_chunk(
                        content=current_chunk_text,
                        source=source_name,
                        section=current_section,
                        subsection=current_subsection,
                        title=current_title,
                        chunk_index=chunk_index
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    
                    # Keep overlap
                    overlap_text = self._get_overlap(current_chunk_text)
                    current_chunk_text = [overlap_text] if overlap_text else []
                    current_chunk_size = len(overlap_text) if overlap_text else 0
                
                current_chunk_text.append(text)
                current_chunk_size += text_size
            
            # Process tables (keep as single chunks)
            elif element.tag.endswith('tbl'):
                table = Table(element, doc)
                
                # Save current text chunk
                if current_chunk_text:
                    chunk = self._create_chunk(
                        content=current_chunk_text,
                        source=source_name,
                        section=current_section,
                        subsection=current_subsection,
                        title=current_title,
                        chunk_index=chunk_index
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    current_chunk_text = []
                    current_chunk_size = 0
                
                # Extract table
                table_text = self._extract_table(table)
                if table_text and not should_exclude_content(table_text):
                    chunk = self._create_chunk(
                        content=[table_text],
                        source=source_name,
                        section=current_section,
                        subsection=current_subsection,
                        title=current_title,
                        chunk_index=chunk_index,
                        is_table=True
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    print(f"    Added table chunk")
        
        # Save final chunk
        if current_chunk_text:
            chunk = self._create_chunk(
                content=current_chunk_text,
                source=source_name,
                section=current_section,
                subsection=current_subsection,
                title=current_title,
                chunk_index=chunk_index
            )
            chunks.append(chunk)
        
        print(f"  Total chunks created: {len(chunks)}")
        return chunks
    
    def _extract_source_name(self, file_path: str) -> str:
        """
        Extract clean source name from file path
        """
        filename = Path(file_path).stem
        # Remove common suffixes
        filename = re.sub(r'[-_](consolidated|amended|version|v\d+).*$', '', filename, flags=re.IGNORECASE)
        return filename.strip()
    
    def _extract_table(self, table: Table) -> Optional[str]:
        """
        Extract table as formatted text
        """
        if not table.rows:
            return None
        
        rows_text = []
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells)
            if row_text.strip():
                rows_text.append(row_text)
        
        return "\n".join(rows_text) if rows_text else None
    
    def _create_chunk(
        self,
        content: List[str],
        source: str,
        section: Optional[str],
        subsection: Optional[str],
        title: Optional[str],
        chunk_index: int,
        is_table: bool = False
    ) -> Dict[str, Any]:
        """
        Create chunk with metadata
        """
        text = "\n\n".join(content)
        
        metadata = merge_metadata(self.base_metadata, {
            "source": source,
            "section": section,
            "subsection": subsection,
            "title": title,
            "chunk_type": "table" if is_table else "text"
        })
        
        return {
            "content": text,
            "metadata": metadata,
            "chunk_id": generate_chunk_id(text, source, chunk_index)
        }
    
    def _get_overlap(self, current_chunk: List[str]) -> str:
        """
        Get overlap text from current chunk
        """
        if not current_chunk:
            return ""
        
        full_text = " ".join(current_chunk)
        if len(full_text) <= self.chunk_overlap:
            return full_text
        
        # Try to break at sentence boundary
        overlap_text = full_text[-self.chunk_overlap:]
        sentence_end = overlap_text.find('. ')
        if sentence_end > 0:
            return overlap_text[sentence_end + 2:]
        
        return overlap_text