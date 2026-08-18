from dataclasses import dataclass, field
import re
from typing import List


@dataclass
class InlineSpan:
    kind: str  # text, bold, italic, code
    text: str


@dataclass
class Block:
    kind: str  # heading, paragraph, list, code, quote, hr
    text: str = ""
    level: int = 1
    ordered: bool = False
    items: List[str] = field(default_factory=list)
    language: str = ""


_INLINE_RE = re.compile(
    r"\*\*(.+?)\*\*"
    r"|\*(.+?)\*"
    r"|`([^`]+)`"
    r"|\[([^\]]+)\]\([^)]+\)"
)
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_HR_RE = re.compile(r"^(\*\*\*|---|___)\s*$")
_QUOTE_RE = re.compile(r"^>\s?(.*)$")
_UL_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_OL_RE = re.compile(r"^(\s*)\d+\.\s+(.*)$")
_FENCE_RE = re.compile(r"^```(.*)$")


def parse_inline(text: str) -> List[InlineSpan]:
    spans: List[InlineSpan] = []
    pos = 0
    source = text or ""
    for match in _INLINE_RE.finditer(source):
        if match.start() > pos:
            spans.append(InlineSpan("text", source[pos:match.start()]))
        if match.group(1) is not None:
            spans.append(InlineSpan("bold", match.group(1)))
        elif match.group(2) is not None:
            spans.append(InlineSpan("italic", match.group(2)))
        elif match.group(3) is not None:
            spans.append(InlineSpan("code", match.group(3)))
        else:
            spans.append(InlineSpan("text", match.group(4)))
        pos = match.end()
    if pos < len(source):
        spans.append(InlineSpan("text", source[pos:]))
    return spans or [InlineSpan("text", source)]


def _starts_block(line: str) -> bool:
    return bool(
        _HEADING_RE.match(line)
        or _HR_RE.match(line)
        or _QUOTE_RE.match(line)
        or _UL_RE.match(line)
        or _OL_RE.match(line)
        or _FENCE_RE.match(line)
    )


def parse_markdown(text: str) -> List[Block]:
    lines = (text or "").replace("\r\n", "\n").split("\n")
    blocks: List[Block] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        fence = _FENCE_RE.match(line)
        if fence:
            language = (fence.group(1) or "").strip()
            i += 1
            body = []
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            blocks.append(Block(kind="code", text="\n".join(body), language=language))
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            blocks.append(
                Block(kind="heading", text=heading.group(2).strip(), level=len(heading.group(1)))
            )
            i += 1
            continue

        if _HR_RE.match(line):
            blocks.append(Block(kind="hr"))
            i += 1
            continue

        quote = _QUOTE_RE.match(line)
        if quote:
            quoted = [quote.group(1)]
            i += 1
            while i < len(lines):
                nxt = _QUOTE_RE.match(lines[i])
                if not nxt:
                    break
                quoted.append(nxt.group(1))
                i += 1
            blocks.append(Block(kind="quote", text="\n".join(quoted)))
            continue

        ul = _UL_RE.match(line)
        ol = _OL_RE.match(line)
        if ul or ol:
            ordered = bool(ol)
            items = []
            while i < len(lines):
                item_match = _OL_RE.match(lines[i]) if ordered else _UL_RE.match(lines[i])
                if not item_match:
                    break
                items.append(item_match.group(2).strip())
                i += 1
            blocks.append(Block(kind="list", items=items, ordered=ordered))
            continue

        if not line.strip():
            i += 1
            continue

        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _starts_block(lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append(Block(kind="paragraph", text=" ".join(para)))
    return blocks


def drop_duplicate_heading(blocks: List[Block], title: str) -> List[Block]:
    if not title or not blocks:
        return blocks
    first = blocks[0]
    if first.kind == "heading" and first.text.strip() == title.strip():
        return blocks[1:]
    return blocks
