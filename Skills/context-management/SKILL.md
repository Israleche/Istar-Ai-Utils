---
name: context-management
description: "Manages context and memory: durable-memory gates, token budgets, output compression, and session handoff. Use when context is near full, output is too verbose, the session must continue in another agent/model, or a memory/handoff call is needed. Not for ordinary tasks with ample context, skill authoring, multi-step feature work, or routine memory-tool lookups."
---

# Context management

Keep the working context sharp: store only durable knowledge, compress closed work, and hand off cleanly when a session must continue elsewhere.

## Route by problem

| Problem | Read |
|---|---|
| Memory is noisy, stale, or needs archiving | `references/memory/SKILL.md` |
| Context is full, output is too verbose, tokens are costly | `references/tokens/SKILL.md` |
| Another agent or model must continue this work | `references/handoff/SKILL.md` |

## What to keep, what to drop

Context is a finite attention budget: aim for the smallest set of high-signal tokens, not the largest set that fits.

| Keep (pin, never summarize away) | Drop once closed |
|---|---|
| User constraints, safety rules, acceptance criteria — verbatim | Raw tool output that can be re-fetched (keep one line: what ran, where to re-run) |
| Decisions with the reason and the alternatives rejected | Exploration that led nowhere (keep the conclusion and the evidence path) |
| Exact error text, stack traces, failing test names | Repeated assistant phrasing, superseded plans |
| Open state: unresolved questions, current hypothesis, next step | Intermediate observations no decision depends on |
| File paths touched and verification commands already run | Completed-task chatter |

Rules:

- Recency: keep the latest turns verbatim, summarize older ones. A summary is lossy; the newest messages are the least safe to paraphrase.
- Recoverability: before dropping detail, make sure the full record exists on disk (transcript, log, diff), say where it is, and say it can be searched. Post-compaction summaries hold a small fraction of exact details; the record closes that gap.
- Re-check pinned constraints after every compaction round. Each round erodes them even when the summary prompt asks to keep them.

## Compression

- Compress a section only when it is closed.
- Copy exact identifiers, paths, rules and error text; do not paraphrase them into prose. Mechanical extraction retains far more recurring detail than a free-form rewrite.
- Every summary entry must trace to an environment output. Do not carry a guessed next step, and do not promote tentative evidence to a conclusion.
- Mark elisions explicitly (`[... 4,213 lines elided: full log recoverable from the transcript ...]`) so absence is visible instead of silent.
- Drop exploration that led nowhere; keep the conclusion and the evidence.
- Keep the active task and its next step in the todo list, not in memory.

## Memory gates

The context window is not memory. Memory is structured note-taking that survives the session, in three layers: working (this task, never persisted), episodic (what happened, dated), semantic (consolidated facts).

Store only:

- a decision that was made and why,
- a reproducible failure and its fix,
- a verified convention that is not obvious from the code.

Promote repeated episodes into one semantic entry (three corrections of the same kind become one rule) instead of appending duplicates. Never persist secrets, keys, credentials or PII; transient state (branch, todo, next step, running process); raw tool output; or unverified speculation.

Apply the global memory rules (AGENTS.md §10: durable/actionable only, never secrets or transient state, ≤50 lines per file); the gates above are the delta for what qualifies.

## Token budget

- Work below the window, not at it: accuracy decays with length and distractors even when everything fits.
- Give each segment a cap (instructions, tools, retrieval, history, tool outputs, output reserve, headroom) and evict in a fixed order: old tool results first, then summarized history, then lowest-ranked retrieval. Never cut instructions, the current request or user constraints.
- Cap tool results at the source: head/tail with an elision marker, or a summary plus how to fetch more.
- Put critical content at the start or end of a long prompt, not in the middle.
- Detail: `references/tokens/SKILL.md`.

## Handoff

Include: goal, constraints (verbatim), decisions already made with their reasons, current state, files touched, verification run with its exact output, open errors, and the exact next step. Add what not to redo, where the full record lives, and which skills the next agent should load. The receiver must be able to continue without reading the old session. Format: `references/handoff/SKILL.md`.

## References

- `references/memory/` — archiving, pruning, consolidation.
- `references/tokens/` — context budgeting and output compression.
- `references/handoff/` — handoff document format.
