---
name: codex-autonomous-workflow
description: Complete a non-trivial coding task end to end; use for multi-step features, bug fixes, refactors, or migrations.
---

For a multi-step coding task, inspect the relevant project instructions and code first, make the smallest complete change, and continue through the requested outcome. Keep the user informed when the work takes time. Ask only when a missing decision materially affects the result or an action needs approval.

Verify the change when the user asks for verification or when a verification step is necessary to make the result reviewable. Do not add tests or run broad test suites unless requested. Follow project instructions for checks and report what was or was not verified. Never commit, publish, deploy, or perform destructive actions unless the user explicitly requests that action.

Prefer focused skills over a fixed pipeline. Use available subagents only when the user or applicable instructions authorize delegation and the work splits cleanly; give each agent one bounded task and integrate its findings.
