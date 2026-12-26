"""Document model: extract sentences from markdown/text."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class DocError(ValueError):
    """Raised when a document cannot be read."""


@dataclass
class Sentence:
    text: str
    index: int


@dataclass
class Document:
    path: str
    sentences: list = field(default_factory=list)


HEADING_RE = re.compile(r"^(#{1,6}\s+|```.*|```$)", re.M)
CODE_FENCE = re.compile(r"```.*?```", re.S)


def extract_sentences(text: str) -> list[str]:
    """Pull plain sentences out of a markdown document."""
    text = CODE_FENCE.sub(" ", text)
    text = "\n".join(
        line for line in text.splitlines()
        if not HEADING_RE.match(line.strip()) and line.strip()
    )
    # split on sentence-ending punctuation followed by whitespace/newline
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        p = p.strip()
        if len(p) >= 12 and re.search(r"[A-Za-z]", p):
            out.append(p)
    return out


def load(path: str | Path) -> Document:
    p = Path(path)
    if not p.exists():
        raise DocError(f"no such file: {p}")
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise DocError(f"unreadable: {exc}") from exc
    sents = extract_sentences(text)
    if not sents:
        raise DocError("document contains no usable sentences")
    return Document(path=str(p), sentences=[Sentence(t, i) for i, t in enumerate(sents)])
