"""Shared routing contract over approved, pinned manifests (RO-01).

Covers function, REST/MCP, PyPI/npm libraries, files, and device endpoints.
Never auto-installs packages, defaults safely to dry-run, and routes missing
capabilities explicitly to URG.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

ROUTING_SCHEMA = "tellmesh.uriresolver.routing-contract/v1"
SUPPORTED_KINDS: frozenset[str] = frozenset(
    {"function", "rest", "mcp", "pypi", "npm", "file", "device"}
)


def select_approved_route(
    capability: str,
    kind: str,
    manifests: Sequence[Mapping[str, Any]],
    *,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Select only an approved manifest with an exact pinned version."""
    if not isinstance(capability, str) or not capability.strip():
        raise ValueError("capability must be a non-empty string")
    if kind not in SUPPORTED_KINDS:
        raise ValueError(f"unsupported endpoint kind: {kind!r}")

    matches = [
        m
        for m in manifests
        if isinstance(m, Mapping)
        and m.get("capability") == capability
        and m.get("kind") == kind
        and m.get("approved") is True
        and isinstance(m.get("version"), str)
        and m["version"].strip() != ""
        and m["version"].strip().lower() not in {"latest", "*", "any"}
    ]
    if not matches:
        return {
            "schema": ROUTING_SCHEMA,
            "status": "missing_capability",
            "capability": capability,
            "kind": kind,
            "route_to": "urg",
            "auto_install": False,
            "dry_run": bool(dry_run),
            "selected": None,
        }

    chosen = sorted(matches, key=lambda m: (str(m.get("id") or ""), str(m["version"])))[0]
    return {
        "schema": ROUTING_SCHEMA,
        "status": "selected",
        "capability": capability,
        "kind": kind,
        "route_to": None,
        "auto_install": False,
        "dry_run": bool(dry_run),
        "selected": {
            "id": chosen.get("id"),
            "version": chosen["version"].strip(),
            "endpoint": chosen.get("endpoint"),
        },
    }
