"""Terminal quiz runner: ask questions, score answers."""
from __future__ import annotations

import sys

from .generate import Quiz


def run_quiz(quiz: Quiz, input_fn=None, print_fn=print) -> int:
    """Run the MCQ part interactively; return the score."""
    if input_fn is None:
        import builtins

        input_fn = builtins.input
    if not quiz.mcqs:
        print_fn("no multiple-choice questions in this quiz")
        return 0
    score = 0
    for i, q in enumerate(quiz.mcqs, 1):
        print_fn(f"Q{i}: {q.question}")
        for idx, opt in enumerate(q.options):
            print_fn(f"    {'abcdefg'[idx]}) {opt}")
        raw = input_fn("> ").strip().lower()
        choice = "abcdefg".index(raw) if raw and raw[0] in "abcdefg" and len(raw) == 1 else -1
        if choice == q.answer:
            print_fn("correct!")
            score += 1
        else:
            print_fn(f"wrong — answer: {'abcdefg'[q.answer]}) {q.options[q.answer]}")
    print_fn(f"\nscore: {score}/{len(quiz.mcqs)}")
    return score


def _print_summary(quiz: Quiz, print_fn=print) -> None:
    print_fn(f"flashcards: {len(quiz.flashcards)}")
    print_fn(f"multiple-choice: {len(quiz.mcqs)}")
