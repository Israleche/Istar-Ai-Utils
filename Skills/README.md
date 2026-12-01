# Portable skills

These skills are assembled here from the VS Code and agent distributions so the hub has one installable skill source. The root `opencode.json` registers this directory with `"skills": ["./Skills"]`, so each subdirectory becomes a skill with its folder name as ID.

| Skill ID | Source | Purpose |
|---|---|---|
| `git-commit-helper` | VS Code setup | Conventional Commit messages with type, scope, subject, body and footer |
| `istar-code-format` | `IstarFormat/AGENTS.md` (canonical, merged 2026-11-30) | House format for PowerShell TUIs, banners and ECO themes; resolves `IstarFormat/` inside the hub |
| `istar-code-format-portable` | `Agents/skills/istar-code-format` | Project-local formatting template; renamed to avoid colliding with the house-style skill |
| `memory-maintenance` | VS Code setup | Decide what knowledge is durable, compress or archive the rest |
| `powershell-best-practices` | VS Code setup | CmdletBinding, approved verbs, error handling, object output |
| `skill-creation` | VS Code setup | Create a skill only when a pattern repeats at least three times |
| `token-optimizer` | VS Code setup | Model-agnostic context budgeting and output compression |

A few of these IDs also exist in the global `C:\Users\isral\.config\opencode\skills\` directory. Project-local skills win while working in this repository; they are not copies of the global versions and may differ in scope.

The original flat Markdown files are still present in `Editors/Istar-VSCode-Setup/skills/` and `Agents/skills/`, so nothing was lost in the conversion.
