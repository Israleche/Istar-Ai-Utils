---
name: skill-creation
description: Create new skills when a workflow repeats 3+ times with stable steps. Validates against criteria before generating skill file.
trigger: when memory-maintenance detects a repeated pattern (>=3 occurrences) with no matching skill
version: 1.0.0
---

# Skill Creation

Use this skill when the agent detects a repeatable workflow that meets all creation criteria. Do not create skills for one-time tasks.

## Purpose
Convert discovered, repeated workflows into reusable, versioned skills that reduce future effort and errors.

## Creation Criteria (ALL must be true)

| Criterion | Verification |
|-----------|--------------|
| **Frequency** | Workflow executed ≥3 times in recent history |
| **Stability** | Steps unchanged across executions |
| **Effort reduction** | Saves ≥5 min or prevents ≥1 error per use |
| **Generality** | Applies to ≥2 distinct contexts/projects |
| **No existing skill** | No skill matches the workflow (check descriptions) |

## Skill Format (Required Frontmatter + Sections)

```markdown
---
name: <kebab-case-name>
description: <one-line trigger description, max 120 chars>
trigger: <when to load this skill>
version: <semver>
author: <agent|user>
tags: [<category>, <subcategory>]
---

# <Skill Name>

## Purpose
<One paragraph: what problem this solves and for whom>

## When to Use
- <Condition 1>
- <Condition 2>
- <Condition 3>

## Procedure
### Phase 1: <Name>
1. <Step 1>
2. <Step 2>
...

### Phase 2: <Name>
...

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

### Example 2: <Scenario>
...
```

## Skill Creation Workflow

### Phase 1: Detection (Automatic via memory-maintenance)
1. `skill_usage_stats.md` shows ≥3 similar task entries
2. No existing skill description matches (fuzzy match on keywords)
3. Pattern logged in `memory/conventions.md` as candidate

### Phase 2: Validation (Before Creation)
Run these checks:
- [ ] Count occurrences in `skill_usage_stats.md` (grep for task pattern)
- [ ] Verify steps stable: compare last 3 executions
- [ ] Estimate time saved: (manual time) - (skill time) ≥ 5 min
- [ ] Check generality: would this work in another repo/project?
- [ ] Search global skills (`~/.config/kilo/skills/`) for duplicate

### Phase 3: Generation
1. Draft skill content using template above
2. Write to `skills/<name>.md` (workspace) OR `~/.config/kilo/skills/<name>/SKILL.md` (global)
3. Add entry to `skill_usage_stats.md`: `Date | <name> | created | success | 0 | auto-generated`
4. Update `memory/conventions.md`: remove candidate, add as established skill

### Phase 4: Verification
1. Load skill via `skill("<name>")`
2. Execute on a test case matching original workflow
3. Confirm output matches manual execution
4. If verification fails → delete skill, log failure

## Naming Rules
- **name**: kebab-case, descriptive, unique (`git-commit-helper`, not `commit`)
- **description**: Imperative, one line, includes trigger keywords
- **trigger**: Natural language condition ("when user asks to...", "when task involves...")
- **tags**: From taxonomy: `git`, `test`, `refactor`, `docs`, `setup`, `debug`, `arch`, `security`, `performance`, `deploy`

## Rejection Reasons (Do Not Create Skill If)
| Reason | Action |
|--------|--------|
| <3 occurrences | Log as candidate in conventions.md |
| Steps vary each time | Document as convention instead |
| Only saves <5 min | Not worth skill overhead |
| Too project-specific | Add to project_profile.md |
| Existing skill covers it | Improve existing skill |
| Requires human judgment each step | Not automatable |

## Skill Lifecycle
| Stage | Criteria | Action |
|-------|----------|--------|
| Candidate | 1-2 occurrences | Track in conventions.md |
| Proposed | 3+ occurrences, stable | Draft skill, validate |
| Active | Verified, used ≥1 time | Available for loading |
| Deprecated | Superseded, broken, unused 30 days | Move to archived/, update stats |
| Archived | Historical reference only | Keep in archived/skills/ |

## Integration Points
- **Triggered by**: `memory-maintenance` skill (after task completion)
- **Reads**: `skill_usage_stats.md`, `conventions.md`, global skill catalog
- **Writes**: New skill file, `skill_usage_stats.md`, `conventions.md`
- **Validates**: Self-test on creation, periodic re-validation