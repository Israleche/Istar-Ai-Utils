"""Tests for the model registry, tier routing and fallback ordering."""

import json

import pytest

from istar_surf import models

REGISTRY = {
    "models": [
        {
            "id": "remote-fast-b",
            "tier": "fast",
            "location": "remote",
            "context_limit": 128000,
            "cost_hint": 0.1,
        },
        {
            "id": "remote-fast-a",
            "tier": "fast",
            "location": "remote",
            "context_limit": 128000,
            "cost_hint": 0.1,
        },
        {
            "id": "local-fast",
            "tier": "fast",
            "location": "local",
            "context_limit": 8192,
            "cost_hint": 0.4,
        },
        {
            "id": "balanced",
            "tier": "balanced",
            "location": "remote",
            "context_limit": 200000,
            "cost_hint": 0.05,
        },
        {"id": "reasoner", "tier": "reasoning", "location": "remote", "context_limit": 200000},
        {
            "id": "local-vision",
            "tier": "vision",
            "location": "local",
            "context_limit": 32768,
            "capabilities": ["vision", "text"],
        },
        {
            "id": "disabled-fast",
            "tier": "fast",
            "location": "local",
            "context_limit": 1000,
            "enabled": False,
        },
    ]
}


def registry() -> models.ModelRegistry:
    return models.ModelRegistry.from_dict(REGISTRY)


def ids(items) -> list[str]:
    return [spec.id for spec in items]


def test_loads_valid_document():
    reg = registry()
    assert len(reg) == 7
    assert reg.errors == ()
    vision = reg.available(capability="vision")[0]
    assert vision.tier is models.ModelTier.VISION
    assert vision.capabilities == frozenset({"vision", "text"})
    assert vision.cost_hint is None
    assert vision.enabled is True


def test_accepts_bare_list_document():
    reg = models.ModelRegistry.from_dict(
        [{"id": "only", "tier": "fast", "location": "local", "context_limit": 4096}]
    )
    assert ids(reg) == ["only"]
    assert reg.errors == ()


def test_document_metadata_is_ignored():
    reg = models.ModelRegistry.from_dict(
        {
            "version": 2,
            "models": [{"id": "m", "tier": "fast", "location": "local", "context_limit": 1}],
        }
    )
    assert ids(reg) == ["m"]
    assert reg.errors == ()


def test_document_without_models_reports_error():
    reg = models.ModelRegistry.from_dict({"version": 1})
    assert reg.models == ()
    assert len(reg.errors) == 1
    assert "models" in reg.errors[0]


def test_models_must_be_a_list():
    reg = models.ModelRegistry.from_dict({"models": {"id": "x"}})
    assert reg.models == ()
    assert len(reg.errors) == 1


def test_broken_entries_are_collected_not_fatal():
    data = {
        "models": [
            {"id": "good", "tier": "fast", "location": "local", "context_limit": 4096},
            {"id": "", "tier": "fast", "location": "local", "context_limit": 4096},
            {"id": "bad-tier", "tier": "quantum", "location": "local", "context_limit": 4096},
            {"id": "bad-location", "tier": "fast", "location": "cloud", "context_limit": 4096},
            {"id": "bad-context", "tier": "fast", "location": "local", "context_limit": 0},
            {
                "id": "bad-cost",
                "tier": "fast",
                "location": "local",
                "context_limit": 4096,
                "cost_hint": -1,
            },
            {
                "id": "bad-enabled",
                "tier": "fast",
                "location": "local",
                "context_limit": 4096,
                "enabled": "yes",
            },
            {
                "id": "bad-caps",
                "tier": "fast",
                "location": "local",
                "context_limit": 4096,
                "capabilities": ["ok", 3],
            },
            "not-an-object",
            {"id": "missing-context", "tier": "fast", "location": "local"},
            {
                "id": "unknown-field",
                "tier": "fast",
                "location": "local",
                "context_limit": 4096,
                "colour": "red",
            },
        ]
    }
    reg = models.ModelRegistry.from_dict(data)
    assert ids(reg) == ["good"]
    assert len(reg.errors) == 10
    assert reg.errors[0].startswith("models[1]:")
    assert "unknown field" in reg.errors[-1]


def test_duplicate_ids_keep_first_and_report():
    reg = models.ModelRegistry.from_dict(
        {
            "models": [
                {"id": "dup", "tier": "fast", "location": "local", "context_limit": 1},
                {"id": "dup", "tier": "reasoning", "location": "remote", "context_limit": 2},
            ]
        }
    )
    assert ids(reg) == ["dup"]
    assert reg.models[0].tier is models.ModelTier.FAST
    assert len(reg.errors) == 1
    assert "duplicate" in reg.errors[0]


def test_invalid_json_reports_error():
    reg = models.ModelRegistry.from_json("{ nope")
    assert reg.models == ()
    assert len(reg.errors) == 1
    assert "invalid JSON" in reg.errors[0]


def test_raise_for_errors():
    reg = models.ModelRegistry.from_json("{ nope")
    with pytest.raises(models.ModelRegistryError):
        reg.raise_for_errors()
    models.ModelRegistry().raise_for_errors()


def test_spec_validates_fields():
    with pytest.raises(models.ModelRegistryError):
        models.ModelSpec(
            id=" ", tier="fast", location="local", capabilities=frozenset(), context_limit=1
        )
    with pytest.raises(models.ModelRegistryError):
        models.ModelSpec(
            id="x", tier="fast", location="local", capabilities="vision", context_limit=1
        )
    with pytest.raises(models.ModelRegistryError):
        models.ModelSpec(
            id="x", tier="fast", location="local", capabilities=frozenset(), context_limit=True
        )


def test_spec_normalizes_values():
    spec = models.ModelSpec(
        id="  m  ",
        tier="FAST",
        location="Local",
        capabilities=["text", "text", " vision "],
        context_limit=100,
        cost_hint=1,
    )
    assert spec.id == "m"
    assert spec.tier is models.ModelTier.FAST
    assert spec.location is models.ModelLocation.LOCAL
    assert spec.capabilities == frozenset({"text", "vision"})
    assert spec.cost_hint == 1.0


def test_available_filters():
    reg = registry()
    assert ids(reg.available(tier="fast", location="remote")) == [
        "remote-fast-b",
        "remote-fast-a",
    ]
    assert "disabled-fast" not in ids(reg.available())
    assert ids(reg.available(capability="vision")) == ["local-vision"]
    assert ids(reg.available(tier="vision", capability="text")) == ["local-vision"]
    assert reg.available(tier="vision", capability="audio") == []
    assert len(reg.available()) == 6


def test_best_is_deterministic():
    reg = registry()
    assert reg.best("fast").id == "remote-fast-a"
    assert reg.best("balanced").id == "balanced"
    assert reg.best("reasoning").id == "reasoner"
    assert reg.best("vision").id == "local-vision"


def test_best_breaks_ties_by_id():
    reg = models.ModelRegistry.from_dict(
        {
            "models": [
                {
                    "id": "zeta",
                    "tier": "fast",
                    "location": "remote",
                    "context_limit": 1,
                    "cost_hint": 0.2,
                },
                {
                    "id": "alpha",
                    "tier": "fast",
                    "location": "remote",
                    "context_limit": 1,
                    "cost_hint": 0.2,
                },
            ]
        }
    )
    assert ids(reg.fallback_chain("fast")) == ["alpha", "zeta"]


def test_missing_cost_sorts_last_within_tier():
    reg = models.ModelRegistry.from_dict(
        {
            "models": [
                {"id": "no-cost", "tier": "fast", "location": "local", "context_limit": 1},
                {
                    "id": "cheap",
                    "tier": "fast",
                    "location": "local",
                    "context_limit": 1,
                    "cost_hint": 0.1,
                },
            ]
        }
    )
    assert ids(reg.fallback_chain("fast")) == ["cheap", "no-cost"]


def test_fallback_chain_order():
    assert ids(registry().fallback_chain("reasoning")) == [
        "reasoner",
        "balanced",
        "remote-fast-a",
        "remote-fast-b",
        "local-fast",
        "local-vision",
    ]


def test_prefer_local():
    reg = registry()
    assert reg.best("fast").id == "remote-fast-a"
    assert reg.best("fast", prefer_local=True).id == "local-fast"
    assert ids(reg.fallback_chain("fast", prefer_local=True)) == ["local-fast", "local-vision"]


def test_prefer_local_without_local_match():
    reg = models.ModelRegistry.from_dict(
        [{"id": "remote-only", "tier": "fast", "location": "remote", "context_limit": 1}]
    )
    assert reg.best("fast", prefer_local=True).id == "remote-only"


def test_select_for_task_maps_kinds():
    reg = registry()
    assert models.select_for_task("mechanical", reg).id == "remote-fast-a"
    assert models.select_for_task("  Analysis ", reg).id == "reasoner"
    assert models.select_for_task("design", reg).id == "reasoner"
    assert models.select_for_task("vision", reg).id == "local-vision"
    assert models.select_for_task("review", reg).id == "reasoner"
    assert models.select_for_task("unknown-kind", reg).id == "balanced"
    assert models.select_for_task("", reg).id == "balanced"


def test_select_for_task_prefers_local():
    assert models.select_for_task("mechanical", registry(), prefer_local=True).id == "local-fast"


def test_empty_registry():
    reg = models.ModelRegistry()
    assert len(reg) == 0
    assert reg.available() == []
    assert reg.best("fast") is None
    assert reg.fallback_chain("reasoning") == []
    assert models.select_for_task("analysis", reg) is None


def test_resolve_registry_path_env_precedence(tmp_path, monkeypatch):
    monkeypatch.delenv("ISTAR_SURF_MODELS", raising=False)
    monkeypatch.delenv("ISTAR_CONTROL_MODELS", raising=False)
    assert models.resolve_registry_path() is None

    legacy = tmp_path / "legacy.json"
    monkeypatch.setenv("ISTAR_CONTROL_MODELS", str(legacy))
    assert models.resolve_registry_path() == legacy

    current = tmp_path / "current.json"
    monkeypatch.setenv("ISTAR_SURF_MODELS", str(current))
    assert models.resolve_registry_path() == current


def test_load_registry_from_env(tmp_path, monkeypatch):
    path = tmp_path / "models.json"
    path.write_text(
        json.dumps(
            {
                "models": [
                    {"id": "env-model", "tier": "fast", "location": "local", "context_limit": 4096}
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("ISTAR_SURF_MODELS", str(path))
    reg = models.load_registry()
    assert ids(reg) == ["env-model"]
    assert reg.errors == ()


def test_load_registry_without_env_is_empty(monkeypatch):
    monkeypatch.delenv("ISTAR_SURF_MODELS", raising=False)
    monkeypatch.delenv("ISTAR_CONTROL_MODELS", raising=False)
    reg = models.load_registry()
    assert reg.models == ()
    assert reg.errors == ()


def test_load_registry_missing_file_records_error(tmp_path, monkeypatch):
    monkeypatch.setenv("ISTAR_SURF_MODELS", str(tmp_path / "absent.json"))
    reg = models.load_registry()
    assert reg.models == ()
    assert len(reg.errors) == 1
    assert "cannot read" in reg.errors[0]
