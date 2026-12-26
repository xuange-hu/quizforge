# quizforge

Turn any document into a study tool — **interactive quizzes and flashcards**,
generated deterministically (no LLM, no API key, no network). Point it at your
notes and get a quiz you can run in the terminal or export to Anki.

## Install

```bash
pip install quizforge
```

## Quick start (中文)

```bash
# 从笔记生成测验与抽认卡
quizforge make notes.md -o quiz.json

# 终端里直接答题（交互式）
quizforge quiz quiz.json

# 导出为 Anki 牌组（TSV）
quizforge export quiz.json -o deck.txt
```

退出码：0 成功 · 2 解析错误。

## Usage (English)

```bash
# build a quiz + flashcards from a document
quizforge make notes.md -o quiz.json

# run the quiz in the terminal (interactive)
quizforge quiz quiz.json

# export to an Anki deck (TSV)
quizforge export quiz.json -o deck.txt
```

Exit codes: 0 success · 2 parse error.

## How it works

1. **Extract** — sentences are pulled from the document (skipping headings,
   code blocks, blank lines).
2. **Generate** — each sentence with a key term becomes a flashcard
   (cloze: term blanked) and, when a contrast is found, a multiple-choice
   question (the true sentence plus distractors drawn from other sentences).
3. **Quiz** — the terminal runner asks questions, scores answers, and shows
   a final score.

Everything is deterministic: the same document always produces the same quiz.

## Example

```text
$ quizforge make notes.md -o quiz.json
extracted 3 sentences -> 3 flashcards, 2 multiple-choice questions

$ quizforge quiz quiz.json
Q1: TLS 1.3 removes RSA key exchange and static Diffie-Hellman.
    a) TLS 1.3 removes RSA key exchange and static Diffie-Hellman.
    b) It also drops support for older cipher suites.
    c) QUIC runs over UDP instead of TCP.
> a
correct!

score: 2/2
```

## Test

```bash
python -m pytest -q
```

## Known limits

- Question generation is template-based (cloze + contrast MCQ). It produces
  solid study material, not creative exam questions — for that, an LLM step
  can be layered on top.
- Documents in English produce the best results; other languages work but
  distractor quality depends on term frequency.
