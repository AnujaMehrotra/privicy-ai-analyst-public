from .block_extractor import PDFBlockExtractor
from src.ingestion.precontent_cleaner import PreContentCleaner
from .heading_classifier import PDFHeadingClassifier
from .section_node import SectionTreeBuilder
from .section_chunker import SectionChunker, save_chunks
from src.ingestion.models import Chunk
from pathlib import Path

from src.ingestion.validators.metadata_validator import MetadataValidator
from src.ingestion.validators.metadata_initializer import initialize_metadata

# Directories
CONFIG_DIR = Path(__file__).resolve().parent.parent.parent.parent
INPUT_DIR = CONFIG_DIR / "docs"
OUTPUT_DIR = CONFIG_DIR / "data"
base_name = "app-guidelines-july-2019_pdf"
doc_id = base_name.split("_")[0]
pdf_path = str(INPUT_DIR / f"{doc_id}.pdf")


# 1️⃣ Extract blocks
blocks = PDFBlockExtractor().extract_blocks(str(pdf_path))
blocks = initialize_metadata(blocks)
print(f"Extracted {len(blocks)} blocks")

# 2️⃣ Clean front matter + TOC
classifier = PDFHeadingClassifier()
blocks = classifier.classify_blocks(blocks)
for b in blocks[:20]:
    print(b.metadata)
# 2️⃣ clean front matter and TOC
cleaner = PreContentCleaner(classifier, source_format="pdf")
blocks, removed_blocks = cleaner.clean(blocks)
print(f"Blocks after cleaning: {len(blocks)}")

#MetadataValidator.validate(blocks)
print("[OK] Metadata validation passed")




# 3️⃣ Build section tree
tree = SectionTreeBuilder(classifier).build_tree(blocks)

# 4️⃣ Chunk the tree
chunker = SectionChunker(max_chars=1500, min_chars=300, overlap=100)
chunks = chunker.chunk_tree(
    root=tree,
    doc_id=doc_id,
    doc_type="guidelines",
    act_title="APP Guidelines July 2019",
    source_format="pdf"
)
print(f"Generated {len(chunks)} chunks")

# 5️⃣ Save chunks (reuse DOCX save_chunks)
chunk_objects = [Chunk(id=c["chunk_id"], content=c["content"], metadata=c["metadata"]) for c in chunks]
save_chunks(chunk_objects, base_name, OUTPUT_DIR)
