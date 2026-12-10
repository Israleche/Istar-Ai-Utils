---
name: debug-loop
description: "Investigate and fix a non-obvious bug: reproduce, isolate, hypothesize, verify, fix, and add regression coverage, with a fast lane for mechanical lint, type, formatting, and import errors. Use when the cause is unclear or the build is broken by many small errors."
---

# Debug loop

Two lanes: a full investigation for non-obvious bugs, and a mechanical fast lane for errors that do not need reasoning about behavior.

## Route by symptom

| Symptom | Lane | Read |
|---|---|---|
| Wrong behavior, intermittent failure, unclear cause | Investigate | `references/debug-loop/SKILL.md` |
| Lint, typecheck, formatting, import, or typo wall | Fast fix | `references/quick-fix/SKILL.md` |
| Regression after a change | Investigate + bisect | `references/debug-loop/SKILL.md` |

## Investigation cycle

1. **Reproduce** with the smallest command or test that fails deterministically.
2. **Isolate** the failing layer: input, state, dependency, environment, or recent change.
3. **Hypothesize** one cause at a time; state what evidence would disprove it.
4. **Verify** with a targeted probe, log, test, or bisect. Do not change code before the cause is evidenced.
5. **Fix** the root cause, not the symptom.
6. **Regress** with a test that fails before the fix and passes after.
7. **Rerun** the full affected suite.

## Fast lane

- Fix one error at a time, rerun the same check, repeat.
- Never suppress a diagnostic without understanding it.
- Never mix a mechanical fix with a behavior change in the same pass.

## Rules

- Preserve the exact error text; it is the cheapest evidence.
- Three failed attempts with the same approach means change strategy.
- If the test is genuinely wrong, explain why before changing it.

