from quizforge.cli import main


def test_make_builds_quiz(tmp_path, capsys):
    doc = tmp_path / "notes.md"
    doc.write_text(
        "## TLS 1.3\n"
        "TLS 1.3 removes RSA key exchange and static Diffie-Hellman.\n"
        "It also drops support for older cipher suites.\n",
        encoding="utf-8",
    )
    out = tmp_path / "quiz.json"
    assert main(["make", str(doc), "-o", str(out)]) == 0
    assert out.exists()
    out_text = capsys.readouterr().out
    assert "flashcards" in out_text


def test_make_missing_doc_exit_two(tmp_path, capsys):
    assert main(["make", str(tmp_path / "gone.md"), "-o", str(tmp_path / "q.json")]) == 2
    assert "no such file" in capsys.readouterr().err


def test_quiz_runs_with_scripted_input(tmp_path, capsys):
    doc = tmp_path / "notes.md"
    doc.write_text(
        "TLS 1.3 removes RSA key exchange and static Diffie-Hellman.\n"
        "It also drops support for older cipher suites.\n"
        "QUIC runs over UDP instead of TCP.\n",
        encoding="utf-8",
    )
    out = tmp_path / "quiz.json"
    main(["make", str(doc), "-o", str(out)])
    import builtins

    answers = iter(["a", "a"])
    old_input = builtins.input
    builtins.input = lambda *a, **k: next(answers)
    try:
        rc = main(["quiz", str(out)])
    finally:
        builtins.input = old_input
    assert rc == 0
    assert "score:" in capsys.readouterr().out


def test_export_writes_tsv(tmp_path):
    doc = tmp_path / "notes.md"
    doc.write_text(
        "TLS 1.3 removes RSA key exchange.\n"
        "It also drops older cipher suites.\n",
        encoding="utf-8",
    )
    quiz_path = tmp_path / "quiz.json"
    main(["make", str(doc), "-o", str(quiz_path)])
    deck = tmp_path / "deck.txt"
    assert main(["export", str(quiz_path), "-o", str(deck)]) == 0
    assert deck.read_text(encoding="utf-8").startswith("#separator:tab")


def test_no_command_is_usage_error(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main([])
