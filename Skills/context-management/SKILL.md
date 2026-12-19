---
name: context-management
description: "Manages context and memory: durable-memory gates, token budgets, output compression, and session handoff. Use when context is near full, the session must continue in another agent/model, or a memory/handoff call is needed. Not for ordinary tasks with ample context."
---

# Context management

Keep the working context sharp: store only durable knowledge, compress closed work, and hand off cleanly when a session must continue elsewhere.

## Route by problem

| Problem | Read |
|---|---|
| Memory is noisy, stale, or needs archiving | `references/memory/SKILL.md` |
| Context is full, output is too verbose, tokens are costly | `references/tokens/SKILL.md` |
| Another agent or model must continue this work | `references/handoff/SKILL.md` |

## Memory gates

Store only:
- a decision that was made and why,
- a reproducible failure and its fix,
- a verified convention that is not obvious from the code.

Apply the global memory rules (AGENTS.md §10: durable/actionable only, never secrets or transient state, ≤50 lines per file); the list above is the gate delta for what qualifies.

## Compression

- Compress a section only when it is closed.
- Preserve exact error text, file paths, decisions, and open questions.
- Drop exploration that led nowhere; keep the conclusion and the evidence.
- Keep the active task and its next step in the todo list, not in memory.

## Handoff

Include: goal, constraints, decisions already made, current state, files touched, verification run, open errors, and the exact next step. The receiver must be able to continue without reading the old session.

## References

- `references/memory/` — archiving, pruning, consolidation.
- `references/tokens/` — context budgeting and output compression.
- `references/handoff/` — handoff document format.

