# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [6.1.0] -- 2026-10-28

Kernel rewrite and OpenCode v2 conformance. The flagship shrinks from roughly
20 KB of prose to a 7 KB operational kernel; every agent now loads under the
current OpenCode schema.

### Added

- `agents/istar.md`: generalist primary agent for everything outside pure
  software development (research, operations, data, documents, planning,
  cross-domain work). Classifies a request into five shapes (fact, operation,
  build, analysis, ambiguous), routes to a specialist when the job is deep, and
  handles it directly when it is not.

### Changed

- Kernel version 6.0.0 → 6.1.0. `istar-code.md` and `agents/istar-code.md`
  rewritten as a single 174-line kernel: instruction hierarchy, loop with an
  explicit exit criterion per phase, scope discipline, V1–V6 verification,
  context discipline, delegation table, memory rules, research rule, reporting
  contract, safety and a close-out self-check.
- Both copies are now byte-identical; the root file is the distributable copy,
  not a separate long-form document.
- `permissions` in every agent converted from the invalid key/value map to the
  OpenCode v2 ordered rule array (`action` / `resource` / `effect`). `allow`
  rules are dropped because the base policy already allows everything; only
  `deny` and `ask` rules are kept, and read-only agents keep explicit denies.
- `README.md`: version bumped, `Istar` added to the flagship table, wording for
  the root kernel updated.

### Fixed

- Agent frontmatter with an unquoted `description` containing `: ` no longer
  breaks YAML parsing; all descriptions are quoted.

---


## [6.0.0]

Public multi-agent release. The flagship `istar-code` kernel was sanitized for
public use, upgraded with current (2026) agent-engineering evidence, and
joined by a full `agents/` collection plus a portable format skill.

### Added

- `agents/` collection (19 files): flagship copy plus 9 `istar-*`
  specialists (`memory`, `pilot`, `search`, `read`, `context`, `think`,
  `vision`, `auto`, `tutor`) and 9 team subagents (`architect`, `debugger`,
  `reviewer`, `explorer`, `fixer`, `test-engineer`, `doc-writer`, `general`,
  `shipper`).
- `skills/istar-code-format/SKILL.md`: portable template binding
  repo-relative format references per project.
- `AGENTS.md`: public contributor conventions for this repository.
- Kernel Section 4 (context surfaces), checkpoint injection, retrieval
  budgeting, error-context preservation, spec-first out-of-scope rule,
  instruction-vs-guidance rule, and Task Self-Check — backed by 2026 context
  engineering literature (Anthropic context engineering, LangChain
  Write-Select-Compress-Isolate, "lost in the middle" ordering, KV-cache
  prefix stability) and SWE-bench scaffold findings (scaffold moves results
  5–30 points; verification and tool design outweigh model choice).

### Changed

- Kernel version 5.0.0 → 6.0.0. Verification hierarchy standardized to
  V1 syntax / V2 lint / V3 tests / V4 typecheck / V5 build-run / V6 smoke,
  minimum V1+V3.
- `README.md` rewritten as a multi-agent catalog with OpenCode-first install.
- `CONTRIBUTING.md` updated for the `agents/` + `skills/` layout.

### Removed (privacy sanitization — breaking for private forks)

- Absolute machine paths, drive roots, usernames, and personal workspace
  layouts (including school, credential-manager, and network-topology details).
- Hardcoded model identifiers and provider-specific fallback chains; no model
  is pinned — the host's global/invoker model applies unless overridden.
- Personal tutor profiles and grades; replaced by a generic configurable
  `istar-tutor` template with no personal data built in.
- Environment-specific integrations (private MCP servers, local config paths,
  host-specific startup sequences); replaced by portable capability notes.

---

## [Unreleased]

### Added

- Repository health files: `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`,
  GitHub issue templates (bug report, feature request) and `PULL_REQUEST_TEMPLATE.md`.
- `assets/logo.png` brand logo.
- Refined `.gitignore` (dependencies, build/cache output, secrets, editor noise).

### Changed

- Split the kernel out of `README.md` into a dedicated, copy-ready
  [`istar-code.md`](istar-code.md) (the agent file). `README.md` is now a project
  overview with install instructions and badges.
- Fixed kernel frontmatter: `author` → `Istar Code Team`,
  `repository` → `github.com/Israleche/istar-code-agent`.
- Frontmatter trimmed to the portable schema (`description`, `mode`,
  `permissions`): the non-portable `options` block (displayName, id, version,
  author, repository, capabilities) was removed from `istar-code.md`,
  `agents/istar-code.md` and `agents/istar.md`. Agent IDs derive from file
  names; display names, versions (kernel 6.1.0, Istar 1.0.0), authorship and
  the repository are documented in `README.md` and this changelog.
- `agents/istar.md`: routing and delegation now reference the delivered
  lowercase file IDs; operator, academic, ecosystem and provider details were
  replaced with portable wording.
- Kernel delegation table: `explore` → `explorer`, matching the delivered
  `agents/explorer.md`.
- `README.md`: repository layout includes `scripts/` and `.gitignore`; the
  versioning note no longer points at a frontmatter `version` field.
- `AGENTS.md`: hub verification entrypoint described without a path that is
  dangling in the standalone repo; versioning rule aligned with the
  frontmatter without `version`.
- Skill renamed: the portable format skill directory is now
  `skills/istar-code-format-portable/` (frontmatter
  `name: istar-code-format-portable`, previously `istar-code-format`);
  path references in `AGENTS.md`, `CONTRIBUTING.md` and `README.md`
  updated to match.

---

## [5.0.0] -- 2026-07-12

### Added

- Standalone distribution of the Istar Code v5.0.0 deterministic kernel.
- 16-section specification: instruction hierarchy, execution cycle with phase
  gates, task classification (T1–T6), tool hierarchy with mandatory batching,
  context budgeting with auto-compression, verification hierarchy (V1–V6),
  structured memory system, skill lifecycle, post-task reflection, and safety
  rules.
