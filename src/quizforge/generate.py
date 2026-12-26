"""Quiz generation: cloze flashcards + contrast multiple-choice, deterministic."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from .model import Document

TERM_RE = re.compile(r"\b([A-Z][A-Za-z0-9\-]{2,}(?:\s[A-Z][A-Za-z0-9\-]{2,}){0,2})\b")


@dataclass
class Flashcard:
    front: str
    back: str


@dataclass
class MCQ:
    question: str
    options: list
    answer: int  # index into options


@dataclass
class Quiz:
    source: str
    flashcards: list = field(default_factory=list)
    mcqs: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "flashcards": [{"front": f.front, "back": f.back} for f in self.flashcards],
            "mcqs": [
                {"question": m.question, "options": m.options, "answer": m.answer}
                for m in self.mcqs
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Quiz":
        return cls(
            source=data.get("source", ""),
            flashcards=[Flashcard(f["front"], f["back"]) for f in data.get("flashcards", [])],
            mcqs=[MCQ(m["question"], m["options"], m["answer"]) for m in data.get("mcqs", [])],
        )


def _terms(sentence: str) -> list[str]:
    seen = []
    for m in TERM_RE.findall(sentence):
        if m not in seen and m.lower() not in ("the", "and", "for", "with", "that", "this"):
            seen.append(m)
    return seen


def generate(doc: Document) -> Quiz:
    quiz = Quiz(source=doc.path)
    sentences = [s.text for s in doc.sentences]

    # cloze flashcards: blank the most salient term in each sentence
    for s in sentences:
        terms = _terms(s)
        if not terms:
            continue
        term = max(terms, key=len)
        front = s.replace(term, "________", 1)
        quiz.flashcards.append(Flashcard(front=front, back=term))

    # contrast MCQs: true sentence + distractors from other sentences
    for i, s in enumerate(sentences):
        terms = _terms(s)
        if len(terms) < 2:
            continue
        distractors = []
        for j, other in enumerate(sentences):
            if j == i:
                continue
            if other in distractors:
                continue
            if len(distractors) >= 3:
                break
            distractors.append(other[:90])
        if len(distractors) >= 2:
            options = [s[:90]] + distractors[:3]
            answer = 0
            quiz.mcqs.append(MCQ(question=s[:110], options=options, answer=answer))

    return quiz


def to_anki_tsv(quiz: Quiz) -> str:
    lines = ["#separator:tab", "#tags column:3"]
    for f in quiz.flashcards:
        lines.append(f"{f.front}\t{f.back}\tquizforge")
    return "\n".join(lines) + "\n"


def save(quiz: Quiz, path: str) -> None:
    import json as _json

    with open(path, "w", encoding="utf-8") as fh:
        _json.dump(quiz.to_dict(), fh, ensure_ascii=False, indent=2)
