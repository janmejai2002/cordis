"""Unit tests for `cordis init` (`cordis/init_cmd.py`) and idempotent hook installers (`cordis/hooks.py`)."""
from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cordis.hooks import (
    CORDIS_CLAUDE_PRE_TOOL_CMD,
    CORDIS_CLAUDE_STOP_CMD,
    CORDIS_PRE_COMMIT_CMD,
    ensure_claude_settings_hooks,
    ensure_git_pre_commit_hook,
)
from cordis.init_cmd import DEFAULT_CORDIS_TOML, register_init_subcommand, run_init


class TestCordisInit(unittest.TestCase):
    def _init_git_repo(self, path: str) -> None:
        subprocess.run(
            ["git", "init"],
            cwd=path,
            check=True,
            capture_output=True,
        )

    def test_fresh_repo_init_creates_config_and_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            self._init_git_repo(td)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_init(repo_dir=td)
            out = buf.getvalue()

            self.assertEqual(rc, 0)
            self.assertIn("Next steps:", out)
            self.assertIn("cordis verify-git", out)

            toml_path = Path(td) / "cordis.toml"
            self.assertTrue(toml_path.is_file())
            toml_text = toml_path.read_text(encoding="utf-8")
            self.assertIn("exclude_paths", toml_text)
            self.assertIn("mar_threshold = 0.25", toml_text)
            self.assertIn("enabled_gates", toml_text)

            if sys.version_info >= (3, 11):
                import tomllib

                parsed = tomllib.loads(toml_text)
                self.assertEqual(parsed["mar_threshold"], 0.25)
                self.assertIsInstance(parsed["exclude_paths"], list)
                self.assertIn("gate1", parsed["enabled_gates"])

            pre_commit = Path(td) / ".git" / "hooks" / "pre-commit"
            self.assertTrue(pre_commit.is_file())
            pre_commit_text = pre_commit.read_text(encoding="utf-8")
            self.assertIn(CORDIS_PRE_COMMIT_CMD, pre_commit_text)

            claude_settings = Path(td) / ".claude" / "settings.json"
            self.assertTrue(claude_settings.is_file())
            data = json.loads(claude_settings.read_text(encoding="utf-8"))
            self.assertIn("hooks", data)
            self.assertEqual(len(data["hooks"]["PreToolUse"]), 1)
            self.assertEqual(len(data["hooks"]["Stop"]), 1)
            self.assertEqual(
                data["hooks"]["PreToolUse"][0]["hooks"][0]["command"],
                CORDIS_CLAUDE_PRE_TOOL_CMD,
            )
            self.assertEqual(
                data["hooks"]["Stop"][0]["hooks"][0]["command"],
                CORDIS_CLAUDE_STOP_CMD,
            )

    def test_dry_run_prints_plan_without_writing_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            self._init_git_repo(td)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_init(repo_dir=td, dry_run=True)
            out = buf.getvalue()

            self.assertEqual(rc, 0)
            self.assertIn("DRY RUN", out)
            self.assertIn("WOULD CREATED", out)
            self.assertFalse((Path(td) / "cordis.toml").exists())
            self.assertFalse((Path(td) / ".git" / "hooks" / "pre-commit").exists())
            self.assertFalse((Path(td) / ".claude" / "settings.json").exists())

    def test_idempotent_rerun_and_force_behavior(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            self._init_git_repo(td)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(run_init(repo_dir=td), 0)

            # Customize cordis.toml and verify second run does not overwrite it
            toml_path = Path(td) / "cordis.toml"
            custom_toml = 'mar_threshold = 0.40\nexclude_paths = ["vendor/"]\n'
            toml_path.write_text(custom_toml, encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc2 = run_init(repo_dir=td)
            out2 = buf.getvalue()

            self.assertEqual(rc2, 0)
            self.assertIn("UNCHANGED", out2)
            self.assertEqual(toml_path.read_text(encoding="utf-8"), custom_toml)

            # Hooks must not be duplicated
            pre_commit_text = (Path(td) / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")
            self.assertEqual(pre_commit_text.count(CORDIS_PRE_COMMIT_CMD), 1)

            claude_data = json.loads((Path(td) / ".claude" / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(len(claude_data["hooks"]["PreToolUse"]), 1)
            self.assertEqual(len(claude_data["hooks"]["Stop"]), 1)

            # --force overwrites cordis.toml while keeping hooks intact
            with redirect_stdout(io.StringIO()):
                rc3 = run_init(repo_dir=td, force=True)
            self.assertEqual(rc3, 0)
            self.assertEqual(toml_path.read_text(encoding="utf-8"), DEFAULT_CORDIS_TOML)

    def test_preserves_preexisting_claude_settings_and_git_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            self._init_git_repo(td)

            # Pre-existing git pre-commit hook
            pre_commit = Path(td) / ".git" / "hooks" / "pre-commit"
            pre_commit.parent.mkdir(parents=True, exist_ok=True)
            pre_commit.write_text("#!/usr/bin/env sh\necho 'user lint hook'\n", encoding="utf-8")

            # Pre-existing .claude/settings.json with user permissions and hooks
            claude_dir = Path(td) / ".claude"
            claude_dir.mkdir(parents=True, exist_ok=True)
            settings_path = claude_dir / "settings.json"
            existing_settings = {
                "permissions": {"allow": ["Bash(pytest:*)"]},
                "hooks": {
                    "PostToolUse": [
                        {
                            "matcher": "Edit",
                            "hooks": [{"type": "command", "command": "echo post-edit"}],
                        }
                    ],
                    "PreToolUse": [
                        {
                            "matcher": "Bash",
                            "hooks": [{"type": "command", "command": "echo user-pre-tool"}],
                        }
                    ],
                },
            }
            settings_path.write_text(json.dumps(existing_settings, indent=2), encoding="utf-8")

            with redirect_stdout(io.StringIO()):
                rc = run_init(repo_dir=td)
            self.assertEqual(rc, 0)

            # Verify user pre-commit hook preserved AND Cordis appended
            hook_text = pre_commit.read_text(encoding="utf-8")
            self.assertIn("echo 'user lint hook'", hook_text)
            self.assertIn(CORDIS_PRE_COMMIT_CMD, hook_text)

            # Verify user Claude settings preserved AND Cordis hooks merged
            merged = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(merged["permissions"], {"allow": ["Bash(pytest:*)"]})
            self.assertEqual(len(merged["hooks"]["PostToolUse"]), 1)
            self.assertEqual(len(merged["hooks"]["PreToolUse"]), 2)
            self.assertEqual(
                merged["hooks"]["PreToolUse"][0]["hooks"][0]["command"],
                "echo user-pre-tool",
            )
            self.assertEqual(
                merged["hooks"]["PreToolUse"][1]["hooks"][0]["command"],
                CORDIS_CLAUDE_PRE_TOOL_CMD,
            )
            self.assertEqual(len(merged["hooks"]["Stop"]), 1)

            # Re-running must remain idempotent
            with redirect_stdout(io.StringIO()):
                rc2 = run_init(repo_dir=td)
            self.assertEqual(rc2, 0)
            merged2 = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(merged2["hooks"]["PreToolUse"]), 2)
            self.assertEqual(len(merged2["hooks"]["Stop"]), 1)

    def test_malformed_claude_settings_returns_error_without_overwriting(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            claude_dir = Path(td) / ".claude"
            claude_dir.mkdir(parents=True, exist_ok=True)
            settings_path = claude_dir / "settings.json"
            broken_content = "{ not valid json"
            settings_path.write_text(broken_content, encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_init(repo_dir=td)
            self.assertEqual(rc, 1)
            self.assertEqual(settings_path.read_text(encoding="utf-8"), broken_content)

    def test_non_git_repo_and_no_hooks_flag(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Non-git dir skips git hook without creating .git
            action = ensure_git_pre_commit_hook(repo_dir=td)
            self.assertEqual(action.status, "skipped")
            self.assertFalse((Path(td) / ".git").exists())

            # install_hooks=False only writes cordis.toml
            with redirect_stdout(io.StringIO()):
                rc = run_init(repo_dir=td, install_hooks=False)
            self.assertEqual(rc, 0)
            self.assertTrue((Path(td) / "cordis.toml").is_file())
            self.assertFalse((Path(td) / ".claude" / "settings.json").exists())

    def test_register_init_subcommand_cli_wiring(self) -> None:
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="command")
        register_init_subcommand(sub)

        with tempfile.TemporaryDirectory() as td:
            args = parser.parse_args(["init", "--repo-dir", td, "--dry-run", "--no-hooks"])
            self.assertEqual(args.command, "init")
            self.assertTrue(args.dry_run)
            self.assertTrue(args.no_hooks)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
            self.assertFalse((Path(td) / "cordis.toml").exists())

    def test_ensure_claude_settings_hooks_preserves_legacy_string_entry(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            claude_dir = Path(td) / ".claude"
            claude_dir.mkdir(parents=True, exist_ok=True)
            settings_path = claude_dir / "settings.json"
            settings_path.write_text(
                json.dumps({"hooks": {"PreToolUse": "echo legacy-hook"}}),
                encoding="utf-8",
            )
            res = ensure_claude_settings_hooks(repo_dir=td)
            self.assertEqual(res.status, "updated")
            merged = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(merged["hooks"]["PreToolUse"][0], "echo legacy-hook")
            self.assertEqual(len(merged["hooks"]["PreToolUse"]), 2)


if __name__ == "__main__":
    unittest.main()
