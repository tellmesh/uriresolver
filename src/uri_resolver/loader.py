"""Resolver YAML loader and runtime config merge."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema import ResolverSchemaError, assert_valid_resolver

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None  # type: ignore[assignment]


def load_resolver_file(path: str | Path, *, validate: bool = True) -> dict[str, Any]:
    if yaml is None:  # pragma: no cover
        raise RuntimeError("PyYAML is required to load resolver config.")
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(str(p))
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Resolver config must be a YAML mapping: {p}")
    if validate:
        assert_valid_resolver(data)
    return data


def apply_resolver_config(runtime: Any, data: dict[str, Any]) -> None:
    """Merge resolver YAML into ``runtime.config`` (targets, environment, runtime defaults)."""
    config = getattr(runtime, "config", None)
    if not isinstance(config, dict):
        runtime.config = {}
        config = runtime.config

    resolver = config.setdefault("resolver", {})
    if data.get("environment"):
        resolver["environment"] = data["environment"]
        config.setdefault("environment", data["environment"])
    if data.get("targets"):
        resolver["targets"] = dict(data["targets"])
        config["targets"] = dict(data["targets"])
    if data.get("uri_aliases"):
        resolver["uri_aliases"] = dict(data["uri_aliases"])
        config["uri_aliases"] = dict(data["uri_aliases"])
    if data.get("policy"):
        resolver["policy"] = dict(data["policy"])
        config["policy"] = dict(data["policy"])

    runtime_section = data.get("runtime") or {}
    if runtime_section:
        resolver["runtime"] = dict(runtime_section)
        for key, value in runtime_section.items():
            if key not in config or config[key] in (None, {}):
                config[key] = value
            elif isinstance(config[key], dict) and isinstance(value, dict):
                merged = dict(config[key])
                merged.update(value)
                config[key] = merged


def load_resolver_into_runtime(runtime: Any, path: str | Path, *, validate: bool = True) -> dict[str, Any]:
    data = load_resolver_file(path, validate=validate)
    apply_resolver_config(runtime, data)
    return data


__all__ = [
    "ResolverSchemaError",
    "apply_resolver_config",
    "load_resolver_file",
    "load_resolver_into_runtime",
]
