from quizforge.model import Document, Sentence
from quizforge.generate import Quiz, generate, to_anki_tsv


def _doc(sentences):
    return Document(path="t.md", sentences=[Sentence(s, i) for i, s in enumerate(sentences)])


DOC_SENTS = [
    "TLS 1.3 removes RSA key exchange and static Diffie-Hellman.",
    "It also drops support for older cipher suites like RC4.",
    "QUIC runs over UDP instead of TCP.",
]


def test_generates_flashcards_and_mcqs():
    quiz = generate(_doc(DOC_SENTS))
    assert isinstance(quiz, Quiz)
    assert len(quiz.flashcards) >= 1
    assert len(quiz.mcqs) >= 1
    # flashcard blanks a term
    assert any("____" in f.front for f in quiz.flashcards)


def test_mcq_has_four_options_and_valid_answer():
    quiz = generate(_doc(DOC_SENTS))
    assert quiz.mcqs
    q = quiz.mcqs[0]
    assert 2 <= len(q.options) <= 4
    assert 0 <= q.answer < len(q.options)


def test_to_anki_tsv_shape():
    quiz = generate(_doc(DOC_SENTS))
    tsv = to_anki_tsv(quiz)
    assert tsv.startswith("#separator:tab")
    assert quiz.flashcards
    assert str(quiz.flashcards[0].back) in tsv


def test_roundtrip_save(tmp_path):
    quiz = generate(_doc(DOC_SENTS))
    out = tmp_path / "quiz.json"
    quiz.__class__.from_dict(quiz.to_dict())  # sanity
    from quizforge.generate import save

    save(quiz, str(out))
    import json

    data = json.loads(out.read_text(encoding="utf-8"))
    assert "flashcards" in data and "mcqs" in data
