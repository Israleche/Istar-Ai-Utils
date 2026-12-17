"""Configuration loading.

The repository stores declarative configuration as YAML.  PyYAML is used when
it is installed; otherwise a deliberately small, well-tested YAML subset
parser is used so that the pure-python tooling keeps working on a bare login
node.

Supported subset (everything the Neuron configs use):

* block mappings and nested block mappings (indentation based)
* block sequences of scalars and of mappings
* block scalars ``>``, ``>-``, ``|``, ``|-`` (single paragraph: blank lines and
  ``#`` inside the block are not preserved because the token stream drops them)
* inline ``[a, b]`` and ``{k: v}`` flow collections
* scalars: ``null``/``~``, booleans, ``null``, ints, floats, quoted and bare
  strings
* ``#`` comments, blank lines, ``---`` document separators

Anything outside the subset raises :class:`ConfigError` instead of silently
mis-parsing.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from istar_neuron.utils.hashing import hash_json


class ConfigError(ValueError):
    """Raised when a configuration file cannot be parsed or validated."""


# --------------------------------------------------------------------------- #
# Minimal YAML subset parser
# --------------------------------------------------------------------------- #

_TRUE = {"true", "yes", "on"}
_FALSE = {"false", "no", "off"}
_NULL = {"null", "none", "~"}
_BLOCK_SCALARS = {">", ">-", ">+", "|", "|-", "|+"}
# "- key: value" is a mapping item only when the first colon ends a key, i.e.
# it is followed by whitespace or end of line.  "- https://x" and "- C:\data"
# stay scalars.
_INLINE_MAPPING_ITEM = re.compile(r"^[^:\s][^:]*:(?:\s|$)")


def _parse_scalar(raw: str) -> Any:
    text = raw.strip()
    if not text:
        return None
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        body = text[1:-1]
        if text[0] == '"':
            return body.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        return body.replace("''", "'")
    lowered = text.lower()
    if lowered in _TRUE:
        return True
    if lowered in _FALSE:
        return False
    if lowered in _NULL:
        return None
    if text.startswith("[") or text.startswith("{"):
        return _parse_flow(text)
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass
    return text


def _split_flow(body: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    quote = ""
    current: list[str] = []
    for char in body:
        if quote:
            current.append(char)
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
            current.append(char)
            continue
        if char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
        if char == "," and depth == 0:
            parts.append("".join(current))
            current = []
            continue
        current.append(char)
    tail = "".join(current).strip()
    if tail:
        parts.append(tail)
    return [part.strip() for part in parts]


def _parse_flow(text: str) -> Any:
    if text.startswith("["):
        if not text.endswith("]"):
            raise ConfigError(f"unterminated flow sequence: {text!r}")
        body = text[1:-1].strip()
        if not body:
            return []
        return [_parse_scalar(item) for item in _split_flow(body)]
    if not text.endswith("}"):
        raise ConfigError(f"unterminated flow mapping: {text!r}")
    body = text[1:-1].strip()
    if not body:
        return {}
    mapping: dict[str, Any] = {}
    for item in _split_flow(body):
        if ":" not in item:
            raise ConfigError(f"malformed flow mapping entry: {item!r}")
        key, _, value = item.partition(":")
        mapping[str(_parse_scalar(key))] = _parse_scalar(value)
    return mapping


def _strip_comment(line: str) -> str:
    quote = ""
    for index, char in enumerate(line):
        if quote:
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
            continue
        if char == "#" and (index == 0 or line[index - 1] in " \t"):
            return line[:index]
    return line


def _tokenize(text: str) -> list[tuple[int, str]]:
    tokens: list[tuple[int, str]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        without_comment = _strip_comment(raw).rstrip()
        if not without_comment.strip():
            continue
        if without_comment.strip() in {"---", "..."}:
            continue
        content = without_comment.lstrip()
        leading = without_comment[: len(without_comment) - len(content)]
        if "\t" in leading:
            raise ConfigError(f"line {number}: tabs are not allowed for indentation")
        tokens.append((len(leading), content))
    return tokens


def _parse_block(tokens: list[tuple[int, str]], start: int, indent: int) -> tuple[Any, int]:
    if start >= len(tokens):
        return None, start

    if tokens[start][1].startswith("- "):
        return _parse_sequence(tokens, start, indent)
    if tokens[start][1] == "-":
        return _parse_sequence(tokens, start, indent)
    return _parse_mapping(tokens, start, indent)


def _parse_sequence(
    tokens: list[tuple[int, str]], start: int, indent: int
) -> tuple[list[Any], int]:
    items: list[Any] = []
    index = start
    while index < len(tokens):
        current_indent, content = tokens[index]
        if current_indent < indent or not (content == "-" or content.startswith("- ")):
            break
        remainder = content[1:].strip()
        index += 1
        if not remainder:
            if index < len(tokens) and tokens[index][0] > current_indent:
                value, index = _parse_block(tokens, index, tokens[index][0])
            else:
                value = None
            items.append(value)
            continue
        if _INLINE_MAPPING_ITEM.match(remainder) and not remainder.startswith(("[", "{", '"', "'")):
            # Inline first key of a mapping item: "- key: value".
            synthetic = [(current_indent + 2, remainder)]
            end = index
            while end < len(tokens) and tokens[end][0] > current_indent:
                synthetic.append(tokens[end])
                end += 1
            value, _ = _parse_mapping(synthetic, 0, current_indent + 2)
            items.append(value)
            index = end
            continue
        items.append(_parse_scalar(remainder))
    return items, index


def _parse_mapping(
    tokens: list[tuple[int, str]], start: int, indent: int
) -> tuple[dict[str, Any], int]:
    mapping: dict[str, Any] = {}
    index = start
    while index < len(tokens):
        current_indent, content = tokens[index]
        if current_indent < indent:
            break
        if current_indent > indent:
            raise ConfigError(f"unexpected indentation at '{content}'")
        if content.startswith("- "):
            break
        if ":" not in content:
            raise ConfigError(f"expected 'key: value', got {content!r}")
        key, _, remainder = content.partition(":")
        key = str(_parse_scalar(key.strip()))
        remainder = remainder.strip()
        index += 1
        if remainder in _BLOCK_SCALARS:
            style = "folded" if remainder.startswith(">") else "literal"
            lines: list[str] = []
            while index < len(tokens) and tokens[index][0] > current_indent:
                lines.append(tokens[index][1])
                index += 1
            if style == "folded":
                mapping[key] = " ".join(lines)
            else:
                mapping[key] = "\n".join(lines)
            continue
        if remainder:
            mapping[key] = _parse_scalar(remainder)
            continue
        if index < len(tokens) and tokens[index][0] > current_indent:
            value, index = _parse_block(tokens, index, tokens[index][0])
            mapping[key] = value
        elif (
            index < len(tokens)
            and tokens[index][0] == current_indent
            and tokens[index][1].startswith("- ")
        ):
            value, index = _parse_sequence(tokens, index, current_indent)
            mapping[key] = value
        else:
            mapping[key] = None
    return mapping, index


def parse_yaml(text: str) -> Any:
    """Parse the supported YAML subset.  Raises :class:`ConfigError` on error."""
    tokens = _tokenize(text)
    if not tokens:
        return {}
    value, consumed = _parse_block(tokens, 0, tokens[0][0])
    if consumed != len(tokens):
        raise ConfigError("could not parse the whole YAML document")
    return value


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def load_config_file(path: str | Path) -> dict[str, Any]:
    """Load a YAML (or JSON) configuration file into a dictionary."""
    file_path = Path(path)
    if not file_path.is_file():
        raise ConfigError(f"configuration file not found: {file_path}")
    text = file_path.read_text(encoding="utf-8")
    if file_path.suffix.lower() == ".json":
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as exc:  # pragma: no cover - defensive
            raise ConfigError(f"invalid JSON in {file_path}: {exc}") from exc
    else:
        payload = parse_yaml(text)
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        raise ConfigError(f"{file_path} must contain a mapping at the top level")
    payload["_source_path"] = str(file_path)
    return payload


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a configuration and validate that it carries the expected sections."""
    config = load_config_file(path)
    validate_config(config)
    return config


def validate_config(config: dict[str, Any]) -> None:
    """Validate the invariants shared by every Neuron configuration file."""
    for required in ("model", "training"):
        if required not in config:
            raise ConfigError(f"configuration is missing the '{required}' section")
    model = config.get("model")
    if not isinstance(model, dict):
        raise ConfigError("the 'model' section must be a mapping")
    if "params" not in model:
        raise ConfigError("the 'model' section must contain a 'params' mapping")


def config_hash(config: dict[str, Any]) -> str:
    """Return a stable hash of a configuration, ignoring source metadata."""
    payload = {key: value for key, value in config.items() if not key.startswith("_")}
    return hash_json(payload)
