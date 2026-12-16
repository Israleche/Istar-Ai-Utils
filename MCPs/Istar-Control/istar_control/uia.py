"""Window-scoped UI Automation. Requires the optional Windows package comtypes.

COM work runs on a fresh MTA thread; elements never escape that apartment.
UIA providers can block and can expose sensitive text as names. Values and
password controls are not read. Foreground checks cannot eliminate races.
"""

from __future__ import annotations

import ctypes
import inspect
import sys
import threading
from ctypes import wintypes
from dataclasses import dataclass


class UIAError(RuntimeError):
    """UI Automation could not safely complete the requested operation."""


_UIA_STOPPED_MESSAGE = "UI Automation stopped: control was stopped or the grant was revoked"


@dataclass(frozen=True)
class WindowTarget:
    hwnd: int
    pid: int


@dataclass(frozen=True)
class Selector:
    automation_id: str | None = None
    control_type: int | None = None


def _validate(target: WindowTarget, selector: Selector | None, limit: int, depth: int):
    if not isinstance(target, WindowTarget) or any(
        type(n) is not int or n <= 0 for n in (target.hwnd, target.pid)
    ):
        raise ValueError("target requires positive integer hwnd and pid")
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    if type(depth) is not int or not 0 <= depth <= 20:
        raise ValueError("depth must be between 0 and 20")
    if selector is not None:
        if not isinstance(selector, Selector):
            raise ValueError("invalid selector")
        if selector.automation_id is None and selector.control_type is None:
            raise ValueError("selector must specify an automation_id or control_type")
        if selector.automation_id is not None and (
            not isinstance(selector.automation_id, str)
            or not 1 <= len(selector.automation_id) <= 256
        ):
            raise ValueError("automation_id must contain 1 to 256 characters")
        if selector.control_type is not None and (
            type(selector.control_type) is not int or not 50000 <= selector.control_type <= 60000
        ):
            raise ValueError("invalid control_type")


class _WindowsBackend:
    def __init__(self):
        if sys.platform != "win32":
            raise UIAError("Windows is required")
        try:
            import comtypes
            import comtypes.client
        except ImportError:
            raise UIAError("UI Automation requires the optional comtypes package") from None
        self.comtypes = comtypes
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        for name, args, result in (
            ("IsWindow", [wintypes.HWND], wintypes.BOOL),
            ("IsWindowVisible", [wintypes.HWND], wintypes.BOOL),
            ("IsIconic", [wintypes.HWND], wintypes.BOOL),
            ("GetForegroundWindow", [], wintypes.HWND),
            (
                "GetWindowThreadProcessId",
                [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)],
                wintypes.DWORD,
            ),
        ):
            fn = getattr(self.user32, name)
            fn.argtypes, fn.restype = args, result
        module = comtypes.client.GetModule("UIAutomationCore.dll")
        self.module = module
        self.automation = comtypes.client.CreateObject(
            module.CUIAutomation, interface=module.IUIAutomation
        )
        self.walker = self.automation.ControlViewWalker

    def check(self, target: WindowTarget, foreground: bool = False):
        u = self.user32
        pid = wintypes.DWORD()
        if (
            not u.IsWindow(target.hwnd)
            or not u.IsWindowVisible(target.hwnd)
            or u.IsIconic(target.hwnd)
            or not u.GetWindowThreadProcessId(target.hwnd, ctypes.byref(pid))
            or pid.value != target.pid
        ):
            raise UIAError("target window is unavailable or identity changed")
        if foreground and u.GetForegroundWindow() != target.hwnd:
            raise UIAError("target window is not foreground")

    def root(self, target):
        return self.automation.ElementFromHandle(target.hwnd)

    def child(self, element):
        return self.walker.GetFirstChildElement(element)

    def sibling(self, element):
        return self.walker.GetNextSiblingElement(element)

    def describe(self, element):
        if element.CurrentIsPassword:
            return None
        automation_id = element.CurrentAutomationId or ""
        return {
            "name": (element.CurrentName or "")[:256],
            "automation_id": automation_id if len(automation_id) <= 256 else None,
            "control_type": int(element.CurrentControlType),
            "enabled": bool(element.CurrentIsEnabled),
        }

    def invoke(self, element):
        pattern = element.GetCurrentPattern(10000)  # UIA_InvokePatternId
        if not pattern:
            raise UIAError("element does not support Invoke")
        pattern.QueryInterface(self.module.IUIAutomationInvokePattern).Invoke()

    def set_value(self, element, value: str):
        pattern = element.GetCurrentPattern(10002)  # UIA_ValuePatternId
        if not pattern:
            raise UIAError("element does not support Value")
        pattern.QueryInterface(self.module.IUIAutomationValuePattern).SetValue(value)

    def toggle(self, element):
        pattern = element.GetCurrentPattern(10015)  # UIA_TogglePatternId
        if not pattern:
            raise UIAError("element does not support Toggle")
        pattern.QueryInterface(self.module.IUIAutomationTogglePattern).Toggle()


def _walk(backend, root, limit, depth):
    # Stack stores the next unvisited sibling, so traversal is bounded without
    # materializing a provider's potentially enormous child array.
    stack = [(root, 0, False)]
    found = []
    truncated = False
    while stack:
        if len(found) >= limit:
            truncated = True
            break
        element, level, siblings = stack.pop()
        if siblings:
            sibling = backend.sibling(element)
            if sibling:
                stack.append((sibling, level, True))
        info = backend.describe(element)
        # Never traverse a password control's descendants.
        if info is not None and level < depth:
            child = backend.child(element)
            if child:
                stack.append((child, level + 1, True))
        elif info is not None and level == depth and backend.child(element):
            truncated = True
        found.append((element, level, info))
    return found, truncated


def _require_active(is_active, hwnd, deadline_expired=None) -> None:
    """Abort (fail-closed) when the injected stop predicate says inactive.

    The predicate is ``is_active(hwnd) -> bool`` built from the guard: it
    turns False when control is stopped or the grant is revoked/expired.
    A predicate that raises counts as inactive.

    ``deadline_expired`` is the per-call ``threading.Event`` created by
    ``_run`` and set by the calling thread when its ``done.wait(timeout)``
    expires and the worker is abandoned. Once set, the abandoned worker
    must desist even if the predicate is still active: the caller already
    received a timeout error, so acting afterwards could duplicate the
    action (for example a second Toggle). Both conditions must pass: the
    predicate is consulted as before and the deadline in addition, and
    either failure raises the same stopped error.
    """
    if is_active is not None:
        try:
            active = is_active(hwnd)
        except Exception:
            active = False
        if not active:
            raise UIAError(_UIA_STOPPED_MESSAGE)
    if deadline_expired is not None and deadline_expired.is_set():
        raise UIAError(_UIA_STOPPED_MESSAGE)


def _call_operation(operation, backend, deadline_expired):
    """Invoke ``operation`` with the backend and the deadline token.

    Operations defined in this module accept ``(backend, deadline_expired)``
    (the deadline defaults to None so a plain ``operation(backend)`` call
    still works). A legacy one-argument operation is called with just the
    backend.
    """
    try:
        params = list(inspect.signature(operation).parameters.values())
    except (TypeError, ValueError):
        return operation(backend, deadline_expired)
    positional = [
        p
        for p in params
        if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    if len(positional) >= 2 or any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in params):
        return operation(backend, deadline_expired)
    return operation(backend)


def _run(operation, timeout: float = 10.0, *, is_active=None, hwnd=None):
    # A new, non-UI thread provides an MTA and keeps COM pointers on one thread.
    # A timeout abandons a stuck provider rather than hanging the caller; the
    # worker thread may continue in the background after the timeout. An
    # abandoned worker rechecks the stop predicate before starting and (in the
    # operation closures) immediately before Invoke/SetValue/Toggle, so it
    # desists instead of acting after a control_stop. The per-call deadline
    # token below closes the remaining window: when done.wait(timeout)
    # expires the calling thread sets it, and an abandoned worker that wakes
    # with the grant still live consults it at those same points and desists
    # with the stopped error instead of acting after the caller timed out.
    if sys.platform != "win32":
        raise UIAError("Windows is required")
    try:
        # comtypes initializes COM on its first importing thread. Import it
        # before creating our worker, then explicitly initialize the worker.
        import comtypes
        import comtypes.client
    except ImportError:
        raise UIAError("UI Automation requires the optional comtypes package") from None

    # Deadline token for this call only: created here, set by the calling
    # thread if done.wait(timeout) below expires, consulted by the worker
    # (in _require_active) before the operation and before each action.
    deadline_expired = threading.Event()

    def worker():
        initialized = False
        try:
            comtypes.CoInitializeEx(comtypes.COINIT_MULTITHREADED)
            initialized = True
            backend = _WindowsBackend()
            try:
                _require_active(is_active, hwnd, deadline_expired)
                return _call_operation(operation, backend, deadline_expired)
            finally:
                del backend
        except UIAError:
            raise
        except Exception:
            raise UIAError("UI Automation provider failed or is unavailable") from None
        finally:
            if initialized:
                comtypes.CoUninitialize()

    box: dict = {}
    done = threading.Event()

    def run():
        try:
            box["value"] = worker()
        except BaseException as exc:
            box["error"] = exc
        finally:
            done.set()

    # Daemon thread: a stuck UIA provider must never block interpreter exit,
    # and an abandoned call must not poison the next one.
    thread = threading.Thread(target=run, name="istar-uia", daemon=True)
    thread.start()
    if not done.wait(timeout):
        deadline_expired.set()
        raise UIAError("UI Automation operation timed out; the provider may be stuck") from None
    if "error" in box:
        raise box["error"]
    return box["value"]


def _check_timeout(timeout):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ValueError("timeout must be a number of seconds")
    if not 1 <= timeout <= 60:
        raise ValueError("timeout must be between 1 and 60 seconds")


def observe(
    target: WindowTarget,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> dict:
    """Return bounded control metadata, not values; names may be sensitive."""
    _validate(target, None, limit, depth)
    _check_timeout(timeout)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.check(target)
        nodes, truncated = _walk(backend, backend.root(target), limit, depth)
        backend.check(target)
        return {
            "elements": [{"depth": level, **info} for _, level, info in nodes if info is not None],
            "truncated": truncated,
        }

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)


def _single_match(backend, target, selector, limit, depth):
    backend.check(target, foreground=True)
    nodes, truncated = _walk(backend, backend.root(target), limit, depth)
    matches = [
        (element, info)
        for element, _, info in nodes
        if info is not None
        and (selector.automation_id is None or info["automation_id"] == selector.automation_id)
        and (selector.control_type is None or info["control_type"] == selector.control_type)
    ]
    if truncated:
        raise UIAError("search was truncated; uniqueness cannot be established")
    if len(matches) != 1:
        raise UIAError("selector must match exactly one element")
    return matches[0]


def invoke(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Invoke exactly one matching non-password control, never physical input."""
    _validate(target, selector, limit, depth)
    _check_timeout(timeout)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        element, info = _single_match(backend, target, selector, limit, depth)
        if not info["enabled"]:
            raise UIAError("element is disabled")
        backend.check(target, foreground=True)
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.invoke(element)

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)


def set_value(
    target: WindowTarget,
    selector: Selector,
    value: str,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Set the value of exactly one non-password ValuePattern control.

    Accepts a bounded string. Password controls never match; very long
    values are rejected. The value is never logged or read back.
    """
    _validate(target, selector, limit, depth)
    _check_timeout(timeout)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("value must be a non-empty string")
    if len(value) > 4096:
        raise ValueError("value must contain at most 4096 characters")

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        element, info = _single_match(backend, target, selector, limit, depth)
        if not info["enabled"]:
            raise UIAError("element is disabled")
        backend.check(target, foreground=True)
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.set_value(element, value)

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)


def toggle(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Toggle exactly one non-password TogglePattern control."""
    _validate(target, selector, limit, depth)
    _check_timeout(timeout)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        element, info = _single_match(backend, target, selector, limit, depth)
        if not info["enabled"]:
            raise UIAError("element is disabled")
        backend.check(target, foreground=True)
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.toggle(element)

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)
