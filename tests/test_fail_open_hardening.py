"""Regression tests for Phase A fail-open hardening.

Covers verify-git no-code-diff / syntax-error verdicts, stop-hook fail-closed
behavior on git errors and deleted test files, and firewall blocking of
undecodable encoded commands and indirect base64 exec.
"""
from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from cordis.cli import run_verify_git
from cordis.git_diff import GitDiffReport, ModifiedFunction
from cordis.hooks import audit_pre_tool_use_command, run_stop_hook_prosecutor
from cordis.mutator import _is_mutation_unsafe, run_in_memory_mutation_gate


def _init_repo(repo: Path) -> None:
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Dev"], cwd=repo, check=True, capture_output=True)


class TestVerifyGitFailOpen(unittest.TestCase):
    def test_nocode_diff_reports_skipped_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "README.md").write_text("hello\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)
            (repo / "README.md").write_text("hello world\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn("SKIPPED", out)
            self.assertNotIn("ALL GATES PASSED", out)

    def test_syntax_error_marks_verification_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod.py").write_text("def f():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)
            # Introduce a syntax error in the working tree.
            (repo / "mod.py").write_text("def f(:\n    return 1\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out = buf.getvalue()
            self.assertEqual(rc, 1)
            self.assertIn("SKIPPED", out)
            self.assertIn("syntax error", out.lower())


class TestStopHookFailOpen(unittest.TestCase):
    def test_git_diff_exception_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod.py").write_text("def f():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)
            with mock.patch("cordis.hooks.extract_git_diff", side_effect=RuntimeError("git boom")):
                err = io.StringIO()
                with redirect_stderr(err):
                    rc = run_stop_hook_prosecutor(repo_dir=str(repo))
            self.assertEqual(rc, 2)
            self.assertIn("refusing to attest", err.getvalue())

    def test_deleted_test_file_is_skipped_not_passed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod.py").write_text("def f():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=repo, check=True, capture_output=True)

            fake = GitDiffReport(
                base_ref="HEAD",
                target_ref=None,
                source_files=["mod.py"],
                test_files=["gone_test.py"],
                modified_functions=[ModifiedFunction("f", "mod.py", 1, 2, False)],
                raw_diff="diff --git a/mod.py b/mod.py\n",
            )
            buf = io.StringIO()
            with mock.patch("cordis.hooks.extract_git_diff", return_value=fake):
                with redirect_stdout(buf):
                    rc = run_stop_hook_prosecutor(repo_dir=str(repo))
            out = buf.getvalue()
            self.assertIn("SKIPPED", out)
            att = repo / ".cordis_attestation.json"
            self.assertTrue(att.exists())
            self.assertEqual(json.loads(att.read_text(encoding="utf-8"))["status"], "SKIPPED")


class TestFirewallFailOpen(unittest.TestCase):
    def test_malformed_encoded_command_blocked(self) -> None:
        dec = audit_pre_tool_use_command("powershell -EncodedCommand !!!not-base64!!!")
        self.assertFalse(dec.allowed)

    def test_indirect_b64decode_exec_blocked(self) -> None:
        dec = audit_pre_tool_use_command('python -c "import base64; exec(base64.b64decode(x))"')
        self.assertFalse(dec.allowed)


class TestMutationUnsafeGuard(unittest.TestCase):
    def test_side_effectful_function_is_flagged_and_skipped(self) -> None:
        src = "import subprocess\ndef deploy():\n    subprocess.run(['git', 'status'])\n    return True\n"
        reason = _is_mutation_unsafe(src, "deploy")
        self.assertIn("subprocess", reason)
        rep = run_in_memory_mutation_gate(
            src, "def test_deploy():\n    assert True\n", target_function="deploy"
        )
        self.assertIn("side-effectful", rep.error)
        self.assertEqual(rep.total_mutants, 0)

    def test_orchestrator_entrypoint_is_flagged(self) -> None:
        reason = _is_mutation_unsafe("def run_verify_git():\n    return 0\n", "run_verify_git")
        self.assertIn("run_verify_git", reason)

    def test_pure_function_is_not_flagged(self) -> None:
        self.assertIsNone(_is_mutation_unsafe("def add(a, b):\n    return a + b\n", "add"))


if __name__ == "__main__":
    unittest.main()
