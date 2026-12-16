# IstarKit

The portable configuration layer of the Istar AI ecosystem. One canonical manifest describes agents, skills, MCP presets, model preferences, instructions, permissions and verification rules; each app adapter renders it into that app's own config format.

The name distinguishes the configuration layer from `IstarOC`, which is only the OpenCode utilities plugin, and from IstarClaw, which is the application product.

## Layout

```text
IstarKit/
├── MANIFEST.json            # canonical data (agents, skills, MCP, models, rules)
├── memory/                  # IstarMemory index and project topic files
│   ├── MEMORY.md
│   └── istarkit.md
├── adapters/
│   ├── opencode/            # OpenCode generator and reviewable fragment
│   └── ...                  # aider, claude-code, codex, cursor, kilo
├── test/                    # synthetic fixtures and separate live contract tests
└── README.md
```

## Invariants

- The manifest records desired portable state; component sources and live host configuration have separate ownership. Generated files are never edited by hand.
- Never store literal secrets in the manifest or generated artifacts; prefer substitution strings such as `{env:VAR}` or `{file:path}`. The OpenCode generator redacts recognized sensitive fields and rejects certain unsafe URLs; it is not a general secret scanner. Review inputs and output using safe checks that do not print values before sharing or applying them.
- The manifest contains MCP runtime definitions and desired enablement. The current OpenCode generator also reads its configured live global source for server definitions; generated output must be reviewed before use.
- The manifest lists curated skills and optional hidden local skills; inspect the current host's discovery and visibility separately.
- Model lists are recorded preferences and historical observations, not proof of current availability.

## Usage

```powershell
# regenerate the OpenCode fragment
node IstarKit/adapters/opencode/generate.js

# run contract tests (reads live configuration and a generated fragment)
node IstarKit/test/manifest.test.js
```

Run from the hub root. The OpenCode generator currently depends on machine-specific paths and the configured global source; inspect them before running. It writes `adapters/opencode/dist/opencode.fragment.json` for review, not the live global configuration. Other adapter directories contain their own generators and, where present, READMEs; their existence does not establish a deployed or working integration.

## Isolated synthetic checks

From the hub root, with Node.js available:

```powershell
Remove-Item Env:ISTARKIT_TEST_SCHEMA_DIR, Env:NODE_PATH, Env:NODE_OPTIONS -ErrorAction SilentlyContinue
node --check IstarKit/test/safety.synthetic.test.js
node --check IstarKit/test/generator-regression.synthetic.test.js
node IstarKit/test/safety.synthetic.test.js
node IstarKit/test/generator-regression.synthetic.test.js
```

These use fictional inputs and a temporary copy of the generator and write only
inside temporary directories, which they remove afterwards. They do not run
`manifest.test.js` as a script or read the real generated fragment. Their stub
validator exercises control flow, **not** compatibility with the official schema.
The generator's `schema OK` output inside these fixtures is not schema evidence.
With those environment variables cleared, the checks do not request network
access or install dependencies.

To additionally require a real schema/validator check, use the pinned schemas
vendored in `test/schemas/` (provenance, source URLs, download date and
SHA-256 pins in `test/schemas/README.md`; a parallel v2.4.1-era pin set
lives in `test/schemas-v2.4.1/`) plus the pinned AJV tooling in this
directory's `package.json`/`package-lock.json` (exact versions there;
`node_modules/` is gitignored and test-only — the generator does not depend
on this `package.json` to run):

```powershell
npm ci --prefix IstarKit   # once, installs the pinned AJV tooling
$env:ISTARKIT_TEST_SCHEMA_DIR = (Join-Path $PWD 'IstarKit/test/schemas')
$env:NODE_PATH = (Join-Path $PWD 'IstarKit/node_modules')
node IstarKit/test/generator-regression.synthetic.test.js --require-schema
Remove-Item Env:ISTARKIT_TEST_SCHEMA_DIR, Env:NODE_PATH
```

A passing run prints `supplied schema and AJV regression checks passed`. With
`--require-schema`, an unset `ISTARKIT_TEST_SCHEMA_DIR`, missing schema files,
or missing/unloadable AJV fail the check. Supplying the variable without the
flag also enables this check. `scripts/verify.ps1 -Only istarkit` sets this up
automatically when the local deps are present (verify installs nothing; CI
runs `npm ci --prefix IstarKit` before the verify step, so the CI gate is the
real pinned check). Without local deps, verify and the test fall back to the
simulated validator with an explicit `official schema and AJV not tested`
message — that fallback is not schema evidence.

An external isolated fixture directory is still supported: a directory
containing `opencode-schema.json`, `model-schema.json`,
`node_modules/ajv/dist/2020.js`, and `node_modules/ajv-formats/` (the test
prefers that layout when present, otherwise `IstarKit/node_modules`).

Limitation: the pinned public schemas are not a guarantee about the schema
bundled with any particular locally installed OpenCode version: a passing
result covers the vendored files, the pinned AJV and the synthetic cases
only, not a live configuration or deployment. Do not use validator stubs to
claim official schema compatibility.

Redaction covers recognized fields and URL forms, not arbitrary secrets.
Review inputs and output before sharing or applying them. Synthetic assertions
do not establish complete secret detection or compatibility of other adapters.

## Status

- M0 (canonical manifest): done.
- M1: OpenCode generator validates against supplied installed schema files; official schema compatibility is not established by synthetic tests.
- IstarOC plugin source and tool documentation are in `../Plugins/IstarOC/`.
- Generators are present for OpenCode, Codex, Kilo, Claude Code, Cursor and Aider. Check each adapter's implementation and tests for its current scope and limitations.
