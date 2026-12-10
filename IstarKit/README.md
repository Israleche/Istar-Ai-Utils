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

To additionally require a real schema/validator check, supply an independently
obtained, versioned and verified schema and compatible validator in a separate
directory, not a live configuration directory:

```powershell
$env:ISTARKIT_TEST_SCHEMA_DIR = 'C:\path\to\isolated-schema-fixture'
node IstarKit/test/generator-regression.synthetic.test.js --require-schema
Remove-Item Env:ISTARKIT_TEST_SCHEMA_DIR
```

The directory must contain `opencode-schema.json`, `model-schema.json`,
`node_modules/ajv/dist/2020.js`, and `node_modules/ajv-formats/`. Missing or
unloadable files fail the check; `--require-schema` also fails if the variable
is unset. Supplying the variable without the flag also enables this check.
These files and their provenance/version are not bundled or authenticated by
the test: a passing result covers the supplied files and synthetic case only,
not a particular OpenCode release, live configuration, or deployment. Do not
use validator stubs to claim official schema compatibility.

Redaction covers recognized fields and URL forms, not arbitrary secrets.
Review inputs and output before sharing or applying them. Synthetic assertions
do not establish complete secret detection or compatibility of other adapters.

## Status

- M0 (canonical manifest): done.
- M1: OpenCode generator validates against supplied installed schema files; official schema compatibility is not established by synthetic tests.
- IstarOC plugin source and tool documentation are in `../Plugins/IstarOC/`.
- Generators are present for OpenCode, Codex, Kilo, Claude Code, Cursor and Aider. Check each adapter's implementation and tests for its current scope and limitations.
