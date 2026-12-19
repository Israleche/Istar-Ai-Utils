# Agents and skills — who does web/format work, and how to delegate

Distillate only; never copy agent prompts into docs or skills (they are
single-source definitions loaded by reference). Canonical sources
(repo-relative to hub root):

- `Agents/agents/*.md` — portable specialist/team definitions (one file per
  agent); `Agents/README.md` — role tables and install notes.
- `Agents/istar-code.md` — flagship kernel copy (identical to
  `Agents/agents/istar-code.md`; sync via `Agents/scripts/sync-kernel.ps1`,
  hash-checked by `scripts/verify.ps1`).
- `scripts/gen-claude-web-agents.js` — generates the Claude-side web agents
  from the live OpenCode bodies (byte-identical bodies, `--check` drift mode).
- `docs/opencode-setup.md`, `docs/istar-ai-ecosystem.md` — live agent roster
  notes (which IDs exist, hidden-but-callable variants, web specialists).
- `Skills/README.md` — curated hub skill index (canonical set + design rules).
- `IstarFormat/DESIGN_STACKS.md` — frozen-archive skill index + local datasets.

## Web and format roles

| Job | Who | Pointer |
|---|---|---|
| Primary web development (sites, web apps, web APIs; architecture, a11y, security preserved) | **IstarWebCode** | Live agent config; hub references: `scripts/gen-claude-web-agents.js`, `IstarKit/MANIFEST.json`, `docs/istar-ai-ecosystem.md`. Not in `Agents/agents/` |
| Delegated web subtask (implement assigned slice, report verified results/blockers to parent) | **IstarSubWebCode** | Same references as above |
| General production code / delegated coding (non-web focus) | **IstarCode** (owner) / **IstarSubCode** (delegated) | `Agents/agents/istar-code.md`; routing table in `Agents/agents/istar.md` |
| Browser verification, web smoke tests, screenshots | **istar-auto** (+ `istar-vision` for UI/diagram/chart analysis) | `Agents/agents/istar-auto.md`, `Agents/agents/istar-vision.md` |
| Documentation only (never implementation) | **doc-writer**; prose/docs skill: `documentation` | `Agents/agents/doc-writer.md`; `Skills/README.md` |
| Strict review before commit (severity + verdict, no edits) | **reviewer** | `Agents/agents/reviewer.md` |
| System design + plan (no implementation) | **architect** | `Agents/agents/architect.md` |
| Bug diagnosis (reproduce/isolate, no fixes) | **debugger** | `Agents/agents/debugger.md` |
| Fast read-only codebase mapping | **explorer** | `Agents/agents/explorer.md` |
| Mechanical lint/typecheck/format fixes | **fixer** | `Agents/agents/fixer.md` |
| TDD tests (unit/integration/characterization) | **test-engineer** | `Agents/agents/test-engineer.md` |
| Release prep (never pushes without confirmation) | **shipper** | `Agents/agents/shipper.md` |
| Self-contained multi-step execution | **general** | `Agents/agents/general.md` |
| Structured memory with write gates | **istar-memory** | `Agents/agents/istar-memory.md` |
| Web-first research with citations / deep reading / library-doc lookup | **istar-search** / **istar-read** / **istar-context** | `Agents/agents/istar-search.md` etc. |
| Deep reasoning, options, verifiable plan (no code) | **istar-think** | `Agents/agents/istar-think.md` |
| System operator (files, shell, services; safe defaults) | **istar-pilot** | `Agents/agents/istar-pilot.md` |
| Generalist fallback (research, ops, data, docs, planning) | **istar** | `Agents/agents/istar.md` (its routing table is the shortcut, not a boundary: unlisted domains stay with the caller) |

Portable-agent conventions (`Agents/AGENTS.md`): English only in committed
files, no machine paths/usernames/secrets/topology, no hardcoded model IDs
(omit `model`; host/invoker model applies), portable frontmatter only
(`description` required as routing signal, `mode`, `permissions`
allow/ask/deny), deterministic numbered procedures with return contracts,
Conventional Commits, and a banned-string grep before every commit
(absolute Windows paths, personal data, credential references, private
hostnames/ports, hardcoded provider model IDs).

## Skill routing for web/format work

The curated set lives in `Skills/README.md` (one skill per job; depth in
`references/`; `description` is the API and must contain the words users
actually say). For this framework, the live pointers are:

- `istarformat` (this skill) — full-framework router; `istar-code-format` —
  code format/TUI only; `istar-ops` — live inventory of agents, skills,
  MCP tools and models on this machine (mutual disambiguation, one line
  each side).
- `antislop` — mandatory Delivery Gate for UI/copy (§2.4 of the meta-skill).
- `frontend-design`, `design-system`, `ui-components`, `web-motion`,
  `performance`, `tui-testing`, `visual-artifacts`, `webapp-testing` —
  owning skills per job; invoke them instead of duplicating their content.
- `Archive/IstarFormat-Skills-frozen-2026/` — 20 frozen snapshots (incl.
  `apple-design`, `ui-ux-pro-max` datasets, motion integrations) with their
  own index; historical/archived distribution, **not** the curated set. Do
  not edit it to match `Skills/`, and do not treat a frozen `apple-design`
  snapshot as the live skill (Apple-style motion guidance now lives inside
  `frontend-design`).

Rule from `Skills/README.md` "Adding or changing a skill": check whether an
existing skill already owns the job — merge/reference instead of adding; a
new top-level skill needs an index row here and the full
`pwsh -File Skills/validate-skills.ps1` gate.

## Delegation rules (distilled)

Source: global agent rules §5 "Delegation", referenced by hub-root
`AGENTS.md` (global rules live in the user's OpenCode configuration), and
`Agents/agents/istar.md` § "Delegation". Distilled operationally:

1. **Delegate only when** the subtask is independent, substantial/
   parallelizable, or a clear specialist fit (e.g. web slice →
   IstarSubWebCode, browser smoke → istar-auto, review → reviewer). Trivial
   work and work already in context stay with the caller; subagents cost
   tokens.
2. **Self-contained brief, every time:** goal, scope, constraints, owned
   files, return format, and verification criterion. The child must not need
   the parent's hidden context.
3. **Exclusive file ownership:** never two writers on one file, no repeated
   delegated work. The parent integrates: inspect the returned diff, run
   parent-level checks, report blockers honestly — a subagent PASS is not
   proof the whole task passed.
4. **Return contract:** compressed result with evidence (`path:line`,
   check names + counts), failures first, explicit out-of-scope statement.
   No invented tool output; if a check was not run, say so.
5. **Routing shortcut, not a boundary:** if a domain is not in the routing
   table, the primary agent does it itself rather than forcing a bad fit.
