"""Platform resolver config — maps logical URI authorities to runtime targets."""

from .aliases import apply_uri_aliases
from .engine import resolve_uri
from .loader import apply_resolver_config, load_resolver_file, load_resolver_into_runtime
from .schema import ResolverSchemaError, assert_valid_resolver, validate_resolver, validate_resolver_issues, validate_resolver_issues
from .target_selector import target_profile

__all__ = [
    "apply_resolver_config",
    "apply_uri_aliases",
    "assert_valid_resolver",
    "load_resolver_file",
    "load_resolver_into_runtime",
    "resolve_uri",
    "ResolverSchemaError",
    "target_profile",
    "validate_resolver",
    "validate_resolver_issues",
]
