"""Regression tests for Gate 0A (forge_guard), Gate 0C (policy_guard), and Skill Audit (skill_compiler) fail-closed paths.

Covers P0 audit findings #13, #15, and #16:
- #13: inspect_git_actor marks unreadable/missing git actor as unknown (is_unknown=True, is_bot=None)
  and prints WARN/SKIPPED; audit_forge_guard / audit_current_environment fail closed on unknown actor,
  unapproved bot commits, and invalid/missing/malformed Cordis-Attestation trailers.
- #15: audit_repository_policy fails closed (BLOCKED_POLICY) and prints WARN/SKIPPED on missing
  repo_path, unreadable governance files/dirs, unreadable .git/config, and unreadable .git/hooks/pre-commit.
- #16: audit_skill_manifests fails closed (clean=False, passed=False) and prints WARN/SKIPPED on missing
  repo_dir, file-as-repo_dir, and unreadable skill/rule manifests or directories.
"""
from __future__ import annotations

import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from cordis.cli import run_check_policy_cli, run_verify_git
from cordis.forge_guard import (
    GitActorInfo,
    audit_current_environment,
    audit_forge_guard,
    compute_diff_attestation_digest,
    inspect_git_actor,
)
from cordis.git_diff import GitDiffReport, ModifiedFunction
from cordis.policy_guard import audit_repository_policy
from cordis.skill_compiler import audit_skill_manifests, compile_agent_skill_manifests


def _init_git_repo(repo: Path, name: str = "Human Dev", email: str = "human@example.com") -> None:
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", name], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", email], cwd=repo, check=True, capture_output=True)


class TestFinding13ForgeGuardFailClosed(unittest.TestCase):
    """Finding #13: Gate 0A must not default unknown/unapproved actors to a clean PASS."""

    def test_inspect_git_actor_missing_repo_or_unborn_head_marks_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            non_git = Path(td) / "not_a_repo"
            non_git.mkdir()
            buf = io.StringIO()
            with redirect_stdout(buf):
                actor = inspect_git_actor(repo_dir=non_git, ref="HEAD")
            out = buf.getvalue()
            self.assertTrue(actor.is_unknown)
            self.assertIsNone(actor.is_bot)
            self.assertIsNotNone(actor.error)
            self.assertEqual(actor.author_name, "unknown")
            self.assertIn("WARN", out)
            self.assertIn("SKIPPED", out)

        with tempfile.TemporaryDirectory() as td:
            empty_repo = Path(td)
            _init_git_repo(empty_repo)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                actor2 = inspect_git_actor(repo_dir=empty_repo, ref="HEAD")
            self.assertTrue(actor2.is_unknown)
            self.assertIsNone(actor2.is_bot)
            self.assertIn("WARN", buf2.getvalue())

    def test_inspect_git_actor_timeout_and_missing_git_binary_mark_unknown(self) -> None:
        with mock.patch(
            "cordis.forge_guard.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["git", "log"], timeout=10),
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                actor = inspect_git_actor(repo_dir=".", ref="HEAD")
            self.assertTrue(actor.is_unknown)
            self.assertIsNone(actor.is_bot)
            self.assertIn("timed out", actor.error or "")
            self.assertIn("WARN", buf.getvalue())

        with mock.patch(
            "cordis.forge_guard.subprocess.run",
            side_effect=FileNotFoundError("git not found"),
        ):
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                actor2 = inspect_git_actor(repo_dir=".", ref="HEAD")
            self.assertTrue(actor2.is_unknown)
            self.assertIsNone(actor2.is_bot)
            self.assertIn("FileNotFoundError", actor2.error or "")
            self.assertIn("SKIPPED", buf2.getvalue())

    def test_unknown_actor_fails_closed_in_audit_and_verify_git(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_git_repo(repo)
            # Unborn HEAD + unknown actor in audit_current_environment
            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = audit_current_environment(repo_dir=repo)
            out = buf.getvalue()
            self.assertFalse(rep.passed)
            self.assertTrue(rep.metadata.get("actor_unknown"))
            self.assertTrue(any("UNKNOWN_ACTOR" in v for v in rep.violations))
            self.assertTrue(any("WARN" in w or "SKIPPED" in w for w in rep.warnings))
            self.assertIn("WARN", out)
            self.assertIn("SKIPPED", out)

            # verify-git on an unborn-HEAD repo with mocked diff must fail closed and NOT print Forge Guard PASS
            (repo / "mod.py").write_text("def f(x):\n    return x + 1\n", encoding="utf-8")
            (repo / "test_mod.py").write_text("def test_f():\n    assert f(1) == 2\n", encoding="utf-8")
            fake_diff = GitDiffReport(
                base_ref="HEAD",
                target_ref=None,
                source_files=["mod.py"],
                test_files=["test_mod.py"],
                modified_functions=[ModifiedFunction(name="f", file_path="mod.py", lineno=1, end_lineno=2, is_test=False)],
            )
            buf_cli = io.StringIO()
            with mock.patch("cordis.cli.extract_git_diff", return_value=fake_diff), redirect_stdout(buf_cli):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            cli_out = buf_cli.getvalue()
            self.assertEqual(rc, 1)
            self.assertIn("[Forge Guard] ❌ FAIL", cli_out)
            self.assertNotIn("Human dual-custody or verified actor signature", cli_out)

            rep_direct = audit_forge_guard(actor_info=GitActorInfo(
                author_name="unknown",
                author_email="unknown@unknown.com",
                committer_name="unknown",
                committer_email="unknown@unknown.com",
                is_bot=None,
                is_unknown=True,
                error="unborn HEAD",
            ))
            self.assertFalse(rep_direct.passed)

    def test_bot_commit_without_human_approval_fails_closed_in_verify_git(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_git_repo(repo, name="dependabot[bot]", email="49699333+dependabot[bot]@users.noreply.github.com")
            (repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (repo / "test_calc.py").write_text(
                "from calc import add\ndef test_add():\n    assert add(1, 2) == 3\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "bot commit"], cwd=repo, check=True, capture_output=True)

            # Working tree modification on top of bot-authored HEAD without human approval
            (repo / "calc.py").write_text("def add(a, b):\n    return a + b + 0\n", encoding="utf-8")

            env_clean = {
                k: v
                for k, v in os.environ.items()
                if k not in ("CORDIS_REVIEW_STATE", "PR_REVIEW_STATE", "GITHUB_REVIEW_STATE", "CORDIS_REVIEWER", "PR_REVIEWER")
            }
            with mock.patch.dict(os.environ, env_clean, clear=True):
                rep = audit_current_environment(repo_dir=repo)
                self.assertFalse(rep.passed)
                self.assertTrue(rep.is_bot_authored)
                self.assertTrue(any("BOT_UNVERIFIED_DUAL_CUSTODY" in v for v in rep.violations))

                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
                out = buf.getvalue()
                self.assertEqual(rc, 1)
                self.assertIn("[Forge Guard] ❌ FAIL", out)
                self.assertNotIn("Human dual-custody or verified actor signature", out)

    def test_attestation_trailer_verification_and_case_insensitive_review_state(self) -> None:
        digest = compute_diff_attestation_digest({"mod.py::fn": "¶mod.py#0123456789abcdef"}, 1.0)
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_git_repo(repo, name="Alice Dev", email="alice@example.com")
            (repo / "mod.py").write_text("def fn(x):\n    return x\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", f"feat: update\n\nCordis-Attestation: ¶{digest}"],
                cwd=repo,
                check=True,
                capture_output=True,
            )

            actor = inspect_git_actor(repo_dir=repo, ref="HEAD")
            self.assertFalse(actor.is_unknown)
            self.assertIn(digest, actor.commit_message)

            rep_ok = audit_current_environment(repo_dir=repo, expected_digest=digest)
            self.assertTrue(rep_ok.passed)
            self.assertTrue(rep_ok.metadata.get("has_attestation_trailer"))

            rep_bad = audit_current_environment(repo_dir=repo, expected_digest="deadbeefcafebabe")
            self.assertFalse(rep_bad.passed)
            self.assertTrue(any("INVALID_ATTESTATION_TRAILER" in v for v in rep_bad.violations))

        # Malformed Cordis-Attestation trailer fails closed even without expected_digest
        malformed_actor = GitActorInfo(
            author_name="Alice Dev",
            author_email="alice@example.com",
            committer_name="Alice Dev",
            committer_email="alice@example.com",
            commit_message="feat: update\n\nCordis-Attestation: not-a-hex-digest",
            is_bot=False,
        )
        rep_malformed = audit_forge_guard(actor_info=malformed_actor)
        self.assertFalse(rep_malformed.passed)
        self.assertTrue(any("MALFORMED_ATTESTATION_TRAILER" in v for v in rep_malformed.violations))

        # Lowercase review_state="approved" must still block self-approval
        rep_lower = audit_forge_guard(pr_author="alice", reviewer="alice", review_state="approved")
        self.assertFalse(rep_lower.passed)
        self.assertTrue(rep_lower.is_self_approved)


class TestFinding15PolicyGuardFailClosed(unittest.TestCase):
    """Finding #15: Gate 0C must fail closed when repo_path is missing or files are unreadable."""

    def test_missing_repo_and_file_target_fail_closed_and_cli_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "missing_repo_xyz"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = audit_repository_policy(missing)
            self.assertEqual(rep.status, "BLOCKED_POLICY")
            self.assertIn("WARN", buf.getvalue())
            self.assertIn("SKIPPED", buf.getvalue())
            self.assertTrue(any("POLICY_AUDIT_ERROR" in c for c in rep.citations))

            buf_cli = io.StringIO()
            with redirect_stdout(buf_cli):
                rc = run_check_policy_cli(str(missing))
            self.assertEqual(rc, 1)
            self.assertIn("BLOCKED_POLICY", buf_cli.getvalue())
            self.assertNotIn("STATUS: PERMITTED", buf_cli.getvalue())

    def test_unreadable_governance_file_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            contrib = repo / "CONTRIBUTING.md"
            contrib.write_text("Some rules", encoding="utf-8")

            orig_read_text = Path.read_text

            def _deny_contrib(self_path: Path, *args, **kwargs):
                if self_path.name == "CONTRIBUTING.md":
                    raise PermissionError("Access denied")
                return orig_read_text(self_path, *args, **kwargs)

            buf = io.StringIO()
            with mock.patch.object(Path, "read_text", _deny_contrib), redirect_stdout(buf):
                rep = audit_repository_policy(repo)
            self.assertEqual(rep.status, "BLOCKED_POLICY")
            self.assertTrue(any("UNREADABLE_GOVERNANCE_FILE" in c for c in rep.citations))
            self.assertIn("WARN", buf.getvalue())
            self.assertIn("SKIPPED", buf.getvalue())

    def test_unreadable_governance_directory_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            gh_dir = repo / ".github"
            gh_dir.mkdir()

            orig_iterdir = Path.iterdir

            def _deny_gh_dir(self_path: Path):
                if self_path.name == ".github":
                    raise PermissionError("Cannot list .github")
                return orig_iterdir(self_path)

            buf = io.StringIO()
            with mock.patch.object(Path, "iterdir", _deny_gh_dir), redirect_stdout(buf):
                rep = audit_repository_policy(repo)
            self.assertEqual(rep.status, "BLOCKED_POLICY")
            self.assertTrue(any("UNREADABLE_GOVERNANCE_DIR" in c for c in rep.citations))
            self.assertIn("WARN", buf.getvalue())

    def test_unreadable_git_config_and_hook_stat_error_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            git_dir = repo / ".git"
            (git_dir / "hooks").mkdir(parents=True)
            cfg = git_dir / "config"
            cfg.write_text("[core]\n\trepositoryformatversion = 0\n", encoding="utf-8")

            orig_read_text = Path.read_text

            def _deny_git_config(self_path: Path, *args, **kwargs):
                # Resolve symlinks and normalize case: macOS /var -> /private/var and
                # Windows 8.3/case differences would otherwise bypass this simulation.
                same_file = os.path.normcase(os.path.realpath(str(self_path))) == os.path.normcase(
                    os.path.realpath(str(cfg))
                )
                if same_file:
                    raise PermissionError("Cannot read .git/config")
                return orig_read_text(self_path, *args, **kwargs)

            with mock.patch("configparser.ConfigParser.read", return_value=[]):
                with mock.patch.object(Path, "read_text", _deny_git_config):
                    buf = io.StringIO()
                    with redirect_stdout(buf):
                        rep = audit_repository_policy(repo)
                    self.assertEqual(rep.status, "BLOCKED_POLICY")
                    self.assertTrue(any("UNREADABLE_GIT_CONFIG" in c for c in rep.citations))
                    self.assertIn("WARN", buf.getvalue())

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            hooks_dir = repo / ".git" / "hooks"
            hooks_dir.mkdir(parents=True)
            hook_file = hooks_dir / "pre-commit"
            hook_file.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")

            with mock.patch("cordis.policy_guard.os.path.getsize", side_effect=OSError("stat failed")):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rep = audit_repository_policy(repo)
                self.assertEqual(rep.status, "BLOCKED_POLICY")
                self.assertTrue(any("UNREADABLE_GIT_HOOK" in c for c in rep.citations))
                self.assertIn("WARN", buf.getvalue())


class TestFinding16SkillAuditFailClosed(unittest.TestCase):
    """Finding #16: audit_skill_manifests must fail closed on missing repo_dir or unreadable files."""

    def test_missing_or_non_directory_repo_dir_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "no_such_repo"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = audit_skill_manifests(missing)
            self.assertFalse(rep.clean)
            self.assertFalse(rep.passed)
            self.assertIsNotNone(rep.error)
            self.assertTrue(any(f.rule == "audit_error_missing_repo" for f in rep.findings))
            self.assertIn("WARN", buf.getvalue())
            self.assertIn("SKIPPED", buf.getvalue())

            file_target = Path(td) / "plain.txt"
            file_target.write_text("hi", encoding="utf-8")
            rep_file = audit_skill_manifests(file_target)
            self.assertFalse(rep_file.clean)
            self.assertFalse(rep_file.passed)

    def test_unreadable_skill_manifest_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            compile_agent_skill_manifests(repo)

            orig_read_text = Path.read_text

            def _deny_skill(self_path: Path, *args, **kwargs):
                if self_path.name.lower() == "skill.md":
                    raise PermissionError("Permission denied")
                return orig_read_text(self_path, *args, **kwargs)

            buf = io.StringIO()
            with mock.patch.object(Path, "read_text", _deny_skill), redirect_stdout(buf):
                rep = audit_skill_manifests(repo)
            self.assertFalse(rep.clean)
            self.assertFalse(rep.passed)
            self.assertIsNotNone(rep.error)
            self.assertTrue(any(f.rule == "audit_error_unreadable_file" for f in rep.findings))
            self.assertIn("WARN", buf.getvalue())
            self.assertIn("SKIPPED", buf.getvalue())

    def test_unreadable_skills_directory_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            compile_agent_skill_manifests(repo)

            with mock.patch.object(Path, "rglob", side_effect=PermissionError("Cannot traverse")):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rep = audit_skill_manifests(repo)
                self.assertFalse(rep.clean)
                self.assertFalse(rep.passed)
                self.assertTrue(any(f.rule == "audit_error_unreadable_dir" for f in rep.findings))
                self.assertIn("WARN", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
