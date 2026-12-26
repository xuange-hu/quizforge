"""CLI: quizforge make | quiz | export."""
from __future__ import annotations

import argparse
import sys

from . import __version__
from .generate import Quiz, generate, save, to_anki_tsv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="quizforge",
        description="Generate interactive quizzes and flashcards from any document — deterministic, no LLM needed.",
    )
    parser.add_argument("--version", action="version", version=f"quizforge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_make = sub.add_parser("make", help="build a quiz from a document")
    p_make.add_argument("document", help="document file (markdown/text)")
    p_make.add_argument("-o", "--output", required=True, help="write the quiz JSON here")

    p_quiz = sub.add_parser("quiz", help="run the quiz in the terminal")
    p_quiz.add_argument("quizfile", help="quiz JSON file")

    p_export = sub.add_parser("export", help="export flashcards to Anki TSV")
    p_export.add_argument("quizfile", help="quiz JSON file")
    p_export.add_argument("-o", "--output", required=True, help="write the Anki TSV here")

    args = parser.parse_args(argv)

    if args.command == "make":
        from .model import DocError, load

        try:
            doc = load(args.document)
        except DocError as exc:
            print(f"quizforge: {exc}", file=sys.stderr)
            return 2
        quiz = generate(doc)
        save(quiz, args.output)
        print(f"extracted {len(doc.sentences)} sentences -> "
              f"{len(quiz.flashcards)} flashcards, {len(quiz.mcqs)} multiple-choice questions")
        return 0

    if args.command == "quiz":
        from .generate import Quiz as Q
        import json as _json

        try:
            with open(args.quizfile, encoding="utf-8") as fh:
                quiz = Q.from_dict(_json.load(fh))
        except (OSError, ValueError, KeyError) as exc:
            print(f"quizforge: cannot read quiz: {exc}", file=sys.stderr)
            return 2
        from .engine import run_quiz

        run_quiz(quiz)
        return 0

    if args.command == "export":
        from .generate import Quiz as Q
        import json as _json

        try:
            with open(args.quizfile, encoding="utf-8") as fh:
                quiz = Q.from_dict(_json.load(fh))
        except (OSError, ValueError, KeyError) as exc:
            print(f"quizforge: cannot read quiz: {exc}", file=sys.stderr)
            return 2
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(to_anki_tsv(quiz))
        print(f"exported {len(quiz.flashcards)} flashcards to {args.output}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
