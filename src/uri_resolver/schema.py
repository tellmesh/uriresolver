"""UriRuntime Resolver v1 structural validation."""

from __future__ import annotations

from typing import Any

from .issues import ResolverIssue, has_errors
from .schema_rules import (
    API_VERSION,
    DEFAULT_RULES,
    KNOWN_TRANSPORTS,
    RESOLVER_KIND,
    ResolverSchemaValidator,
)

RESOLVER_PROFILE = "uri-resolver/v1"

_DEFAULT_VALIDATOR = ResolverSchemaValidator(DEFAULT_RULES)


class ResolverSchemaError(ValueError):
    """Raised when resolver validation finds error-severity issues."""

    def __init__(self, issues: list[ResolverIssue]):
        self.issues = issues
        messages = [i.message for i in issues if i.severity == "error"]
        super().__init__("; ".join(messages))


def validate_resolver_issues(data: dict[str, Any]) -> list[ResolverIssue]:
    """Return structured validation issues (errors + warnings)."""
    return _DEFAULT_VALIDATOR.validate(data)


def validate_resolver(data: dict[str, Any]) -> list[str]:
    """Return human-readable validation errors (empty list = ok)."""
    return [i.message for i in validate_resolver_issues(data) if i.severity == "error"]


def assert_valid_resolver(data: dict[str, Any]) -> None:
    issues = validate_resolver_issues(data)
    if has_errors(issues):
        raise ResolverSchemaError(issues)


__all__ = [
    "API_VERSION",
    "KNOWN_TRANSPORTS",
    "RESOLVER_KIND",
    "RESOLVER_PROFILE",
    "ResolverSchemaError",
    "assert_valid_resolver",
    "validate_resolver",
    "validate_resolver_issues",
]
