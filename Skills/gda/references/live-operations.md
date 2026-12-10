# Live operations (gda daemon)

Moved from SKILL.md; same content, loaded on demand.

## Live operations (via the daemon; Godot 4.6+, macOS/Linux)

Prerequisites: the project defines `application/run/main_scene`, or you pass `--scene`.
For settings it can determine from the project files, `daemon start` refuses an empty main
scene with `live_main_scene_undefined`, or a `uid://` main scene without its UID cache with
`live_main_scene_unresolved` — run `gda resource import <any existing res:// asset>` once,
or open the project in the editor. Main-scene feature overrides, default/custom settings
overlays (`override.cfg`, or a nonempty `application/config/project_settings_override` path,
including feature overrides of that path), and escaped application keys defer to the engine; feature overrides
or unrecognized boolean values for `application/config/use_hidden_project_data_directory` defer only
the UID-cache check. Deferred cases can still show a native alert on macOS even headless
until the readiness deadline tears down the session. An explicit valid `--scene res://<scene>.tscn`
avoids main-scene resolution. Run `gda daemon start` first (optionally `--scene <res://...>` to boot a
specific scene instead of the project's main scene); the engine session launches lazily on
the first operation that requires one. To establish the session deterministically, run
`gda daemon wait-ready` (`--timeout` budgets daemon waits and new-work decisions;
a synchronous launch call can delay expiry observation; idempotent while the session is
alive) — success means live reads serve. This matters for the read-only diagnostics: `diag errors` /
`logger tail` never launch a session themselves, so right after `daemon start` they report
`engine_session_not_running` by design — expected, not a defect; run `wait-ready` first.
A `live_timeout` discards the session (its late reply can no longer be attributed), so the
next operation starts a fresh game and the runtime state you had set is gone. Most often
it means the game stopped returning to its main loop — look for a blocking loop or wait in
game code. But the 30s bound is a wall clock while a multi-frame window (`--frames`,
`--await-frames`) waits that many ENGINE frames, so on a slow-ticking game a window op
outruns it with the loop running normally: ask for fewer frames when `gda logger tail`
shows the log kept advancing. A paused `SceneTree` is NOT a cause; see "paused vs
suspended" below.
`screen capture` needs a windowed session
(`gda daemon start --windowed`).

A windowed session needs the host's real desktop session — an on-console GUI login on
macOS, `$DISPLAY` / `$WAYLAND_DISPLAY` on Linux. Over SSH, on a headless CI box, or from
a sandbox that blocks the window server, `daemon start --windowed` refuses before
spawning Godot. Branch on the code, not the sentence:

- `live_windowed_unavailable` — nothing refused the probe and no session is reachable, so
  this host cannot show a window. Skip the rendered check; headless live ops (`game`,
  `perf`, `input`, `diag`, `logger`) still work.
- `live_windowed_permission_denied` — this process is not allowed to even look up the
  window server (e.g. a sandbox). It does NOT mean the host has one: macOS refuses the
  lookup before resolving it, so a broadly-confined process is refused either way. Re-run
  outside the restriction to find out; do not record the machine as display-less on this
  code alone.

A refusal from `gda daemon start --windowed` carries `error.probe` `{name, platform}`
naming the OS call that decided — including when the refusal is relayed from an
already-running daemon's lazy Engine-session launch; only the outer
`{stdout, stderr, exit_code}` transport shape is probe-less.

| Group | Commands |
| ----- | -------- |
| `daemon` | `start`, `wait-ready`, `stop`, `status`, `install`, `uninstall` (lifecycle; `start` installs the in-game harness itself, so `install` is only for doing that step deliberately — e.g. to review or commit the `project.godot` change — and `uninstall` reverses it; `wait-ready` establishes the lazily-launched engine session, with `--timeout` shared by its waits and new-work decisions, so a first `diag errors` serves instead of reporting `engine_session_not_running`; `status` reports the last successfully established engine session's `session_id` — the identity a `screen capture` receipt correlates with, minted anew per established session and retained across a failed replacement launch) |
| `game` | `tree`, `find`, `get`, `rect`, `set`, `call` (the running game's runtime scene graph; `tree --root <runtime path> --max-depth N` bounds the read, and `find` locates nodes by SELECTOR rather than by path — see "Find a node before you address it" below; `get --texture-digest` opts a read into content digests for path-less `Texture2D` values. `call --method NAME [--args JSON]` invokes a method named by the `GDA_CALLABLE` declaration resolved from the node's attached script along its base chain — use it for a debug/state contract exposed as a method rather than a property. gda calls nothing undeclared, so an undeclared-but-present method is `live_method_not_allowlisted` and its message names the declared set; a missing one is `live_unknown_method`, and arguments the declared parameters cannot take (wrong count, a type the engine would not convert, a typed `Array[int]` parameter) are `live_invalid_call_args`, refused before the call. The live parser materializes every JSON number as float. `NaN`/`Infinity` are refused; RFC JSON excludes them, although some in-memory schema validators accept them as numbers. Finite floats do not inherit the integer bound, but a float whose wire literal Godot's parser reads as `0.0` is refused too — `DBL_MIN`, any subnormal, and many-digit values such as `1.2345678901234567e-300`, none of which any decimal spelling can deliver; a float it does read arrives changed in its low-order bits — 1 ULP at ordinary magnitudes, and tens of doubles for a full-precision literal between `1e-4` and `1e-2`, where the parser truncates past 18 mantissa digits (#752). JSON integer values beyond ±(2^53−1) are refused CLI-side because the wire can change them. Standard JSON Schema cannot distinguish an exponent-form float from the equal integer, so the params model enforces the integer-token limit at execution. LIMIT: gda CANNOT verify a declared method has no side effects — the constant records the project's own read-only assertion, and what gda guarantees is only that no undeclared method is called. GDScript forbids redeclaring a base class's constant, so an opted-in inheritance chain has at most one declaration owner; a base owner covers its subclasses and need not define every method it names) |
| `diag` | `errors` (structured runtime errors with callstacks; survive a crash) |
| `logger` | `tail` (the running game's structured log stream; `--raw` for verbatim lines, `--level <min>` to filter by severity, `--limit N`) |
| `perf` | `monitors`, `monitor` (counters: a one-frame snapshot, or with `--frames` a bounded window with statistics and optional `--budget` verdicts / a per-node timeline) |
| `input` | `key`, `mouse-click`, `mouse-move`, `action`, `tap`, `sequence` |
| `screen` | `capture`, `frames` (viewport PNGs; needs `--windowed`. `frames --summary` returns the compact aggregate — directory, filename pattern, frame size, total bytes — instead of the per-frame list, so a large capture's envelope stays small; every frame is still written. `capture --await-node/--await-property/--await-value [--await-frames] [--await-events]` is the predicate-gated form: it fires on the first frame boundary where the property equals the value, optionally injecting input inside the same window — use it for short transients instead of a separate input + capture. The observed property and the pixels belong to the same COMPLETED frame; a value overwritten before its frame completes is never observable, an injected event's effect is observable from the next boundary, and a declared event that fails makes the capture that typed failure. Every `capture` result carries a `receipt` binding the image to its capture event — `session_id` correlating with `daemon status`, the LAUNCHED scene's path and header uid (uid null for gda-authored scenes), the engine frame, the gated capture's observed echo, and the written file's SHA-256 — so a plain capture needs no local hashing, and a gated capture's complete evidence is the receipt plus the sibling `predicate` report) |

Every live reply carries its floats at full binary64 precision, so a value read back through `game get`, `game call`, `perf`, or a monitored timeline equals the value the running game holds; the one residual belongs to the ENGINE's writer — a negative zero it wrote reads back as `0.0` (#752). A number gda produces CLI-side meets no Godot writer and so does not carry that residual: `perf monitors --frames` reports its `mean` and every budget-verdict number (the bounds copied from your own budget file) exactly, negative zero included. Each live result field says which of the two it is.

In the other direction the wire is narrower, and EVERY live command RELAYED to the game applies the same rule — not just `game call`; the three the daemon answers itself (`diag errors`, `logger tail`, `daemon wait-ready`) send no number to the engine and are outside it. A number gda cannot send unchanged is refused before the request leaves: a float whose wire literal Godot's parser reads as `0.0` (`DBL_MIN`, any subnormal, many-digit values such as `1.2345678901234567e-300`) and a JSON integer beyond ±(2^53−1). It is a usage error on the argv path and `invalid_params` on `--params-json`, decided without a running daemon, and it reaches nested values — a sequence event's `x`, a `game call` argument inside a dictionary. A float the parser DOES read still arrives changed in its low-order bits: 1 ULP at ordinary magnitudes, tens of doubles for a full-precision literal between `1e-4` and `1e-2`. That residual is disclosed, not refused (#752). `game set --value` is OUTSIDE that rule — the value travels as a STRING, so the wire never sees a number — and has a refusal of its own, decided in the session by the harness: the string is coerced with the engine's own parser and a literal it reads as `0.0` when you did not write zero, or as `NaN` at all, fails with `live_uncoercible_value` (exit 6, the running game untouched), the same rule headless `--value` follows (#772) — containers included, so a destroyed number inside a Dictionary or Array value is refused here too (#805).

`gda input` injects through two routes, and every result names the one it used
(`injection_route`). By default `input action`, `input tap --action` and a sequence
`action` event drive `Input.action_press`/`action_release`: the `action_state` route, a
change to the POLLED action state that reaches no `_input`, `_gui_input` or
`_unhandled_input` handler. `input key`, the mouse commands and the `key` /
`mouse_*` sequence kinds push an InputEvent through the root viewport: the
`viewport_event` route. Rule of thumb — drive event-driven UI (a Control, a
modal, a scrollable) with a key or mouse event, and use an action where the game
polls `Input.is_action_*`. A successful action injection is not evidence that the
event path works.

`--as-event` is the explicit opt-in to the OTHER door for an action: gda pushes an
`InputEventAction` through the root viewport, so handlers matching the action
receive it and the polled state stays untouched. It rides `input action`,
`input tap --action`, and a sequence `action` event (`"as_event": true`), and the
opted-in result reports `viewport_event`. The default is unchanged. The matrix, for
one action and the key it is mapped to:

| injection | `Input.is_action_pressed` | `_input` / `_unhandled_input` | `_gui_input` |
| --- | --- | --- | --- |
| `input action` (state route) | yes | no | no |
| `input action --as-event` | no | yes | yes (focused Control) |
| `input key` of the mapped key | no | yes | yes (focused Control) |

Reach for it when a Control, a modal or another event-driven handler must react to
an ACTION rather than to the key it is bound to — otherwise a key or mouse event is
the plainer tool.

The matrix describes eligible delivery under Godot's normal propagation and
consumption rules, not proof that every handler ran or a UI action succeeded.
Use the current harness bundled with gda. After updating gda, stop/start an existing
daemon session before using live commands; syncing the installed file does not
reload code in the running game. Mixed-version sessions are not supported.

For a UI activation, use the gesture commands, not a lone event. Godot activates a
`Button` on the RELEASE, so a bare press never emits `pressed`; and a focused UI
does not advance when the press and the release land on the same process frame.
`gda input mouse-click` injects the whole gesture — the initial move, the press,
and the release, one per process frame — and `gda input tap --key K` /
`gda input tap --action NAME` presses at frame 0, holds `--hold-frames` (default 2)
process frames, releases, then runs `--settle-frames` (default 2) more frames so
the game observes the release before the op returns. Both report the injected
`phases` and the focused Control before/after as activation evidence. Reach for
`gda input key <KEY> --released` or a `mouse_button` sequence phase only when a
single edge is the point (a hold, a drag).

`gda input sequence` events are a discriminated union on `type`: each kind accepts
only its own fields, and `gda input sequence --schema` publishes them per kind. The
press/release spelling differs by kind — `pressed` belongs to `mouse_button` alone,
an `action` releases with `release`, a `key` with `released` — so read the kind's
variant rather than assuming a shared shape.

For `gda input sequence`, event `frame` offsets are the original
harness/process-frame clock from the harness `_process` loop; they are not Godot's
fixed physics frames. When input timing must map to physics simulation, use
`physics_frame` offsets instead. To hold an action for N physics frames, press at
`{"type":"action","action":"move_right","physics_frame":0}` and release at
`{"type":"action","action":"move_right","release":true,"physics_frame":N}` in the
same sequence. At Godot's default 60 Hz physics clock, N=30 is 0.5 seconds of
physics simulation. Do not mix `frame` and `physics_frame` in one sequence.
For a drag, use a sequence-only mouse-button phase event followed by motion and
release events in the same request, for example
`{"type":"mouse_button","x":10,"y":10,"pressed":true}`, then
`{"type":"mouse_move","x":40,"y":20,"frame":1}`, then
`{"type":"mouse_button","x":40,"y":20,"release":true,"frame":2}`. Motion events
between the press and release carry the held mouse button mask for `_input(event)`
drag handlers.

For `gda input mouse-click`, `gda input mouse-move`, and mouse events inside
`gda input sequence`, the reliable injected coordinate is the mouse event's
`position` (`InputEventMouseButton.position` / `InputEventMouseMotion.position`).
Godot may leave `Viewport.get_mouse_position()` and
`Node2D.get_global_mouse_position()` stale in daemon sessions, so game code that
needs the injected coordinate should read it from the input event.

Live operations keep serving even while `SceneTree.paused` is true, but injected
input still only reaches nodes whose process mode is `PROCESS_MODE_ALWAYS` or
`PROCESS_MODE_WHEN_PAUSED` — a paused game's ordinary handlers will not see it, so
drive resume through a pause-menu-style always-processing handler.

**paused vs suspended.** That escape exists for `paused` only. No process mode ticks
while the tree is SUSPENDED — the engine gates `Node::can_process()` on
`!tree->is_suspended()` before it ever consults the process mode — so a suspended tree
would stop the gda harness too, with no way back in (input injection is served by the
loop that is not ticking) and nothing gda could detect or recover. You cannot cause this
from game code: on Godot 4.6.3 `SceneTree`'s `set_suspend`/`is_suspended` are bound to
neither GDScript nor ClassDB (`get_tree().suspended = true` is an invalid assignment),
and the engine's only callers are the remote debugger's suspend/next-frame messages —
the editor Game view's buttons, which do not reach a daemon-launched session. So for a
freeze-frame in an agent session, use `paused`, which live operations survive; a
`live_timeout` never means the game is paused — see the causes it does name, above.

### Find a node before you address it

Every live op that ADDRESSES a node takes an exact runtime path, and `game tree` /
`game find` are how you learn one. Resolve the path first — with a bounded `game tree`
read (1) or a `game find` selector search (2) — then address it (3). Never dump the
whole tree:

1. **Bound the read.** `gda game tree --max-depth 2 --json` shows the top levels of the
   running CURRENT SCENE; then `gda game tree --root /root/Main/HUD --max-depth 2 --json`
   walks into the branch you want. An autoload is not under the current scene but beside
   it, so to discover one read `gda game tree --root /root --max-depth 1 --json`. An
   unbounded `game tree` on a production UI is a very large result — it can exceed your
   own context budget and be truncated by your client, and a truncated dump cannot prove
   a node is absent.
2. **Or search by selector.** `gda game find --type Button --group hud --json` returns a
   flat list of matches instead of a tree — each one an object carrying `path`, `name`,
   `type` and `script_path`. Selectors are ANDed and at least one is required: `--type`
   is the ENGINE class and subclass-inclusive (`Button` also matches a `CheckBox`), and
   it never sees a project `class_name` — `--script res://ui/card_view.gd` is what
   reaches that, matching the node's attached script or any script in its base chain.
   `--group` and `--name` are the plain identity checks, and `--unique-name` matches a
   `%`-addressable node whose OWNER is the search root or lies inside the searched
   subtree, so the same `%Name` owned from ABOVE that root does not match. `--root` and
   `--max-depth` bound the search exactly as they bound the read above, from the same
   default root — so reaching an autoload takes `--root /root` here too, and a broad
   selector needs the bounds as much as the tree read does: `--type Node` matches every
   node in the subtree, which on a production UI is the same very large result. Zero
   matches is a success with an empty list, not an error. Several matches are data too:
   every candidate comes back and you choose, because the ops that need one node still
   take an exact path.
3. **Address exactly.** With the path in hand, use `game get` / `game rect` /
   `game set` / `game call` on that path. Do not re-read the tree per node.

A bounded read says what it left out, so you never mistake it for a complete one:
`omitted_nodes` counts every unserialized node at any depth below the selected root,
`truncated` is that count above zero, and a node whose children were not walked carries
`children_omitted` (its direct children only; the key is absent when nothing was
omitted). The counters cover the selected subtree alone — a complete current-scene read
says nothing about its siblings. To see what a node hid, re-read with `--root <that
node's path>`. There is no continuation token — a live
tree changes between calls, so the follow-up is a narrower `--root`, not a resumed page.

`game find` carries the same two counters (a flat match list has no `children_omitted`),
where they count the nodes the search never REACHED: while `omitted_nodes` is above
zero, an empty match list does not prove the node is absent — widen `--max-depth` or
move `--root` before concluding it is gone.

### Structured logging from game code

To emit a record `gda logger tail` reads back as a rich, field-carrying `LogRecord`,
call the harness autoload from your GDScript — but **gate it on the daemon-launched
predicate, not on harness presence**. The harness is present only where it was
installed, and a supported `gda export run` artifact omits it entirely (ADR-0028), so
resolve it by node path and null-check it — never the `GdaHarness` global, which fails
to *parse* when the autoload is absent (a stripped export build, a project before
`gda daemon start`, or after `gda daemon uninstall`), taking the whole script down with
it. Even where it is present, it only captures logs when `gda-daemon` launched the
session. Resolve the node, then gate on `is_daemon_launched()` (a pure read), falling
back to `print()` when it is absent or dormant so no record is lost:

```gdscript
var harness := get_node_or_null("/root/GdaHarness")
if harness != null and harness.is_daemon_launched():
    harness.gda_log("info", "player spawned", {"hp": 100})
else:
    print("player spawned")  # absent or dormant: gda_log() would be a silent no-op
```
