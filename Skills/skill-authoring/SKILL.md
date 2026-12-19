---
name: skill-authoring
description: Create, validate, evaluate, and optimize agent skills, and turn a recurring agent workflow into one. Use when a workflow has repeated three or more times, a skill needs to be written or edited, its description misfires or undertriggers, or evals and benchmarks should show whether it changes behavior. Not for writing a one-off prompt (prompt-engineering), checking which Istar agents, skills, or tools exist on this machine (istar-ops), or budgeting context and handing off a session (context-management).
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

## Is a skill warranted?

A skill is a procedure the agent reloads across tasks, not a place to store facts.

- The workflow ran at least three times with stable steps, saves time or prevents an error each use, and generalizes beyond one project.
- One-off tasks, project facts, and user preferences belong in `AGENTS.md`, memory, or the conversation, not in a skill.
- Search the existing catalog first; extend or merge an existing skill before adding a new one.

## Anatomy

```
<skill-name>/
├── SKILL.md        # frontmatter + instructions
├── references/     # detail loaded on demand
├── scripts/        # deterministic or repeated work
└── assets/         # templates, images, data
```

Progressive disclosure has three levels: metadata (name + description, always in context), the SKILL.md body (loaded when the skill activates), and bundled resources (read only when a task needs them). Keep in the body only what the agent needs on every run; move depth to `references/` and point to each file with the condition for reading it.

## Description craft

The description is the API the model sees - all "when to use" information lives there, not in the body.

- Third person, one line: what the skill does, then "Use when ..." with concrete contexts and phrases.
- Add near-miss negatives ("Not for ...") naming adjacent skills or capabilities. They keep the skill quiet on tasks another skill owns.
- Undertriggering is the common failure: be slightly pushy and list contexts where the user does not name the domain, without stuffing keywords.
- Stay under 1024 characters; validation enforces the limit.

## Body rules

- Add what the agent lacks, omit what it knows. Every instruction should answer "would the agent get this wrong without it?".
- Prefer defaults over menus: pick one approach and mention the alternative briefly.
- Explain why an instruction matters instead of shouting ALWAYS/NEVER; match specificity to fragility - prescriptive for fragile sequences, freedom where variation is fine.
- Keep a Gotchas section for environment facts that defy reasonable assumptions; it is usually the highest-value content.
- Use templates for output formats, checklists for multi-step workflows, and validation loops (do, validate, fix, repeat).
- Keep SKILL.md under 500 lines and roughly 5,000 tokens; give reference files over 300 lines a table of contents.
- Reference files one level deep from SKILL.md, with relative paths and a clear "read this when" condition.

## Workflow

1. Evidence: the workflow repeated at least three times with stable steps.
2. Define the job and the trigger; draft the description before the body.
3. Write a minimal SKILL.md; move depth to `references/`.
4. Validate: `Skills/validate-skills.ps1` checks frontmatter YAML, name uniqueness, reference paths, and the 500-line recommendation.
5. Trigger evals: does it fire when it should, and stay quiet on near misses?
6. Outcome evals against a baseline: does it produce better output than no skill, or than the previous version?
7. Optimize the description on a fixed train/validation split; keep the best validation score.
8. Maintain: version, re-evaluate, deprecate when superseded or unused.

## Evaluation

Store outcome prompts under `evals/` and trigger queries in `evals/trigger_evals.json` (20 queries: 10 should-trigger, 10 near-miss should-not).

- Trigger evals: run each query three times, compute the trigger rate, and require it above 0.5 for should-trigger and below 0.5 for should-not. Realistic prompts with paths, jargon, and typos beat abstract requests.
- Outcome evals: run each case twice, with the skill and with a baseline (no skill, or the previous version), in a clean context. Capture timing and tokens, grade assertions with evidence (text, passed, evidence), aggregate pass rate and delta, and read the transcripts, not just the final output.
- Only assert what is objectively checkable; keep subjective qualities for human review.

## Optimization loop

- Split queries 60/40 into train and validation, with both classes in each, and keep the split fixed across iterations.
- Change the description only from train failures; validation decides whether the change generalizes.
- Do not copy keywords from failed queries - fix the general category they represent.
- Stop after about five iterations or when validation stops improving; select the best iteration by validation score, not the last one.

## Maintenance

- Keep `name` stable (it is the address); bump a version under `metadata` when behavior changes.
- Re-run evals when the target model or the surrounding configuration changes.
- Deprecate instead of deleting when other skills reference it; archive it and update the catalog.

## Rules

- One skill per job; no skill for a one-off task.
- Never duplicate a capability that exists; merge or reference it.
- No secrets, credentials, or transient task state in a skill.
- Prefer editing an existing skill over adding a new one.
- Keep descriptions and bodies lean; the context they consume is paid on every trigger.

## References

- `references/creation/` - justification and authoring criteria.
- `references/creator/` - creation and improvement workflow.
- `references/opencode-creator/` - OpenCode plugin tooling and evaluation.
- `references/optimizer/` - text-space optimization of skill prompts.
- `references/self-improvement/` - friction detection and setup changes.
