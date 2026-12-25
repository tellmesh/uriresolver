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


A = {"id": "a", "capability": "probe", "kind": "rest", "version": "1.0.0", "approved": True, "endpoint": "https://example.test/a"}
B = {**A, "id": "b", "endpoint": "https://example.test/b"}


@pytest.mark.parametrize("second", [B, {**A, "version": "2.0.0"}, {**A, "endpoint": "https://example.test/other"}])
def test_competing_bindings_go_to_urg_in_any_order(second):
    first = select_approved_route("probe", "rest", [A, second])
    assert (first["status"], first["route_to"], first["selected"]) == ("ambiguous_binding", "urg", None)
    assert len(first["candidates"]) == 2
    assert select_approved_route("probe", "rest", [second, A]) == first


def test_a_policy_binding_decides():
    for manifests in ([A, B], [B, A]):
        res = select_approved_route("probe", "rest", manifests, binding=("b", "1.0.0"))
        assert (res["status"], res["selected"]["endpoint"]) == ("selected", "https://example.test/b")
    for refused in ({**B, "approved": False}, {**B, "version": "latest"}):
        res = select_approved_route("probe", "rest", [A, refused], binding=("b", refused["version"]))
        assert (res["status"], res["selected"], res["route_to"]) == ("missing_capability", None, "urg")


def test_the_same_binding_twice_is_one_binding():
    assert select_approved_route("probe", "rest", [A, dict(A)])["selected"]["id"] == "a"
    assert select_approved_route("probe", "rest", [A, {**B, "approved": False}])["selected"]["id"] == "a"
