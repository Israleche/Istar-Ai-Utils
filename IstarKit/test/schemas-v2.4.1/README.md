# Pinned OpenCode v2.4.1-era schema (installed-version gate)

Parallel pin set for the locally installed OpenCode v2.4.1, used by the
second `--require-schema` regression run in `scripts/verify.ps1`
(`-Only istarkit`, "v2.4.1 schema gate"). The harness
(`generator-regression.synthetic.test.js`) expects exactly the two file
names below in `ISTARKIT_TEST_SCHEMA_DIR`. Do not edit by hand —
re-download and update the hashes below instead.

| File | Source URL | Captured / downloaded | SHA-256 |
|---|---|---|---|
| `opencode-schema.json` | https://web.archive.org/web/20261123182346id_/https://opencode.ai/config.json | 2026-11-23T18:23:46Z | `9CC64B30AFA4CB3B1B01FD595749C1A984CFAE214FD3585E9CD4D09CC7A2463E` |
| `model-schema.json` | https://models.dev/model-schema.json (same pin as `../schemas/model-schema.json`) | 2026-12-11 | `F532B63383F652A3E6F10AA8925EDB0D72B6320C033C33F26704AA321B2C91E6` |

Provenance and limits:

- `opencode-schema.json` is the full published
  `https://opencode.ai/config.json` (74782 bytes, `$id`
  `https://opencode.ai/config.json`, 50 top-level properties; no version
  field). Its Wayback capture (2026-11-23T18:23:46Z) falls after the
  v2.4.1 release (2026-11-23T15:57:40Z) and before v2.4.2
  (2026-11-26T00:59:05Z), i.e. while v2.4.1 was the latest public release.
  Attribution is therefore by capture window, not by a version field in
  the file: the site schema deploys independently of release tags, so
  this cannot prove byte-identity with the schema bundled inside the
  v2.4.1 binaries (release assets carry no schema file either).
- The upstream repo at tag `v2.4.1` commits no merged published schema:
  the generator (`packages/schema/script/config-schema.ts`) merges the
  frozen V1 half `packages/schema/script/config-v1.json` (raw URL
  `https://raw.githubusercontent.com/anomalyco/opencode/v2.4.1/packages/schema/script/config-v1.json`,
  SHA-256 `98DB67DC07B8216E2502CA4C19365BAE5F8F550CAE5D0B0204AE47F41E712B89`)
  with a V2 document generated from `Config.Info` and writes it to an
  argv path. The tag-committed `config-v1.json` alone was probed and
  rejected: it fails the regression gate (first AJV error: root
  `additionalProperties`, additional property `agents`) because it
  covers only the frozen V1 shape.
- `model-schema.json` is byte-identical to the current pin in
  `../schemas/`; it is included only because the harness requires the
  pair. models.dev publishes it independently of OpenCode versions, so
  no v2.4.1 attribution is claimed for it.
