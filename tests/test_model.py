from quizforge.model import DocError, extract_sentences, load


def test_extract_skips_headings_and_code():
    text = (
        "# Title\n"
        "```python\n"
        "print('x')\n"
        "```\n"
        "The quick brown fox jumps over the lazy dog. It was a good day.\n"
    )
    sents = extract_sentences(text)
    assert len(sents) == 2
    assert "quick brown fox" in sents[0]


def test_load_jsonless_doc(tmp_path):
    p = tmp_path / "notes.md"
    p.write_text(
        "## TLS 1.3\n"
        "TLS 1.3 removes RSA key exchange and static Diffie-Hellman.\n"
        "It also drops support for older cipher suites.\n",
        encoding="utf-8",
    )
    doc = load(p)
    assert len(doc.sentences) >= 2
    assert any("TLS 1.3" in s.text for s in doc.sentences)


def test_missing_file(tmp_path):
    import pytest

    with pytest.raises(DocError):
        load(tmp_path / "gone.md")


def test_empty_doc_raises(tmp_path):
    import pytest

    p = tmp_path / "empty.md"
    p.write_text("# only headings\n\n## nothing\n", encoding="utf-8")
    with pytest.raises(DocError):
        load(p)
