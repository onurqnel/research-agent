---
name: restyle
description: Rewrite code files to this repo's Code style and keep their behaviour. Use when the user dislikes how written code reads or asks to restyle files.
---

# Restyle

A restyle changes form and keeps behaviour: the same tests pass and assert the same values. The rules are in the Code style section of CLAUDE.md, and `tests/test_financebench.py` is the model. The checklist below shows what each rule looks like in this repo's files.

Every file should read easily to the Python beginner described in the Simplicity rule under Code style.

## Steps

1. **Pin the scope and the complaint.** The scope is the files the user named. If they named none, use the Python files `git status` shows as modified or untracked. If there are none of those either, ask. Quote the user's complaint word for word. Done when your reply lists the files and quotes the complaint.
2. **Baseline.** Run `uv run pytest -q`. Done when you have noted which tests pass.
3. **Restyle.** Read `tests/test_financebench.py`. Fix the complaint first, everywhere it occurs in scope, then take each file through the checklist. Done when the complaint occurs nowhere in scope and every file meets every checklist line.
4. **Check form-only.** Run `uv run ruff format`, `uv run ruff check` and `uv run pytest -q`. For each name you changed, `grep -rn` it across `src/`, `tests/` and `evals/`, and rename every caller. Read `git diff`: each hunk should rename, comment, add a docstring, or split a step into named lines, and every asserted value should be unchanged. Done when ruff is clean, the same tests pass as at baseline, and every hunk is form-only.
5. **Report.** Give one line per file saying what changed. In plain words, explain each construct that stayed and that a beginner may not know. If the complaint is a rule future files should follow, or it overrides a Code style rule, propose the exact line for the Code style section of CLAUDE.md. Edit CLAUDE.md only after the user OKs that line.

Done when step 4's checks hold and the user has the report.

## Checklist

### Simplicity over complexity

- Each step uses the plainest construct that works: a `for` loop, an `if`/`else`, a list, a dict, a plain function. If a cleverer form (a lambda, a nested comprehension, `:=`, `map` or `filter`, chained calls) can be done the plain way, rewrite it the plain way.
- A construct a beginner may not know stays only when it is still the plainest way to do the job. It gets a comment saying in plain words what it does and why it is there: `with … as f` closes the file afterwards; `@dataclass(frozen=True)` writes `__init__` for you and blocks later changes; `{{` in an f-string writes a literal `{`; `if __name__ == "__main__":` runs only when the file is run directly.

### Plain words

- The file opens with a docstring: one line saying what the file does, then a short paragraph on how and why. A test file adds `What we check:` with one numbered item per test. A script adds `Run it with: uv run python <path>`.
- Each function has a docstring that starts with a verb (`Returns…`, `Turns…`, `Sets up…`). Arguments that need explaining go below it as `name  meaning` lines.
- A comment is one line saying why.
- Domain words are terms from `GLOSSARY.md`, capitalized as they are there (Filing, Page, Gold answer).

### Names say what a thing holds

- A name says what the value is (`cached_file`, `fingerprint`, `tuning_ids`), plural for a collection. One-letter names appear only inside a one-line comprehension or in `with … as f`.
- Each module constant is UPPER_CASE with a trailing comment saying what it holds. A dataclass field whose name leaves a question gets the same kind of trailing comment.

### Explicit over clever

- A function with several steps numbers them in comments: `# 1. …`, `# 2. …`.
- A choice between two values is an if/else block, like `split` in `evals/make_split.py`.
- Each line does one step. A value the next step uses gets its own named variable (`message = …` before `raise ValueError(message)`), and comprehensions stay one level deep.
- Each bare number has a name or a comment saying where it comes from (`# a third of 50, rounded up`).

### Tests read as Setup, Run, Check

- The test body is marked with `# Setup: …`, `# Run: …` and `# Check: …` comments, each a sentence saying what that part does. Use `# Run and check: …` when one line does both.
- The test name says what happens, in a few words: `test_changed_file_fails`, `test_pages_start_at_1`.
- The `def` line ends with the ACs the test checks: `# AC-6, page basis`.
- Made-up data is labelled as made up. The Check comment, or a comment on the expected value, says where that value comes from: a spec example, a Gold answer or a hand computation.
