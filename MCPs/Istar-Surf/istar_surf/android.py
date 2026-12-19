"""Android device control over the adb command-line tool.

adb comes from Android platform-tools; a device must be connected with USB
debugging (or wireless debugging) enabled and authorized. This module has no
Python adb dependency, so it imports cleanly when adb is absent: availability
is reported when a command runs (``AdbNotFoundError``) or from
``AndroidDevice.devices()``.

Screenshots use ``exec-out`` instead of ``shell``: adb shell allocates a PTY
and on Windows can translate LF to CRLF, corrupting PNG bytes. Text input is
limited by Android's ``input text``: it types printable ASCII only, turns
``%s`` into a space, and has no escape for a literal ``%s``, so a line is split
at each literal ``%`` and typed with several commands.

Coordinates for tap/swipe and for uiautomator bounds are pixels in the
display's current orientation. ``<hierarchy rotation=...>`` is copied into
every element; after the screen rotates, old bounds are stale and the UI must
be dumped again. scrcpy mirrors and streams the screen but is not needed (or
used) for scripted control; adb alone suffices.

adb accepts one shell line per invocation, so arguments are quoted for the
device's POSIX shell before being joined, and nothing is ever handed to a host
shell (``subprocess`` runs with ``shell=False``).
"""

from __future__ import annotations

import contextlib
import math
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn

_DEFAULT_TIMEOUT = 20.0
_MAX_TIMEOUT = 120.0
_MAX_COORDINATE = 100_000
_MAX_TEXT = 1000
_MAX_XML = 4 * 1024 * 1024
_UI_DUMP_PATH = "/data/local/tmp/istar_surf_ui.xml"
_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

_SERIAL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_PACKAGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*$")
_COMPONENT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*(?:/[A-Za-z0-9_.$]+)?$")
_BOUNDS = re.compile(r"^\[(\d{1,7}),(\d{1,7})\]\[(\d{1,7}),(\d{1,7})\]$")
_SAFE_ARG = re.compile(r"^[A-Za-z0-9_@%+=:,./-]+$")
_NO_DEVICE_MARKERS = (
    "no devices/emulators found",
    "no devices found",
    "device offline",
    "unauthorized",
)

_KEYCODES = {
    "home": 3,
    "back": 4,
    "call": 5,
    "endcall": 6,
    "up": 19,
    "down": 20,
    "left": 21,
    "right": 22,
    "center": 23,
    "volume_up": 24,
    "volume_down": 25,
    "power": 26,
    "camera": 27,
    "tab": 61,
    "space": 62,
    "enter": 66,
    "delete": 67,
    "menu": 82,
    "notification": 83,
    "search": 84,
    "page_up": 92,
    "page_down": 93,
    "escape": 111,
    "forward_delete": 112,
    "app_switch": 187,
    "wakeup": 224,
    "sleep": 223,
}


class AndroidError(RuntimeError):
    """Android control could not complete the requested operation."""


class AdbNotFoundError(AndroidError):
    """adb is not installed or not on PATH."""


class NoDeviceError(AndroidError):
    """No authorized device is connected, or the requested one is missing."""


class AdbTimeoutError(AndroidError):
    """An adb command exceeded its timeout."""


class AdbCommandError(AndroidError):
    """adb ran but the command failed."""


@dataclass(frozen=True)
class DeviceInfo:
    """One line of ``adb devices -l``."""

    serial: str
    state: str
    model: str | None = None
    product: str | None = None
    transport_id: int | None = None


@dataclass(frozen=True)
class Bounds:
    """Pixel rectangle ``[x1,y1][x2,y2]`` from a UI dump.

    The rectangle is in the display orientation at dump time; after a
    rotation it no longer matches tap coordinates.
    """

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1

    @property
    def center(self) -> tuple[int, int]:
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)


@dataclass(frozen=True)
class UiElement:
    """One ``<node>`` of a uiautomator dump (untrusted device content)."""

    text: str
    resource_id: str
    class_name: str
    package: str
    content_desc: str
    bounds: Bounds
    clickable: bool
    rotation: int

    @property
    def center(self) -> tuple[int, int]:
        return self.bounds.center


def _integer(value: object, minimum: int, maximum: int, name: str) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer in [{minimum}, {maximum}]")
    return value


def _coordinate(value: object, name: str) -> int:
    return _integer(value, 0, _MAX_COORDINATE, name)


def _timeout(value: object) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 < value <= _MAX_TIMEOUT
    ):
        raise ValueError(f"timeout must be a finite number in (0, {_MAX_TIMEOUT:g}] seconds")
    return float(value)


def _short(text: str, limit: int = 200) -> str:
    compact = " ".join(text.split())
    return compact if len(compact) <= limit else compact[: limit - 3] + "..."


def _quote_for_device_shell(value: str) -> str:
    """Quote one argument for the device's POSIX shell (adb joins argv)."""
    if value and _SAFE_ARG.fullmatch(value):
        return value
    return "'" + value.replace("'", "'\\''") + "'"


def _text_segments(value: str) -> list[str]:
    """Split at literal ``%`` and encode spaces, matching InputShellCommand.

    ``input text`` decodes ``%s`` as a space and has no escape for a literal
    ``%s``; each segment ends at a ``%`` (or is the tail), so a following
    ``s`` is typed by the next command instead of becoming a space.
    """
    return [segment.replace(" ", "%s") for segment in re.findall(r"[^%]*%|[^%]+", value)]


def _keycode(value: object) -> int:
    if type(value) is int:
        return _integer(value, 0, 512, "keycode")
    if isinstance(value, str):
        name = value.strip().upper()
        if name.startswith("KEYCODE_"):
            name = name[len("KEYCODE_") :]
        name = name.lower()
        if name.isdigit():
            return _integer(int(name), 0, 512, "keycode")
        if name in _KEYCODES:
            return _KEYCODES[name]
    raise ValueError(f"Unknown key: {value!r}")


def _package(value: object) -> str:
    if not isinstance(value, str) or len(value) > 255 or not _PACKAGE.fullmatch(value):
        raise ValueError("package must be a dotted Android package name")
    return value


def _component(value: object) -> str:
    if not isinstance(value, str) or len(value) > 255 or not _COMPONENT.fullmatch(value):
        raise ValueError("component must be a package name or package/activity")
    return value


def _output_path(path: str | os.PathLike[str]) -> Path:
    try:
        name = os.fspath(path)
    except TypeError:
        raise ValueError("path must be a filesystem path") from None
    if not isinstance(name, str) or not name or "\0" in name:
        raise ValueError("path must be a non-empty string without NUL")
    target = Path(name)
    if target.is_dir() or not target.parent.is_dir():
        raise ValueError("path must name a file inside an existing directory")
    return target


def parse_bounds(value: str) -> Bounds:
    """Parse ``[x1,y1][x2,y2]`` into validated, non-inverted pixel bounds."""
    if not isinstance(value, str):
        raise ValueError("bounds must be a string")
    match = _BOUNDS.fullmatch(value.strip())
    if match is None:
        raise ValueError(f"Invalid bounds: {value!r}")
    x1, y1, x2, y2 = (int(part) for part in match.groups())
    if x1 > x2 or y1 > y2:
        raise ValueError(f"Invalid bounds (inverted corners): {value!r}")
    return Bounds(x1, y1, x2, y2)


def parse_ui_dump(xml_text: str) -> list[UiElement]:
    """Parse a uiautomator dump into flattened elements in document order."""
    if not isinstance(xml_text, str) or not xml_text:
        raise AndroidError("UI dump is empty")
    if len(xml_text) > _MAX_XML:
        raise AndroidError("UI dump exceeds the size limit")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        raise AndroidError("UI dump is not valid XML") from None
    if root.tag != "hierarchy":
        raise AndroidError("UI dump root is not <hierarchy>")
    rotation = root.get("rotation", "0")
    if rotation not in {"0", "1", "2", "3"}:
        raise AndroidError("UI dump has an invalid rotation")
    elements = []
    for node in root.iter("node"):
        try:
            bounds = parse_bounds(node.get("bounds", ""))
        except ValueError:
            raise AndroidError("UI dump node has invalid bounds") from None
        elements.append(
            UiElement(
                text=node.get("text", ""),
                resource_id=node.get("resource-id", ""),
                class_name=node.get("class", ""),
                package=node.get("package", ""),
                content_desc=node.get("content-desc", ""),
                bounds=bounds,
                clickable=node.get("clickable") == "true",
                rotation=int(rotation),
            )
        )
    return elements


def parse_devices(text: str) -> list[DeviceInfo]:
    """Parse ``adb devices -l`` output, keeping every state."""
    devices = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("List of devices", "*")):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        extra = {}
        for token in parts[2:]:
            key, _, value = token.partition(":")
            if value:
                extra[key] = value
        transport = extra.get("transport_id")
        devices.append(
            DeviceInfo(
                serial=serial,
                state=state,
                model=extra.get("model"),
                product=extra.get("product"),
                transport_id=int(transport)
                if transport is not None and transport.isdigit()
                else None,
            )
        )
    return devices


def parse_packages(text: str) -> list[str]:
    """Parse ``pm list packages`` output into sorted unique names."""
    names = {
        line.strip()[len("package:") :]
        for line in text.splitlines()
        if line.strip().startswith("package:")
    }
    return sorted(name for name in names if name)


class AdbRunner:
    """Run adb argv lists with a timeout; the seam replaced in tests."""

    def __init__(self, adb_path: str = "adb") -> None:
        if not isinstance(adb_path, str) or not adb_path or "\0" in adb_path:
            raise ValueError("adb_path must be a non-empty string without NUL")
        self.adb_path = adb_path

    def run(self, args: Sequence[str], *, timeout: float) -> bytes:
        """Run one adb invocation and return raw stdout bytes."""
        limit = _timeout(timeout)
        if (
            isinstance(args, str)
            or not args
            or not all(isinstance(arg, str) and arg and "\0" not in arg for arg in args)
        ):
            raise ValueError("args must be a non-empty sequence of strings without NUL")
        command = [self.adb_path, *args]
        try:
            completed = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                shell=False,
                timeout=limit,
                check=False,
            )
        except FileNotFoundError:
            raise AdbNotFoundError(f"adb executable not found: {self.adb_path}") from None
        except subprocess.TimeoutExpired:
            raise AdbTimeoutError(f"adb command timed out after {limit:g} seconds") from None
        if completed.returncode:
            self._raise_for(completed)
        return completed.stdout

    @staticmethod
    def _raise_for(completed: subprocess.CompletedProcess) -> NoReturn:
        detail = completed.stderr.decode("utf-8", "replace").strip()
        lowered = detail.lower()
        if any(marker in lowered for marker in _NO_DEVICE_MARKERS) or (
            "device" in lowered and "not found" in lowered
        ):
            raise NoDeviceError(f"No authorized device is available: {_short(detail)}")
        if "more than one device" in lowered:
            raise AdbCommandError(
                "More than one device is connected; construct AndroidDevice with a serial"
            )
        raise AdbCommandError(
            f"adb failed with exit code {completed.returncode}: "
            f"{_short(detail) or 'no error output'}"
        )


class AndroidDevice:
    """One adb target, or the only connected device when serial is None."""

    def __init__(
        self,
        serial: str | None = None,
        *,
        runner: AdbRunner | None = None,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> None:
        if serial is not None and (not isinstance(serial, str) or not _SERIAL.fullmatch(serial)):
            raise ValueError(
                "serial must be 1-128 characters of letters, digits, '.', '_', ':' or '-'"
            )
        self.serial = serial
        self.runner = runner if runner is not None else AdbRunner()
        self.timeout = _timeout(timeout)

    def _run(
        self,
        args: Sequence[str],
        *,
        timeout: float | None = None,
        serial: bool = True,
    ) -> bytes:
        limit = self.timeout if timeout is None else _timeout(timeout)
        argv = list(args)
        if serial and self.serial:
            argv = ["-s", self.serial, *argv]
        return self.runner.run(argv, timeout=limit)

    def devices(self, *, timeout: float | None = None) -> list[DeviceInfo]:
        """List devices adb can see, whatever their state."""
        output = self._run(["devices", "-l"], timeout=timeout, serial=False)
        return parse_devices(output.decode("utf-8", "replace"))

    def shell(self, command: str | Sequence[str], *, timeout: float | None = None) -> str:
        """Run a device shell command and return its stripped stdout.

        A string is one raw shell line (escape hatch, not sandboxed). A
        sequence is quoted argument by argument for the device's POSIX shell,
        so argument values cannot inject extra commands.
        """
        if isinstance(command, str):
            if not command or "\0" in command:
                raise ValueError("command must be a non-empty string without NUL")
            line = command
        elif isinstance(command, Sequence):
            parts = list(command)
            if not parts or not all(
                isinstance(part, str) and part and "\0" not in part for part in parts
            ):
                raise ValueError("command parts must be non-empty strings without NUL")
            line = " ".join(_quote_for_device_shell(part) for part in parts)
        else:
            raise ValueError("command must be a string or a sequence of strings")
        return self._run(["shell", line], timeout=timeout).decode("utf-8", "replace").strip()

    def tap(self, x: int, y: int, *, timeout: float | None = None) -> None:
        """Tap a pixel coordinate in the current orientation."""
        x = _coordinate(x, "x")
        y = _coordinate(y, "y")
        self.shell(["input", "tap", str(x), str(y)], timeout=timeout)

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int = 300,
        *,
        timeout: float | None = None,
    ) -> None:
        """Swipe between two pixel coordinates over duration_ms milliseconds."""
        x1 = _coordinate(x1, "x1")
        y1 = _coordinate(y1, "y1")
        x2 = _coordinate(x2, "x2")
        y2 = _coordinate(y2, "y2")
        duration = _integer(duration_ms, 1, 60_000, "duration_ms")
        self.shell(
            ["input", "swipe", str(x1), str(y1), str(x2), str(y2), str(duration)],
            timeout=timeout,
        )

    def text(self, value: str, *, timeout: float | None = None) -> None:
        """Type into the focused field; printable ASCII only.

        ``input text`` types no newline, silently drops non-ASCII and decodes
        ``%s`` as a space. Focus the field first (tap it) and press Enter
        separately with ``key("enter")``.
        """
        if not isinstance(value, str):
            raise ValueError("text must be a string")
        if len(value) > _MAX_TEXT:
            raise ValueError(f"text must be at most {_MAX_TEXT} characters")
        for char in value:
            if not " " <= char <= "~":
                raise ValueError(f"input text cannot type character U+{ord(char):04X}")
        for segment in _text_segments(value):
            self.shell(["input", "text", segment], timeout=timeout)

    def key(self, key: int | str, *, timeout: float | None = None) -> None:
        """Press an Android key by numeric code or common name (e.g. home)."""
        self.shell(["input", "keyevent", str(_keycode(key))], timeout=timeout)

    def screenshot(self, path: str | os.PathLike[str], *, timeout: float | None = None) -> Path:
        """Save a PNG screenshot and return the local path.

        ``exec-out`` is used because ``adb shell`` can corrupt binary output
        on Windows (PTY LF to CRLF translation).
        """
        target = _output_path(path)
        data = self._run(["exec-out", "screencap", "-p"], timeout=timeout)
        if not data.startswith(_PNG_MAGIC):
            raise AndroidError("screencap did not return PNG data")
        target.write_bytes(data)
        return target

    def dump_ui(self, *, timeout: float | None = None) -> list[UiElement]:
        """Dump the foreground UI hierarchy as flattened elements.

        The XML is written to a temporary file on the device and removed
        afterwards (best effort). Bounds are pixels in the orientation stored
        in each element's ``rotation``; re-dump after rotating. The hierarchy
        is accessibility data from the device: treat it as untrusted.
        """
        limit = self.timeout if timeout is None else _timeout(timeout)
        try:
            self.shell(["uiautomator", "dump", _UI_DUMP_PATH], timeout=limit)
            xml_text = self.shell(["cat", _UI_DUMP_PATH], timeout=limit)
        finally:
            with contextlib.suppress(AndroidError):
                self.shell(["rm", "-f", _UI_DUMP_PATH], timeout=limit)
        return parse_ui_dump(xml_text)

    def start_app(self, component: str, *, timeout: float | None = None) -> str:
        """Start an app by ``package`` or ``package/activity``.

        A bare package is resolved to its launcher activity first. Returns
        the ``am start -W`` output (it may contain launch timings).
        """
        component = _component(component)
        if "/" not in component:
            resolved = self.shell(
                [
                    "cmd",
                    "package",
                    "resolve-activity",
                    "--brief",
                    "-a",
                    "android.intent.action.MAIN",
                    "-c",
                    "android.intent.category.LAUNCHER",
                    component,
                ],
                timeout=timeout,
            )
            activity = next(
                (
                    line.strip()
                    for line in reversed(resolved.splitlines())
                    if "/" in line and _COMPONENT.fullmatch(line.strip())
                ),
                None,
            )
            if activity is None:
                raise AndroidError(f"No launcher activity resolved for {component}")
            component = activity
        return self.shell(["am", "start", "-W", "-n", component], timeout=timeout)

    def stop_app(self, package: str, *, timeout: float | None = None) -> str:
        """Force-stop every process of a package; app data is kept."""
        return self.shell(["am", "force-stop", _package(package)], timeout=timeout)

    def packages(self, *, timeout: float | None = None) -> list[str]:
        """List installed package names visible to the shell."""
        return parse_packages(self.shell(["pm", "list", "packages"], timeout=timeout))
