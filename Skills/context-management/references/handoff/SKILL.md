---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
metadata:
  opencode/autoinvoke: false
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save it outside the workspace, in the OS temp directory (on Windows, %TEMP%) - not in the repository.

## Structure

Use this skeleton; drop a section only when it is genuinely empty.

```text
# Handoff: <task>
## Goal          the outcome wanted, not the activity done
## Constraints   user rules, acceptance criteria and non-goals, verbatim
## Decisions     table: decision | why | alternatives rejected
## Current state what works, what is broken, what is half done
## Files touched path - status (new / edited / untested)
## Verification  command -> exact output, or "not run"
## Open errors   exact text, never a paraphrase
## Next step     the single next action, concrete enough to start
## Do not redo   finished work and dead ends already ruled out
## Record        where the full transcript/logs live and what to search for
## Suggested skills  skills the next agent should load
```

## Rules

- Constraints and error text go in verbatim: they are the first thing a summary loses.
- Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.
- Redact sensitive information: API keys, passwords, personal data.
- State what was verified and how. Never write "should work".
- If the next session runs on a different model or tool, note the assumptions: tools available, code mode or not, no subagents, OS and shell.
- If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
