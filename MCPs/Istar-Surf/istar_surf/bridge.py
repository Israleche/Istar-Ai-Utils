"""Local, network-free activity status for companion OpenCode surfaces.

The server publishes a small JSON status file so an OpenCode plugin can show
what is being controlled without opening a port. The file contains no typed
text, no screenshots and no credentials. It is a status hint, not an
authorization channel: any local process can write it.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from .identity import SERVER_NAME, status_read_paths
from .identity import status_path as _status_path


class BridgeError(RuntimeError):
    """The status file could not be published or read."""


MAX_STATUS_BYTES = 64 * 1024
MAX_TITLE = 200
MAX_DETAIL = 120
ACTIONS = {
    "focus",
    "screenshot",
    "capture",
    "key",
    "keys",
    "type",
    "click",
    "move",
    "scroll",
    "drag",
    "uia",
    "browser",
}
# Only allowlisted operation names may be published, so arbitrary user text
# (for example typed content) can never reach the status file.
OPERATIONS = {
    "open",
    "navigate",
    "back",
    "snapshot",
    "aria",
    "click",
    "fill",
    "press",
    "scroll",
    "shot",
}


def status_path() -> Path:
    """Return the status file path, honouring an explicit override."""
    return _status_path()


# C0/C1 controls (including ESC) and bidirectional controls: a crafted
# status file must not be able to steer a terminal or disguise its text.
# Shared with server.py, which sanitizes window titles from other apps.
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\u200e\u200f\u2028\u2029]")
# Per-field caps for text read back from the status file, coherent with what
# publish() writes (allowlisted action/operation names stay well under 32).
_TEXT_LIMITS = {
    "server": 64,
    "action": 32,
    "state": 32,
    "title": MAX_TITLE,
    "operation": 32,
}


def _text(value: str | None, limit: int) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("text fields must be strings")
    cleaned = " ".join(CONTROL_RE.sub("", value).split())
    return cleaned[:limit] or None


def publish(
    *,
    action: str,
    state: str,
    hwnd: int | None = None,
    title: str | None = None,
    operation: str | None = None,
) -> dict:
    """Write the current activity status atomically and return it."""
    if action not in ACTIONS:
        raise ValueError("unsupported action")
    if state not in {"active", "completed", "failed", "idle"}:
        raise ValueError("unsupported state")
    if operation is not None and operation not in OPERATIONS:
        raise ValueError("unsupported operation")
    if hwnd is not None and (type(hwnd) is not int or hwnd <= 0):
        raise ValueError("hwnd must be a positive integer")
    payload = {
        "server": SERVER_NAME,
        "action": action,
        "state": state,
        "hwnd": hwnd,
        "title": _text(title, MAX_TITLE),
        "operation": operation,
        "pid": os.getpid(),
        "updated_at": time.time(),
    }
    path = status_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(json.dumps(payload), encoding="utf-8")
        os.replace(temporary, path)
    except OSError as error:
        raise BridgeError("Unable to publish the control status") from error
    return payload


def read_status() -> dict:
    """Read the last published status, or an idle status when none exists.

    The current path wins; the legacy status file is still read when the
    current one does not exist, so an upgrade loses no status.
    """
    path = None
    for candidate in status_read_paths():
        try:
            size = candidate.stat().st_size
        except FileNotFoundError:
            continue
        except OSError as error:
            raise BridgeError("Unable to read the control status") from error
        path = candidate
        break
    if path is None:
        return {
            "server": SERVER_NAME,
            "state": "idle",
            "action": None,
            "hwnd": None,
            "title": None,
            "operation": None,
            "updated_at": None,
            "pid": None,
        }
    if size > MAX_STATUS_BYTES:
        raise BridgeError("Control status file is unexpectedly large")
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise BridgeError("Unable to read the control status") from error
    try:
        data = json.loads(raw)
    except ValueError:
        raise BridgeError("Control status file is not valid JSON") from None
    if not isinstance(data, dict):
        raise BridgeError("Control status file is not a JSON object")
    for field, value in list(data.items()):
        if isinstance(value, str):
            # Known fields get their publish-coherent cap; any other string
            # field is bounded by MAX_DETAIL so a crafted file cannot smuggle
            # oversized or control-laden text to control_status consumers.
            data[field] = _text(value, _TEXT_LIMITS.get(field, MAX_DETAIL))
    return data


def clear() -> None:
    """Remove every status file (current and legacy); failures are not fatal."""
    for path in status_read_paths():
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
