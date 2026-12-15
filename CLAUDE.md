# CLAUDE.md

An agent that answers questions about US public companies from their Filings, cites every Claim or declines, and is measured against FinanceBench.

## Docs

- `GLOSSARY.md`: every capitalized term means exactly what its entry says. Write the term, never an entry from its _Avoid_ list, in code, tests and issues.
- `docs/specs/sec-filings-agent.md`: what to build, as AC-1 to AC-58. Tests cite ACs by number.
- `docs/plans/sec-filings-agent.md`: how to build it. §12 holds slices S1 to S23, one card each; §4 to §7 hold the modules, data model, contracts and test seams.
- `docs/adr/`: settled decisions. When work would contradict one, stop and raise it with the maintainer.
- `docs/agents/`: `domain.md` says how to read the glossary and ADRs; `issue-tracker.md` holds the GitHub issue conventions (`gh`, no labels).

## Workflow

- **Tutor while building.** Ask questions and explain each step as you go, tying it to the AI Engineering learning objective it serves. The maintainer is new to Python, so also explain any Python beyond the basics named under Code style.
- **Spec or glossary change:** use the `revise-spec` skill.
- **Code that reads badly to the maintainer:** use the `restyle` skill.
- **Commit:** use the `commit` skill, and get the maintainer's OK on the message first.

## Code style

- **Simplicity over complexity.** The plainest code that works, one step at a time, for a Python beginner who knows variables, `for` loops, `if`/`else`, lists, dicts and plain functions. Anything beyond those gets a comment saying what it does.
- **Explicit over clever.** Spell out what a shortcut would hide.
- **Plain words.** Each file opens with a docstring saying what it does; comments say why, briefly.
- **Names say what a thing holds.**
- **Tests read as Setup, Run, Check**, under a short name that says what happens.
- **Before handing code over**, run `uv run ruff format` and `uv run ruff check`.

## Rules

- **Test first.** Expected values come from the spec's examples, FinanceBench gold answers or hand computation, never from the code under test.
- **Unit tests run offline.** CI runs the unit job under `sudo unshare -n` (AC-47). Fake the model, the SEC and the database at the seams of plan §7, never internal functions.
- **Every number traces to a source.** Figures come from the XBRL snapshot or cited text; code never derives or completes a number from model output.
- **FinanceBench files stay in `data/`** (gitignored, CC BY-NC licence, AC-17). Committed fixtures are synthetic.
- **Tune on the Tuning split only.**
  - Eval runs default to the Tuning split. The Held-out split runs only when named, and its results are only reported, except that AC-43's rule picks the shipped Tier from them.
  - Develop decline behaviour on the Unanswerable dev set, never on the Unanswerable set.
- **Ship decisions apply a rule fixed in advance, once.** This covers Search mode, Tier, Adapted embedder and Orchestrated system; each decision lands as an ADR with the numbers.
- **Secrets live in the environment** (`SEC_USER_AGENT`, API keys).
