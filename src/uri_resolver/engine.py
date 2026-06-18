"""Target profile selection and URI resolution engine."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit, urlunsplit

from .aliases import apply_uri_aliases
from .target_selector import target_profile

__all__ = ["resolve_uri", "target_profile"]


def resolve_uri(
    uri: str, config: dict[str, Any], context: dict[str, Any] | None = None
) -> tuple[str, dict[str, Any]]:
    """Return URI (optionally rewritten) and extra call context from target profile."""
    uri = apply_uri_aliases(uri, config)
    parts = urlsplit(uri)
    authority = parts.netloc
    if not authority:
        return uri, {}

    profile = target_profile(config, authority, context)
    if not profile:
        return uri, {}

    extra: dict[str, Any] = {
        "target": authority,
        "target_profile": profile,
    }

    remap = profile.get("uri_host") or profile.get("host")
    if remap and str(remap) != authority:
        uri = urlunsplit((parts.scheme, str(remap), parts.path, parts.query, parts.fragment))

    transport = profile.get("transport")
    if transport:
        extra["transport"] = transport

    if (context or {}).get("runtime_profile"):
        extra["runtime_profile"] = context["runtime_profile"]

    return uri, extra
