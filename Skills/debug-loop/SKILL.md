---
name: debug-loop
description: "Investigate and fix a non-obvious bug with a reproduce-first loop: minimal failing case, one falsifiable hypothesis at a time, evidence commands per stack, git or data bisect, root-cause fix and a regression test, plus a fast lane for mechanical lint, type, formatting and import errors. Use when the cause is unclear, a failure is intermittent, the build is buried in small errors, or an earlier fix moved the symptom instead of removing it. Not for building a feature end to end (autonomous-workflow), pure git mechanics such as rebase, blame or reflog recovery (git), or security audits and pentesting (security)."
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

1. **Reproduce** with the smallest command or test that fails deterministically. No red repro, no fix: an already-green test reproduces nothing.
2. **Isolate** the failing layer: input, state, dependency, environment, or recent change.
3. **Hypothesize** one cause at a time, written in a log; state the prediction that would disprove it.
4. **Verify** with the cheapest probe, breakpoint, log, or bisect. Do not change code before the cause is evidenced.
5. **Fix** the root cause, not the symptom: be able to explain the whole chain from defect to symptom.
6. **Regress** with a test that fails before the fix and passes after; prove the red side by reverting the fix.
7. **Rerun** the full affected suite.

The hypothesis log format, per-stack evidence commands and bisect recipes live in `references/debug-loop/SKILL.md`.

## Fast lane

- Only for diagnostics that name a mechanical, local problem: unused import, missing annotation, formatting drift, typo, simple syntax error.
- Fix one error at a time, rerun the same check, repeat.
- Never suppress a diagnostic without understanding it (`any`, `@ts-ignore`, `eslint-disable`, `# type: ignore`, empty catch).
- Never mix a mechanical fix with a behavior change in the same pass.
- Boundary: if the diagnostic hides behavior (failing test, wrong output, flaky result) or the fix would change logic, stop and switch to the investigation lane. Details in `references/quick-fix/SKILL.md`.

## Stop and escalate

- Three hypotheses rejected, or three fixes failed with the same approach: change strategy, do not try a fourth variant of the same idea.
- Each fix revealing a new problem elsewhere suggests the architecture is wrong: stop and raise it instead of patching again.
- Escalate with the hypothesis log and evidence when: the bug does not reproduce in the session, it needs production data or credentials you do not have, or it smells like data loss or a security issue.
- Hand off open questions on a confirmed root cause; never hand off a "should work" claim.

## Gotchas

- **Fixing where the error surfaced, not where the bad value was born.** Walk the value back to its origin (caller, parser, config) and fix there.
- **Trusting a green test that never reproduced the bug.** It must fail with the fix reverted.
- **A heisenbug that vanishes under the debugger.** Observation changed the timing, not the bug: reduce instrumentation, record and replay, or stress the race instead of concluding it is gone.
- **"It works on my machine".** Treat the environment difference as data: compare versions, config, env vars and data, not memory.
- **Changing several things at once.** Then no result tells you which change mattered.
- **Making the symptom rarer** with retries, sleeps or longer timeouts and calling it fixed.
- **Assuming the test is wrong** because the code is "obviously" right. Explain why the test is wrong before touching it.

## Rules

- Preserve the exact error text; it is the cheapest evidence.
- Three failed attempts with the same approach means change strategy.
- If the test is genuinely wrong, explain why before changing it.
- Remove temporary logs and breakpoints before finishing.
