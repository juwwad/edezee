"""Validation for CLI arguments that reach the filesystem or the network.

The harness is driven by arguments a caller supplies, and it runs unattended, so
a mistyped or hostile value must be refused loudly instead of followed: an
``--out`` that escapes the results directory would overwrite an unrelated file,
and a ``--base-url`` pointing at an arbitrary host would make the runner issue
requests on someone else's behalf.
"""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlparse

LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


class UnsafeArgumentError(ValueError):
    """A CLI argument pointed outside the locations the harness allows."""


def default_output_roots(results_dir: Path) -> tuple[Path, ...]:
    """Where ``--out`` may write: the results directory, plus an opt-in root.

    Results belong in ``evaluation/results``. A caller that needs another
    location (the test suite writing to a temporary directory, say) names it in
    ``EVAL_OUTPUT_ROOT``. Nothing else is allowed, which is what stops a bad
    ``--out`` from reaching an unrelated file.
    """
    roots = [results_dir]
    override = os.environ.get("EVAL_OUTPUT_ROOT", "").strip()
    if override:
        roots.append(Path(override))
    return tuple(roots)


def resolve_output_path(
    raw: str | None,
    *,
    default: Path,
    roots: tuple[Path, ...],
) -> Path:
    """Resolve ``raw`` (or ``default``) and require it to stay inside ``roots``."""
    candidate = Path(raw).expanduser() if raw else default
    if not candidate.is_absolute():
        candidate = Path.cwd() / candidate
    resolved = candidate.resolve()

    allowed = tuple(root.resolve() for root in roots)
    if not any(root == resolved or root in resolved.parents for root in allowed):
        permitted = ", ".join(str(root) for root in allowed)
        raise UnsafeArgumentError(
            f"--out must stay inside one of [{permitted}], got {resolved}"
        )
    return resolved


def validate_base_url(raw: str) -> str:
    """Require an http(s) URL on a loopback host, or one explicitly allowed.

    The live mode drives a backend started from this repository, so loopback is
    the only host it needs. A remote host is allowed only when the operator names
    it in ``EVAL_ALLOWED_HOSTS`` (comma separated), which keeps a hostile
    ``--base-url`` from turning the runner into a request proxy.
    """
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"}:
        raise UnsafeArgumentError(
            f"--base-url must be http or https, got scheme {parsed.scheme or '(none)'!r}"
        )

    host = (parsed.hostname or "").lower()
    if not host:
        raise UnsafeArgumentError(f"--base-url has no host: {raw!r}")

    extra = {
        entry.strip().lower()
        for entry in os.environ.get("EVAL_ALLOWED_HOSTS", "").split(",")
        if entry.strip()
    }
    if host not in LOOPBACK_HOSTS and host not in extra:
        raise UnsafeArgumentError(
            f"--base-url host {host!r} is not loopback; list it in EVAL_ALLOWED_HOSTS "
            "to allow it"
        )
    return raw.rstrip("/")
