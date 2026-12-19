---
name: claude-code
description: Delegates large multi-step work to Claude Code CLI like a subagent—include full goal, prior decisions, scope, and constraints in prompts so isolated sessions stay aligned with the main thread (context handoff per Cognition-style delegation). Use for heavy edits, exploration, and agentic coding. Skip for trivial one-shot tasks or when everything is already in context.
allowed-tools:
  - Bash
  - Read
  - Write
  - Grep
  - Glob
---

# Claude Code CLI (subagent/task delegation)

Use **Claude Code CLI** to run a **separate long-horizon pass** over the repo: multi-step implementation, broad refactors, batch file writes, or deep exploration. You stay orchestrator: smaller prompts, less context burn, often lower spend than doing the same work entirely in-session.

## When to use Claude Code CLI

- **Large or multi-step work**: several files, phases, or checkpoints (feature slice, migration, test suite, docs sweep).
- **Heavy code generation or editing**: Claude Code drives tool use while you summarize outcomes and merge.
- **Parallel mental lane**: you continue planning or reviewing while Claude Code runs a bounded task.
- **User explicitly asks** for Claude Code or "use Claude Code for this."

## When not to use

- **Small / single-step** tasks answerable with one or two edits or a short explanation.
- **Tight feedback loops** where the user wants rapid back-and-forth refinement in one thread.
- **Secrets or policy-sensitive** flows: avoid piping credentials; redact before delegating.
- **Already-loaded context** where duplicating the whole plan adds no value: handle locally.
- **Low ROI**: if the task is "needle-in-a-haystack" precision on one line, or composing the handoff takes longer than editing the file locally, delegation loses. It only pays when the mental offloading outweighs the handoff overhead.

## Delegation and context (critical)

Isolated subagent context saves tokens but **splits the story**: Claude Code does not see the main session's thread. Poor handoffs cause misread subtasks, conflicting assumptions (stack, style, APIs), and wasted edits.

Treat the prompt as passing **enough shared state**, not just a title:

| Include | Why |
|---------|-----|
| **Original goal** | Same north star as the user, not only the immediate micro-task. |
| **Decisions already made** | Framework, patterns, naming, auth approach, "use X not Y": anything it would otherwise guess wrong. |
| **Scope** | Paths, modules, and explicit **out of scope** / do-not-touch areas. |
| **Constraints** | Performance, a11y, compatibility, review gates, "no new deps". |
| **Verification** | The exact command (e.g. `npm test`, `lint`) it **must** run and pass before returning. |
| **Expected output** | e.g. "summarize, then list files changed", "report only, no edits", or "apply edits with minimal diff". |

## Model selection

Model names age fast. Use an alias listed by `claude --help` (`sonnet`, `opus`, `haiku`, ...) or a full name, and check the web plus [Artificial Analysis](https://artificialanalysis.ai/) for current names, pricing, and benchmarks. Never invent a model ID; omit `--model` to use the configured default.

## Programmatic usage (required)

You **MUST** use Claude Code CLI programmatically. Do **NOT** start interactive sessions.

| Requirement | Flag |
|-------------|------|
| **Non-interactive** | `-p` or `--print` |
| **Minimal startup** | `--bare` |
| **Auto-approval** | `--allowedTools "Read,Edit,Bash"` (permission-rule syntax, e.g. `Bash(npm test *)`) or `--permission-mode auto` |
| **Restrict tools** | `--tools "Read,Edit"` limits what exists; `--allowedTools` only skips the prompt |
| **Model** | `--model <alias-or-name>` |
| **Structured output** | `--output-format json` or `stream-json` |
| **Caps** (print mode only) | `--max-turns <n>`, `--max-budget-usd <n>` |
| **Isolation** | `--worktree <name>` starts in a fresh git worktree |

`--allowedTools` auto-approves; it does not remove tools. To remove them use `--tools`, and `--disallowedTools` to deny MCP tools too.

### Permission modes

`--permission-mode` accepts `default`/`manual`, `acceptEdits`, `plan` (read-only investigation), `auto` (a classifier reviews most actions), `dontAsk` (deny anything that would prompt), and `bypassPermissions` (= `--dangerously-skip-permissions`). Use the bypass only in an isolated sandbox; in CI, `dontAsk` plus explicit `--allowedTools` is the safer baseline. `--permission-prompts none` denies prompts instead of waiting for a host that isn't there.

### Bare mode and auth

`--bare` skips hooks, MCP servers, skills, subagents, and `CLAUDE.md` discovery: fast startup, and a strange repo cannot run its hooks behind your back. It also ignores your claude.ai/Console login, so set `ANTHROPIC_API_KEY` (or pass credentials another way) or the run fails. Omit `--bare` when the task genuinely needs the project's hooks, MCP servers, or `CLAUDE.md`.

## Command pattern

```bash
claude --bare -p "GOAL: [goal] | DECISIONS: [decisions] | SCOPE: [paths] | CONSTRAINTS: [constraints] | VERIFICATION: [test_command] | OUTPUT: [format]" \
  --allowedTools "Read,Edit,Bash(npm test *)" --max-turns 20 --max-budget-usd 3 --output-format json
```

## Read the result

With `--output-format json`, parse the payload instead of scraping text:

- `.result` is the answer; check `.is_error` first and treat `true` as failure even when `subtype` says `success`.
- `.total_cost_usd` tracks spend; `.session_id` resumes the run with `--resume <id>` (or `--continue`).
- `--json-schema` requests structured output; check that `structured_output` is present before using it.

Exit code 0 means success and non-zero means failure, but some failures inside the run (missing auth, rate limit) print as the result on stdout, so check `is_error` too. Piped stdin is capped at 10MB; reference a file path instead of piping more.

## Isolate the edit

`claude -w <name>` starts the run in a git worktree at `<repo>/.claude/worktrees/<name>` (it also accepts a PR number or URL to branch from one). Delegate there when the task edits files you are touching too: review the diff, then merge or discard.

## After Claude Code returns

- **Review** diffs and security-sensitive areas (XSS, injection, auth): do not merge blindly.
- **Run** project checks (`lint`, `test`, `typecheck`) as appropriate.
- **Compress** results for the user: summarize instead of pasting huge logs unless asked.
- **Reconcile context**: note decisions, files touched, and remaining risks so the **main** session stays aligned.

## If the call fails or hangs

Headless runs fail quietly more often than loudly:

- **Wrap the call in an external timeout.** A headless CLI can stall before its own timeout arms.
- **Exit 0 is not success.** Empty stdout means a failed run: read stderr. A tool permission it could not prompt for and a prompt that never arrived both look like success.
- **A finished run can stay open** waiting for background work (10 minutes of idle by default, tunable with `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`). Do not read that as a hang.
- **Never carry a flag habit across CLIs.** The same short flag means different things: in OpenCode `-p` is `--password`, so passing a prompt there silently empties the message and hangs the run. Confirm every flag against `claude --help`.
- **An unrecognized-flag error means this skill is stale, not that the task is impossible.** Run `claude --help`, proceed with the flags that exist, and tell the user which line here needs updating.

## Quick prompts

- **Delegate implementation**: `claude --bare -p "GOAL: [goal] | DECISIONS: [decisions] | SCOPE: [paths] | CONSTRAINTS: [constraints] | VERIFICATION: [test_command] | OUTPUT: [format]" --allowedTools "Read,Edit,Bash" --max-turns 20 --max-budget-usd 3`
- **Investigate**: `claude -p "GOAL: Map how [feature] works | SCOPE: [paths] | OUTPUT: concise file:line map" --permission-mode plan`
- **Plan**: `claude -p "GOAL: Design architecture for [feature] | SCOPE: [paths] | OUTPUT: architecture plan" --permission-mode plan`
