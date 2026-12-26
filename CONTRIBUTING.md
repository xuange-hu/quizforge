# Contributing

Thanks for looking at quizforge.

## Dev setup

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Adding a question type

1. Add the generator to `src/quizforge/generate.py` and register it in
   `GENERATORS`.
2. Add a test that shows the question firing on a document and staying
   silent on a clean one.

## Before you push

- `python -m pytest -q` is green.
- README example output matches what the tool actually prints today.
