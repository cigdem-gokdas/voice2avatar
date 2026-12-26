"""Cut a text into pieces short enough to be spoken in one go, at natural pauses, in any script."""

from __future__ import annotations

import re

MAX_CHARS = 220
# after . ! ? … and a space, or right after the full-width marks of Chinese and Japanese, Hindi danda, Burmese, Khmer
SENTENCE = re.compile(r"(?<=[.!?…؟])[\"'”’»)]*\s+|(?<=[。！？।॥။។])[。！？।॥」』”’）]*\s*")
CLAUSE = re.compile(r"(?<=[,;:،؛])\s+|(?<=[，、；：])")
ABBREVIATION = re.compile(r"(?:^|\s)(?:Dr|Prof|Doç|Av|Sn|Mr|Mrs|Ms|vb|vs|örn|No|St|\w|\d+)\.$", re.IGNORECASE)


def sentences(paragraph: str, open_end: bool = False) -> list[str]:
    """open_end: the text is still being written; what follows its last full sentence comes last, as it is."""
    found: list[str] = []
    start = 0
    for m in SENTENCE.finditer(paragraph):
        if open_end and m.end() == len(paragraph):    # more marks or a closing quote may still come
            break
        if m.end() <= start:
            continue
        piece = paragraph[start:m.end()]
        if ABBREVIATION.search(piece.rstrip()):
            continue
        found.append(piece.strip())
        start = m.end()
    if open_end:
        return [*found, paragraph[start:]]
    found.append(paragraph[start:].strip())
    return [s for s in found if s]


def _shorten(piece: str, limit: int) -> list[str]:
    """Split one long sentence at commas, then at spaces, then anywhere."""
    if len(piece) <= limit:
        return [piece]
    for parts in ([p for p in CLAUSE.split(piece) if p.strip()], piece.split()):
        if len(parts) > 1:
            return _pack([p for part in parts for p in _shorten(part.strip(), limit) if p], limit)
    return [piece[i:i + limit] for i in range(0, len(piece), limit)]


def _pack(parts: list[str], limit: int) -> list[str]:
    out: list[str] = []
    for part in parts:
        if out and len(out[-1]) + 1 + len(part) <= limit:
            out[-1] += " " + part
        else:
            out.append(part)
    return out


def split(text: str, limit: int = MAX_CHARS) -> list[str]:
    pieces: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        whole = sentences(re.sub(r"\s+", " ", paragraph).strip())
        pieces += _pack([p for s in whole for p in _shorten(s, limit)], limit)
    return [p for p in pieces if any(c.isalnum() for c in p)]       # nobody can say "!"
