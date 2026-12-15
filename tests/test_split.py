"""
Tests for the question split saved in evals/sets/split.json.

The questions are split once into Tuning, used for every decision, and Held-out,
which is only reported and never tuned on. The split was saved to a file, and this
test checks that file.

What we check:
1. Every question appears exactly once, so no question is in both splits.
2. Each split holds the expected number of questions of each Question type.
"""

import json
from collections import Counter
from pathlib import Path

# The split file's path: repo root / evals/sets/split.json
SPLIT = Path(__file__).parents[1] / "evals" / "sets" / "split.json"


def test_split_is_fixed():  # AC-7
    # Setup: read the saved split; each question has an id, a split and a type.
    questions = json.loads(SPLIT.read_text())["questions"]
    # Run: collect the ids, and count the questions per (split, type) pair.
    ids = [q["id"] for q in questions]
    counts = Counter((q["split"], q["question_type"]) for q in questions)
    # Check: 150 ids and no duplicates, so every question appears exactly once.
    assert len(ids) == 150
    assert len(set(ids)) == 150  # a set drops duplicates
    # Check: each type has 50 questions, and Tuning takes about a third of each.
    assert counts == {
        ("tuning", "metrics-generated"): 17,  # a third of 50, rounded up
        ("tuning", "domain-relevant"): 17,  # a third of 50, rounded up
        ("tuning", "novel-generated"): 16,  # rounded down, so Tuning totals 50
        ("held-out", "metrics-generated"): 33,  # 50 - 17
        ("held-out", "domain-relevant"): 33,  # 50 - 17
        ("held-out", "novel-generated"): 34,  # 50 - 16, so Held-out totals 100
    }
