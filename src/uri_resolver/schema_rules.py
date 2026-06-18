"""Rule engine for UriRuntime Resolver v1 structural validation."""

from __future__ import annotations

from typing import Any, Protocol
from urllib.parse import urlsplit

from .issues import ResolverIssue

API_VERSION = "tellmesh.io/v1"
RESOLVER_KIND = "UriRuntimeResolver"

KNOWN_TRANSPORTS = frozenset(
    {"", "local", "http", "mqtt", "ssh", "websocket", "nats", "serial", "usb", "unsupported"}
)

KNOWN_TOP_LEVEL = frozenset(
    {
        "apiVersion",
        "kind",
        "metadata",
        "environment",
        "targets",
        "uri_aliases",
        "policy",
        "runtime",
        "resolver",
    }
)


class ResolverRule(Protocol):
    code: str

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        ...


class RR001RootObject:
    code = "RR001"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        if isinstance(data, dict):
            return []
        return [
            ResolverIssue(
                code=self.code,
                severity="error",
                message="resolver root must be a mapping",
            )
        ]


class RR002ApiVersion:
    code = "RR002"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        api_version = data.get("apiVersion")
        if api_version is None or api_version == API_VERSION:
            return []
        return [
            ResolverIssue(
                code=self.code,
                severity="error",
                message=f"apiVersion must be {API_VERSION!r}, got {api_version!r}",
                path="apiVersion",
            )
        ]


class RR003Kind:
    code = "RR003"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        kind = data.get("kind")
        if kind is None or kind == RESOLVER_KIND:
            return []
        return [
            ResolverIssue(
                code=self.code,
                severity="error",
                message=f"kind must be {RESOLVER_KIND!r}, got {kind!r}",
                path="kind",
            )
        ]


class RR004MetadataMapping:
    code = "RR004"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        metadata = data.get("metadata")
        if metadata is None or isinstance(metadata, dict):
            return []
        return [ResolverIssue(code=self.code, severity="error", message="metadata must be a mapping", path="metadata")]


class RR005EnvironmentString:
    code = "RR005"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        environment = data.get("environment")
        if environment is None or isinstance(environment, str):
            return []
        return [
            ResolverIssue(code=self.code, severity="error", message="environment must be a string", path="environment")
        ]


class RR006TargetsRequired:
    code = "RR006"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        targets = data.get("targets")
        if targets is None:
            return [ResolverIssue(code=self.code, severity="error", message="targets is required", path="targets")]
        if not isinstance(targets, dict):
            return [ResolverIssue(code=self.code, severity="error", message="targets must be a mapping", path="targets")]
        return []


class RR007TargetProfiles:
    code = "RR007"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        targets = data.get("targets")
        if not isinstance(targets, dict):
            return []
        issues: list[ResolverIssue] = []
        for authority, profile in targets.items():
            path = f"targets.{authority}"
            if not isinstance(profile, dict):
                issues.append(
                    ResolverIssue(
                        code=self.code,
                        severity="error",
                        message=f"targets.{authority} must be a mapping",
                        path=path,
                    )
                )
                continue
            transport = str(profile.get("transport") or "local").lower()
            if transport not in KNOWN_TRANSPORTS:
                issues.append(
                    ResolverIssue(
                        code="RR008",
                        severity="error",
                        message=f"targets.{authority}.transport unknown: {transport!r}",
                        path=f"{path}.transport",
                    )
                )
        return issues


class RR009HttpEndpoint:
    code = "RR009"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        targets = data.get("targets")
        if not isinstance(targets, dict):
            return []
        issues: list[ResolverIssue] = []
        for authority, profile in targets.items():
            if not isinstance(profile, dict):
                continue
            transport = str(profile.get("transport") or "local").lower()
            if transport != "http":
                continue
            endpoint = str(profile.get("endpoint") or "").strip()
            base_url = str((profile.get("options") or {}).get("base_url") or "").strip()
            if not endpoint and not base_url:
                issues.append(
                    ResolverIssue(
                        code=self.code,
                        severity="error",
                        message=f"targets.{authority} http transport requires endpoint or options.base_url",
                        path=f"targets.{authority}.endpoint",
                    )
                )
        return issues


class RR010MqttBrokerOrBridge:
    code = "RR010"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        targets = data.get("targets")
        if not isinstance(targets, dict):
            return []
        issues: list[ResolverIssue] = []
        for authority, profile in targets.items():
            if not isinstance(profile, dict):
                continue
            transport = str(profile.get("transport") or "local").lower()
            if transport != "mqtt":
                continue
            options = profile.get("options") if isinstance(profile.get("options"), dict) else {}
            broker = str((options or {}).get("broker") or "").strip()
            bridge = str((options or {}).get("bridge_url") or "").strip()
            endpoint = str(profile.get("endpoint") or profile.get("topic") or "").strip()
            if not broker and not bridge:
                issues.append(
                    ResolverIssue(
                        code=self.code,
                        severity="error",
                        message=(
                            f"targets.{authority} mqtt transport requires options.broker "
                            "or options.bridge_url"
                        ),
                        path=f"targets.{authority}.options",
                    )
                )
            elif bridge and not endpoint and not broker:
                pass
        return issues


class RR011AliasUri:
    code = "RR011"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        aliases = data.get("uri_aliases")
        if not isinstance(aliases, dict):
            return []
        issues: list[ResolverIssue] = []
        for source, target in aliases.items():
            for label, value in (("source", source), ("target", target)):
                text = str(value)
                parts = urlsplit(text)
                if not parts.scheme or "://" not in text:
                    issues.append(
                        ResolverIssue(
                            code=self.code,
                            severity="error",
                            message=f"uri_aliases {label} must be a valid URI, got {text!r}",
                            path=f"uri_aliases.{source}",
                        )
                    )
        return issues


class RR012SectionMappings:
    code = "RR012"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        issues: list[ResolverIssue] = []
        for section in ("uri_aliases", "policy", "runtime"):
            value = data.get(section)
            if value is not None and not isinstance(value, dict):
                issues.append(
                    ResolverIssue(
                        code=self.code,
                        severity="error",
                        message=f"{section} must be a mapping",
                        path=section,
                    )
                )
        return issues


class RR013UnknownTopLevel:
    code = "RR013"

    def check(self, data: dict[str, Any]) -> list[ResolverIssue]:
        issues: list[ResolverIssue] = []
        for key in data:
            if key not in KNOWN_TOP_LEVEL:
                issues.append(
                    ResolverIssue(
                        code=self.code,
                        severity="warning",
                        message=f"unknown top-level key {key!r}",
                        path=key,
                    )
                )
        return issues


DEFAULT_RULES: tuple[ResolverRule, ...] = (
    RR001RootObject(),
    RR002ApiVersion(),
    RR003Kind(),
    RR004MetadataMapping(),
    RR005EnvironmentString(),
    RR006TargetsRequired(),
    RR007TargetProfiles(),
    RR009HttpEndpoint(),
    RR010MqttBrokerOrBridge(),
    RR011AliasUri(),
    RR012SectionMappings(),
    RR013UnknownTopLevel(),
)


class ResolverSchemaValidator:
    def __init__(self, rules: tuple[ResolverRule, ...] = DEFAULT_RULES):
        self._rules = rules

    def validate(self, data: dict[str, Any]) -> list[ResolverIssue]:
        root_issues = RR001RootObject().check(data)
        if root_issues:
            return root_issues
        issues: list[ResolverIssue] = []
        for rule in self._rules:
            if isinstance(rule, RR001RootObject):
                continue
            issues.extend(rule.check(data))
        return issues


__all__ = [
    "DEFAULT_RULES",
    "ResolverRule",
    "ResolverSchemaValidator",
]
