# sec-filings-agent

> The build is in progress

An agent that answers questions about US public companies from their SEC filings.

- **Cited or not answered.** Every Claim carries a Citation: an exact quote with its Filing and Page, or a reported figure with the Filing it came from. When the Filings don't support an answer, the agent says so. It declines investment advice and forecasts.
- **Measured against simpler systems.** It runs on 100 held-out [FinanceBench](https://huggingface.co/datasets/PatronusAI/financebench) questions, next to a model that answers from memory and a basic retrieval system (Naive RAG).

Capitalized words are defined in the [glossary](GLOSSARY.md).

## How a question becomes an Answer

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/answer-flow-dark.svg">
  <img alt="Flowchart: Claude answers a question with three read-only tools, then code builds the Answer from the cited text and checks it. A failed Answer gets one retry, then its Claims are dropped. Every Answer ends as Answered, Abstained or Declined." src="docs/diagrams/answer-flow.svg">
</picture>

1. Claude gets the question and three tools: search the Filings, look up a reported figure, or read a whole Section.
2. Each result goes back as text that Claude can cite line by line. Claude never types a Citation itself.
3. Code builds the Answer from the cited text and checks it. Every number must match a cited source or come from a calculation that shows its inputs.
4. An Answer that fails gets one retry. If it fails again, its Claims are dropped.

Every Answer ends in one of three Outcomes:

| Outcome | When |
| --- | --- |
| Answered | Every Claim is cited |
| Abstained | The question is in scope, but the Filings don't support an answer |
| Declined | The question is out of scope: advice, a forecast, a source other than Filings, or a company that isn't covered |

## How the parts fit together

The agent answers over an HTTP API and on the command line. Any MCP client, such as Claude Code, can use the same three tools.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/system-map-dark.svg">
  <img alt="System map: API callers and the command line reach the agent, and MCP clients reach its three read-only tools directly. The tools read one PostgreSQL database, loaded once from public sources. An hourly Watch checks the service and its Audit rows." src="docs/diagrams/system-map.svg">
</picture>

Read more: the [spec](docs/specs/sec-filings-agent.md) for what it does, the [plan](docs/plans/sec-filings-agent.md#3-architecture) for the architecture, and the decisions on [Citations](docs/adr/0003-answers-built-from-citations.md), [figures](docs/adr/0005-dated-xbrl-snapshot.md) and [tools](docs/adr/0006-tools-in-process-mcp-adapter.md).

## How it is measured

- **The questions** are split once: 50 for tuning and 100 held out. The split is [committed](evals/sets/split.json), and nothing is tuned on the held-out questions.
- **The comparison** is paired: every system answers the same questions, and a difference counts as a gain only when its 95% confidence interval excludes zero.
- **The grading** of numbers is done in code. Text answers go to a judge model that isn't Claude, and its grades count only once they agree with grading by hand.
- **The results** can be recomputed from one committed record per question, without calling a model.

The targets are in the spec's [success metrics](docs/specs/sec-filings-agent.md#success-metrics).

## When something breaks

- **Claude is down.** The caller gets an error, never a guess, and no other model answers instead. [Why](docs/adr/0012-fail-closed-without-claude.md)
- **A new version is broken.** It takes no traffic until its checks pass, so the previous version keeps serving. [Why](docs/adr/0014-traffic-after-hosted-checks.md)
- **Something fails in production.** Every question leaves a row with its Outcome, cost and timing, but never the question itself. An hourly check reads the rows and emails me. [Why](docs/adr/0013-audit-rows-without-the-question.md)
- **A failure is fixed.** It becomes a [test](docs/specs/sec-filings-agent.md#production-operations) that fails without the fix.

## Run the tests

You need [uv](https://docs.astral.sh/uv/). The unit tests need no network and no API key.

```sh
uv sync
uv run pytest
```

[CI](.github/workflows/ci.yml) runs them with the network switched off by the operating system, so a test that needs it can't pass there.

## How it is built

I turn requirements into a [spec](docs/specs/sec-filings-agent.md) with testable acceptance criteria, record architecture decisions as [ADRs](docs/adr/), and split the work into small, test-first cycles in a [plan](docs/plans/sec-filings-agent.md). Coding agents write the code, guided by custom skills. I decide the architecture, and I review the specs and the code.

## Licence

The code is under the [MIT licence](LICENSE). It doesn't cover [`evals/records/`](evals/records/NOTICE.md), which quotes FinanceBench under CC BY-NC 4.0.
