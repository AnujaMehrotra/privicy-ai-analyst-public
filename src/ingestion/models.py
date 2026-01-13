from dataclasses import dataclass, field
from typing import Literal, Optional, List, Dict, Any


@dataclass
class Block:
    """
    Atomic unit extracted from DOCX.
    One block == one paragraph or one table.
    """
    index: int
    type: Literal["paragraph", "table"]
    text: str
    style: Optional[str] = None
    page_number: Optional[int] = None  # DOCX will keep None, PDF will set actual page
    role: Optional[str] = None
    metadata: Dict[str, Optional[str]] = field(default_factory=dict)

@dataclass
class Heading:
    level: str #Literal["part","chapter","division","subdivision","section","subsection","paragraph"]
    title: str
    raw_text: str
    number: Optional[str] = None

@dataclass
class SectionNode:
    """
    Node in the document hierarchy.
    """
    heading: Optional["Heading"]        # None for root
    parent: Optional["SectionNode"] = None
    children: List["SectionNode"] = field(default_factory=list)
    content_blocks: List["Block"] = field(default_factory=list)

    def add_child(self, child: "SectionNode"):
        self.children.append(child)

@dataclass
class Chunk:

    id: str
    content: str
    metadata: dict

