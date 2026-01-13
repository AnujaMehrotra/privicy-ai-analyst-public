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

@dataclass
class Heading:
    level: Literal["part", "division", "subdivision", "section"]
    number: str
    title: str
    raw_text: str  

@dataclass
class SectionNode:
    """
    Node in the document hierarchy.
    """
    heading: Optional["Heading"]        # None for root
    parent: Optional["SectionNode"]
    children: List["SectionNode"] = field(default_factory=list)
    content_blocks: List["Block"] = field(default_factory=list)

    def add_child(self, child: "SectionNode"):
        self.children.append(child)

@dataclass
class Chunk:
    id: str
    content: str
    metadata: Dict[str, Any]

