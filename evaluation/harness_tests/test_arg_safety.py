"""Tests for the harness argument guards.

Both evaluation scripts take ``--out`` and ``--base-url`` from whoever invokes
them, and they run unattended in CI and in review runs. SonarCloud flagged the
unguarded sinks (``pythonsecurity:S8707`` on both ``--out`` writes,
``pythonsecurity:S8703`` on the live-mode request). These tests pin the guards
that replace them: a results path must stay inside a directory the harness
writes to, and a live run must talk to a loopback host unless one is named.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

EVALUATION_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = EVALUATION_DIR.parent
RESULTS_DIR = EVALUATION_DIR / "results"

sys.path.insert(0, str(EVALUATION_DIR))

from arg_safety import (  # noqa: E402
    UnsafeArgumentError,
    default_output_roots,
    resolve_output_path,
    validate_base_url,
)


def resolve(raw: str | None) -> Path:
    return resolve_output_path(
        raw,
        default=RESULTS_DIR / "eval_results.json",
        roots=default_output_roots(RESULTS_DIR),
    )


class TestOutputPath:
    def test_default_is_the_results_artifact(self):
        assert resolve(None) == (RESULTS_DIR / "eval_results.json").resolve()

    def test_relative_path_inside_results_is_accepted(self):
        assert resolve("evaluation/results/eval_results_live.json") == (
            RESULTS_DIR / "eval_results_live.json"
        ).resolve()

    def test_absolute_path_inside_results_is_accepted(self):
        target = RESULTS_DIR / "baseline.json"
        assert resolve(str(target)) == target.resolve()

    def test_named_root_is_accepted(self, monkeypatch, tmp_path):
        monkeypatch.setenv("EVAL_OUTPUT_ROOT", str(tmp_path))
        target = tmp_path / "results.json"
        assert resolve(str(target)) == target.resolve()

    def test_temporary_directory_is_refused_when_not_named(self, monkeypatch, tmp_path):
        monkeypatch.delenv("EVAL_OUTPUT_ROOT", raising=False)
        with pytest.raises(UnsafeArgumentError, match="--out must stay inside"):
            resolve(str(tmp_path / "results.json"))

    @pytest.mark.parametrize(
        "raw",
        [
            "evaluation/results/../../../etc/passwd",
            "/etc/passwd",
            str(RESULTS_DIR.parent / "cases" / "test_cases.json"),
            str(RESULTS_DIR) + "-elsewhere/results.json",
        ],
    )
    def test_escape_is_refused(self, raw):
        with pytest.raises(UnsafeArgumentError, match="--out must stay inside"):
            resolve(raw)


class TestBaseUrl:
    @pytest.mark.parametrize(
        "url",
        ["http://localhost:8000", "http://127.0.0.1:8000/", "https://[::1]:8443"],
    )
    def test_loopback_is_accepted(self, url):
        assert validate_base_url(url) == url.rstrip("/")

    @pytest.mark.parametrize(
        "url",
        ["file:///etc/passwd", "ftp://localhost/x", "http://169.254.169.254/latest", "localhost:8000"],
    )
    def test_scheme_or_host_outside_policy_is_refused(self, url):
        with pytest.raises(UnsafeArgumentError):
            validate_base_url(url)

    def test_named_host_is_accepted_when_allowlisted(self, monkeypatch):
        monkeypatch.setenv("EVAL_ALLOWED_HOSTS", "staging.example.test, other.example.test")
        assert validate_base_url("https://staging.example.test") == "https://staging.example.test"


def run_script(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )


class TestScriptsRefuseUnsafeArguments:
    """The guards must run before the script touches the filesystem or network."""

    def test_run_eval_refuses_an_escaping_out_path(self):
        outside = REPO_ROOT.parent / "escaped-eval-results.json"
        proc = run_script(
            str(EVALUATION_DIR / "run_eval.py"), "--mode", "mock", "--out", str(outside),
        )
        assert proc.returncode == 2, proc.stderr
        assert "--out must stay inside" in proc.stderr
        assert not outside.exists()

    def test_run_eval_refuses_a_remote_base_url(self):
        proc = run_script(
            str(EVALUATION_DIR / "run_eval.py"), "--mode", "live",
            "--base-url", "http://169.254.169.254",
        )
        assert proc.returncode == 2, proc.stderr
        assert "--base-url host" in proc.stderr

    def test_baseline_refuses_an_escaping_out_path(self):
        outside = REPO_ROOT.parent / "escaped-baseline-results.json"
        proc = run_script(
            str(EVALUATION_DIR / "baseline.py"), "--out", str(outside),
        )
        assert proc.returncode == 2, proc.stderr
        assert "--out must stay inside" in proc.stderr
        assert not outside.exists()
