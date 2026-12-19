# Istar ecosystem compass

This machine has a central hub with the curated tooling for every project.
Hub root: `S:/Proyectos/Istar AI Utils` (if `ISTAR_HUB_DIR` is set, use it).

## What already exists (check before building)

- The session catalog already exposes the curated skills and agents from the
  hub. Prefer loading an existing skill over reinventing its procedure.
- Skills: `<hub>/Skills` - the canonical table is `Skills/README.md`
  (design, code, testing, security, docs, data, ops, research...; the
  canonical count lives in that README).
- Agents: `<hub>/Agents/agents` - the `istar-*` set; `istar` is the primary
  entrypoint and delegates to the rest.
- House format: `<hub>/IstarFormat/AGENTS.md` - read it before writing
  PowerShell, TUIs, banners or Istar web/design code.
- Documentation index: `<hub>/docs/README.md` (roadmap, MCP suite, runtime
  notes, plugin design...).
- Portable configuration: `<hub>/IstarKit/MANIFEST.json`.

## Working rules that apply everywhere

- Read the local project first: its `AGENTS.md`, `README.md`, manifests and
  existing conventions win over generic defaults.
- Web-first for anything that changes (APIs, versions, prices, errors).
- Verify before claiming done (syntax, lint, tests, build); a claim without
  output is not a result.
- Exact scope: do what was asked, report what was found but not done.
- Never print, commit or publish secrets; using credentials operationally is
  fine, exposing them is not.
- Delegating: self-contained briefs, one writer per file, verify the result.
- If the hub or a resource is unavailable, say so and continue with the local
  project's own instructions.
