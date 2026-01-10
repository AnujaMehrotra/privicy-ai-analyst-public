# clean_layout.py

BOILERPLATE_KEYWORDS = [
    "Privacy Act 1988",
    "Compilation No.",
    "Authorised Version",
    "registered",
]

def remove_headers_footers(pages, top_ratio=0.1, bottom_ratio=0.18):
    cleaned_pages = []

    for page in pages:
        height = page["blocks"][0]["page_height"] if page["blocks"] else 0
        top_cut = height * top_ratio
        bottom_cut = height * (1 - bottom_ratio)

        filtered = []
        for b in page["blocks"]:
            if not (top_cut < b["y"] < bottom_cut):
                continue

            if any(k in b["text"] for k in BOILERPLATE_KEYWORDS):
                continue

            filtered.append(b)

        cleaned_pages.append({
            "page_number": page["page_number"],
            "blocks": filtered
        })

    return cleaned_pages
