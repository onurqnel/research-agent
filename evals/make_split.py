"""
Splits the questions into Tuning and Held-out, and saves the split to a file.

Each Question type is split on its own, so both splits get the same mix of types.
Run it once: after that, the saved file is the split and is never rewritten.
Run it with: uv run python evals/make_split.py
"""

import json
import random
from pathlib import Path

from filings_agent import financebench

SEED = 13042003  # any fixed number
# How many questions of each type go to Tuning; the rest go to Held-out.
TUNING = {"metrics-generated": 17, "domain-relevant": 17, "novel-generated": 16}
OUT = Path(__file__).parent / "sets" / "split.json"  # evals/sets/split.json


def main() -> None:
    # 1. Stop if the split already exists: the saved file is the split.
    if OUT.exists():
        raise SystemExit(f"{OUT} already exists and is never regenerated.")
    # 2. For each type, pick its Tuning questions at random; the rest are Held-out.
    rng = random.Random(SEED)  # our own generator, untouched by other random calls
    questions = financebench.questions()
    rows = []
    for question_type, tuning_count in TUNING.items():
        # Sorted, so the pick doesn't depend on the order the source file lists them.
        ids = sorted(q.id for q in questions if q.question_type == question_type)
        assert len(ids) == 50, (question_type, len(ids))  # each type has 50
        tuning_ids = set(rng.sample(ids, tuning_count))
        for question_id in ids:
            if question_id in tuning_ids:
                split = "tuning"
            else:
                split = "held-out"
            row = {"id": question_id, "split": split, "question_type": question_type}
            rows.append(row)
    # 3. Save one line per question, so a later change shows up as a one-line diff.
    body = ",\n".join("  " + json.dumps(row) for row in rows)
    # In an f-string, {{ and }} write a literal { and }.
    OUT.write_text(f'{{"seed": {SEED}, "questions": [\n{body}\n]}}\n')


if __name__ == "__main__":  # only when run directly, not when imported
    main()
