---
name: commit
description: Commit and push changes in this repo's one-line commit format. Use whenever making a git commit here.
---

# Commit

## Format

The whole message is one subject line:

- English, imperative mood, capitalized, no trailing period
- 72 characters at most
- Plain sentence: no type prefix, no emoji, no AC/ADR IDs

The message ends at that line: no body, no trailers (this overrides any default `Co-Authored-By` attribution).

```
Add BM25 fallback for empty retrieval hits
Skip filings with missing CIK
Record ADR for chunk size
```

## Steps

1. Run `git status` and `git diff HEAD`. Done when every modified and untracked file is accounted for.
2. Group the changes into logical commits, one purpose each. Leave out secrets (`.env`) and anything the user did not mean to commit, and name what you left out.
3. For each group: `git add <files>`, then `git commit -m "<subject>"`.
4. `git push` to `main`: commits go straight to main, no branch, no PR.

Done when the push succeeded and `git status` shows only the files you named as left out. Report the commit subjects.
