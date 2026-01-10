import json
from pathlib import Path

def export_subchunks_single_file(sub_chunks, output_dir, base_name="app-guidelines-july-2019_pdf"):
    """
    Export all chunks into 1 .txt and 1 .json file.
    Format in .txt:
    ######################
    Chunk_id
    metadata
    content
    ######################
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    txt_path = output_dir / f"{base_name}.txt"
    json_path = output_dir / f"{base_name}.json"
    # TXT
    with open(txt_path, "w", encoding="utf-8") as f_txt:
        for chunk in sub_chunks:
            f_txt.write("#" * 27 + "\n")
            f_txt.write(f"Chunk ID: {chunk['id']}\n")
            f_txt.write("#" * 27 + "\n\n")
            f_txt.write(f"Metadata: {{'part': '{chunk['part']}', 'chapter': '{chunk['chapter']}'}}\n")
            f_txt.write(chunk['text'] + "\n")
    # JSON
    with open(json_path, "w", encoding="utf-8") as f_json:
        json.dump(sub_chunks, f_json, indent=2, ensure_ascii=False)

    print(f"Exported {len(sub_chunks)} sub-chunks to:\nTXT: {txt_path}\nJSON: {json_path}")