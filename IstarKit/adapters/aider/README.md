# IstarKit — Aider adapter

## Format emitted

`node generate.js` reads only `IstarKit/MANIFEST.json` and writes two review artifacts:

- `dist/aider.json` — generated JSON for safe review. Aider's native format is YAML
  (`.aider.conf.yml`), so this artifact is never applied to Aider directly. Secrets
  are `{env:VAR}` / `{file:path}` strings; dead model IDs are omitted.
- `dist/.aider.conf.yml` — native-shaped YAML with documented Aider keys only:
  `read` (the manifest instruction files), `git`, `architect`, and `model` /
  `weak-model` when chosen explicitly.

## Model ids are not committed

Aider uses LiteLLM `provider/model` ids, which are not IstarKit's OpenCode ids.
The adapter ships no model id: pass `--model <id>` (optionally `--weak-model`)
or set `AIDER_MODEL` / `AIDER_WEAK_MODEL` when generating the native file. Without
a choice, the YAML carries commented guidance only.

## Verified

- Official Aider YAML config docs (aider.chat/docs/config/aider_conf.html)
  confirm `model`, `weak-model`, `read`, `set-env`, `git` and `architect`, the
  config search order (home, git root, cwd; last wins), and that API keys belong
  in `.env`, not the YAML file.
- Official conventions docs (aider.chat/docs/usage/conventions.html): Aider does
  not load `CONVENTIONS.md` by itself. `CONVENTIONS.md` is a conventional name,
  not a fixed filename; it is loaded read-only through `/read`, `--read` or
  `read:` in `.aider.conf.yml`. The adapter therefore lists the manifest
  instruction files under `read:` instead of emitting a duplicate file.
- Aider 0.86.2 (February 2026) has no MCP client in any release; MCP server names
  stay as `set-env` placeholders in the JSON review artifact only.
- Contract tests pass (`node --test test/aider.test.js`): JSON parses, no baked
  model id, explicit `--model` rendering, all manifest agent IDs, curated
  skills, native `read:` list, no live-config overwrite, atomic writes, no
  literal credentials.

## ⚠️ unverified

- The chosen LiteLLM model id must be checked against the models available to
  your provider account before copying the file to a project root.
- `set-env` in YAML is documented for API settings, not as a general MCP
  credential channel; the JSON artifact keeps it as metadata only.
