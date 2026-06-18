"""Target profile models for resolver placement."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TargetProfile:
    authority: str
    transport: str
    endpoint: str
    adapter: str | None
    raw: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, authority: str, profile: dict[str, Any]) -> TargetProfile:
        return cls(
            authority=authority,
            transport=str(profile.get("transport") or "local").lower(),
            endpoint=str(profile.get("endpoint") or ""),
            adapter=str(profile.get("adapter") or "") or None,
            raw=dict(profile),
        )


__all__ = ["TargetProfile"]
