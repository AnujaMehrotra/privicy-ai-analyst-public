import re
from typing import List, Dict, Optional
from collections import defaultdict

from src.ingestion.models import Block


class PDFHeadingClassifier:
    """
    Stateful heading classifier for APP Guidelines PDF.
    Annotates blocks with hierarchical metadata.
    """

    # --- hard noise ---
    FOOTER_RE = re.compile(
        r"Office of the Australian Information Commissioner\s+—\s+APP Guidelines",
        re.IGNORECASE,
    )
    PAGE_RE = re.compile(r"^Page\s+\d+", re.IGNORECASE)
    VERSION_RE = re.compile(r"Version\s+\d+\.\d+", re.IGNORECASE)

    # --- global structure ---
    PART_RE = re.compile(r"^Part\s+\d+", re.IGNORECASE)
    CHAPTER_RE = re.compile(r"^Chapter\s+[A-Z0-9]+", re.IGNORECASE)

    # --- numbered paragraphs ---
    PARA_RE = re.compile(r"^([A-Z]\.\d+)\s+(.*)")

    # --- TOC line ---
    TOC_ENTRY_RE = re.compile(r"^(.*?)\s+\d+$")

    def __init__(self):
        # Global TOC
        self.parts: Dict[str, str] = {}
        self.chapters: Dict[str, str] = {}

        # Chapter TOCs
        self.chapter_sections: Dict[str, List[str]] = defaultdict(list)

        # Stateful cursor
        self.current_part: Optional[str] = None
        self.current_part_title: Optional[str] = None
        self.current_chapter: Optional[str] = None
        self.current_chapter_title: Optional[str] = None
        self.current_section: Optional[str] = None

        # Mode flags
        self.in_global_toc = False
        self.in_chapter_toc = False
        self.active_chapter_for_toc: Optional[str] = None

        # Tracking
        self.last_page: Optional[int] = None

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def classify_blocks(self, blocks: List[Block]) -> List[Block]:
        for block in blocks:
            text = block.text.strip()
            page = block.page_number

            # page transition
            if self.last_page != page:
                self._on_new_page()
                self.last_page = page

            # 1. noise
            if self._is_noise(text):
                block.role = "noise"
                continue

            # 2. detect global TOC
            if self._is_global_toc_start(text):
                self.in_global_toc = True
                continue

            if self.in_global_toc:
                if self._parse_global_toc(text):
                    continue
                if self._end_global_toc(text):
                    self.in_global_toc = False
                continue

            # 3. chapter start
            if self._is_chapter_start(text):
                self._enter_chapter(text)
                continue

            # 4. chapter TOC
            if self._is_chapter_toc_start(text):
                self.in_chapter_toc = True
                self.active_chapter_for_toc = self.current_chapter
                continue

            if self.in_chapter_toc:
                if self._parse_chapter_toc(text):
                    continue
                if self._end_chapter_toc(text):
                    self.in_chapter_toc = False
                continue

            # 5. section heading
            if self._is_section_heading(text):
                self.current_section = self._normalize_section(text)
                continue

            # 6. numbered paragraph
            m = self.PARA_RE.match(text)
            if m:
                self.current_section = m.group(1)

            # 7. assign metadata
            self._assign_metadata(block)

        return blocks

    # --------------------------------------------------
    # Helpers
    # --------------------------------------------------

    def _on_new_page(self):
        # reset nothing; state carries across pages
        pass

    def _is_noise(self, text: str) -> bool:
        return bool(
            self.FOOTER_RE.search(text)
            or self.PAGE_RE.match(text)
            or self.VERSION_RE.search(text)
            )
    # ---------- Global TOC ----------

    def _is_global_toc_start(self, text: str) -> bool:
        return bool(text.lower() == "contents")

    def _parse_global_toc(self, text: str) -> bool:
        if self.PART_RE.match(text):
            self.current_part = text.strip()
            self.parts[self.current_part] = ""
            return True

        if self.CHAPTER_RE.match(text):
            chap = text.strip()
            self.chapters[chap] = ""
            return True

        return False

    def _end_global_toc(self, text: str) -> bool:
        return bool(self.CHAPTER_RE.match(text))

    # ---------- Chapter ----------

    def _is_chapter_start(self, text: str) -> bool:
        return bool(text.startswith("Chapter "))

    def _enter_chapter(self, text: str):
        self.current_chapter = text.strip()
        self.current_chapter_title = None
        self.current_section = None
        self.in_chapter_toc = False

    # ---------- Chapter TOC ----------

    def _is_chapter_toc_start(self, text: str) -> bool:
        return bool(text.lower() == "contents" and self.current_chapter is not None)

    def _parse_chapter_toc(self, text: str) -> bool:
        m = self.TOC_ENTRY_RE.match(text)
        if m and self.active_chapter_for_toc:
            title = m.group(1).strip()
            self.chapter_sections[self.active_chapter_for_toc].append(title)
            return True
        return False

    def _end_chapter_toc(self, text: str) -> bool:
        return bool(not self.TOC_ENTRY_RE.match(text))

    # ---------- Sections ----------

    def _is_section_heading(self, text: str) -> bool:
        if not self.current_chapter:
            return False
        return text in self.chapter_sections.get(self.current_chapter, [])

    def _normalize_section(self, text: str) -> str:
        return text.strip()

    # ---------- Metadata ----------

    def _assign_metadata(self, block: Block):
        block.metadata["part"] = self.current_part
        block.metadata["part_title"] = self.current_part_title
        block.metadata["chapter"] = self.current_chapter
        block.metadata["chapter_title"] = self.current_chapter_title
        block.metadata["section"] = self.current_section

