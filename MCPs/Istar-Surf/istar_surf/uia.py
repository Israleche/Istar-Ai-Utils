"""Window-scoped UI Automation. Requires the optional Windows package comtypes.

COM rules (Microsoft UI Automation guidance): every thread that touches UIA
must initialize COM itself, element and pattern pointers never cross
apartments, and a worker thread without a message loop should join an MTA
(COINIT_MULTITHREADED), as this module does. Each operation runs on a fresh
MTA worker thread and its COM objects are released before the apartment is
torn down; nothing escapes to the calling thread.

Properties are read live (Current*) rather than through a cache request: the
walk is bounded and single-pass, and a cache would have to be built and
validated for every element anyway. UIA providers can block and can expose
sensitive text as names. Values and password controls are not read.
Foreground checks cannot eliminate races.
"""

from __future__ import annotations

import ctypes
import inspect
import re
import sys
import threading
import time
from ctypes import wintypes
from dataclasses import dataclass


class UIAError(RuntimeError):
    """UI Automation could not safely complete the requested operation."""


_UIA_STOPPED_MESSAGE = "UI Automation stopped: control was stopped or the grant was revoked"

# Clock seams for wait_for; tests replace them, production uses the stdlib.
_now = time.monotonic
_pause = time.sleep
_POLL_SECONDS = 0.2


@dataclass(frozen=True)
class WindowTarget:
    hwnd: int
    pid: int


@dataclass(frozen=True)
class Selector:
    """Criteria for exactly one element; fields combine with AND.

    At least one field is required. Prefer the most stable identity
    available: ``automation_id`` first, then ``name`` plus ``control_type``,
    and the positional ``path`` only as a last resort because it shifts when
    siblings are added, removed or reordered. ``path`` is the child-index
    path from the window root, e.g. ``0/2/1`` (root is ``0``).
    """

    automation_id: str | None = None
    control_type: int | None = None
    name: str | None = None
    path: str | None = None


_PATH = re.compile(r"^0(?:/\d{1,4}){0,20}$")


def _validate_target(target: WindowTarget) -> None:
    if not isinstance(target, WindowTarget) or any(
        type(n) is not int or n <= 0 for n in (target.hwnd, target.pid)
    ):
        raise ValueError("target requires positive integer hwnd and pid")


def _validate_limit_depth(limit: int, depth: int) -> None:
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    if type(depth) is not int or not 0 <= depth <= 20:
        raise ValueError("depth must be between 0 and 20")


def _validate_control_type(control_type: int) -> None:
    if type(control_type) is not int or not 50000 <= control_type <= 60000:
        raise ValueError("invalid control_type")


def _validate_selector(selector: Selector) -> None:
    if not isinstance(selector, Selector):
        raise ValueError("invalid selector")
    if (
        selector.automation_id is None
        and selector.control_type is None
        and selector.name is None
        and selector.path is None
    ):
        raise ValueError(
            "selector must specify at least one of automation_id, control_type, name or path"
        )
    if selector.automation_id is not None and (
        not isinstance(selector.automation_id, str) or not 1 <= len(selector.automation_id) <= 256
    ):
        raise ValueError("automation_id must contain 1 to 256 characters")
    if selector.control_type is not None:
        _validate_control_type(selector.control_type)
    if selector.name is not None and (
        not isinstance(selector.name, str) or not 1 <= len(selector.name) <= 256
    ):
        raise ValueError("name must contain 1 to 256 characters")
    if selector.path is not None and (
        not isinstance(selector.path, str) or not _PATH.match(selector.path)
    ):
        raise ValueError("path must be a '0/1/2' child-index path with at most 21 segments")


def _validate(target: WindowTarget, selector: Selector | None, limit: int, depth: int) -> None:
    _validate_target(target)
    _validate_limit_depth(limit, depth)
    if selector is not None:
        _validate_selector(selector)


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

    def _pattern(self, element, pattern_id: int, interface: str):
        """Return the pattern interface, or None when the element lacks it.

        This mirrors ``TryGetCurrentPattern``: ``GetCurrentPattern`` raises
        for an unsupported pattern, so any failure is treated as "not
        available" and the caller fails closed with a clear error. Querying
        the pattern first is cheaper than checking Is*PatternAvailable
        properties (each check is another cross-process call).
        """
        try:
            raw = element.GetCurrentPattern(pattern_id)
        except Exception:
            return None
        if not raw:
            return None
        try:
            return raw.QueryInterface(getattr(self.module, interface))
        except Exception:
            return None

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

    def select(self, element):
        pattern = self._pattern(element, 10010, "IUIAutomationSelectionItemPattern")
        if pattern is None:
            raise UIAError("element does not support SelectionItem")
        pattern.Select()

    def expand(self, element):
        pattern = self._pattern(element, 10005, "IUIAutomationExpandCollapsePattern")
        if pattern is None:
            raise UIAError("element does not support ExpandCollapse")
        pattern.Expand()

    def collapse(self, element):
        pattern = self._pattern(element, 10005, "IUIAutomationExpandCollapsePattern")
        if pattern is None:
            raise UIAError("element does not support ExpandCollapse")
        pattern.Collapse()

    def scroll(self, element, horizontal: int, vertical: int):
        pattern = self._pattern(element, 10004, "IUIAutomationScrollPattern")
        if pattern is None:
            raise UIAError("element does not support Scroll")
        pattern.Scroll(horizontal, vertical)

    def scroll_into_view(self, element):
        pattern = self._pattern(element, 10017, "IUIAutomationScrollItemPattern")
        if pattern is None:
            raise UIAError("element does not support ScrollItem")
        pattern.ScrollIntoView()

    def check_toggle(self, element):
        """Ensure a TogglePattern control is on; never turns it off."""
        pattern = self._pattern(element, 10015, "IUIAutomationTogglePattern")
        if pattern is None:
            raise UIAError("element does not support Toggle")
        state = int(pattern.CurrentToggleState)
        if state == 1:  # ToggleState_On
            return
        if state != 0:  # ToggleState_Indeterminate
            raise UIAError("element toggle state is indeterminate")
        pattern.Toggle()


def _address(info: dict) -> str:
    """Stable label with the documented priority: id, name+type, then path."""
    if info["automation_id"]:
        return f"id:{info['automation_id']}"
    if info["name"]:
        return f"name:{info['name']}|type:{info['control_type']}"
    return f"path:{info['path']}"


def _walk(backend, root, limit, depth):
    # Stack stores the next unvisited sibling with its child index, so
    # traversal is bounded without materializing a provider's potentially
    # enormous child array.
    stack = [(root, 0, 0, ())]
    found = []
    truncated = False
    while stack:
        if len(found) >= limit:
            truncated = True
            break
        element, level, index, parent_path = stack.pop()
        path = parent_path + (index,)
        if level:
            sibling = backend.sibling(element)
            if sibling:
                stack.append((sibling, level, index + 1, parent_path))
        info = backend.describe(element)
        # Never traverse a password control's descendants.
        if info is not None:
            info = {**info, "path": "/".join(map(str, path))}
            info["address"] = _address(info)
        if info is not None and level < depth:
            child = backend.child(element)
            if child:
                stack.append((child, level + 1, 0, path))
        elif info is not None and level == depth and backend.child(element):
            truncated = True
        found.append((element, level, info))
    return found, truncated


def _matches(selector: Selector, info: dict) -> bool:
    return (
        (selector.automation_id is None or info["automation_id"] == selector.automation_id)
        and (selector.control_type is None or info["control_type"] == selector.control_type)
        and (selector.name is None or info["name"] == selector.name)
        and (selector.path is None or info["path"] == selector.path)
    )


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
    control_type: int | None = None,
    is_active=None,
) -> dict:
    """Return bounded control metadata, not values; names may be sensitive.

    ``control_type`` filters returned elements by UIA role after the bounded
    walk; the walk itself is unchanged, so ``truncated`` still reflects the
    traversal bound.
    """
    _validate(target, None, limit, depth)
    _check_timeout(timeout)
    if control_type is not None:
        _validate_control_type(control_type)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.check(target)
        nodes, truncated = _walk(backend, backend.root(target), limit, depth)
        backend.check(target)
        return {
            "elements": [
                {"depth": level, **info}
                for _, level, info in nodes
                if info is not None
                and (control_type is None or info["control_type"] == control_type)
            ],
            "truncated": truncated,
        }

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)


def _single_match(backend, target, selector, limit, depth):
    backend.check(target, foreground=True)
    nodes, truncated = _walk(backend, backend.root(target), limit, depth)
    matches = [
        (element, info)
        for element, _, info in nodes
        if info is not None and _matches(selector, info)
    ]
    if truncated:
        raise UIAError("search was truncated; uniqueness cannot be established")
    if len(matches) != 1:
        raise UIAError("selector must match exactly one element")
    return matches[0]


def _act(target, selector, action, *, limit, depth, timeout, is_active):
    _validate(target, selector, limit, depth)
    _check_timeout(timeout)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        element, info = _single_match(backend, target, selector, limit, depth)
        if not info["enabled"]:
            raise UIAError("element is disabled")
        backend.check(target, foreground=True)
        _require_active(is_active, target.hwnd, deadline_expired)
        action(backend, element)

    return _run(operation, timeout, is_active=is_active, hwnd=target.hwnd)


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
    _act(
        target,
        selector,
        lambda backend, element: backend.invoke(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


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
    if not isinstance(value, str) or not value.strip():
        raise ValueError("value must be a non-empty string")
    if len(value) > 4096:
        raise ValueError("value must contain at most 4096 characters")
    _act(
        target,
        selector,
        lambda backend, element: backend.set_value(element, value),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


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
    _act(
        target,
        selector,
        lambda backend, element: backend.toggle(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


def select(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Select exactly one non-password SelectionItemPattern control."""
    _act(
        target,
        selector,
        lambda backend, element: backend.select(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


def expand(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Expand exactly one non-password ExpandCollapsePattern control."""
    _act(
        target,
        selector,
        lambda backend, element: backend.expand(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


def collapse(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Collapse exactly one non-password ExpandCollapsePattern control."""
    _act(
        target,
        selector,
        lambda backend, element: backend.collapse(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


def check(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Ensure exactly one non-password TogglePattern control is on.

    Already-on controls are left untouched, so this never turns a check off;
    an indeterminate state is an error.
    """
    _act(
        target,
        selector,
        lambda backend, element: backend.check_toggle(element),
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


# (horizontal, vertical) ScrollAmount pairs: 0 large decrement, 1 small
# decrement, 2 no amount, 3 small increment, 4 large increment.
_SCROLL_STEPS = {
    ("up", "small"): (2, 1),
    ("down", "small"): (2, 3),
    ("left", "small"): (1, 2),
    ("right", "small"): (3, 2),
    ("up", "large"): (2, 0),
    ("down", "large"): (2, 4),
    ("left", "large"): (0, 2),
    ("right", "large"): (4, 2),
}
_DIRECTIONS = {"up", "down", "left", "right", "into_view"}


def scroll(
    target: WindowTarget,
    selector: Selector,
    direction: str = "down",
    *,
    amount: str = "small",
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> None:
    """Scroll one non-password control or bring it into view.

    ``direction`` is up/down/left/right (ScrollPattern with a small or large
    increment) or ``into_view`` (ScrollItemPattern.ScrollIntoView).
    """
    if direction not in _DIRECTIONS:
        raise ValueError("direction must be up, down, left, right or into_view")
    if amount not in ("small", "large"):
        raise ValueError("amount must be 'small' or 'large'")
    if direction == "into_view":
        action = lambda backend, element: backend.scroll_into_view(element)  # noqa: E731
    else:
        horizontal, vertical = _SCROLL_STEPS[(direction, amount)]
        action = lambda backend, element: backend.scroll(  # noqa: E731
            element, horizontal, vertical
        )
    _act(
        target,
        selector,
        action,
        limit=limit,
        depth=depth,
        timeout=timeout,
        is_active=is_active,
    )


def wait_for(
    target: WindowTarget,
    selector: Selector,
    *,
    limit: int = 100,
    depth: int = 8,
    timeout: float = 10.0,
    is_active=None,
) -> dict:
    """Wait until exactly one matching non-password element exists.

    Polls the bounded walk every 0.2 s until the selector matches exactly one
    element or ``timeout`` (1-60 s) elapses. Fails closed on truncation or
    ambiguity, and returns the same metadata shape as one ``observe`` entry.
    """
    _validate(target, selector, limit, depth)
    _check_timeout(timeout)

    def operation(backend, deadline_expired=None):
        _require_active(is_active, target.hwnd, deadline_expired)
        backend.check(target)
        deadline = _now() + timeout
        while True:
            _require_active(is_active, target.hwnd, deadline_expired)
            nodes, truncated = _walk(backend, backend.root(target), limit, depth)
            if truncated:
                raise UIAError("search was truncated; uniqueness cannot be established")
            matches = [
                (level, info)
                for _, level, info in nodes
                if info is not None and _matches(selector, info)
            ]
            if len(matches) > 1:
                raise UIAError("selector must match exactly one element")
            if matches:
                level, info = matches[0]
                return {"depth": level, **info}
            remaining = deadline - _now()
            if remaining <= 0:
                raise UIAError("element was not found within the timeout")
            _pause(min(_POLL_SECONDS, remaining))
            backend.check(target)

    return _run(operation, timeout + 0.5, is_active=is_active, hwnd=target.hwnd)
