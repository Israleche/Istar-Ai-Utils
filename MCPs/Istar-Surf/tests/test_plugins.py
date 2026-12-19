"""Tests for plugin discovery and registration."""

import importlib.metadata
from types import SimpleNamespace

import pytest

from istar_surf import plugins


class FakeEntryPoint:
    """Minimal stand-in for importlib.metadata.EntryPoint."""

    def __init__(self, name, loaded=None, *, error=None, version="1.0.0"):
        self.name = name
        self._loaded = loaded
        self._error = error
        self.dist = SimpleNamespace(name=f"{name}-plugin", version=version)

    def load(self):
        if self._error is not None:
            raise self._error
        return self._loaded


class FakeModule:
    """A module-shaped plugin: a ``register`` attribute plus a docstring."""

    def __init__(self, register):
        self.register = register


def install_entry_points(monkeypatch, *entry_points):
    """Replace importlib.metadata.entry_points with a fake group lookup."""
    calls = []

    def fake_entry_points(group=None):
        calls.append(group)
        return tuple(entry_points)

    monkeypatch.setattr(importlib.metadata, "entry_points", fake_entry_points)
    return calls


def make_register(tag, *tool_names):
    """Build a register callable that adds one tool per name."""

    def register(registry):
        for tool_name in tool_names:
            registry.add_tool(tool_name, lambda: tag)

    return register


# ---------------------------------------------------------------- discovery


def test_discover_returns_specs_sorted_by_name(monkeypatch):
    calls = install_entry_points(
        monkeypatch,
        FakeEntryPoint("zeta", make_register("zeta", "z_tool"), version="2.0"),
        FakeEntryPoint("beta", make_register("beta", "b_tool"), version="1.5"),
    )
    errors = []
    specs = plugins.discover_plugins(errors=errors)
    assert [spec.name for spec in specs] == ["beta", "zeta"]
    assert [spec.version for spec in specs] == ["1.5", "2.0"]
    assert all(callable(spec.register) for spec in specs)
    assert errors == []
    assert calls == [plugins.DEFAULT_GROUP]


def test_discover_passes_custom_group(monkeypatch):
    calls = install_entry_points(monkeypatch)
    assert plugins.discover_plugins("custom.group") == []
    assert calls == ["custom.group"]


def test_broken_plugin_is_an_error_not_a_crash(monkeypatch):
    install_entry_points(
        monkeypatch,
        FakeEntryPoint("broken", error=ImportError("no module named 'missing'")),
        FakeEntryPoint("good", make_register("good", "good_tool")),
    )
    errors = []
    specs = plugins.discover_plugins(errors=errors)
    assert [spec.name for spec in specs] == ["good"]
    assert len(errors) == 1
    assert "broken" in errors[0]
    assert "missing" in errors[0]
    # Without an error sink it is still skipped silently, never raised.
    assert [spec.name for spec in plugins.discover_plugins()] == ["good"]


def test_entry_point_without_register_is_an_error(monkeypatch):
    install_entry_points(monkeypatch, FakeEntryPoint("empty", object()))
    errors = []
    assert plugins.discover_plugins(errors=errors) == []
    assert "register" in errors[0]


def test_metadata_failure_is_an_error_not_a_crash(monkeypatch):
    def broken(group=None):
        raise RuntimeError("metadata exploded")

    monkeypatch.setattr(importlib.metadata, "entry_points", broken)
    errors = []
    assert plugins.discover_plugins(errors=errors) == []
    assert "metadata exploded" in errors[0]


def test_module_payload_uses_register_attribute(monkeypatch):
    module = FakeModule(make_register("mod", "mod_tool"))
    install_entry_points(monkeypatch, FakeEntryPoint("mod", module, version="3.1"))
    [spec] = plugins.discover_plugins()
    assert spec.name == "mod"
    assert spec.version == "3.1"
    assert spec.register == module.register
    assert spec.description == "A module-shaped plugin: a ``register`` attribute plus a docstring."


def test_entry_point_can_return_a_plugin_spec(monkeypatch):
    spec = plugins.PluginSpec("ready", "9.9", make_register("ready", "ready_tool"), "Shaped.")
    install_entry_points(monkeypatch, FakeEntryPoint("ignored", spec))
    assert plugins.discover_plugins() == [spec]


def test_missing_distribution_version_is_unknown(monkeypatch):
    entry_point = FakeEntryPoint("nodist", make_register("nodist"))
    entry_point.dist = None
    install_entry_points(monkeypatch, entry_point)
    [spec] = plugins.discover_plugins()
    assert spec.version == "unknown"


def test_no_plugins_installed():
    # The project ships no plugin distributions, so the default group is empty.
    assert plugins.discover_plugins() == []


# ----------------------------------------------------------------- registry


def test_register_adds_tools_in_order():
    registry = plugins.PluginRegistry()
    spec = plugins.PluginSpec("p", "1.0", make_register("p", "one", "two"))
    assert registry.register(spec) is True
    assert list(registry.tools()) == ["one", "two"]
    assert registry.errors == []


def test_duplicate_tool_cannot_shadow_core():
    registry = plugins.PluginRegistry(core_tools={"echo": lambda: "core"})

    def register(reg):
        reg.add_tool("echo", lambda: "plugin")
        reg.add_tool("extra", lambda: "extra")

    assert registry.register(plugins.PluginSpec("shadow", "1.0", register)) is False
    tools = registry.tools()
    assert tools["echo"]() == "core"
    assert tools["extra"]() == "extra"
    assert len(registry.errors) == 1
    assert "echo" in registry.errors[0]
    assert "core" in registry.errors[0]


def test_duplicate_tool_cannot_shadow_earlier_plugin():
    registry = plugins.PluginRegistry()
    assert registry.register(plugins.PluginSpec("first", "1.0", make_register("first", "shared")))
    assert not registry.register(
        plugins.PluginSpec("second", "1.0", make_register("second", "shared"))
    )
    assert registry.tools()["shared"]() == "first"
    assert any("plugin first" in error for error in registry.errors)


def test_duplicate_plugin_name_is_rejected():
    registry = plugins.PluginRegistry()
    calls = []

    def register(reg):
        calls.append(reg)
        reg.add_tool("only_once", lambda: None)

    assert registry.register(plugins.PluginSpec("same", "1.0", register)) is True
    assert registry.register(plugins.PluginSpec("same", "2.0", register)) is False
    assert len(calls) == 1
    assert any("same" in error for error in registry.errors)


def test_failing_register_is_recorded_and_keeps_earlier_tools():
    def register(reg):
        reg.add_tool("partial", lambda: None)
        raise RuntimeError("kaboom")

    registry = plugins.PluginRegistry()
    assert registry.register(plugins.PluginSpec("boom", "1.0", register)) is False
    assert "partial" in registry.tools()
    assert any("kaboom" in error for error in registry.errors)


def test_add_tool_validates_name_and_callable():
    registry = plugins.PluginRegistry()

    def register(reg):
        assert reg.add_tool("", lambda: None) is False
        assert reg.add_tool("not_callable", "nope") is False

    registry.register(plugins.PluginSpec("bad", "1.0", register))
    assert registry.tools() == {}
    assert len(registry.errors) == 2


def test_tools_returns_a_snapshot():
    registry = plugins.PluginRegistry(core_tools={"core": lambda: None})
    snapshot = registry.tools()
    snapshot["injected"] = lambda: None
    assert "injected" not in registry.tools()


def test_register_requires_a_plugin_spec():
    with pytest.raises(TypeError):
        plugins.PluginRegistry().register(object())


def test_plugin_spec_validates_fields():
    with pytest.raises(ValueError):
        plugins.PluginSpec("", "1.0", lambda registry: None)
    with pytest.raises(TypeError):
        plugins.PluginSpec("p", "1.0", "not callable")
    with pytest.raises(TypeError):
        plugins.PluginSpec("p", None, lambda registry: None)


# -------------------------------------------------------------- load_plugins


def test_load_plugins_registers_in_name_order(monkeypatch):
    order = []

    def make(tag):
        def register(reg):
            order.append(tag)
            reg.add_tool(f"tool_{tag}", lambda: tag)

        return register

    install_entry_points(
        monkeypatch,
        FakeEntryPoint("second", make("second")),
        FakeEntryPoint("first", make("first")),
    )
    registry = plugins.PluginRegistry()
    loaded = plugins.load_plugins(registry)
    assert [spec.name for spec in loaded] == ["first", "second"]
    assert order == ["first", "second"]
    assert list(registry.tools()) == ["tool_first", "tool_second"]


def test_load_plugins_returns_only_clean_specs(monkeypatch):
    install_entry_points(
        monkeypatch,
        FakeEntryPoint("broken", error=ImportError("gone")),
        FakeEntryPoint("ok", make_register("ok", "ok_tool")),
    )
    registry = plugins.PluginRegistry(core_tools={"ok_tool": lambda: "core"})
    assert plugins.load_plugins(registry) == []
    assert len(registry.errors) == 2


def test_empty_group(monkeypatch):
    calls = install_entry_points(monkeypatch)
    errors = []
    assert plugins.discover_plugins(errors=errors) == []
    assert errors == []
    assert calls == [plugins.DEFAULT_GROUP]
