"""Server identity, environment resolution and local paths.

The ``ISTAR_SURF_*`` environment variables are authoritative. The former
``ISTAR_CONTROL_*`` names remain as fallbacks so existing installations,
scripts and companion surfaces keep working; they are confined to this module.
"""

from __future__ import annotations

import os
from pathlib import Path

SERVER_NAME = "IstarSurf"
SERVER_ID = "istar-surf"

_NEW_PREFIX = "ISTAR_SURF_"
_LEGACY_PREFIX = "ISTAR_CONTROL_"
_STATUS_FILE = "status.json"


def env(name: str) -> str | None:
    """Resolve ``ISTAR_SURF_<name>``, falling back to ``ISTAR_CONTROL_<name>``."""
    return os.environ.get(_NEW_PREFIX + name) or os.environ.get(_LEGACY_PREFIX + name) or None


def _data_root() -> Path:
    base = os.environ.get("XDG_DATA_HOME")
    return Path(base).expanduser() if base else Path.home() / ".local" / "share"


def status_path() -> Path:
    """Status file path: explicit override, else ``opencode/istar-surf``."""
    override = env("STATUS_PATH")
    if override:
        return Path(override).expanduser()
    return _data_root() / "opencode" / SERVER_ID / _STATUS_FILE


def legacy_status_path() -> Path:
    """Former status location, still read so an old file is not lost."""
    override = os.environ.get(_LEGACY_PREFIX + "STATUS_PATH")
    if override:
        return Path(override).expanduser()
    return _data_root() / "opencode" / "istar-control" / _STATUS_FILE


def status_read_paths() -> list[Path]:
    """Paths to try when reading the status, newest first, without duplicates."""
    primary = status_path()
    legacy = legacy_status_path()
    return [primary] if legacy == primary else [primary, legacy]


def data_dir() -> Path:
    """Data directory for audit logs: override, else ``LOCALAPPDATA``/XDG."""
    override = env("DATA_DIR")
    if override:
        return Path(override).expanduser()
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "opencode" / SERVER_ID
    return _data_root() / "opencode" / SERVER_ID


def auto_approve() -> bool:
    """True when the consent dialog is bypassed (tests and unattended machines)."""
    return env("AUTO_APPROVE") == "1"
