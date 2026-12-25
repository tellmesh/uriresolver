"""Shared routing contract over approved, pinned manifests (RO-01).

Covers function, REST/MCP, PyPI/npm libraries, files, and device endpoints.
Never auto-installs packages, defaults safely to dry-run, and routes missing
capabilities explicitly to URG. When two approved bindings compete, URG decides
too: approval alone does not say which one to use.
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
    binding: tuple[str, str] | None = None,
) -> dict[str, Any]:
    """Select only an approved manifest with an exact pinned version.

    ``binding`` is the ``(id, version)`` that a policy chose for this capability. Without it a route is
    selected only when there is exactly one; the order of ``manifests`` never decides. ``binding`` cannot
    select a manifest that is not approved and pinned.
    """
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
    # The same binding listed twice is one binding.
    routes = {(str(m.get("id") or ""), m["version"].strip(), str(m.get("endpoint") or "")): m for m in matches}
    if binding is not None:
        routes = {key: m for key, m in routes.items() if key[:2] == tuple(binding)}

    result: dict[str, Any] = {
        "schema": ROUTING_SCHEMA,
        "status": "selected",
        "capability": capability,
        "kind": kind,
        "route_to": None,
        "auto_install": False,
        "dry_run": bool(dry_run),
        "selected": None,
    }
    if len(routes) != 1:
        result["status"] = "ambiguous_binding" if routes else "missing_capability"
        result["route_to"] = "urg"
        if routes:
            result["candidates"] = [{"id": key[0], "version": key[1], "endpoint": key[2]} for key in sorted(routes)]
        return result

    chosen = next(iter(routes.values()))
    result["selected"] = {
        "id": chosen.get("id"),
        "version": chosen["version"].strip(),
        "endpoint": chosen.get("endpoint"),
    }
    return result
