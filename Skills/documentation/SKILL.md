---
name: documentation
description: "Writes, co-authors, and cleans technical documentation: README, ADR, API reference, runbook, spec, proposal, and internal comms, including removal of AI writing tells. Use when the deliverable is markdown or prose that a reader must act on. Not for binary Office files (→office), LaTeX papers (→latex-academic), designed visual artifacts such as posters or decks (→visual-artifacts), or prompts for other models (→prompt-engineering)."
---

# Documentation

Match the document to its reader and the decision they must act on. A decision record, a runbook, or a one-paragraph answer can be the right document; a generic page rarely is.

## Route by document

| Document | Use when | Template | Deep reference |
|---|---|---|---|
| README | someone must install, run, or evaluate the project | [README](#readme) | `references/writer/SKILL.md` |
| ADR | a choice must be recorded with context and consequences | [ADR](#adr) | `references/writer/SKILL.md` |
| API reference | a caller needs parameters, responses, and errors | [API reference](#api-reference) | `references/writer/SKILL.md` |
| Runbook | on-call must diagnose or mitigate an alert | [Runbook](#runbook) | `references/writer/SKILL.md` |
| Spec | a design must be reviewed before building | [Spec](#spec) | `references/coauthoring/SKILL.md` |
| Proposal | an investment or direction must be approved | [Proposal](#proposal) | `references/coauthoring/SKILL.md` |
| Internal comms | status, leadership update, newsletter, FAQ, incident report | [Internal comms](#internal-comms) | `references/internal-comms/SKILL.md` |
| Any prose | remove AI tells before publishing | - | `references/stop-slop/SKILL.md` |

Classify by the reader's need before picking a template (Diátaxis): tutorial (learning by doing), how-to (finish a task), reference (look up facts), explanation (understand why). One document serves one need; split a page that mixes a tutorial with reference tables.

## Structure

- Inverted pyramid: the first lines say what this is, who it is for, and what the reader gets. Background comes later.
- One idea per section. The heading states the question the section answers.
- Task-oriented headings for procedures, verb first: "Deploy to staging", not "Deployment".
- Scannable: paragraphs of four lines or fewer, tables for parameters and errors, code blocks for commands, numbered lists for sequences, bullets otherwise.
- Conditions before instructions: "To rotate a key, run ...", not "Run ... if you want to rotate a key".
- Every step states the action and the expected result. A step is not done until the reader knows what success looks like.
- Real examples only: real paths, real output. No invented commands, versions, or benchmarks.
- Front-load each section; the last paragraph is not a second introduction.

## Voice

- Second person ("you"), active voice, present tense; imperative for steps.
- Sentence case for headings; serial comma; code in code font, UI labels in bold.
- Descriptive link text: "see the deployment guide", never "click here".
- One noun per concept, using the project's term, not a synonym.
- Short sentences and no idioms: write for a global audience.
- State facts, not the journey: no "we are excited", no pre-announcement ("in this section we will ...").

## Remove AI tells

| Tell | Rewrite |
|---|---|
| "It's important to note that X" | "X" |
| "In today's fast-paced landscape" | Delete; start with the fact |
| "Not X, it's Y" / "isn't just X, but Y" | State Y |
| delve, leverage, seamless, robust, comprehensive, crucial | Plain verb or noun: use, works, covers, important |
| "plays a crucial role in" | Name what it does |
| "Here's the thing" / "Let's dive in" | Delete |
| "The implications are significant" | Name the implication |
| "arguably", "somewhat", "perhaps" | Delete or commit |
| Em dashes | Period, comma, or colon |
| Every paragraph ending in a punchline | End on the fact, not a slogan |
| A triad in every sentence ("fast, simple, reliable") | Keep the one that is true |

Full rubric and scoring: `references/stop-slop/SKILL.md`.

## Verify before publishing

Docs-as-code: the document ships with the code and passes the same gates.

- Links: every relative link resolves from the file. Use the repo's checker if present (`lychee`, `markdown-link-check`); otherwise Test-Path each path.
- Code: run every command and snippet; paste the real output. A sample that fails on paste is worse than no sample.
- Claims: versions, flags, defaults, and dates come from the repo or official docs, never memory.
- Vale if available: `vale --config=.vale.ini <file>` with Google, Microsoft, or alex styles; `markdownlint` for structure. If the repo has no config, say the check is unverified instead of inventing rules.
- Update the existing document instead of creating a new one; change code and docs in the same commit.
- Runbooks carry an owner and a last-reviewed date, checked against the current alert.

## Co-authoring protocol

For specs, proposals, and decision docs the user owns:

1. Gather context: doc type, reader, desired impact, template, constraints; then an unstructured dump of background, rejected alternatives, org context, and timelines; then 5-10 gap questions.
2. Build section by section, most uncertain first (core proposal or technical approach; summary last). Per section: questions, 5-20 brainstormed points, user keeps or cuts, gap check, draft, surgical edits until stable.
3. Reader-test: predict 5-10 questions a fresh reader would ask and answer them from the document alone (or with a no-context subagent); fix the sections that fail.

Full workflow: `references/coauthoring/SKILL.md`.

## Templates

Use the skeleton, drop sections that do not apply, and never leave a placeholder in a published document.

### README

````markdown
# <Name>

<One line: what it does and who it is for.>

## Quick start
1. Install: `<command>`
2. Run: `<command>` -> <expected output>

## Usage
<Shortest real example, with output.>

## Configuration
| Option | Default | Meaning |
|---|---|---|

## Contributing / License
<One line or link.>
````

### ADR

````markdown
# ADR-0001: <the decision in one sentence>

- Status: proposed | accepted | superseded by ADR-0002
- Date: <YYYY-MM-DD>
- Deciders: <roles, not names>

## Context
<The forces: constraint, incident, deadline, the part that hurts.>

## Options
| Option | Strengths | Costs |
|---|---|---|

## Decision
We will <choice>, because <the driver it satisfies>.

## Consequences
- Positive: <what gets better>
- Negative: <what gets worse, and who pays>
- Follow-up: <the work this creates>
- Reversal: <what undoing it costs, and the signal that would trigger it>
````

### API reference

````markdown
## POST /v1/invoices

<One line: what it does.> Auth: <scheme>.

### Request
| Field | Type | Required | Description |
|---|---|---|---|
| `customer_id` | string | yes | ... |

```bash
curl -X POST <base-url>/v1/invoices -H "Authorization: ..." -d '{"customer_id": "cus_1"}'
```

### Response
```json
{ "id": "inv_123", "status": "open" }
```

### Errors
| Status | Code | Cause and fix |
|---|---|---|
````

### Runbook

````markdown
# Runbook: <AlertName>

Owner: <team or rotation> | Last reviewed: <YYYY-MM-DD> | Severity: <page | ticket>

## What this alert means
<One sentence: the metric and threshold. One sentence: what users feel.>

## Triage (< 2 minutes)
- Dashboard or query: <link or command> -> <healthy looks like | broken looks like>

## Mitigate (safe and reversible first)
1. If <condition>: `<command>` -> success: <signal>
2. Irreversible: <step> (needs <role> approval)

## Verify recovery
- <metric> below <threshold> for <duration>

## Escalate
- Not mitigated in <N> minutes: page <rotation> via <tool>

## Rollback
<command>
````

### Spec

````markdown
# <Title>

Status: draft | review | accepted | Owner: <role> | Date: <YYYY-MM-DD>

## Problem
<What hurts, for whom, with evidence.>

## Goals / Non-goals
## Proposed design
## Alternatives
| Option | Why not |
|---|---|

## Risks and mitigations
## Rollout and success metrics
## Open questions
````

### Proposal

````markdown
# Proposal: <Title>

## TL;DR
<The ask in three lines: do X, costs Y, gets Z.>

## Problem
## Options
| Option | Cost | Upside | Risk |
|---|---|---|---|

## Recommendation
## What I need from you
<Decision, budget, reviewer, or deadline.>
````

### Internal comms

````markdown
# <Update type>: <subject>

<Bottom line first: status, change, or ask.>

- Shipped: ...
- Next: ...
- Blocked: ... (owner, needed by)

<Detail or link.>
````

Formats per type and examples: `references/internal-comms/SKILL.md` and `references/internal-comms/examples/`.

## References

- `references/writer/SKILL.md`: structure, tone, and formats.
- `references/coauthoring/SKILL.md`: interview-driven co-authoring workflow.
- `references/internal-comms/SKILL.md`: internal communication formats and examples.
- `references/stop-slop/SKILL.md`: AI writing-pattern removal rubric.
