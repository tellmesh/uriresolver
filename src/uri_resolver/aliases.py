"""URI alias resolution."""

from __future__ import annotations

from typing import Any


def apply_uri_aliases(uri: str, config: dict[str, Any]) -> str:
    """Remap domain URIs (e.g. ``package://chromium/...``) via resolver aliases."""
    resolver = config.get("resolver") or {}
    aliases = config.get("uri_aliases") or resolver.get("uri_aliases") or {}
    if not isinstance(aliases, dict) or not aliases:
        return uri
    exact = aliases.get(uri)
    if isinstance(exact, str) and exact:
        return exact
    for prefix, replacement in sorted(aliases.items(), key=lambda item: -len(str(item[0]))):
        prefix_s = str(prefix)
        repl = str(replacement)
        if uri.startswith(prefix_s):
            suffix = uri[len(prefix_s) :]
            return f"{repl}{suffix}"
    return uri


__all__ = ["apply_uri_aliases"]
