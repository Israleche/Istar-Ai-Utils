---
name: skill-authoring
description: Create, validate, evaluate, and optimize agent skills, and improve a recurring agent workflow. Use when a workflow repeats three or more times, a skill needs better triggers, or the local setup keeps causing friction.
---

# Skill authoring

Build the smallest skill that reliably changes behavior, then measure whether it does.

## Route by task

| Task | Read |
|---|---|
| Decide whether a skill is justified; minimal authoring rules | `references/creation/SKILL.md` |
| Create or improve a skill with the standard workflow | `references/creator/SKILL.md` |
| OpenCode plugin: validate, evaluate, benchmark, review UI | `references/opencode-creator/SKILL.md` |
| Optimize triggers, descriptions, and token cost | `references/optimizer/SKILL.md` |
| Turn recurring friction into a focused setup improvement | `references/self-improvement/SKILL.md` |

## Workflow

1. Evidence: the workflow repeated at least three times with stable steps.
2. Define the job and the trigger. The description is the API the model sees.
3. Write a minimal `SKILL.md`: when to use, workflow, rules, references. Move depth to `references/`.
4. Validate frontmatter and links.
5. Test with real prompts: does the skill fire when it should, and stay quiet when it should not?
6. Measure token cost and outcome quality; iterate once.

## Rules

- One skill per job; do not create a skill for a one-off task.
- Descriptions must include concrete trigger phrases, not adjectives.
- Never duplicate a capability that already exists; merge or reference it.
- No secrets, credentials, or transient task state in a skill.
- Prefer editing an existing skill over adding a new one.

## References

- `references/creation/` — justification and authoring criteria.
- `references/creator/` — creation and improvement workflow.
- `references/opencode-creator/` — OpenCode plugin tooling and evaluation.
- `references/optimizer/` — text-space optimization of skill prompts.
- `references/self-improvement/` — friction detection and setup changes.

