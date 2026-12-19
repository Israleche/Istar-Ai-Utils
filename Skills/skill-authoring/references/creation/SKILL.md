---
name: skill-creation
description: Create new skills when a workflow repeats 3+ times with stable steps. Validates against criteria before generating the skill file.
---

# Skill Creation

Use this skill when the agent detects a repeatable workflow that meets all creation criteria. Do not create skills for one-time tasks.

## Purpose

Convert discovered, repeated workflows into reusable, versioned skills that reduce future effort and errors.

## Creation Criteria (ALL must be true)

| Criterion | Verification |
|-----------|--------------|
| **Frequency** | Workflow executed >=3 times in recent history |
| **Stability** | Steps unchanged across executions |
| **Effort reduction** | Saves >=5 min or prevents >=1 error per use |
| **Generality** | Applies to >=2 distinct contexts/projects |
| **No existing skill** | No skill matches the workflow (check descriptions) |

## Skill Format (Required Frontmatter + Sections)

```markdown
---
name: <kebab-case-name>
description: <what it does>. Use when <trigger contexts>. Not for <near-miss>.
metadata:
  version: <semver>
---

# <Skill Name>

## When to Use
- <Condition 1>
- <Condition 2>

## Procedure
### Phase 1: <Name>
1. <Step 1>
2. <Step 2>

## Validation
- <Check 1: how to verify success>
- <Check 2: how to verify quality>

## Failure Cases
| Symptom | Cause | Resolution |
|---------|-------|------------|

## Examples
### Example 1: <Scenario>
**Input:** <What triggers it>
**Output:** <Expected result>
```

Only `name` and `description` are required by the Agent Skills spec. Put version, tags or author under `metadata` (a string-to-string map) so the skill stays portable across agents.

## Skill Creation Workflow

### Phase 1: Detection
1. The same workflow appears in >=3 recent tasks
2. No existing skill description matches (fuzzy match on keywords)
3. The pattern is logged as a candidate convention

### Phase 2: Validation (Before Creation)
Run these checks:
- [ ] Count occurrences in the task history (grep for the task pattern)
- [ ] Verify steps are stable: compare the last 3 executions
- [ ] Estimate time saved: (manual time) - (skill time) >= 5 min
- [ ] Check generality: would this work in another repo/project?
- [ ] Search the skill catalog for a duplicate

### Phase 3: Generation
1. Draft the skill content using the template above
2. Write it to a kebab-case directory with a `SKILL.md` inside: in this hub under `Skills/`, for a project under its OpenCode skills directory, globally under the OpenCode user skills directory
3. Add `references/` or `scripts/` only when the body would pass 500 lines or a deterministic step repeats
4. Record the decision in the project's conventions or memory

### Phase 4: Verification
1. Validate the frontmatter and reference paths: `Skills/validate-skills.ps1`
2. Run trigger evals on the description (20 queries: 10 should-trigger, 10 near-miss)
3. Execute one real task matching the original workflow
4. Confirm the output matches manual execution
5. If verification fails -> fix or delete the skill, and log the failure

## Naming Rules
- **name**: kebab-case, descriptive, unique (`git-commit-helper`, not `commit`); max 64 chars
- **description**: third person, one line, max 1024 chars, includes trigger keywords and near-miss negatives
- **metadata**: optional version, tags or author

## Rejection Reasons (Do Not Create Skill If)
| Reason | Action |
|--------|--------|
| <3 occurrences | Log as candidate in conventions |
| Steps vary each time | Document as convention instead |
| Only saves <5 min | Not worth skill overhead |
| Too project-specific | Add to the project profile |
| Existing skill covers it | Improve existing skill |
| Requires human judgment each step | Not automatable |

## Skill Lifecycle
| Stage | Criteria | Action |
|-------|----------|--------|
| Candidate | 1-2 occurrences | Track in conventions |
| Proposed | 3+ occurrences, stable | Draft skill, validate |
| Active | Verified, used >=1 time | Available for loading |
| Deprecated | Superseded, broken, unused 30 days | Move to archive, update catalog |
| Archived | Historical reference only | Keep in the archive |

## Integration Points
- **Triggered by**: `memory-maintenance` skill (after task completion)
- **Reads**: task history, conventions, skill catalog
- **Writes**: new skill file, conventions
- **Validates**: self-test on creation, periodic re-validation
