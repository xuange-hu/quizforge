"""quizforge — document-to-quiz generator (deterministic, no LLM)."""
__version__ = "0.1.0"

from quizforge.model import Document, DocError, Sentence, extract_sentences, load
from quizforge.generate import Flashcard, MCQ, Quiz, generate, save, to_anki_tsv
from quizforge.engine import run_quiz

__all__ = [
    "Document", "DocError", "Sentence", "extract_sentences", "load",
    "Flashcard", "MCQ", "Quiz", "generate", "save", "to_anki_tsv", "run_quiz",
]
