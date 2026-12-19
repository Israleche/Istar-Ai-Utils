"""Model registry, capability tiers and task routing.

IstarSurf never hardcodes provider model IDs: a registry is supplied as JSON
(``ISTAR_SURF_MODELS`` or an explicit path) and the host configuration owns
the real IDs, so the same server works with any provider.

Routing follows current practice for agent platforms: models are grouped by
capability tier, carry a cost hint and a local/remote location, and a request
resolves to a deterministic preference order with a fallback chain, so an
unavailable model degrades to the next usable one instead of failing the task.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, fields
from enum import StrEnum
from pathlib import Path
from typing import Any, TypeVar

from . import identity


class ModelRegistryError(RuntimeError):
    """Invalid registry document, model entry or registry path."""


class ModelTier(StrEnum):
    """Capability tier, coarse enough to stay provider-agnostic."""

    FAST = "fast"
    BALANCED = "balanced"
    REASONING = "reasoning"
    VISION = "vision"


class ModelLocation(StrEnum):
    """Where inference runs: on this machine or behind an endpoint."""

    LOCAL = "local"
    REMOTE = "remote"


# For a requested tier, the order in which tiers are acceptable: the exact
# tier first, then the nearest on the fast < balanced < reasoning ladder (ties
# toward the cheaper tier), and vision last because a text model cannot see
# images. An explicit table keeps routing easy to audit.
_TIER_PREFERENCE: dict[ModelTier, tuple[ModelTier, ...]] = {
    ModelTier.FAST: (ModelTier.FAST, ModelTier.BALANCED, ModelTier.REASONING, ModelTier.VISION),
    ModelTier.BALANCED: (ModelTier.BALANCED, ModelTier.FAST, ModelTier.REASONING, ModelTier.VISION),
    ModelTier.REASONING: (
        ModelTier.REASONING,
        ModelTier.BALANCED,
        ModelTier.FAST,
        ModelTier.VISION,
    ),
    ModelTier.VISION: (ModelTier.VISION, ModelTier.REASONING, ModelTier.BALANCED, ModelTier.FAST),
}

# Task kind -> tier. Unknown kinds fall back to BALANCED, the safe middle.
_TASK_TIERS: dict[str, ModelTier] = {
    "mechanical": ModelTier.FAST,
    "analysis": ModelTier.REASONING,
    "design": ModelTier.REASONING,
    "vision": ModelTier.VISION,
    "review": ModelTier.REASONING,
}

_REQUIRED_FIELDS = ("id", "tier", "location", "context_limit")

_EnumT = TypeVar("_EnumT", bound=StrEnum)


def _coerce_enum(enum_type: type[_EnumT], value: Any, field_name: str) -> _EnumT:
    """Return ``value`` as a member of ``enum_type``, accepting its string value."""
    if isinstance(value, enum_type):
        return value
    if isinstance(value, str):
        try:
            return enum_type(value.strip().lower())
        except ValueError:
            pass
    allowed = ", ".join(member.value for member in enum_type)
    raise ModelRegistryError(f"{field_name} must be one of: {allowed}")


def _validated_id(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ModelRegistryError("id must be a non-empty string")
    return value.strip()


def _validated_capabilities(value: Any) -> frozenset[str]:
    if isinstance(value, str) or not isinstance(value, Iterable):
        raise ModelRegistryError("capabilities must be a collection of non-empty strings")
    capabilities: set[str] = set()
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ModelRegistryError("capabilities must contain only non-empty strings")
        capabilities.add(item.strip())
    return frozenset(capabilities)


def _validated_context_limit(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ModelRegistryError("context_limit must be a positive integer")
    return value


def _validated_cost_hint(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ModelRegistryError("cost_hint must be a non-negative finite number or null")
    cost = float(value)
    if not math.isfinite(cost) or cost < 0:
        raise ModelRegistryError("cost_hint must be a non-negative finite number or null")
    return cost


@dataclass(frozen=True)
class ModelSpec:
    """One registered model. Enum fields also accept their string values.

    ``cost_hint`` is a relative price signal, not a currency amount; the
    registry owner decides its unit. ``None`` means unknown and sorts last
    among otherwise equal candidates.
    """

    id: str
    tier: ModelTier
    location: ModelLocation
    capabilities: frozenset[str]
    context_limit: int
    cost_hint: float | None = None
    enabled: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "id", _validated_id(self.id))
        object.__setattr__(self, "tier", _coerce_enum(ModelTier, self.tier, "tier"))
        object.__setattr__(self, "location", _coerce_enum(ModelLocation, self.location, "location"))
        object.__setattr__(self, "capabilities", _validated_capabilities(self.capabilities))
        object.__setattr__(self, "context_limit", _validated_context_limit(self.context_limit))
        object.__setattr__(self, "cost_hint", _validated_cost_hint(self.cost_hint))
        if not isinstance(self.enabled, bool):
            raise ModelRegistryError("enabled must be a boolean")


_SPEC_FIELDS = frozenset(field.name for field in fields(ModelSpec))


def _spec_from_entry(entry: Any) -> ModelSpec:
    """Build one ModelSpec from a JSON object, rejecting unknown or missing keys."""
    if not isinstance(entry, Mapping):
        raise ModelRegistryError("entry must be a JSON object")
    unknown = sorted(str(key) for key in set(entry) - _SPEC_FIELDS)
    if unknown:
        raise ModelRegistryError(f"unknown field(s): {', '.join(unknown)}")
    for required in _REQUIRED_FIELDS:
        if required not in entry:
            raise ModelRegistryError(f"missing required field {required!r}")
    return ModelSpec(
        id=entry["id"],
        tier=entry["tier"],
        location=entry["location"],
        capabilities=entry.get("capabilities", ()),
        context_limit=entry["context_limit"],
        cost_hint=entry.get("cost_hint"),
        enabled=entry.get("enabled", True),
    )


@dataclass(frozen=True)
class ModelRegistry:
    """Validated models plus every problem found while loading them.

    Loading never raises for bad entries: good entries are kept and broken
    ones are reported in ``errors``. Call :meth:`raise_for_errors` when a
    caller wants a hard failure instead.
    """

    models: tuple[ModelSpec, ...] = ()
    errors: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "models", tuple(self.models))
        object.__setattr__(self, "errors", tuple(self.errors))

    def __iter__(self) -> Iterator[ModelSpec]:
        return iter(self.models)

    def __len__(self) -> int:
        return len(self.models)

    def raise_for_errors(self) -> None:
        """Raise ModelRegistryError carrying every accumulated error, if any."""
        if self.errors:
            joined = "; ".join(self.errors)
            raise ModelRegistryError(f"{len(self.errors)} registry error(s): {joined}")

    def available(
        self,
        tier: ModelTier | str | None = None,
        location: ModelLocation | str | None = None,
        capability: str | None = None,
    ) -> list[ModelSpec]:
        """Enabled models matching every given filter, in document order."""
        wanted_tier = None if tier is None else _coerce_enum(ModelTier, tier, "tier")
        wanted_location = (
            None if location is None else _coerce_enum(ModelLocation, location, "location")
        )
        result: list[ModelSpec] = []
        for spec in self.models:
            if not spec.enabled:
                continue
            if wanted_tier is not None and spec.tier is not wanted_tier:
                continue
            if wanted_location is not None and spec.location is not wanted_location:
                continue
            if capability is not None and capability not in spec.capabilities:
                continue
            result.append(spec)
        return result

    def _ranked(
        self,
        tier: ModelTier | str,
        *,
        location: ModelLocation | str | None = None,
        capability: str | None = None,
        prefer_local: bool = False,
    ) -> list[ModelSpec]:
        wanted_tier = _coerce_enum(ModelTier, tier, "tier")
        preference = _TIER_PREFERENCE[wanted_tier]
        specs = self.available(location=location, capability=capability)
        if prefer_local:
            # Soft preference: when at least one local model matches, keep only
            # local ones; otherwise the full list stays available.
            local = [spec for spec in specs if spec.location is ModelLocation.LOCAL]
            if local:
                specs = local

        def sort_key(spec: ModelSpec) -> tuple[int, float, str]:
            cost = spec.cost_hint if spec.cost_hint is not None else math.inf
            return (preference.index(spec.tier), cost, spec.id)

        return sorted(specs, key=sort_key)

    def best(
        self,
        tier: ModelTier | str,
        *,
        location: ModelLocation | str | None = None,
        capability: str | None = None,
        prefer_local: bool = False,
    ) -> ModelSpec | None:
        """Highest-priority model for a tier, or None when nothing matches.

        Ordering is deterministic: tier preference, then ``cost_hint``
        (unknown last), then ``id``.
        """
        ranked = self._ranked(
            tier, location=location, capability=capability, prefer_local=prefer_local
        )
        return ranked[0] if ranked else None

    def fallback_chain(
        self,
        tier: ModelTier | str,
        *,
        location: ModelLocation | str | None = None,
        capability: str | None = None,
        prefer_local: bool = False,
    ) -> list[ModelSpec]:
        """Every matching model in preference order; the first one is ``best``."""
        return self._ranked(
            tier, location=location, capability=capability, prefer_local=prefer_local
        )

    @classmethod
    def from_dict(cls, data: Any) -> ModelRegistry:
        """Parse a document: a list of entries or ``{"models": [...]}``.

        Top-level keys other than ``models`` are ignored so the file can carry
        metadata; entry objects are strict and reject unknown fields.
        """
        if isinstance(data, Mapping):
            if "models" not in data:
                return cls(errors=("registry document must be a list or an object with 'models'",))
            entries = data["models"]
        elif isinstance(data, list):
            entries = data
        else:
            return cls(errors=("registry document must be a list or an object with 'models'",))
        if not isinstance(entries, list):
            return cls(errors=("'models' must be a list of entries",))

        specs: list[ModelSpec] = []
        errors: list[str] = []
        seen: set[str] = set()
        for index, entry in enumerate(entries):
            try:
                spec = _spec_from_entry(entry)
            except ModelRegistryError as exc:
                errors.append(f"models[{index}]: {exc}")
                continue
            if spec.id in seen:
                errors.append(f"models[{index}]: duplicate id {spec.id!r}")
                continue
            seen.add(spec.id)
            specs.append(spec)
        return cls(tuple(specs), tuple(errors))

    @classmethod
    def from_json(cls, text: str) -> ModelRegistry:
        """Parse registry JSON text; invalid JSON becomes one recorded error."""
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            return cls(errors=(f"invalid JSON: {exc}",))
        return cls.from_dict(data)

    @classmethod
    def from_json_file(cls, path: str | Path) -> ModelRegistry:
        """Read and parse a registry file; I/O errors become recorded errors."""
        file_path = Path(path).expanduser()
        try:
            text = file_path.read_text(encoding="utf-8")
        except OSError as exc:
            return cls(errors=(f"cannot read {file_path}: {exc}",))
        return cls.from_json(text)


def resolve_registry_path() -> Path | None:
    """Path from ``ISTAR_SURF_MODELS`` (legacy ``ISTAR_CONTROL_MODELS``), or None.

    Uses :func:`istar_surf.identity.env`, so the ``ISTAR_SURF_*`` name wins and
    the former ``ISTAR_CONTROL_*`` name keeps working. No variable set means no
    registry: callers get an empty one instead of an error.
    """
    value = identity.env("MODELS")
    return Path(value).expanduser() if value else None


def load_registry(path: str | Path | None = None) -> ModelRegistry:
    """Load from ``path`` or the environment; never raises for bad input."""
    resolved = Path(path).expanduser() if path is not None else resolve_registry_path()
    if resolved is None:
        return ModelRegistry()
    return ModelRegistry.from_json_file(resolved)


def select_for_task(
    kind: str, registry: ModelRegistry, *, prefer_local: bool = False
) -> ModelSpec | None:
    """Route a free-form task kind to the best available model.

    ``kind`` is normalized (stripped, lowercased); unknown kinds use the
    balanced tier rather than failing.
    """
    key = kind.strip().lower() if isinstance(kind, str) else ""
    tier = _TASK_TIERS.get(key, ModelTier.BALANCED)
    return registry.best(tier, prefer_local=prefer_local)
