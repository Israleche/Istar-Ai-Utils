# Headless command semantics (gda)

Moved from SKILL.md; loaded on demand. The command surface is in SKILL.md; this
file holds the fine print for the commands whose results need careful reading.

## Project ownership

gda refuses up front, with `target_outside_project`, when the resolved project
plainly does not own a path — outside its tree, or claimed by a nested
`project.godot` — and with no project resolved too (`script run` and
`resource import` refuse the same way). It names the owner it found
(`evidence.owning_project`) but never switches to it, and the message states the
whole re-issue: `--project <owner>` AND the target respelled relative to that
owner — a relative path anchors at the project, so your original spelling would
not be found under the new one.

`--all` needs no such check: every project-wide listing (`script list`,
`scene list`, `script validate --all`, `project` analysis) walks the `res://`
tree with the engine's own skip rule, declining the engine cache, a directory holding a
nested `project.godot`, and one holding a `.gdignore` (hidden and dot-prefixed
directories gda still enumerates, unlike the engine). So `--all` reports only
what the resolved project owns; to work on a nested project's files, run with
`--project <that project>`.

## Scenes

### `scene validate`

The STATIC verdict `scene get` does not give: a scene loads fine with its
script and texture missing, so check that dependencies resolve and attached
scripts compile before trusting it. An invalid scene exits `0` with
`valid: false` plus one problem per problem file.

The verdict is COMPOSED over the sub-scenes it references: normally the ones it
instances, but a reference is followed when its path ends in `.tscn`/`.scn` OR
its `[ext_resource]` line declares `type="PackedScene"` — a union because Godot
loads every `[ext_resource]` whatever it is called, while `ResourceSaver` will
put a PackedScene in a plain `.res` (one saved under a non-scene extension AND
declared as something else stays outside). A parent whose child is broken is
therefore invalid too, and every problem carries `scene`, the file it was found
in, in the same canonical spelling as the result's `path`: read its
`path`/`nodes` against THAT file.

Three kinds of edge are reported instead of followed:

- `cyclic_instance` for a cycle;
- `unreadable_sub_scene` for a scene that loads but carries no `[gd_scene]`
  text to walk (a binary `.scn`, or a PackedScene in a `.res`);
- `instance_depth_exceeded` for a scene no route reaches within 16 levels of
  sub-scenes.

The last two say that subtree is UNCHECKED, not sound (validate it directly, or
re-save it as `.tscn`, for its own verdict). The depth bound is on the shortest
route, so the verdict does not depend on declaration order, and it covers gda's
walk only, not the engine's own load of the chain.

The check is staged: unresolved dependencies suppress the script
compile/binding pass, so repair them and rerun for the rest.

### `scene preflight`

The DYNAMIC one: it boots the scene headless, waits for `_ready`, and reports
`status` (`ready`/`not_ready`/`timeout`) plus the script errors seen during
startup. Read `started`.

A `timeout` verdict also carries `elapsed_seconds` and `timeout_seconds` (the
`--timeout` it reached) — the same evidence pair the `launch_timeout` envelope
gives elsewhere. It names the consumed ceiling, not the cause: a stuck scene
and a healthy one whose `--frames` window outruns the same ceiling read alike,
so pick a larger `--timeout` or fewer `--frames` from what the scene should do,
and rerun. Both keys are on that verdict only and omitted from every other.

Passing `validate` is not "it works": check both.

## Scripts

`script validate` takes SEVERAL paths at once (one engine launch for the whole
batch): one aggregate `valid` plus a per-file entry under `scripts`, or `--all`
for every script in the project.

`script run` executes a project script one-shot. Address it project-relative or
as `res://` (the two portable forms, which `script validate` takes too); `run`
alone refuses absolute paths. It passes the script's
`exit_status`/`stdout`/`stderr` through:

- `stdout` above 64 KiB is truncated to its leading bytes with the COMPLETE
  stream spilled to the file named in `stdout_file` (`stdout_bytes` /
  `stdout_truncated` disclose it; a spill gda cannot write is the typed
  `stdout_spill_failed`, never an unbounded result).
- A non-zero `quit()` is still success: read `exit_status`, or pass `--strict`
  to get a `script_failed` failure (exit `4`) whose `diagnostics` carries the
  script's own stdout and stderr.
- A script that never ran — missing, or a failed parse/compile — always fails.
- `--timeout <s>` sets the ceiling (default 120); a run that reaches it fails
  with `launch_timeout` carrying the captured partial output, the elapsed
  seconds and a termination phase.
- `--completion-marker <line>` names a line your script prints when its work is
  done: a caller-declared liveness contract, not a death detector. gda ends the
  run once it observes a recognized error attributable to the entry script, no
  marker line yet, and then silence on both streams: `script_aborted` (exit
  `4`) with the captured error, in seconds rather than at the ceiling.
  Declaring the marker asserts the script keeps printing until that line, so
  have it print progress during quiet stretches longer than ~3 s, or omit the
  marker.
- A script that writes `user://` belongs under
  `gda --user-data-root DIR script run …` (see Setup): the result then names
  `user_data_root` and `log_file` beside the always-present `engine_data_path`.

## Project writes

A `project` WRITE saves through the engine, which reserializes the whole
`project.godot`: it deletes explicit lines whose value equals the engine
default, adds or rewrites `application/config/features`, and reorders the
sections. gda restores the deleted lines and reports `added_settings`,
`rewritten_settings`, `restored_settings` and `sections_reordered` on every
write result: read them when the file is tracked, and expect the section order
to be the engine's.

## Resources and exports

`resource import` ensures importable assets (PNGs and other files the engine
imports) are in the project cache for clean-worktree loading; a script needs no
import and reports `not_importable`.

`export run` exports a preset by name (`--mode release`/`debug`/`pack`).
`export get` also reports `templates_root`, the export-templates directory it
checked, and `templates_root_host`, set when a `--user-data-root` redirect hid
templates installed on the host.

## Values and number fidelity

Every headless reply carries its floats at full binary64 precision, so a value
read back through `node get`, `scene get-exports`, `project get` /
`project list`, `resource get`, or the echo of a `set` is the exact number the project
holds — `1e-300` reads back as `1e-300`, not `0.0`. The one residual belongs to
the ENGINE's writer: a negative zero reads back as `0.0` (#771).

The `--value` string you send IN is coerced by the engine's own parser, and gda
refuses what that parser would destroy: a literal it reads as `0.0` when you
did not write zero, or as `NaN` at all, fails with `uncoercible_value` (exit
`4`, target untouched) instead of writing a number you never sent. That covers
`2.2250738585072014e-308` and `5e-324`, and also `0.000000000000000001`, whose
18 leading zeros fill the parser's whole mantissa window (`1e-18` is exact).
The rule follows the LITERAL, not the property type, so a number inside a
Dictionary or Array `--value` is refused the same way and names the offending
literal: `--value '{"a": 1e-320}'` fails, `--value '{"a": 1e-18}'` stores
exactly. Only real JSON numbers are read: a numeric-looking STRING value
(`{"a": "1e-320"}`) and a numeric-looking KEY (`{"1e-320": 1.0}`) are stored
unchanged (#805).

So spell a small or many-digit value in SCIENTIFIC notation carrying only the
digits it needs: that also avoids the low-digit loss the parser inflicts on a
full-precision literal between `1e-4` and `1e-2`, which is disclosed rather
than refused (#772). Read the `set` echo when the exact bits matter.
