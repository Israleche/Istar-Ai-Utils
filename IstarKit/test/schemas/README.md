# Pinned official schemas (IstarKit synthetic gate)

Vendored copies used by `generator-regression.synthetic.test.js` when
`ISTARKIT_TEST_SCHEMA_DIR` points at this directory. They are public JSON
schemas downloaded from their official sources; do not edit by hand —
re-download and update the hashes below instead.

| File | Source URL | Downloaded | SHA-256 |
|---|---|---|---|
| `opencode-schema.json` | https://opencode.ai/config.json | 2026-12-16 | `1372B0293DAF384D91025E4830B71E5A09BDA75B912F78DA738EB8B71DC17085` |
| `model-schema.json` | https://models.dev/model-schema.json | 2026-12-17 | `3F71C78F8BE03C082F4B96A159B217AD5AC9E31969FCAD102B11707212EBA032` |

Notes:

- Refreshed again 2026-12-17: the model schema changed once more upstream
  (previous pin `E9309DA35CC38517DE9DA02153AA63F2993E41C36020F05560963C4543B31483`,
  2026-12-16). The synthetic gate passes against the new file.
- Refreshed 2026-12-16 (both upstream files had changed; the configured
  trigger «refrescar el pin» fired). Historical hashes, kept as record:
  opencode `F6322EB0AA7D60293A191B9FF174BF6AC727D5DCE6A0EF30E533E81DA5714F91`
  (2026-12-11 download, matching the 2026-12-10 pin); model
  `F532B63383F652A3E6F10AA8925EDB0D72B6320C033C33F26704AA321B2C91E6`
  (2026-12-11) and `C6F3C7DFD206213354A36C16E044D479D51EE0E20788843C08C8CFC03DCD00A0`
  (2026-12-10). The synthetic gate passes against the refreshed files.
- Validator pins (test tooling only): exact versions in
  `../../package.json`/`package-lock.json`, installed with
  `npm ci --prefix IstarKit`.
- Limitation: a pinned public schema is not a guarantee about the schema
  bundled with any locally installed OpenCode version. A passing gate
  covers these vendored files and the synthetic cases only.
- A parallel v2.4.1-era pin set for the locally installed OpenCode lives
  in `../schemas-v2.4.1/` (provenance in its README); it does not replace
  this pin.
