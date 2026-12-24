"""Tests for RO-01 shared routing contract."""

import pytest

from uri_resolver.routing_contract import SUPPORTED_KINDS, select_approved_route


def test_selects_only_approved_pinned_manifest_without_auto_install():
    manifests = [
        {"id": "unapproved", "capability": "ocr.read", "kind": "pypi", "version": "1.2.3", "approved": False},
        {"id": "floating", "capability": "ocr.read", "kind": "pypi", "version": "latest", "approved": True},
        {"id": "pinned", "capability": "ocr.read", "kind": "pypi", "version": "1.2.3", "approved": True, "endpoint": "pypi://pkg==1.2.3"},
    ]
    res = select_approved_route("ocr.read", "pypi", manifests, dry_run=True)
    assert res["status"] == "selected"
    assert res["selected"]["id"] == "pinned"
    assert res["selected"]["version"] == "1.2.3"
    assert res["auto_install"] is False
    assert res["dry_run"] is True


def test_missing_capability_routes_to_urg_and_covers_all_kinds():
    assert SUPPORTED_KINDS == {"function", "rest", "mcp", "pypi", "npm", "file", "device"}
    res = select_approved_route("sensor.temp", "device", [], dry_run=True)
    assert res["status"] == "missing_capability"
    assert res["route_to"] == "urg"
    assert res["auto_install"] is False
    with pytest.raises(ValueError):
        select_approved_route("x", "unknown_kind", [])
