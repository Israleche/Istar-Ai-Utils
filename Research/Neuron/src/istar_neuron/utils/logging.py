"""Structured logging setup.

Plain ``logging`` with a deterministic, greppable format.  No third-party
dependency: the log format is part of the reproducibility contract (the same
run id must be greppable in the SLURM stdout file and in the JSONL run
registry).
"""

from __future__ import annotations

import logging
import os
import sys

_CONSOLE_FORMAT = "%(asctime)s %(levelname)-7s %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S%z"
_CONFIGURED = False


def setup_logging(level: str | int = "INFO", *, force: bool = False) -> None:
    """Configure the root logger once, honouring ``NEURON_LOG_LEVEL``."""
    global _CONFIGURED
    if _CONFIGURED and not force:
        return

    if isinstance(level, str):
        level = getattr(logging, level.upper(), logging.INFO)
    level = int(os.environ.get("NEURON_LOG_LEVEL", level))

    handler = logging.StreamHandler(stream=sys.stderr)
    handler.setFormatter(logging.Formatter(_CONSOLE_FORMAT, datefmt=_DATE_FORMAT))

    root = logging.getLogger()
    for existing in list(root.handlers):
        root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(level)
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced logger, configuring logging on first use."""
    setup_logging()
    return logging.getLogger(name)
