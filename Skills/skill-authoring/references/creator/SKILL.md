---
name: skill-creator
description: Create new skills, modify and improve existing skills. Use when users want to create a skill from scratch, edit, or optimize an existing skill.
---

# Skill Creator

Help the user create a new skill by guiding them through these steps:

1. **Define the skill**: Ask what the skill should do, when it should trigger, and what tools it needs. Check the existing catalog for a skill that already covers it.
2. **Create the folder structure**: Use a kebab-case directory named after the skill. In this hub that is a directory under `Skills/`; for an OpenCode project use its OpenCode skills directory, or the global OpenCode skills directory for all projects.
3. **Write SKILL.md**: YAML frontmatter (`name`, `description`) plus markdown instructions. The directory name and the `name` field must match.
4. **Optional files**: Add scripts for repeated deterministic work, references for detail loaded on demand, and assets for templates or static files, each only when it has content.

## SKILL.md Format

```markdown
---
name: your-skill-name
description: What it does. Use when [trigger conditions]. Not for [near-miss task].
---

# Your Skill Name

## Instructions

### Step 1: [First Major Step]
Clear explanation of what happens.

### Step 2: [Next Step]
...
```

## Rules

- Folder name and frontmatter `name`: kebab-case, max 64 chars, lowercase letters, digits and single hyphens only (`my-cool-skill`, never `My_Skill` or `my--skill`).
- File must be exactly `SKILL.md` (case-sensitive).
- Description: one line, max 1024 chars, third person. Include what it does AND when to use it, with concrete trigger contexts and near-miss negatives.
- No XML angle brackets in frontmatter.
- Keep SKILL.md under 500 lines and focused on core instructions; put detailed docs in `references/` and say when to read each one.
- Add what the agent lacks - project conventions, gotchas, defaults - not general knowledge it already has.
- Validate the result with `Skills/validate-skills.ps1` from the hub root before installing.
