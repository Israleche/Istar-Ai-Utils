"""Plugin discovery and registration for IstarSurf.

A third-party distribution extends the server by advertising an entry point in
the ``istar_surf.plugins`` group (PEP 621 ``[project.entry-points]``)::

    [project.entry-points."istar_surf.plugins"]
    my_tools = "my_package.plugin:register"

The entry point may resolve to a :class:`PluginSpec`, to a
``register(registry)`` callable, or to an object (typically a module) with a
``register`` attribute. A plugin adds tools by calling
``registry.add_tool(name, callable)`` from its ``register`` function.

Discovery reads package metadata only; an entry point is imported when it is
loaded, one at a time and in name order. Every failure is collected instead of
raised, so one broken plugin never stops the server, and a plugin can never
silently shadow a core tool or a tool registered earlier. Nothing here runs at
import time: the server decides when to call :func:`load_plugins`.
"""

from __future__ import annotations

import importlib.metadata
from collections.abc import Callable, Mapping
from dataclasses import dataclass

DEFAULT_GROUP = "istar_surf.plugins"


@dataclass(frozen=True)
class PluginSpec:
    """One plugin: its identity and the callable that registers its tools."""

    name: str
    version: str
    register: Callable[[PluginRegistry], None]
    description: str = ""

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("plugin name must be a non-empty string")
        if not isinstance(self.version, str):
            raise TypeError("plugin version must be a string")
        if not callable(self.register):
            raise TypeError(f"plugin {self.name!r} register must be callable")
        if not isinstance(self.description, str):
            raise TypeError("plugin description must be a string")


class PluginRegistry:
    """Collects tools from the core server and from plugins.

    Core tools are seeded at construction so a plugin can never shadow one.
    Every rejected tool, duplicate name or failing plugin is recorded in
    :attr:`errors` and skipped: registration never raises for plugin-supplied
    problems. Tool order is core tools first, then registration order.
    """

    def __init__(self, core_tools: Mapping[str, Callable] | None = None):
        self._tools: dict[str, Callable] = {}
        self._origins: dict[str, str] = {}
        self._plugins: dict[str, PluginSpec] = {}
        self._current: str | None = None
        self.errors: list[str] = []
        for name, tool in (core_tools or {}).items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("core tool name must be a non-empty string")
            if not callable(tool):
                raise TypeError(f"core tool {name!r} is not callable")
            self._tools[name] = tool
            self._origins[name] = "core"

    def add_tool(self, name: str, tool: Callable) -> bool:
        """Offer one tool from the plugin currently registering.

        Returns ``False`` and records an error when the name is invalid, the
        tool is not callable, or the name is already taken; the existing tool
        is never replaced.
        """
        plugin = self._current or "?"
        if not isinstance(name, str) or not name.strip():
            self.errors.append(f"plugin {plugin!r}: tool name must be a non-empty string")
            return False
        if not callable(tool):
            self.errors.append(f"plugin {plugin!r}: tool {name!r} is not callable")
            return False
        if name in self._tools:
            self.errors.append(
                f"plugin {plugin!r}: duplicate tool {name!r} ignored; "
                f"already provided by {self._origins[name]}"
            )
            return False
        self._tools[name] = tool
        self._origins[name] = f"plugin {plugin}"
        return True

    def register(self, spec: PluginSpec) -> bool:
        """Run one plugin's ``register`` callable.

        Returns ``True`` only when the plugin registered without errors. A
        duplicate plugin name is rejected before its code runs; an exception
        from the plugin is recorded and the tools it added before failing are
        kept.
        """
        if not isinstance(spec, PluginSpec):
            raise TypeError("register expects a PluginSpec")
        if spec.name in self._plugins:
            self.errors.append(
                f"plugin {spec.name!r}: duplicate plugin name ignored; "
                f"already registered with version {self._plugins[spec.name].version!r}"
            )
            return False
        before = len(self.errors)
        self._plugins[spec.name] = spec
        self._current = spec.name
        try:
            spec.register(self)
        except Exception as exc:  # a plugin must never crash the server
            self.errors.append(f"plugin {spec.name!r}: register failed: {exc}")
        finally:
            self._current = None
        return len(self.errors) == before

    def tools(self) -> dict[str, Callable]:
        """Snapshot of every accepted tool, core tools first."""
        return dict(self._tools)


def discover_plugins(
    group: str = DEFAULT_GROUP, *, errors: list[str] | None = None
) -> list[PluginSpec]:
    """Return usable plugin specs advertised in ``group``, in name order.

    Entry points are loaded lazily, one at a time. Any failure (metadata
    error, import error, invalid plugin object) is appended to ``errors`` when
    given and the plugin is skipped; this function never raises for a broken
    installed distribution.
    """
    sink = errors if errors is not None else []
    try:
        entry_points = importlib.metadata.entry_points(group=group)
    except Exception as exc:
        sink.append(f"entry point group {group!r}: discovery failed: {exc}")
        return []
    specs: list[PluginSpec] = []
    for entry_point in sorted(entry_points, key=lambda ep: ep.name):
        try:
            spec = _coerce(entry_point, entry_point.load())
        except Exception as exc:
            sink.append(f"plugin {entry_point.name!r}: load failed: {exc}")
            continue
        specs.append(spec)
    return specs


def load_plugins(registry: PluginRegistry, group: str = DEFAULT_GROUP) -> list[PluginSpec]:
    """Discover ``group`` and register every plugin into ``registry``.

    Returns the specs whose registration finished without errors. Discovery
    and registration problems are collected in ``registry.errors``.
    """
    if not isinstance(registry, PluginRegistry):
        raise TypeError("load_plugins expects a PluginRegistry")
    specs = discover_plugins(group, errors=registry.errors)
    return [spec for spec in specs if registry.register(spec)]


def _coerce(entry_point, loaded) -> PluginSpec:
    """Turn one loaded entry point into a PluginSpec or raise."""
    if isinstance(loaded, PluginSpec):
        return loaded
    register = loaded if callable(loaded) else getattr(loaded, "register", None)
    if not callable(register):
        raise TypeError(
            "entry point must resolve to a PluginSpec, a register callable "
            "or an object with a callable register attribute"
        )
    return PluginSpec(
        name=entry_point.name,
        version=_entry_point_version(entry_point),
        register=register,
        description=_description(loaded),
    )


def _entry_point_version(entry_point) -> str:
    dist = getattr(entry_point, "dist", None)
    version = getattr(dist, "version", None)
    return str(version) if version else "unknown"


def _description(loaded) -> str:
    doc = (getattr(loaded, "__doc__", None) or "").strip()
    return doc.splitlines()[0].strip() if doc else ""
