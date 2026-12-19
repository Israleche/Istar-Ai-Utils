---
name: gda
description: Drives the Godot engine from the command line with gda, an agent-first CLI with structured JSON output, for building, editing, or inspecting a Godot project (scenes, nodes, GDScript, resources, shaders, themes, static analysis, headless exports) and for controlling a running game live via the gda daemon (runtime scene tree, input simulation, screenshots, performance, runtime logs/errors). Use when the user mentions gda, Godot automation, or headless Godot, or asks an agent to make or modify a Godot game.
---

`gda` is an agent-first CLI for the Godot engine: every operation is one command
with structured JSON output, so you build and inspect a game without opening the
editor. This file is the workflow; `gda schema` is the man page.

## Command index

| Kind | Commands |
| ---- | -------- |
| Meta (no group) | `info`, `version`, `help`, `schema`, `skill` |
| Headless | `scene`, `node`, `script`, `project`, `resource`, `export`, `shader`, `theme` |
| Live | `daemon`, `game`, `diag`, `logger`, `perf`, `input`, `screen` |

## Headless vs live

| Mode | What runs | Requires | Use for |
| ---- | --------- | -------- | ------- |
| Headless | a one-shot `godot --headless` per call | Godot 4.4+, all platforms | authoring and inspecting the project: scenes, nodes, scripts, resources, shaders, themes, project settings and analysis, exports |
| Live | your running game, driven through `gda-daemon` | Godot 4.6+, macOS/Linux; a `--windowed` session for captures | runtime scene tree, input injection, viewport captures, performance counters, runtime logs and errors |

Live operations are documented in `references/live-operations.md`.

## Grammar

```
gda <group> <command> [options] --json
```

Exactly one JSON result is printed to **stdout**; all engine noise (warnings,
progress, the engine banner) goes to **stderr** — read stdout, ignore stderr
unless debugging. Always pass `--json`: it selects the channel for BOTH outcomes.

## Setup

- **Engine** — set `GDA_GODOT` to your Godot binary (or pass `--godot PATH`).
- **Project** — resolved by `--project DIR` → `$GDA_PROJECT` → the current
  directory; it must contain `project.godot`. Resolving a project runs its
  autoloads at engine startup.
- **Projectless** — file-path-only operations run with no project and resolve
  filesystem paths but not `res://`. Meta commands never *inherit* a project
  (`$GDA_PROJECT`/cwd is ignored, so an invalid one cannot break them);
  `gda info` still accepts an explicit `--project`, the other meta commands
  take none.
- **Provenance** — `gda --version --json` reports which gda is running: version,
  executable and interpreter paths, `package_path`, `install_kind` (`wheel`,
  `editable`, or `unknown` when the install metadata cannot be read), and for an
  editable install the `source` checkout with Git `revision` and `dirty`. No
  Godot is spawned, so it works where an engine spawn fails. Run it first in a
  long session and keep it: an editable install can change revision under you
  mid-run, and this is what ties results to the code that produced them. Bare
  `gda --version` stays one human-readable line.
- **User data** — each headless run's engine log goes to a private temporary
  file, so a read-only Godot application-data directory is not fatal and
  concurrent runs never contend. Run ANY script that writes `user://` under a
  root of your own: the GLOBAL `--user-data-root DIR` (it comes before the
  group) or `$GDA_USER_DATA_ROOT`. An unwritable target is refused as
  `user_data_unwritable` before the engine starts. A successful `script run`
  then reports `engine_data_path` (always) plus `user_data_root` and `log_file`
  (the one case the log survives the run). Godot also reads **export templates**
  from that directory: under a redirect, a `release`/`debug` export reports none
  installed unless you put templates there — the `export_templates_missing`
  failure names both directories and carries them as
  `evidence.templates_root_checked` / `evidence.templates_root_host`, which is
  how you tell "hidden by the redirect" (drop it, or use `--mode pack`, which
  needs no templates) from "not installed anywhere" (install them). Engine
  sessions are unaffected: the daemon owns their log.

## Structured output & errors

A success is the operation's result object. A failure is

```json
{"error": {"category": "...", "code": "...", "message": "..."}}
```

Branch on the stable `category`/`code` and the **exit code**, never on prose:

| Exit | Meaning |
| ---- | ------- |
| `0` | success (but see "exit 0 is not always a pass" below) |
| `2` | gda could not resolve what you asked for: `unknown_command`, `unknown_option` |
| `127` | environment unusable: `binary_not_found`, `user_data_unwritable`, `live_unsupported_platform`, `live_windowed_unavailable`, `live_windowed_permission_denied`, `harness_install_permission_denied` |
| `124` | engine timed out: `launch_timeout` |
| `3` | engine version too old |
| `4` | operation-reported failure |
| `5` | could not parse the engine's output |
| `6` | live operation failed (e.g. `daemon_not_running`) |

**Reading a `124`.** It describes how the run ENDED, not the host: read the
captured partial output in `diagnostics` for how far it got, then raise the
ceiling with `--timeout` where the command exposes one. Any engine error inside
that capture is advisory; the verdict is the timeout.

**Evidence.** A failure that computed evidence carries it as DATA under the
envelope's optional `evidence` key (omitted, never null, when none was
computed): `elapsed_seconds` and `termination_phase` (`launched` = the engine
wrote nothing at all, suspect the binary or host; `output_seen` = alive but
unfinished, raise the ceiling; `aborted_on_error`), `timeout_seconds` on the
timeout verdict only, `exit_status` (the CHILD's, not gda's) on the
`script run --strict` failure `script_failed`, and `script_errors` on the `script run` failures
that parse stderr. Each `script_errors` entry is `{kind, message, path, line}`
(path/line null where the engine named neither). The list has three states:
absent = this failure does not parse stderr (read `diagnostics`); `[]` =
parsed and recognized nothing; non-empty = what it recognized.

**Exit 0 is not always a pass.** `script validate` carries its verdict inside a
success envelope: read the aggregate `valid` (false as soon as one script
fails), then each entry under `scripts` (`path`, `valid`, `error_string`,
`diagnostics`). It also names `project_root`: a verdict full of missing-`res://`
errors (plus the type errors derived from them) usually means the wrong
project, not a broken script; `null` means no project was resolved at all.
Validate the whole set you changed in ONE call
(`gda script validate a.gd b.gd c.gd --json` uses a single engine launch;
`--all` covers the project).

**Re-issuing.** `unknown_command`/`unknown_option` (exit `2`) may carry a
`hint` naming the invocation to run instead. When a target is refused as
`target_outside_project`, gda names the owner it found
(`evidence.owning_project`) but never switches to it: re-issue with
`--project <owner>` AND the target respelled relative to it (a relative path
anchors at the project, so the original spelling would not be found under the
new one).
Project-wide listings (`script list`, `scene list`, `script validate --all`,
`project` analysis) walk `res://` with the engine's skip rule, so `--all`
reports only what the resolved project owns.

## Discovery

- `gda --help` (every group), `gda <group> --help` (a group's commands),
  `gda help <group> <command>` (the command form; with `--json` it returns
  `{command, text}`).
- `gda <group> <command> --schema` — one command's input/output/error JSON
  Schema (no Godot spawned), plus `argv`: how each parameter is written on a
  command line (`kind` positional or option, its `position` or `--option`
  spelling, `required`, a valueless `flag`, `multiple` (repeat per value), or a
  `json_value` (one token carrying the value's JSON)). Build the command line
  from `argv`; `input_property` links each binding to the input property it
  fills.
- `gda schema` — the whole surface as one JSON manifest, `argv` included.
- `gda version --json` (which gda) and `gda info` (the engine's version).

`--json` placement: it may be written before the group, before the command or
after it, and all spellings are equivalent (several at once too); the flag is
also accepted by `gda schema --json`, where it is idempotent because the
manifest is already JSON. Two limits:
the `--help` FLAG always renders TEXT (use `gda help <command> --json` for a
structured payload), and a bare `gda --json` with no command is the usage error
`Missing command.` (exit `2`).

## Headless commands

| Group | Commands |
| ----- | -------- |
| `scene` | `create`, `get`, `list`, `get-exports`, `delete`, `validate`, `preflight` |
| `node` | `add`, `get`, `list`, `set`, `remove`, `duplicate`, `move`, `connect-signal`, `disconnect-signal` |
| `script` | `create`, `get`, `list`, `set`, `delete`, `attach`, `validate`, `run` |
| `project` | `info`, `get`, `set`, `list`, `add-autoload`, `remove-autoload`, `add-input-action`, `remove-input-action`, `find-references`, `dependencies`, `find-unused-resources`, `statistics` |
| `resource` | `create`, `get`, `set`, `delete`, `uid`, `import` |
| `export` | `list`, `get`, `run` |
| `shader` | `create`, `get`, `set` (`.gdshader` files) |
| `theme` | `create` (a loadable `.tres` Theme) |

What the checks mean:

- `scene validate` is the STATIC verdict `scene get` does not give (a scene
  loads fine with its script and texture missing): it checks that dependencies
  resolve and attached scripts compile, composed over referenced sub-scenes,
  and reports one problem per problem file with the `scene` each was found in.
  `scene preflight` is the DYNAMIC one: it boots the scene headless, waits for
  `_ready`, and reports `status` (`ready`/`not_ready`/`timeout`) plus startup
  script errors. Passing one is not "it works": check both.
- `script run` executes a project script one-shot (project-relative or
  `res://`; absolute paths are refused) and passes `exit_status`/`stdout`/
  `stderr` through. A non-zero `quit()` is still success: read `exit_status`, or
  pass `--strict` to get a `script_failed` failure. `--timeout` (default 120 s)
  and `--completion-marker <line>` bound the run.
- A `project` WRITE saves through the engine, which reserializes
  `project.godot`; gda reports `added_settings`, `rewritten_settings`,
  `restored_settings` and `sections_reordered` on every write result.
- `resource import` puts importable assets in the project cache; a script needs
  no import (`not_importable`).
- `export run --mode release|debug|pack` maps to Godot's `--export-release` /
  `--export-debug` / `--export-pack`; `pack` needs no export templates.

Deep per-command semantics (scene composition edges, script streams,
project-write details, number fidelity): `references/headless-commands.md`.

## Worked example

Headless: build a scene and export.

```bash
export GDA_GODOT="/path/to/Godot"   # pwsh: $env:GDA_GODOT = "<path-to-Godot.exe>"
gda scene create game/main.tscn --root-type Node2D --project game --json
gda node add game/main.tscn --type Sprite2D --name Hero --project game --json
gda node set game/main.tscn --node Hero --property position --value "100,50" --project game --json
gda export run --preset "Linux/X11" --output "$PWD/game/build/game.zip" --project game --json  # preset from 'gda export list'
```

Live: observe the running game, then tear down.

```bash
gda daemon start --project game --json   # the session launches on the first op that needs one
gda game tree --project game --json      # the runtime scene tree, after _ready
gda daemon stop --project game --json
```

## Scene authoring

Wiring a functional scene means binding scripts, authoring Resources, and
setting typed properties.

**Control layout.** `node set --property position --value "x,y"` is supported on
free-positioned Controls: gda writes the underlying `offset_left`, `offset_top`,
`offset_right` and `offset_bottom` while preserving the current size. Direct
children of a `Container` are layout-managed: use those offset properties
explicitly instead. Live `game set --property position` mirrors this policy,
while `game rect` remains a read-only rendered-geometry query.

`scene create` with a `Control-derived` `--root-type` writes a root with zero
anchors and zero offsets, so it does not fill the viewport: a class with no
intrinsic minimum size (plain `Control`, `Panel`, an empty container) renders
as a zero-size rect at the origin, one with a minimum (`Button`, `Label`)
renders at that minimum. Container minimum sizes can
mask a zero-size root until `game rect` reports the true size. Fix it by setting
the root's `anchor_right` and `anchor_bottom` to `1` with `node set` (offsets
stay `0`); confirm with `game rect`.

**Attach a script with `script attach`, never `node set --property script`.** It
is the one authoritative way to bind a `.gd` script to a node: it verifies the
script compiles, checks its base type against the node, and reports any script
it displaced. `node set` on `script` is refused with an actionable
`use_script_attach` error. Create any asset a script `preload("res://...")`
references before attaching it; a missing target fails as `missing_dependency`
and names the missing path.

```bash
gda script attach game/main.tscn --node Player --script res://player.gd --project game --json
```

**Author and populate a Resource** with `resource create` / `resource set` (a
built-in type, or a project-local `class_name` resolved without opening the
editor):

```bash
gda resource create res://shapes/box.tres --type RectangleShape2D --project game --json
gda resource set    res://shapes/box.tres --property size --value "32,64" --project game --json
```

**Assign a Resource to an Object-typed property** (e.g. a `CollisionShape2D`'s
`shape`) by passing the `.tres` path as `--value` (pass `--project` so `res://`
resolves). It is loaded, type-checked
against the property's expected class, and stored as an external `ext_resource`,
not inlined:

```bash
gda node set game/main.tscn --node Col --property shape --value res://shapes/box.tres --project game --json
```

Its failures are distinct structured codes, never `uncoercible_value`: a
non-`res://` value → `expected_resource_path`; a path that is not a Resource →
`not_a_resource`; a type mismatch → `resource_type_mismatch`; a
`class_name`-typed target (not yet supported) → `unsupported_property_type`.

### `--value` string forms

`--value` is a **string** coerced to the property's declared Godot type. The
forms are shared by `node set`, `resource set`, `project set` and live
`game set`; the `res://` Resource assignment is headless-only (`node set` /
`resource set`).

| Type | Accepted form |
| ---- | ------------- |
| `bool` | `true` / `false` (case-insensitive) |
| `int` / `float` | a numeric literal (`7`, `-3`, `1.5`) |
| `String` / `StringName` | the string, verbatim |
| `Vector2` / `Vector2i` | comma-separated components: `"48,72"` → `Vector2(48, 72)`; a JSON array (`"[48,72]"`) or a constructor literal (`"Vector2(48,72)"`) is rejected |
| `Color` | `#rrggbb` / `#rrggbbaa`, or 3–4 comma-separated floats in 0..1 (`0.2,0.6,1,1`) |
| `Dictionary` | a JSON object string: `'{"wine":2}'` |
| `Array` | a JSON array string: `'["wine","key"]'` |
| Object-typed (Resource) | a `res://….tres` path (headless only) |

Whitespace is trimmed for the numeric forms (bool, int/float, Vector components,
Color) but **not** for `String`/`StringName` (verbatim) or the `res://` path
(matched literally, so a leading space fails as `expected_resource_path`). In
Dictionary/Array JSON, integer literals stay int and float literals stay float;
typed containers assign entries through their declared container type. A number
the engine's parser would destroy is refused (`uncoercible_value`) rather than
written wrong, and the rule follows the literal, not the property type. Numbers
read back at full binary64 precision (the one residual: a negative zero the
engine wrote reads back as `0.0`).

For live `game get` / `game set`, an attached script's variable is addressable
after storage properties (an unfiltered `game get` lists only storage
properties).
Inspect `game set --json` results' `verified` field: `true` means the read-back
equals the coerced request; `false` means the set completed but read back
differently — a diagnostic for getter-only/no-op variables or
edge-triggered/self-consuming controls. Use a domain-specific follow-up
`game get` when the side effect matters.

## Tips

- Node paths are relative to the scene root; `.` is the root itself.
- For large or scripted input, pass one JSON object with `--params-json '{...}'`
  (or `--params-json -` to read it from stdin) instead of individual flags.
- Live ops with no daemon report `daemon_not_running` (exit `6`) and name the
  remedy.
- Write GDScript to the project's style guide: tabs, snake_case files,
  functions and variables, PascalCase `class_name` and node names,
  CONSTANT_CASE constants, past-tense signal names, lines ≤100 characters.

## Provenance

gda's surface changes with its version: when this file and the tool disagree,
`gda schema` wins. Godot-side facts here (headless and export flags, `.tscn`
structure, GDScript style) were checked against docs.godotengine.org in
December 2026; the Godot version floors (4.4+ headless, 4.6+ live) come from
gda's own reporting.
