import sys
import threading
import time
from types import SimpleNamespace

import pytest

from istar_surf import uia


class Node:
    def __init__(
        self,
        ident,
        children=(),
        *,
        password=False,
        enabled=True,
        automation_id=None,
        control_type=50000,
    ):
        self.ident = ident
        self.children = list(children)
        self.password = password
        self.enabled = enabled
        self.automation_id = ident if automation_id is None else automation_id
        self.control_type = control_type


class Backend:
    def __init__(self, root):
        self.tree = root
        self.checks = []
        self.invoked = []
        self.selected = []
        self.expanded = []
        self.collapsed = []
        self.scrolled = []
        self.checked = []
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
            "automation_id": node.automation_id,
            "control_type": node.control_type,
            "enabled": node.enabled,
        }

    def invoke(self, node):
        self.invoked.append(node.automation_id)

    def select(self, node):
        self.selected.append(node.automation_id)

    def expand(self, node):
        self.expanded.append(node.automation_id)

    def collapse(self, node):
        self.collapsed.append(node.automation_id)

    def scroll(self, node, horizontal, vertical):
        self.scrolled.append((node.automation_id, horizontal, vertical))

    def scroll_into_view(self, node):
        self.scrolled.append((node.automation_id, "into_view"))

    def check_toggle(self, node):
        self.checked.append(node.automation_id)


@pytest.fixture
def setup(monkeypatch):
    def install(root=None, backend=None):
        backend = backend if backend is not None else Backend(root)
        monkeypatch.setattr(
            uia,
            "_run",
            lambda operation, timeout=10.0, is_active=None, hwnd=None: operation(
                backend, threading.Event()
            ),
        )
        return backend

    return install


class Clock:
    def __init__(self):
        self.value = 0.0

    def now(self):
        return self.value

    def pause(self, seconds):
        self.value += seconds


@pytest.fixture
def clock(monkeypatch):
    clock = Clock()
    monkeypatch.setattr(uia, "_now", clock.now)
    monkeypatch.setattr(uia, "_pause", clock.pause)
    return clock


TARGET = uia.WindowTarget(100, 200)


def test_observe_bounded_and_password_subtree_hidden(setup):
    setup(Node("root", [Node("password", [Node("secret")], password=True), Node("button")]))
    result = uia.observe(TARGET, limit=3)
    assert [e["name"] for e in result["elements"]] == ["root", "button"]
    assert not result["truncated"]
    assert uia.observe(TARGET, limit=2)["truncated"]


def test_observe_role_filter_and_paths(setup):
    setup(Node("root", [Node("ok"), Node("edit", control_type=50004)]))
    full = uia.observe(TARGET)
    assert [e["path"] for e in full["elements"]] == ["0", "0/0", "0/1"]
    assert uia.observe(TARGET, control_type=50004)["elements"] == [
        {
            "depth": 1,
            "name": "edit",
            "automation_id": "edit",
            "control_type": 50004,
            "enabled": True,
            "path": "0/1",
            "address": "id:edit",
        }
    ]
    with pytest.raises(ValueError):
        uia.observe(TARGET, control_type=49999)


def test_observe_address_priority(setup):
    setup(
        Node(
            "root",
            [
                Node("identified"),
                Node("named", automation_id=""),
                Node("", automation_id=""),
            ],
        )
    )
    assert [e["address"] for e in uia.observe(TARGET)["elements"]] == [
        "id:root",
        "id:identified",
        "name:named|type:50000",
        "path:0/2",
    ]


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


@pytest.mark.parametrize(
    "selector",
    [
        uia.Selector(name="x" * 257),
        uia.Selector(path="1"),
        uia.Selector(path="0/"),
        uia.Selector(path="0/" + "1/" * 21 + "1"),
        uia.Selector(control_type=49999),
    ],
)
def test_invalid_selector_fields(selector):
    with pytest.raises(ValueError):
        uia.wait_for(TARGET, selector)


def test_selector_by_name_and_path(setup):
    backend = setup(
        Node("root", [Node("button", automation_id="a"), Node("button", automation_id="b")])
    )
    with pytest.raises(uia.UIAError):
        uia.invoke(TARGET, uia.Selector(name="button"))
    uia.invoke(TARGET, uia.Selector(name="button", path="0/1"))
    assert backend.invoked == ["b"]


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


def test_semantic_pattern_operations(setup):
    backend = setup(Node("root", [Node("item")]))
    selector = uia.Selector(automation_id="item")
    uia.select(TARGET, selector)
    uia.expand(TARGET, selector)
    uia.collapse(TARGET, selector)
    uia.scroll(TARGET, selector, "down")
    uia.scroll(TARGET, selector, "up", amount="large")
    uia.scroll(TARGET, selector, "into_view")
    uia.check(TARGET, selector)
    assert backend.selected == ["item"]
    assert backend.expanded == ["item"]
    assert backend.collapsed == ["item"]
    assert backend.scrolled == [("item", 2, 3), ("item", 2, 0), ("item", "into_view")]
    assert backend.checked == ["item"]
    assert backend.checks == [True] * 14  # identity/foreground revalidated per action


@pytest.mark.parametrize("action", [uia.select, uia.expand, uia.collapse, uia.scroll, uia.check])
def test_semantic_operations_fail_closed(setup, action):
    backend = setup(Node("root", [Node("item", enabled=False)]))
    with pytest.raises(uia.UIAError, match="disabled"):
        action(TARGET, uia.Selector(automation_id="item"))
    assert backend.selected == backend.expanded == backend.collapsed == backend.checked == []
    assert backend.scrolled == []


def test_scroll_rejects_unknown_direction_and_amount(setup):
    setup(Node("root", [Node("item")]))
    selector = uia.Selector(automation_id="item")
    for direction in ("sideways", "UP", None):
        with pytest.raises(ValueError):
            uia.scroll(TARGET, selector, direction)
    with pytest.raises(ValueError):
        uia.scroll(TARGET, selector, "down", amount="huge")


class FakeElement:
    def __init__(self, patterns):
        self.patterns = patterns

    def GetCurrentPattern(self, pattern_id):
        value = self.patterns.get(pattern_id)
        if isinstance(value, Exception):
            raise value
        return value


class FakePattern:
    def __init__(self, state=None):
        self.calls = []
        self.interface = None
        self.state = state

    def QueryInterface(self, interface):
        self.interface = interface
        return self

    def Select(self):
        self.calls.append("Select")

    def Toggle(self):
        self.calls.append("Toggle")

    @property
    def CurrentToggleState(self):
        return self.state


def test_backend_pattern_helpers_use_try_semantics():
    backend = object.__new__(uia._WindowsBackend)
    backend.module = SimpleNamespace(
        IUIAutomationSelectionItemPattern=object,
        IUIAutomationTogglePattern=object,
    )
    pattern = FakePattern()
    backend.select(FakeElement({10010: pattern}))
    assert pattern.calls == ["Select"]
    assert pattern.interface is object

    with pytest.raises(uia.UIAError, match="SelectionItem"):
        backend.select(FakeElement({}))
    with pytest.raises(uia.UIAError, match="SelectionItem"):
        backend.select(FakeElement({10010: RuntimeError("provider failed")}))


def test_backend_check_only_turns_toggle_on():
    backend = object.__new__(uia._WindowsBackend)
    backend.module = SimpleNamespace(IUIAutomationTogglePattern=object)
    on = FakePattern(state=1)
    backend.check_toggle(FakeElement({10015: on}))
    assert on.calls == []
    off = FakePattern(state=0)
    backend.check_toggle(FakeElement({10015: off}))
    assert off.calls == ["Toggle"]
    with pytest.raises(uia.UIAError, match="indeterminate"):
        backend.check_toggle(FakeElement({10015: FakePattern(state=2)}))


def test_timeout_validation(setup):
    setup(Node("root", [Node("button")]))
    for call in (
        lambda: uia.observe(TARGET, timeout=0),
        lambda: uia.observe(TARGET, timeout=61),
        lambda: uia.invoke(TARGET, uia.Selector(automation_id="button"), timeout=True),
        lambda: uia.wait_for(TARGET, uia.Selector(automation_id="button"), timeout=0),
    ):
        with pytest.raises(ValueError):
            call()


class LateBackend(Backend):
    def __init__(self, root, polls):
        super().__init__(root)
        self.polls = polls

    def child(self, node):
        if node is self.tree:
            self.polls -= 1
            return None if self.polls > 0 else node.children[0]
        return super().child(node)


def test_wait_for_polls_until_element_appears(setup, clock):
    setup(backend=LateBackend(Node("root", [Node("late")]), polls=2))
    result = uia.wait_for(TARGET, uia.Selector(automation_id="late"), timeout=5)
    assert result["name"] == "late"
    assert result["path"] == "0/0"
    assert clock.value == pytest.approx(uia._POLL_SECONDS)


def test_wait_for_timeout(setup, clock):
    setup(Node("root", [Node("other")]))
    with pytest.raises(uia.UIAError, match="not found within"):
        uia.wait_for(TARGET, uia.Selector(automation_id="late"), timeout=1)
    assert clock.value >= 1


def test_wait_for_rejects_ambiguity_and_truncation(setup, clock):
    setup(Node("root", [Node("dup"), Node("dup")]))
    with pytest.raises(uia.UIAError, match="exactly one"):
        uia.wait_for(TARGET, uia.Selector(name="dup"))
    setup(Node("root", [Node("a"), Node("b")]))
    with pytest.raises(uia.UIAError, match="truncated"):
        uia.wait_for(TARGET, uia.Selector(name="zzz"), limit=1)


def test_wait_for_honours_stop_predicate(setup, clock):
    setup(Node("root", [Node("late")]))
    with pytest.raises(uia.UIAError, match="stopped or the grant was revoked"):
        uia.wait_for(TARGET, uia.Selector(automation_id="late"), is_active=lambda hwnd: False)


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
