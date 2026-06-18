"""Select a target profile for a URI authority with optional runtime_profile overlay."""

from __future__ import annotations

from typing import Any

from .targets import TargetProfile


def _targets_map(config: dict[str, Any]) -> dict[str, Any]:
    return (config.get("resolver") or {}).get("targets") or config.get("targets") or {}


def candidates_for_authority(config: dict[str, Any], authority: str) -> list[TargetProfile]:
    targets = _targets_map(config)
    raw = targets.get(authority)
    if not isinstance(raw, dict):
        return []
    return [TargetProfile.from_mapping(authority, raw)]


def apply_runtime_profile_overlay(profile: dict[str, Any], context: dict[str, Any] | None) -> dict[str, Any]:
    merged = dict(profile)
    nested = merged.get("profiles")
    runtime_profile = (context or {}).get("runtime_profile")
    if isinstance(nested, dict) and runtime_profile:
        selected = nested.get(str(runtime_profile))
        if isinstance(selected, dict):
            overlay = dict(selected)
            overlay.pop("profiles", None)
            merged.update(overlay)
    merged.pop("profiles", None)
    return merged


class TargetSelector:
    def __init__(self, config: dict[str, Any]):
        self._config = config

    def select(self, authority: str, context: dict[str, Any] | None = None) -> dict[str, Any] | None:
        candidates = candidates_for_authority(self._config, authority)
        if not candidates:
            return None
        return apply_runtime_profile_overlay(candidates[0].raw, context)


def target_profile(
    config: dict[str, Any], authority: str, context: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    return TargetSelector(config).select(authority, context)


__all__ = [
    "TargetSelector",
    "apply_runtime_profile_overlay",
    "candidates_for_authority",
    "target_profile",
]
