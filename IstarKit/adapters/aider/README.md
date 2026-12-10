# IstarKit — Aider adapter

## Format emitted
`node generate.js` reads only `IstarKit/MANIFEST.json` and writes
`dist/aider.json`: a generated, reviewable JSON artifact. Aider's native
format is YAML `.aider.conf.yml`, so JSON is used here purely as the safe,
parseable review artifact; it is never applied to `.aider.conf.yml`. Secrets
are `{env:VAR}` / `{file:path}` strings; dead model IDs are omitted.

## Verified
- Official Aider YAML config docs (aider.chat/docs/config/aider_conf.html)
  confirm keys `model`, `weak-model`, `read`, `set-env`, `git` and `architect`,
  and that API keys belong in `.env`, not the config file.
- Local reference `Tools/FreeAI-Reference/config/aider.json` was also checked.
- Contract tests pass (`node --test test/aider.test.js`): JSON parses, no dead
  model IDs, all 33 agent IDs, curated skills, no literal credentials.

- `dist/.aider.conf.yml` is also emitted. It does not set environment variables:
  Aider's `set-env` assigns values and is not a safe way to forward MCP credentials.
  Aider has no MCP client, and models use LiteLLM
  `provider/model` IDs. The native file uses `openrouter/openai/o3-mini`, the
  same provider style as the local Aider installer.

## ⚠️ unverified
- `opencode/...` IDs remain in `dist/aider.json` only as IstarKit metadata; they
  are not written to the native YAML.
- The custom model name must be checked against the models available to your
  OpenRouter account before copying the file to a project root.
