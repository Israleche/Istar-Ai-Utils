---
name: cli-delegation
description: Delegate work to an external coding CLI (Claude Code or OpenCode CLI) with a self-contained prompt. Use for large isolated tasks, a second implementation pass, or work that benefits from a fresh context.
---

# CLI delegation

Delegate only work that is independent, substantial, and cheap to verify. The delegated session has no memory of this conversation.

## Route by CLI

| CLI | Read |
|---|---|
| Claude Code | `references/claude-code/SKILL.md` |
| OpenCode CLI | `references/opencode-cli/SKILL.md` |

## Prompt contract

Every delegation prompt must include:

1. **Goal** — the exact outcome and acceptance criteria.
2. **Context** — repository, paths, stack, conventions, and prior decisions.
3. **Scope** — files or directories owned; what not to touch.
4. **Constraints** — dependencies, style, compatibility, time, and safety.
5. **Return format** — summary, files changed, commands run, verification, blockers.

## Workflow

1. Confirm the task is independent and worth a fresh context.
2. Write the self-contained prompt.
3. Run the CLI in the correct working directory.
4. Inspect the diff; do not trust the summary.
5. Run the verification yourself; the parent owns the final result.
6. Integrate or reject; do not duplicate the delegated work.

## Rules

- Never send secrets, credentials, or proprietary data without approval.
- Never assign the same files to two writers.
- Preserve the original objective and constraints in the prompt.
- A delegated result is not verified until you verify it.
- If the CLI fails twice for the same reason, stop and diagnose.

## References

- `references/claude-code/` — Claude Code delegation workflow.
- `references/opencode-cli/` — OpenCode CLI delegation workflow.

