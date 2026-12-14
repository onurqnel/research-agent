---
name: revise-spec
description: Propagate a revised AC or glossary term to every copy of it in the docs and open GitHub issues. Use when an AC's text changes or a glossary term is redefined.
---

# Revise spec

The spec owns each AC's meaning and `GLOSSARY.md` owns each term's. Every other place that restates either is a **copy**, and a revision leaves copies stale until this skill brings them in line.

## Where copies live

- **Spec** `docs/specs/sec-filings-agent.md`: the status line, and prose that restates an AC (Solution, Scenarios, Success metrics, Assumptions).
- **Plan** `docs/plans/sec-filings-agent.md`: the status line; the slice card whose "closes" line names the AC (its Builds and Tests, including case counts such as "the spec's five cases"); the ask steps in §3, the rules in §5, the contracts in §6, the decisions in §8, the risks in §9.
- **ADRs** `docs/adr/`: an ADR records a decision and keeps its text.
- **Open GitHub issues**: each slice issue quotes its ACs as `- [ ] **AC-n [X] Title.** *(part note)* text […] *Test: …*`, and its questions and steps may restate the rule. Closed issues stay frozen.
- **Code and tests**, once they exist: tests cite ACs by number.

Copies often restate a rule without its AC number (plan §3 step 4 restates AC-22 with no ID), so search for the rule's key phrases as well as its number.

## Steps

1. **Pin the change.** Read `git diff` of the spec and `GLOSSARY.md` (against `HEAD`, or the commit the revision started from). Done when every changed AC and term is listed with its old and new text.
2. **Status lines.** The spec's status line gains `revised <Mon D, YYYY> (AC-n, …)`, merged into today's entry if one exists; the plan's status line gains the same entry. Done when both name today's date and every changed AC.
3. **Find copies.** For each change, grep its number (`AC-21\b`, so AC-2 doesn't match AC-21) and its key phrases across `GLOSSARY.md`, `docs/`, and `src/`, `tests/`, `evals/` when they exist. For issues: `gh issue list --state open --limit 300 --json number,title,body --jq '.[] | select(.body | test("AC-21\\b")) | "\(.number) \(.title)"'`. Done when every hit is marked stale or still true.
4. **Fix doc copies.** Rewrite each stale copy in spec, glossary and plan to the new meaning, in the surrounding wording and with glossary terms. When an ADR contradicts the new text, stop and put the conflict to the maintainer: a new ADR that supersedes it, or a change to the revision. Done when every stale doc copy reads true and every ADR conflict has the maintainer's answer.
5. **Fix issue copies.** For each stale open issue: `gh issue view N --json body --jq .body > <tmp>/N.md`, edit, `gh issue edit N --body-file <tmp>/N.md`. Swap in the new AC text, keeping the checkbox, the part note and the cut (re-cut `[…]` to the same part), and rewrite any question, step or test line that restates the old rule. Done when every issue from step 3 reads true on a fresh `gh issue view`.
6. **Code follow-ups.** Code or tests that implement the old rule are a behaviour change: name each one in the report as follow-up work for its slice.
7. **Report and commit.** List each copy changed (file or issue), each ADR answer and each follow-up. Then commit and push with the `commit` skill.

Done when every copy found in step 3 reads true to the new text and the push succeeded.
