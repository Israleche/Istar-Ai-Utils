---
name: documentation
description: "Write, co-author, or clean technical documentation: README, ADR, API docs, specs, proposals, internal communications, and removal of AI writing tells. Use for markdown/prose writing where a reader must act on the result. Not for binary Office files (→office), LaTeX (→latex-academic), or designed visual files/posters (→visual-artifacts)."
---

# Documentation

Match the document to its reader and decision. Do not write a generic page when a decision record, a runbook, or a one-paragraph answer is what the reader needs.

## Route by document

| Document | Read |
|---|---|
| README, CHANGELOG, API docs, architecture, ADR, guide | `references/writer/SKILL.md` |
| Spec, proposal, decision doc co-authored with the user | `references/coauthoring/SKILL.md` |
| Status report, leadership update, newsletter, FAQ, incident report | `references/internal-comms/SKILL.md` |
| Remove AI tells, filler, and predictable phrasing | `references/stop-slop/SKILL.md` |

## Workflow

1. Identify the reader, the decision they must make, and the shortest path to it.
2. Outline before drafting; one idea per section.
3. Draft with concrete examples, real commands, and file paths.
4. Cut filler, hedging, and repeated conclusions.
5. Verify every command and link.
6. Run the prose through the stop-slop pass before publishing.

## Rules

- Lead with the answer; details after.
- Use the project's terminology and language.
- No invented commands, versions, or benchmarks.
- Do not create a new documentation file when an existing one should be updated.
- Keep implementation and documentation consistent in the same change.

## References

- `references/writer/` — structure, tone, and formats.
- `references/coauthoring/` — interview-driven co-authoring workflow.
- `references/internal-comms/` — internal communication formats and examples.
- `references/stop-slop/` — AI writing-pattern removal rubric.

