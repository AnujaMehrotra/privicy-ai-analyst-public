"""
Main orchestrator for document chunking pipeline
"""

import json
from pathlib import Path
from typing import List, Dict, Any

from .docx_processor import DOCXProcessor  
from .config import INPUT_DIR, OUTPUT_DIR  

class ChunkingPipeline:
    """
    Main pipeline for processing documents
    """
    
    def __init__(self, input_dir: str = "", output_dir: str = ""):
        """
        Args:
            input_dir: Input directory (defaults to config)
            output_dir: Output directory (defaults to config)
        """
        self.input_dir = Path(input_dir) if input_dir else INPUT_DIR
        self.output_dir = Path(output_dir) if output_dir else OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def process_docx_files(self, doc_type: str = "legislation"):
        """
        Process all DOCX files in input directory
        
        Args:
            doc_type: Document type for metadata
        """
        processor = DOCXProcessor(doc_type=doc_type)
        docx_files = list(self.input_dir.glob("*.docx"))
        
        if not docx_files:
            print(f"No DOCX files found in {self.input_dir}")
            return
        
        print(f"\n{'='*80}")
        print(f"PROCESSING {len(docx_files)} DOCX FILE(S)")
        print(f"{'='*80}")
        
        for file_path in docx_files:
            try:
                chunks = processor.process(str(file_path))
                self._save_chunks(chunks, file_path.stem)
            except Exception as e:
                print(f"ERROR processing {file_path.name}: {str(e)}")
                import traceback
                traceback.print_exc()
    
    def _save_chunks(self, chunks: List[Dict[str, Any]], base_name: str):
        """
        Save chunks to output directory
        """
        # JSON output
        json_path = self.output_dir / f"{base_name}_chunks.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        print(f"  Saved: {json_path}")
        
        # Human-readable output
        txt_path = self.output_dir / f"{base_name}_chunks.txt"
        with open(txt_path, 'w', encoding='utf-8') as f:
            for i, chunk in enumerate(chunks, 1):
                f.write(f"\n{'='*80}\n")
                f.write(f"CHUNK {i}\n")
                f.write(f"ID: {chunk['chunk_id']}\n")
                f.write(f"Metadata: {json.dumps(chunk['metadata'], indent=2)}\n")
                f.write(f"{'='*80}\n\n")
                f.write(chunk['content'])
                f.write("\n\n")
        print(f"  Readable: {txt_path}")


if __name__ == "__main__":
    pipeline = ChunkingPipeline()
    pipeline.process_docx_files(doc_type="legislation")
    print("\n✓ Processing complete!")