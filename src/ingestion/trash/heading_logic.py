# heading_logic.py
from collections import Counter

def detect_font_levels(pages):
    sizes = []
    for page in pages:
        for b in page["blocks"]:
            sizes.append(b["font_size"])

    common = [s for s, _ in Counter(sizes).most_common(6)]
    common.sort(reverse=True)

    return {
        "division": common[0],
        "subdivision": common[1],
        "section": common[2]
    }
