# writers.py
import json
from pathlib import Path

# Directories
CONFIG_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CONFIG_DIR.parent.parent.parent

INPUT_DIR = PROJECT_ROOT / "docs"
OUTPUT_DIR = PROJECT_ROOT / "data"

def write_chunks(chunks, base_name):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # JSON
    json_path = OUTPUT_DIR / f"{base_name}_chunks.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    # TXT
    txt_path = OUTPUT_DIR / f"{base_name}_chunks.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        for i, c in enumerate(chunks, start=1):
            f.write(f"CHUNK {i}\n")
            f.write(f"ID: {c['id']}\n")
            f.write("Metadata: {\n")
            f.write(f'  "section": "{c["section"]}",\n')
            f.write(f'  "section_title": "{c["section_title"]}"\n')
            f.write("}\n")
            f.write("=" * 65 + "\n")
            f.write("\n".join(c["text"]))
            f.write("\n\n")
