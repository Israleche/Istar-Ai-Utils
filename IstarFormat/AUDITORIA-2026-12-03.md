---
title: IstarFormat — General Audit
description: Baseline audit, verified findings, and confirmed product direction.
date: 2026-12-03
---

# IstarFormat — general audit

## Purpose and scope

This baseline reviews the entry contracts, format standards, web and TUI routing,
local skills, example inventory, and available checks. It is a broad structural
audit, not a line-by-line review of every vendored file or an accessibility,
security, browser, or production-readiness certification.

## Direction confirmed with the owner

- IstarFormat combines its own identity with references adaptable to each project.
- The most appropriate reference for the project takes priority when external
  references and an initial visual preference conflict.
- Istar identity is an adaptable default for a new project, not an immutable theme.
- PowerShell guidance expresses the Istar format for projects with TUI designs;
  it is a distinct branch alongside frontend design.
- Visual references and design criteria, and functional verified starters, have
  equal priority.
- The green versus lavender decision requires a review of visual examples first.
- The visual review starts with existing Istar examples and the external
  references selected by the owner from the repository index.
- The owner selected the existing website index as external references and
  prefers a project-dependent mixture of Linear's restrained product direction
  and Raycast's more expressive direction.
- Product interfaces and dashboards, and landing or presentation sites, have
  equal priority; their visual patterns should be evaluated in context.
- The owner liked the Istar visual concept and prioritizes UX and dynamism.
  A common identity should adapt to each product; stars can reflect the name.
- Liquid glass is a preferred material. Motion, glass, scale and 3D should be
  adaptive and measured, with emphasis where the composition warrants it.

## Inventory

| Area | Existing material | Role and limits |
|---|---|---|
| Entry and format | `AGENTS.md`, `README.md`, `Code Format Standards.md` | Agent routing and format rules; their scope and precedence need clarification. |
| Web and design | `Web/`, `ENCYCLOPEDIA_WEB.md`, `DESIGN_STACKS.md`, `Frontend/` | UX, design system, technology decisions, sources, and IstarClaw-derived visual references. |
| Skills | `Skills/README.md` and 20 indexed skill folders | Design, brand, components, motion, performance, and TUI testing; some are dated snapshots. |
| TUI | `ENCYCLOPEDIA_TUI.md`, `ABECEDARIO_ASCII.txt`, five PowerShell examples | Visual vocabulary, starter, full examples, and theme reference. |
| Web examples | `Proyectos-Web-de-Ejemplo/README.md` | Two static examples, three upstream project snapshots, and an isolated component; readiness varies. |
| Verification | `Test-RepoDocs.ps1` and Python test suites | Structural checks and behavior tests; coverage and environment limitations are recorded below. |

## Findings

### 1. Project-specific visual scope is ambiguous — high priority

`Frontend/README.md:9-16` describes its IstarClaw-derived design system as
normative for Istar frontends, while `Proyectos-Web-de-Ejemplo/README.md:29-30`
says examples are not a universal product theme. `AGENTS.md:50` routes every
web build through the design system, described there as normative for Istar UIs.
The design system's motion limits (`Frontend/docs/WEB-DESIGN-SYSTEM.md:142`)
also differ from the adaptable choices in `ENCYCLOPEDIA_WEB.md:465-483`.
These can coexist under different scopes, but the current boundary is unclear.
This matters because the owner wants a default that can adapt to the product.

### 2. Visual tokens and documentation disagree — high priority, decision pending

`Frontend/README.md:28` and `Frontend/docs/WEB-DESIGN-SYSTEM.md:61` specify
lavender accents; `Frontend/web/shared/tokens.css:57` and `:104` use green.
The inventory already notes the discrepancy (`Web/LOCAL-RESOURCES.md:175`).
The local frontend, showcase, and inspected IstarClaw token files currently have
matching hashes. The documented lavender contrast calculations do not establish
the contrast of the green tokens. Decide only after comparing visual examples;
then align the chosen source, its documentation, and relevant checks.

### 3. PowerShell starting point and universal rules conflict — high priority

`AGENTS.md:46` selects `Mini-Tui-Starter.ps1` for new scripts;
`Code Format Standards.md:18,31,78` and `README.md:43` point to `Istar-Pack.ps1`
as the primary template or exact structure. The standards also apply a TUI- and
PowerShell-centered workflow to any code (`Code Format Standards.md:3,31-35`),
which conflicts with the owner's distinction between frontend and TUI work.
Clarify a task-specific starter, a reference hierarchy, and their boundaries.

### 4. Recommended TUI examples contradict the rules — medium priority

`AGENTS.md:59-60` prohibits empty `catch` blocks and requires a BOM for `.ps1`.
The recommended starter contains empty catches, including
`Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1:42-53`, and its header calls
the BOM optional (`:16`). Some catches deliberately tolerate console failures;
their presence alone does not prove a runtime defect. The actual script passes
the BOM check. Review the intended exception handling policy before changes.

### 5. Validation is useful but does not cover the whole system — medium priority

`Test-RepoDocs.ps1` checks required paths, selected frontmatter and links,
PowerShell parsing and BOM, and other structural constraints. Its skill check
is limited to basic fields and count (`:202`); its relative-link check covers
selected web indexes (`:216`). It does not establish visual consistency,
behavior of every example, current third-party APIs, or accessibility compliance.
Consider task-specific checks after the intended contracts are settled.

### 6. Reuse and runtime maturity vary — medium priority

`Web/LOCAL-RESOURCES.md:26-40` records unverified Astro sample photo licenses,
an unverified Bun build, and an isolated component that cannot run alone.
Research notes (`:50-57`) explicitly limit the evidence for interaction,
responsive design, and accessibility. The static showcase is a visual
reference; its illustrative controls do not establish complete working flows.
Keep inspiration, runnable starter, and verified reusable component statuses
distinct when selecting material.

### 7. Historical snapshots require contextual use — medium priority

The IstarClaw stack encyclopedia is marked historical in `AGENTS.md:26`.
Some frontend architecture documents also describe a past product snapshot;
the local skill index notes that 12 web skills do not auto-update
(`Skills/README.md`). Verify changing dependencies and product-specific facts
against the target and primary sources when a concrete implementation needs them.

## Verification performed

| Check | Result | Meaning |
|---|---|---|
| `Test-RepoDocs.ps1` | Summary: 330 passed, 0 failed; process exit was not observed in the earlier session | Structural baseline only, not full runtime validation. |
| Python 3.13: brand, design-system, ui-styling and ui-ux-pro-max test directories | 191 passed; 7,923 subtests passed | Tests for the included scripts and datasets passed in this environment. |
| Python 3.13: TUI test suite | Collection failed in four modules: missing `winpty` | Interactive TUI suite remains unverified; no dependency was installed. |
| Python 3.13: `test_render_units.py` | 1 passed | One independent render-unit test passed. |
| Web asset synchronization | `node scripts/sync-web-assets.mjs --check` passed during delegated review | Internal asset synchronization, not visual or accessibility consistency. |

The default Python 3.14 does not have pytest; Python 3.13 was used for the
tests above. No source examples or product rules were changed during this audit.

## Proposed order of work

1. Define the boundary between shared design principles, the adaptable Istar
   default, and project-specific visual identities.
2. Compare actual green and lavender visual examples and choose the intended
   IstarCloud reference before modifying tokens or claims about contrast.
3. Clarify PowerShell/TUI routing, starter versus reference, and error handling.
4. Label examples by evidence and readiness; verify functional starters in their
   own environments and resolve third-party asset questions before reuse.
5. Add targeted checks only after the desired contracts and scope are decided.

## Open questions

- Which visual examples best represent the desired Istar identity and why?
- Which criteria must remain common across products, and which should be selected
  independently for each brief?
- What minimum behavior and verification should a reference meet to be called
  a reusable starter?
