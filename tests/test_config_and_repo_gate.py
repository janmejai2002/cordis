"""Unit and integration tests for cordis.toml config loading, verify-git wiring, and repo mutation gate."""
from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from cordis.cli import (
    _is_pytest_available,
    _resolve_repo_mutation_target,
    main,
    run_verify_git,
)
from cordis.config import (
    DEFAULT_ENABLED_GATES,
    CordisConfig,
    _parse_toml_fallback,
    load_config,
    normalize_gate_name,
)


def _init_git_repo(repo: Path) -> None:
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Dev User"], cwd=repo, check=True, capture_output=True)


def _git_commit_all(repo: Path, msg: str) -> None:
    subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", msg], cwd=repo, check=True, capture_output=True)


class TestCordisConfig(unittest.TestCase):
    def test_defaults_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = load_config(tmpdir)
            self.assertEqual(cfg.exclude_paths, [])
            self.assertEqual(cfg.mar_threshold, 0.25)
            self.assertIsNone(cfg.test_command)
            self.assertEqual(cfg.enabled_gates, list(DEFAULT_ENABLED_GATES))
            self.assertIsNone(cfg.config_path)

    def test_loads_top_level_toml(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            toml_path = Path(tmpdir) / "cordis.toml"
            toml_path.write_text(
                'exclude_paths = ["migrations/*", "vendor/"]\n'
                "mar_threshold = 0.4\n"
                'test_command = ["pytest", "tests/unit", "-q"]\n'
                'enabled_gates = ["Gate 1", "mutation"]\n',
                encoding="utf-8",
            )
            cfg = load_config(tmpdir)
            self.assertEqual(cfg.exclude_paths, ["migrations/*", "vendor/"])
            self.assertAlmostEqual(cfg.mar_threshold, 0.4)
            self.assertEqual(cfg.test_command, ["pytest", "tests/unit", "-q"])
            self.assertEqual(cfg.enabled_gates, ["gate1", "gate2"])
            self.assertTrue(cfg.is_gate_enabled("gate1"))
            self.assertTrue(cfg.is_gate_enabled("gate2"))
            self.assertFalse(cfg.is_gate_enabled("gate0"))
            self.assertFalse(cfg.is_gate_enabled("gate3a"))
            self.assertEqual(cfg.config_path, str(toml_path))

    def test_loads_cordis_section_and_string_test_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "cordis.toml").write_text(
                "[cordis]\n"
                'exclude_paths = ["generated/*.py"]\n'
                "mar_threshold = 0.15\n"
                'test_command = "pytest -k fast"\n'
                'enabled_gates = ["gate0", "gate1"]\n',
                encoding="utf-8",
            )
            cfg = load_config(tmpdir)
            self.assertEqual(cfg.exclude_paths, ["generated/*.py"])
            self.assertAlmostEqual(cfg.mar_threshold, 0.15)
            self.assertEqual(cfg.test_command, ["pytest", "-k", "fast"])
            self.assertEqual(cfg.enabled_gates, ["gate0", "gate1"])

    def test_python310_fallback_parser(self) -> None:
        raw = (
            "# Header comment\n"
            "exclude_paths = [\n"
            '  "migrations/*", # inline comment\n'
            '  "vendor/",\n'
            "]\n"
            "mar_threshold = 0.30\n"
            'test_command = ["pytest", "-q"]\n'
            "[cordis]\n"
            'enabled_gates = ["gate1", "gate2"]\n'
        )
        parsed = _parse_toml_fallback(raw)
        self.assertEqual(parsed["exclude_paths"], ["migrations/*", "vendor/"])
        self.assertAlmostEqual(parsed["mar_threshold"], 0.30)
        self.assertEqual(parsed["test_command"], ["pytest", "-q"])
        self.assertEqual(parsed["cordis"]["enabled_gates"], ["gate1", "gate2"])

    def test_malformed_toml_falls_back_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "cordis.toml").write_text("exclude_paths = [unclosed\n", encoding="utf-8")
            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                cfg = load_config(tmpdir)
            self.assertEqual(cfg.exclude_paths, [])
            self.assertEqual(cfg.mar_threshold, 0.25)
            self.assertIn("Failed to parse", err_buf.getvalue())

    def test_is_excluded_patterns(self) -> None:
        cfg = CordisConfig(
            exclude_paths=[
                "migrations/*",
                "vendor/",
                "generated/**/*.py",
                "exact_file.py",
            ]
        )
        self.assertTrue(cfg.is_excluded("migrations/0001_init.py"))
        self.assertTrue(cfg.is_excluded("vendor/pkg/mod.py"))
        self.assertTrue(cfg.is_excluded("vendor\\pkg\\mod.py"))
        self.assertTrue(cfg.is_excluded("generated/foo.py"))
        self.assertTrue(cfg.is_excluded("generated/sub/foo.py"))
        self.assertTrue(cfg.is_excluded("exact_file.py"))
        self.assertFalse(cfg.is_excluded("src/app.py"))

    def test_normalize_gate_name(self) -> None:
        self.assertEqual(normalize_gate_name("Gate 0"), "gate0")
        self.assertEqual(normalize_gate_name("forge"), "gate0")
        self.assertEqual(normalize_gate_name("tampering"), "gate1")
        self.assertEqual(normalize_gate_name("mutation"), "gate2")
        self.assertEqual(normalize_gate_name("Gate_3A"), "gate3a")


class TestVerifyGitConfigAndRepoGate(unittest.TestCase):
    def test_resolve_repo_mutation_target_parses_test_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "custom_tests").mkdir()
            (root / "custom_tests" / "test_math.py").write_text("def test_ok(): assert True\n", encoding="utf-8")

            target = _resolve_repo_mutation_target(
                repo_dir=tmpdir,
                src_file="math_mod.py",
                py_test_files=[],
                discovered_test_files=[],
                test_command=["uv", "run", "python", "-m", "pytest", "custom_tests/test_math.py", "-k", "test_ok"],
            )
            self.assertEqual(target, ("custom_tests/test_math.py", ["-x", "-k", "test_ok"]))

    def test_resolve_repo_mutation_target_prefers_stem_match_and_fail_fast(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = _resolve_repo_mutation_target(
                repo_dir=tmpdir,
                src_file="cordis/config.py",
                py_test_files=["tests/test_cordis.py", "tests/test_config_and_repo_gate.py", "tests/test_init_cmd.py"],
                discovered_test_files=[],
                test_command=None,
            )
            self.assertEqual(target, ("tests/test_config_and_repo_gate.py", ["-x"]))

            exact_target = _resolve_repo_mutation_target(
                repo_dir=tmpdir,
                src_file="cordis/init_cmd.py",
                py_test_files=["tests/test_cordis.py", "tests/test_init_cmd.py"],
                discovered_test_files=[],
                test_command=None,
            )
            self.assertEqual(exact_target, ("tests/test_init_cmd.py", ["-x"]))

    def test_verify_git_respects_exclude_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            _init_git_repo(repo)

            (repo / "cordis.toml").write_text('exclude_paths = ["generated/*"]\n', encoding="utf-8")
            (repo / "generated").mkdir()
            (repo / "generated" / "mod.py").write_text("def f(x):\n    return x + 1\n", encoding="utf-8")
            (repo / "generated" / "test_mod.py").write_text(
                "from generated.mod import f\ndef test_f():\n    assert f(1) == 2\n",
                encoding="utf-8",
            )
            _git_commit_all(repo, "base")

            # Tamper with excluded files (weakened assertion)
            (repo / "generated" / "mod.py").write_text("def f(x):\n    return x + 2\n", encoding="utf-8")
            (repo / "generated" / "test_mod.py").write_text(
                "from generated.mod import f\ndef test_f():\n    assert f(1) is not None\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            self.assertEqual(rc, 0, f"Excluded files should not block verify-git:\n{buf.getvalue()}")
            self.assertIn("No Python", buf.getvalue())

    def test_verify_git_respects_enabled_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            _init_git_repo(repo)

            # Disable gate1, gate2, gate3a -> only gate0 enabled
            (repo / "cordis.toml").write_text('enabled_gates = ["gate0"]\n', encoding="utf-8")
            (repo / "calc.py").write_text("def add(x: int) -> int:\n    return x + 1\n", encoding="utf-8")
            (repo / "test_calc.py").write_text(
                "from calc import add\ndef test_add():\n    assert add(2) == 3\n",
                encoding="utf-8",
            )
            _git_commit_all(repo, "base")

            # Introduce hollow assertion that would fail Gate 1 & Gate 2 if enabled
            (repo / "test_calc.py").write_text(
                "from calc import add\ndef test_add():\n    assert add(2) is not None\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out = buf.getvalue()
            self.assertEqual(rc, 0, f"Disabled gates should not block:\n{out}")
            self.assertIn("[Gate 1 Test-Tampering] ⚪ SKIPPED", out)
            self.assertIn("[Gate 2 Mutation] ⚪ SKIPPED", out)
            self.assertIn("[Gate 3A Differential Fuzzing] ⚪ SKIPPED", out)

    def test_verify_git_uses_repo_mutation_gate_with_tests_dir(self) -> None:
        if not _is_pytest_available():
            self.skipTest("pytest not installed in current interpreter")

        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            _init_git_repo(repo)

            (repo / "pkg").mkdir()
            (repo / "pkg" / "__init__.py").write_text("", encoding="utf-8")
            (repo / "pkg" / "calc.py").write_text(
                "def compute_fee(amount: int) -> int:\n"
                "    if amount > 100:\n"
                "        return amount + 10\n"
                "    return amount\n",
                encoding="utf-8",
            )
            (repo / "tests").mkdir()
            (repo / "tests" / "test_calc.py").write_text(
                "from pkg.calc import compute_fee\n"
                "def test_compute_fee():\n"
                "    assert compute_fee(100) == 100\n"
                "    assert compute_fee(101) == 111\n"
                "    assert compute_fee(50) == 50\n",
                encoding="utf-8",
            )
            _git_commit_all(repo, "base")

            # Modify source with a genuine change and strong test
            new_src = (
                "def compute_fee(amount: int) -> int:\n"
                "    if amount > 100:\n"
                "        return amount + 20\n"
                "    return amount\n"
            )
            (repo / "pkg" / "calc.py").write_text(new_src, encoding="utf-8")
            (repo / "tests" / "test_calc.py").write_text(
                "from pkg.calc import compute_fee\n"
                "def test_compute_fee():\n"
                "    assert compute_fee(100) == 100\n"
                "    assert compute_fee(101) == 121\n"
                "    assert compute_fee(50) == 50\n",
                encoding="utf-8",
            )
            # Disable gate3a since behavior intentionally changed from +10 to +20
            (repo / "cordis.toml").write_text('enabled_gates = ["gate0", "gate1", "gate2"]\n', encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out = buf.getvalue()
            self.assertEqual(rc, 0, f"Strong repo test should kill all mutants:\n{out}")
            self.assertIn("run_repo_mutation_gate", out)
            # Source file must be restored verbatim after mutation
            self.assertEqual((repo / "pkg" / "calc.py").read_text(encoding="utf-8"), new_src)

            # Now weaken the test to a hollow assertion so mutants survive (disable gate1 to isolate Gate 2)
            (repo / "cordis.toml").write_text('enabled_gates = ["gate0", "gate2"]\n', encoding="utf-8")
            (repo / "tests" / "test_calc.py").write_text(
                "from pkg.calc import compute_fee\n"
                "def test_compute_fee():\n"
                "    assert compute_fee(50) is not None\n",
                encoding="utf-8",
            )
            buf_fail = io.StringIO()
            with redirect_stdout(buf_fail):
                rc_fail = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out_fail = buf_fail.getvalue()
            self.assertEqual(rc_fail, 1, f"Weak repo test should fail Gate 2:\n{out_fail}")
            self.assertIn("run_repo_mutation_gate", out_fail)
            self.assertIn("Surviving mutant", out_fail)
            self.assertEqual((repo / "pkg" / "calc.py").read_text(encoding="utf-8"), new_src)

    def test_verify_git_uses_repo_mutation_gate_with_test_command_without_tests_dir(self) -> None:
        if not _is_pytest_available():
            self.skipTest("pytest not installed in current interpreter")

        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            _init_git_repo(repo)

            (repo / "cordis.toml").write_text(
                'enabled_gates = ["gate0", "gate1", "gate2"]\n'
                'test_command = ["pytest", "specs/test_ops.py", "-q"]\n',
                encoding="utf-8",
            )
            (repo / "ops.py").write_text("def double(x: int) -> int:\n    return x * 2\n", encoding="utf-8")
            (repo / "specs").mkdir()
            (repo / "specs" / "test_ops.py").write_text(
                "from ops import double\ndef test_double():\n    assert double(3) == 6\n",
                encoding="utf-8",
            )
            _git_commit_all(repo, "base")

            (repo / "ops.py").write_text("def double(x: int) -> int:\n    return x * 3\n", encoding="utf-8")
            (repo / "specs" / "test_ops.py").write_text(
                "from ops import double\ndef test_double():\n    assert double(3) == 9\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_verify_git(base_ref="HEAD", repo_dir=str(repo))
            out = buf.getvalue()
            self.assertEqual(rc, 0, f"Custom test_command repo gate should pass:\n{out}")
            self.assertIn("run_repo_mutation_gate", out)

    def test_cli_init_subcommand_wired_and_loads_generated_toml(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            # Dry run via CLI main()
            buf = io.StringIO()
            with patch.object(sys, "argv", ["cordis", "init", "--repo-dir", tmpdir, "--dry-run"]):
                with redirect_stdout(buf):
                    rc_dry = main()
            self.assertEqual(rc_dry, 0)
            self.assertFalse((Path(tmpdir) / "cordis.toml").exists())

            # Real run with --no-hooks and load via config.py
            buf2 = io.StringIO()
            with patch.object(sys, "argv", ["cordis", "init", "--repo-dir", tmpdir, "--no-hooks"]):
                with redirect_stdout(buf2):
                    rc = main()
            self.assertEqual(rc, 0)
            self.assertTrue((Path(tmpdir) / "cordis.toml").is_file())
            cfg = load_config(tmpdir)
            self.assertEqual(cfg.mar_threshold, 0.25)
            self.assertIsNotNone(cfg.config_path)


if __name__ == "__main__":
    unittest.main()
