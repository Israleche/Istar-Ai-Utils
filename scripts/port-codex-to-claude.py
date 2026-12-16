#!/usr/bin/env python3
"""Port the Istar agent/command definitions into Claude Code's global config.

manual-only: su consumidor es la máquina del operador (fuera del repo); verify/CI no lo ejecutan.

Sources
  ~/.codex/agents/*.toml            (name, description, developer_instructions)
  <opencode>/config/agents/*.md     (frontmatter permissions, markdown body)
  <opencode>/config/command/*.md    (description, agent, markdown body)

Target
  ~/.claude/agents/<name>.md        (YAML: name, description, tools, model)
  ~/.claude/commands/<name>.md      (YAML: description, markdown body)

Rules
  - A role whose opencode permissions deny edit and shell becomes read-only
    (Read, Grep, Glob, WebSearch, WebFetch). Deny edit only: adds Bash.
  - IstarFast runs on haiku, the heavy planners on opus, everything else
    inherits the caller's model.
  - Existing files are overwritten: ~/.claude is generated, the sources of
    truth stay in ~/.codex and the opencode config.

Usage
  python scripts/port-codex-to-claude.py [--dry-run]

  The opencode config dir defaults to ~/.config/opencode under the user's
  home; set OPENCODE_CONFIG to point it at an alternate opencode config dir
  (the directory that contains agents/ and command/).
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    sys.exit("Python 3.11+ required (tomllib)")

HOME = pathlib.Path(os.environ["USERPROFILE"])
CODEX_AGENTS = HOME / ".codex" / "agents"
OPENCODE = pathlib.Path(
    os.environ.get("OPENCODE_CONFIG") or pathlib.Path.home() / ".config" / "opencode"
)
OC_AGENTS = OPENCODE / "agents"
OC_COMMANDS = OPENCODE / "command"
CLAUDE = HOME / ".claude"

READ_ONLY = "Read, Grep, Glob, WebSearch, WebFetch"
READ_SHELL = "Read, Grep, Glob, Bash, WebSearch, WebFetch"
MODEL = {
    "IstarFast": "haiku",
    "IstarHeavy": "opus",
    "IstarThink": "opus",
    "Istar": "opus",
    "IstarSub": "opus",
}


def decode(path: pathlib.Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def oc_permissions() -> dict[str, tuple[bool, bool]]:
    info: dict[str, tuple[bool, bool]] = {}
    for f in OC_AGENTS.glob("*.md"):
        front = re.match(r"^---\r?\n(.*?)\r?\n---", decode(f), re.S)
        fm = front.group(1) if front else ""
        edit = bool(re.search(r"action:\s*edit[^\n]*effect:\s*deny", fm))
        shell = bool(re.search(r"action:\s*shell[^\n]*effect:\s*deny", fm))
        info[f.stem] = (edit, shell)
    return info


def yaml_desc(text: str) -> str:
    return " ".join(str(text).split()).replace(":", " -")


# The name lands in YAML frontmatter and in the output file name, so it must
# be a plain slug: no separators, whitespace, newlines or traversal.
NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def is_valid_name(name: object) -> bool:
    return isinstance(name, str) and NAME_RE.fullmatch(name) is not None


def port_agents(dry: bool) -> tuple[list[str], list[str]]:
    perms = oc_permissions()
    out = CLAUDE / "agents"
    out.mkdir(parents=True, exist_ok=True)
    written = []
    skipped = []
    for f in sorted(CODEX_AGENTS.glob("*.toml")):
        with open(f, "rb") as fh:
            data = tomllib.load(fh)
        name = data.get("name") or f.stem
        if not is_valid_name(name):
            print(
                f"warning: skipping agent with invalid name {name!r} ({f})",
                file=sys.stderr,
            )
            skipped.append(str(name))
            continue
        deny_edit, deny_shell = perms.get(name, (False, False))
        tools = (
            READ_ONLY
            if (deny_edit and deny_shell)
            else (READ_SHELL if deny_edit else None)
        )
        lines = [
            "---",
            f"name: {name}",
            f"description: {yaml_desc(data.get('description', ''))}",
        ]
        if tools:
            lines.append(f"tools: {tools}")
        lines.append(f"model: {MODEL.get(name, 'inherit')}")
        lines += ["---", "", str(data.get("developer_instructions", "")).strip(), ""]
        if not dry:
            (out / f"{name}.md").write_text("\n".join(lines), encoding="utf-8")
        written.append(name)
    return written, skipped


def port_commands(dry: bool) -> list[str]:
    out = CLAUDE / "commands"
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for f in sorted(OC_COMMANDS.glob("*.md")):
        text = decode(f)
        m = re.match(r"(?s)^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text)
        fm, body = (m.group(1), m.group(2)) if m else ("", text)
        desc = ""
        for line in fm.splitlines():
            if line.strip().startswith("description:"):
                desc = line.split(":", 1)[1].strip().strip('"').strip("'")
        header = (
            ["---"] + ([f"description: {yaml_desc(desc)}"] if desc else []) + ["---"]
        )
        content = "\n".join(header) + "\n\n" + body.strip() + "\n"
        if not dry:
            (out / f.name).write_text(content, encoding="utf-8")
        written.append(f.stem)
    return written


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if not CODEX_AGENTS.is_dir():
        sys.exit(f"missing source: {CODEX_AGENTS}")
    agents, skipped_agents = port_agents(args.dry_run)
    commands = port_commands(args.dry_run) if OC_COMMANDS.is_dir() else []
    verb = "would write" if args.dry_run else "wrote"
    print(f"{verb} {len(agents)} agents -> {CLAUDE / 'agents'}")
    if skipped_agents:
        print(
            f"skipped {len(skipped_agents)} agent(s) with invalid names",
            file=sys.stderr,
        )
    print(f"{verb} {len(commands)} commands -> {CLAUDE / 'commands'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
