import sys
import threading
import time

import pytest

from istar_control import uia


class Node:
    def __init__(self, ident, children=(), *, password=False, enabled=True):
        self.ident, self.children = ident, list(children)
        self.password, self.enabled = password, enabled


class Backend:
    def __init__(self, root):
        self.tree = root
        self.checks = []
        self.invoked = []
        self.siblings = {}

        def index(node):
            for i, child in enumerate(node.children):
                self.siblings[child] = node.children[i + 1] if i + 1 < len(node.children) else None
                index(child)

        index(root)

    def check(self, target, foreground=False):
        self.checks.append(foreground)

    def root(self, target):
        return self.tree

    def child(self, node):
        return node.children[0] if node.children else None

    def sibling(self, node):
        return self.siblings.get(node)

    def describe(self, node):
        if node.password:
            return None
        return {
            "name": node.ident,
            "automation_id": node.ident,
            "control_type": 50000,
            "enabled": node.enabled,
        }

    def invoke(self, node):
        self.invoked.append(node.ident)


@pytest.fixture
def setup(monkeypatch):
    def install(root):
        backend = Backend(root)
        monkeypatch.setattr(
            uia,
            "_run",
            lambda operation, timeout=10.0, is_active=None, hwnd=None: operation(
                backend, threading.Event()
            ),
        )
        return backend

    return install


TARGET = uia.WindowTarget(100, 200)


def test_observe_bounded_and_password_subtree_hidden(setup):
    setup(Node("root", [Node("password", [Node("secret")], password=True), Node("button")]))
    result = uia.observe(TARGET, limit=3)
    assert [e["name"] for e in result["elements"]] == ["root", "button"]
    assert not result["truncated"]
    assert uia.observe(TARGET, limit=2)["truncated"]


def test_invoke_unique_and_foreground_checked_twice(setup):
    backend = setup(Node("root", [Node("button")]))
    uia.invoke(TARGET, uia.Selector(automation_id="button"))
    assert backend.checks == [True, True]
    assert backend.invoked == ["button"]


@pytest.mark.parametrize(
    "children,limit,depth",
    [
        ([Node("button"), Node("button")], 10, 8),
        ([Node("button"), Node("other")], 2, 8),
        ([Node("button", [Node("child")])], 10, 1),
        ([Node("button", enabled=False)], 10, 8),
    ],
)
def test_invoke_fails_closed(setup, children, limit, depth):
    backend = setup(Node("root", children))
    with pytest.raises(uia.UIAError):
        uia.invoke(TARGET, uia.Selector(automation_id="button"), limit=limit, depth=depth)
    assert backend.invoked == []


def test_focus_loss_before_action(setup):
    backend = setup(Node("root", [Node("button")]))

    def check(target, foreground=False):
        backend.checks.append(foreground)
        if len(backend.checks) == 2:
            raise uia.UIAError("target window is not foreground")

    backend.check = check
    with pytest.raises(uia.UIAError):
        uia.invoke(TARGET, uia.Selector(automation_id="button"))
    assert not backend.invoked


@pytest.mark.parametrize(
    "target,selector,limit,depth",
    [
        (uia.WindowTarget(True, 2), uia.Selector(automation_id="x"), 1, 1),
        (TARGET, uia.Selector(), 1, 1),
        (TARGET, uia.Selector(automation_id="x" * 257), 1, 1),
        (TARGET, uia.Selector(control_type=True), 1, 1),
        (TARGET, uia.Selector(control_type=50000), 501, 1),
        (TARGET, uia.Selector(control_type=50000), 1, 21),
    ],
)
def test_invalid_arguments(target, selector, limit, depth):
    with pytest.raises(ValueError):
        uia.invoke(target, selector, limit=limit, depth=depth)


def test_set_value_and_toggle_unique(setup):
    backend = setup(Node("root", [Node("field")]))

    backend.values = []
    backend.set_value = lambda node, value: backend.values.append((node.ident, value))

    backend.toggles = []
    backend.toggle = lambda node: backend.toggles.append(node.ident)

    uia.set_value(TARGET, uia.Selector(automation_id="field"), "hello")
    uia.toggle(TARGET, uia.Selector(automation_id="field"))
    assert backend.values == [("field", "hello")]
    assert backend.toggles == ["field"]
    assert backend.checks == [True, True, True, True]


def test_set_value_rejects_long_values(setup):
    backend = setup(Node("root", [Node("field")]))
    with pytest.raises(ValueError):
        uia.set_value(TARGET, uia.Selector(automation_id="field"), "x" * 4097)
    with pytest.raises(ValueError):
        uia.set_value(TARGET, uia.Selector(automation_id="field"), "")
    assert not hasattr(backend, "values")


def test_timeout_validation(setup):
    setup(Node("root", [Node("button")]))
    with pytest.raises(ValueError):
        uia.observe(TARGET, timeout=0)
    with pytest.raises(ValueError):
        uia.observe(TARGET, timeout=61)
    with pytest.raises(ValueError):
        uia.invoke(TARGET, uia.Selector(automation_id="button"), timeout=True)


def test_require_active_deadline_expired_aborts_despite_active_predicate():
    expired = threading.Event()
    expired.set()
    # Deadline expired: desist even with an active predicate...
    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia._require_active(lambda hwnd: True, TARGET.hwnd, expired)
    # ...and even with no predicate at all (abandoned worker, no poll).
    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia._require_active(None, TARGET.hwnd, expired)
    # Deadline not expired: active predicate (or none) passes unchanged.
    uia._require_active(lambda hwnd: True, TARGET.hwnd, threading.Event())
    uia._require_active(None, TARGET.hwnd, threading.Event())
    uia._require_active(lambda hwnd: True, TARGET.hwnd, None)


def test_inactive_predicate_aborts_before_invoke(setup):
    backend = setup(Node("root", [Node("button")]))
    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia.invoke(TARGET, uia.Selector(automation_id="button"), is_active=lambda hwnd: False)
    assert backend.invoked == []


def test_predicate_flipping_after_revalidation_aborts_before_invoke(setup):
    backend = setup(Node("root", [Node("button")]))
    polls = []

    def is_active(hwnd):
        polls.append(hwnd)
        return len(polls) == 1  # active at operation start, stopped by the act

    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia.invoke(TARGET, uia.Selector(automation_id="button"), is_active=is_active)
    assert polls == [TARGET.hwnd, TARGET.hwnd]
    assert backend.checks == [True, True]  # identity/foreground revalidated twice
    assert backend.invoked == []


def test_predicate_flipping_after_revalidation_aborts_before_set_value(setup):
    backend = setup(Node("root", [Node("field")]))
    backend.values = []
    backend.set_value = lambda node, value: backend.values.append((node.ident, value))
    polls = []

    def is_active(hwnd):
        polls.append(hwnd)
        return len(polls) == 1

    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia.set_value(TARGET, uia.Selector(automation_id="field"), "hello", is_active=is_active)
    assert backend.values == []


@pytest.mark.skipif(sys.platform != "win32", reason="UIA workers are Windows-only")
def test_run_timeout_abandoned_worker_desists_when_inactive(monkeypatch):
    pytest.importorskip("comtypes")
    release = threading.Event()
    active = threading.Event()
    active.set()
    polled_after_release = threading.Event()
    polls = []

    def is_active(hwnd):
        polls.append(hwnd)
        if release.is_set():
            polled_after_release.set()
        return active.is_set()

    class BlockingBackend(Backend):
        def root(self, target):
            release.wait(2)  # stuck provider until the test releases it
            return self.tree

    backend = BlockingBackend(Node("root", [Node("button")]))
    monkeypatch.setattr(uia, "_WindowsBackend", lambda: backend)
    try:
        with pytest.raises(uia.UIAError, match="timed out"):
            uia.invoke(
                TARGET,
                uia.Selector(automation_id="button"),
                timeout=1,
                is_active=is_active,
            )
        # The caller timed out and abandoned the worker; now stop control and
        # release the stuck provider. The worker must poll, desist, and never
        # invoke.
        active.clear()
        release.set()
        assert polled_after_release.wait(2)
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            if not any(t.is_alive() and t.name == "istar-uia" for t in threading.enumerate()):
                break
            threading.Event().wait(0.01)
        assert not any(t.is_alive() and t.name == "istar-uia" for t in threading.enumerate())
        assert backend.invoked == []
    finally:
        release.set()


@pytest.mark.skipif(sys.platform != "win32", reason="UIA workers are Windows-only")
@pytest.mark.parametrize("action", ["invoke", "set_value", "toggle"])
def test_run_timeout_abandoned_worker_desists_despite_active_predicate(monkeypatch, action):
    # Deadline twin of the F3 test above: the predicate stays ACTIVE the
    # whole time (grant never stopped/revoked), yet the abandoned worker
    # must desist after the caller timed out instead of acting late.
    pytest.importorskip("comtypes")
    release = threading.Event()
    polled_after_release = threading.Event()

    def is_active(hwnd):
        if release.is_set():
            polled_after_release.set()
        return True

    class BlockingBackend(Backend):
        def __init__(self, root):
            super().__init__(root)
            self.values = []
            self.toggles = []

        def root(self, target):
            release.wait(5)  # stuck provider until the test releases it
            return self.tree

        def set_value(self, node, value):
            self.values.append((node.ident, value))

        def toggle(self, node):
            self.toggles.append(node.ident)

    backend = BlockingBackend(Node("root", [Node("button")]))
    monkeypatch.setattr(uia, "_WindowsBackend", lambda: backend)
    try:
        with pytest.raises(uia.UIAError, match="timed out"):
            if action == "invoke":
                uia.invoke(
                    TARGET,
                    uia.Selector(automation_id="button"),
                    timeout=1,
                    is_active=is_active,
                )
            elif action == "set_value":
                uia.set_value(
                    TARGET,
                    uia.Selector(automation_id="button"),
                    "hello",
                    timeout=1,
                    is_active=is_active,
                )
            else:
                uia.toggle(
                    TARGET,
                    uia.Selector(automation_id="button"),
                    timeout=1,
                    is_active=is_active,
                )
        # The caller timed out and abandoned the worker, but the predicate
        # is still active. Release the stuck provider: the worker must
        # poll, see the expired deadline, desist, and never act.
        release.set()
        assert polled_after_release.wait(2)
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            if not any(t.is_alive() and t.name == "istar-uia" for t in threading.enumerate()):
                break
            threading.Event().wait(0.01)
        assert not any(t.is_alive() and t.name == "istar-uia" for t in threading.enumerate())
        assert backend.invoked == []
        assert backend.values == []
        assert backend.toggles == []
    finally:
        release.set()
