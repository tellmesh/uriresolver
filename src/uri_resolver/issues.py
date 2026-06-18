"""Structured validation issues for UriRuntime Resolver v1."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

IssueSeverity = Literal["error", "warning"]


@dataclass(frozen=True)
class ResolverIssue:
    code: str
    severity: IssueSeverity
    message: str
    path: str | None = None


def has_errors(issues: list[ResolverIssue]) -> bool:
    return any(i.severity == "error" for i in issues)


__all__ = ["IssueSeverity", "ResolverIssue", "has_errors"]
