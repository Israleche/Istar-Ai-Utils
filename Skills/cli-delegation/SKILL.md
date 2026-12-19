---
name: cli-delegation
description: Delegates substantial, independent work to an external coding CLI (Claude Code or OpenCode CLI) through a self-contained headless prompt, then verifies the returned diff. Use when a task is large and isolated, needs a second implementation pass, or benefits from a fresh context and a bounded budget. Skip for trivial one-shot tasks or when everything is already in context. Not for shaping prompts inside an LLM feature (prompt-engineering), running an unattended plan-implement-verify loop yourself (autonomous-workflow), or authoring and evaluating agent skills (skill-authoring).
---

# CLI delegation

Delegate only work that is independent, substantial, and cheap to verify. The delegated session has no memory of this conversation: everything it needs must be in the prompt.

## Delegate or do it inline

| Delegate | Do it inline |
|---|---|
| Multi-file feature slice, migration, test sweep, docs pass | One or two edits, a quick answer, a single grep |
| Broad exploration across a large repo | Needle-in-a-haystack precision on one line |
| A second, independent implementation to compare | A tight feedback loop with the user |
| Work that benefits from a clean context | Everything is already loaded and the handoff costs more than the edit |

If composing the handoff takes longer than doing the task, do the task.

## Route by CLI

| CLI | Read |
|---|---|
| Claude Code | `references/claude-code/SKILL.md` |
| OpenCode CLI | `references/opencode-cli/SKILL.md` |

## Prompt contract

Every delegation prompt must include:

1. **Goal** — the exact outcome and the acceptance criteria.
2. **Context** — repository, paths, stack, conventions, and decisions already made.
3. **Scope** — files or directories owned, and what not to touch.
4. **Constraints** — dependencies, style, compatibility, time, budget, and safety.
5. **Success criteria** — the verification command that must pass before returning.
6. **Return format** — summary, files changed, commands run, verification output, blockers.

Write it as one prompt, not a conversation: a headless CLI cannot ask follow-up questions.

## Isolation

Assume the delegated run writes wherever it is pointed:

- Prefer a dedicated worktree or a fresh clone over the directory you are actively editing (`claude -w <name>`, `opencode run --worktree=<name>`).
- Never assign the same files to two writers: not two CLIs, not a CLI and yourself.
- Review the diff before integrating; a worktree makes rejection cheap.

## Workflow

1. Confirm the task is independent and worth a fresh context.
2. Write the self-contained prompt.
3. Run the CLI headless, in the correct working directory, with the documented flags of that CLI.
4. Inspect the diff; do not trust the summary.
5. Run the verification yourself; the parent owns the final result.
6. Integrate or reject; do not duplicate the delegated work.

## Guardrails

- **Bound the run**: `--max-turns` and `--max-budget-usd` on Claude Code, a timeout or a watched log on OpenCode; never leave a blocking call unbounded.
- **Exit 0 is not success**: an empty stdout is a failed run; read stderr.
- **Least privilege**: grant only the tools and permissions the task needs; bypass-style flags only inside an isolated sandbox.
- **Never send secrets, credentials, or proprietary data without approval.**
- **Two failures with the same cause means stop** and diagnose instead of retrying the same invocation.

## References

- `references/claude-code/SKILL.md` — Claude Code delegation workflow.
- `references/opencode-cli/SKILL.md` — OpenCode CLI delegation workflow.
