"""Regression tests for Gate 2 (mutation engine & pytest shim) fail-closed behavior.

Covers P0 audit findings #3, #4, #5, and #19:
- #3: In-memory Gate 2 broken test suite (ImportError/ModuleNotFoundError/NameError/SyntaxError/TypeError) fails closed.
- #4: Repo Gate 2 coverage-probe and mutant-loop timeouts/exceptions fail closed and do not score killed=True or target_executed=True.
- #5: Gate 2 returns passed=False and prints SKIPPED when source file is missing, 0 mutants are generated, or target function is not found.
- #19: Missing fixture injection under _shims/pytest.py fallback when target_function=None fails closed instead of TypeError -> killed=True.
"""
from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import cordis._shims.pytest as pytest_shim
from cordis.mutator import run_in_memory_mutation_gate, run_repo_mutation_gate


class TestGate2FailClosed(unittest.TestCase):
    """Verifies Gate 2 fails closed across findings #3, #4, #5, and #19."""

    # ------------------------------------------------------------------
    # Finding #3: In-memory Gate 2 broken test suite must fail closed
    # ------------------------------------------------------------------
    def test_finding_3_in_memory_import_error_fails_closed(self) -> None:
        src = "def add(a, b):\n    return a + b\n"
        broken_tests = [
            "import nonexistent_pkg_xyz_123\ndef test_a():\n    assert add(1, 2) == 3\n",
            "from nonexistent_mod_xyz import foo\ndef test_a():\n    assert add(1, 2) == 3\n",
            "def test_a():\n    from nonexistent_mod_xyz import foo\n    assert add(1, 2) == 3\n",
        ]
        for test_code in broken_tests:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = run_in_memory_mutation_gate(src, test_code, target_function="add", max_mutants=2)
            out = buf.getvalue()
            self.assertFalse(rep.passed, f"Broken import must fail closed: {test_code}")
            self.assertEqual(rep.killed_mutants, 0)
            self.assertFalse(rep.target_executed)
            self.assertIsNotNone(rep.error)
            self.assertIn("SKIPPED", out)

    def test_finding_3_in_memory_name_error_and_syntax_error_fail_closed(self) -> None:
        src = "def mul(a, b):\n    return a * b\n"
        # Top-level and test-body NameError
        for test_code in (
            "UNDEFINED_CONST = missing_global_symbol + 1\ndef test_m():\n    assert mul(2, 3) == 6\n",
            "def test_m():\n    assert undefined_helper(2, 3) == 6\n",
            "import unittest\nclass T(unittest.TestCase):\n    def test_m(self):\n        self.assertEqual(undefined_helper(2, 3), 6)\n",
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = run_in_memory_mutation_gate(src, test_code, target_function="mul", max_mutants=2)
            self.assertFalse(rep.passed)
            self.assertEqual(rep.killed_mutants, 0)
            self.assertFalse(rep.target_executed)
            self.assertIn("SKIPPED", buf.getvalue())

        # Missing fixture argument on standalone test function
        buf_fix = io.StringIO()
        with redirect_stdout(buf_fix):
            rep_fix = run_in_memory_mutation_gate(
                src,
                "def test_needs_fixture(missing_fixture):\n    assert mul(2, 3) == 6\n",
                target_function="mul",
                max_mutants=2,
            )
        self.assertFalse(rep_fix.passed)
        self.assertEqual(rep_fix.killed_mutants, 0)
        self.assertFalse(rep_fix.target_executed)
        self.assertIn("SKIPPED", buf_fix.getvalue())

        # SyntaxError in source or test
        for bad_src, bad_test in (
            ("def broken(:\n    pass\n", "def test_x(): assert True\n"),
            (src, "def test_broken(:\n    pass\n"),
        ):
            buf_syn = io.StringIO()
            with redirect_stdout(buf_syn):
                rep_syn = run_in_memory_mutation_gate(bad_src, bad_test, max_mutants=2)
            self.assertFalse(rep_syn.passed)
            self.assertFalse(rep_syn.target_executed)
            self.assertIn("SKIPPED", buf_syn.getvalue())

    def test_finding_3_valid_runtime_exception_in_mutant_still_kills(self) -> None:
        # UnboundLocalError / ZeroDivisionError caused by mutating valid code MUST still kill the mutant
        src = (
            "def compute(flag, x):\n"
            "    if flag:\n"
            "        val = 10\n"
            "    return val + x\n"
        )
        test = "def test_compute():\n    assert compute(True, 5) == 15\n"
        rep = run_in_memory_mutation_gate(src, test, target_function="compute", max_mutants=2)
        self.assertTrue(rep.passed)
        self.assertGreater(rep.killed_mutants, 0)

    # ------------------------------------------------------------------
    # Finding #4: Repo Gate 2 probe & mutant-loop timeout/exception fail closed
    # ------------------------------------------------------------------
    def test_finding_4_repo_coverage_probe_timeout_and_exception_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (root / "test_calc.py").write_text(
                "from calc import add\ndef test_add():\n    assert add(1, 2) == 3\n",
                encoding="utf-8",
            )

            real_run = subprocess.run

            def _make_probe_side_effect(exc_to_raise: Exception):
                def _side_effect(cmd, *args, **kwargs):
                    # Allow the pytest-availability check to succeed; fail on the coverage probe subprocess
                    if len(cmd) >= 3 and cmd[1] == "-c" and "_cordis_shim" in cmd[2]:
                        return real_run(cmd, *args, **kwargs)
                    raise exc_to_raise
                return _side_effect

            for exc in (subprocess.TimeoutExpired(cmd="pytest", timeout=1.0), OSError("probe io failure")):
                buf = io.StringIO()
                with patch("cordis.mutator.subprocess.run", side_effect=_make_probe_side_effect(exc)):
                    with redirect_stdout(buf):
                        rep = run_repo_mutation_gate(
                            repo_root=root,
                            source_rel_path="calc.py",
                            test_rel_path="test_calc.py",
                            target_function="add",
                            max_mutants=2,
                        )
                self.assertFalse(rep.target_executed, f"Probe error {type(exc).__name__} must not report target_executed=True")
                self.assertFalse(rep.passed)
                self.assertEqual(rep.killed_mutants, 0)
                self.assertIn("SKIPPED", buf.getvalue())

    def test_finding_4_repo_mutant_loop_timeout_and_exception_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            orig = "def add(a, b):\n    return a + b\n"
            (root / "calc.py").write_text(orig, encoding="utf-8")
            (root / "test_calc.py").write_text(
                "from calc import add\ndef test_add():\n    assert add(1, 2) == 3\n",
                encoding="utf-8",
            )

            real_run = subprocess.run

            def _make_mutant_loop_side_effect(exc_to_raise: Exception):
                test_cycle_calls = 0

                def _side_effect(cmd, *args, **kwargs):
                    nonlocal test_cycle_calls
                    if len(cmd) >= 3 and cmd[1] == "-c" and "_cordis_shim" in cmd[2]:
                        return real_run(cmd, *args, **kwargs)
                    test_cycle_calls += 1
                    # Call 1 = coverage probe (let it run), Call 2 = baseline (let it run), Call >=3 = mutant loop
                    if test_cycle_calls <= 2:
                        return real_run(cmd, *args, **kwargs)
                    raise exc_to_raise

                return _side_effect

            for exc in (subprocess.TimeoutExpired(cmd="pytest", timeout=1.0), RuntimeError("runner crashed")):
                buf = io.StringIO()
                with patch("cordis.mutator.subprocess.run", side_effect=_make_mutant_loop_side_effect(exc)):
                    with redirect_stdout(buf):
                        rep = run_repo_mutation_gate(
                            repo_root=root,
                            source_rel_path="calc.py",
                            test_rel_path="test_calc.py",
                            target_function="add",
                            max_mutants=2,
                        )
                self.assertFalse(rep.passed, f"Mutant loop {type(exc).__name__} must fail closed")
                self.assertEqual(rep.killed_mutants, 0)
                self.assertEqual(rep.survived_mutants, rep.total_mutants)
                self.assertIsNotNone(rep.error)
                self.assertIn("SKIPPED", buf.getvalue())
                self.assertEqual((root / "calc.py").read_text(encoding="utf-8"), orig)

    # ------------------------------------------------------------------
    # Finding #5: Missing source/test, 0 mutants, or missing target function
    # ------------------------------------------------------------------
    def test_finding_5_missing_targets_and_zero_mutants_fail_closed_with_skipped(self) -> None:
        # In-memory: target function not found
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            rep1 = run_in_memory_mutation_gate(
                "def real_fn(x):\n    return x + 1\n",
                "def test_r():\n    assert real_fn(1) == 2\n",
                target_function="missing_fn",
            )
        self.assertFalse(rep1.passed)
        self.assertFalse(rep1.target_executed)
        self.assertEqual(rep1.total_mutants, 0)
        self.assertIn("SKIPPED", buf1.getvalue())

        # In-memory: 0 mutants generated
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rep2 = run_in_memory_mutation_gate(
                "def noop():\n    pass\n",
                "def test_n():\n    assert noop() is None\n",
                target_function="noop",
            )
        self.assertFalse(rep2.passed)
        self.assertFalse(rep2.target_executed)
        self.assertEqual(rep2.total_mutants, 0)
        self.assertIn("SKIPPED", buf2.getvalue())

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "mod.py").write_text("def noop():\n    pass\n", encoding="utf-8")
            (root / "test_mod.py").write_text(
                "from mod import noop\ndef test_n():\n    assert noop() is None\n",
                encoding="utf-8",
            )

            # Repo: missing source file
            buf3 = io.StringIO()
            with redirect_stdout(buf3):
                rep3 = run_repo_mutation_gate(root, "does_not_exist.py", "test_mod.py")
            self.assertFalse(rep3.passed)
            self.assertFalse(rep3.target_executed)
            self.assertEqual(rep3.total_mutants, 0)
            self.assertIn("SKIPPED", buf3.getvalue())

            # Repo: missing target function
            buf4 = io.StringIO()
            with redirect_stdout(buf4):
                rep4 = run_repo_mutation_gate(root, "mod.py", "test_mod.py", target_function="missing_fn")
            self.assertFalse(rep4.passed)
            self.assertFalse(rep4.target_executed)
            self.assertEqual(rep4.total_mutants, 0)
            self.assertIn("SKIPPED", buf4.getvalue())

            # Repo: 0 mutants generated on valid function
            buf5 = io.StringIO()
            with redirect_stdout(buf5):
                rep5 = run_repo_mutation_gate(root, "mod.py", "test_mod.py", target_function="noop")
            self.assertFalse(rep5.passed)
            self.assertFalse(rep5.target_executed)
            self.assertEqual(rep5.total_mutants, 0)
            self.assertIn("SKIPPED", buf5.getvalue())

            # Repo: missing test file
            (root / "real.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            buf6 = io.StringIO()
            with redirect_stdout(buf6):
                rep6 = run_repo_mutation_gate(root, "real.py", "missing_test.py", target_function="add")
            self.assertFalse(rep6.passed)
            self.assertFalse(rep6.target_executed)
            self.assertIn("SKIPPED", buf6.getvalue())

    # ------------------------------------------------------------------
    # Finding #19: Missing fixture injection under _shims/pytest.py when target_function=None
    # ------------------------------------------------------------------
    def test_finding_19_shim_fixture_marker_and_missing_fixture_fails_closed(self) -> None:
        @pytest_shim.fixture
        def f1():
            return 1

        @pytest_shim.fixture(scope="module")
        def f2():
            return 2

        self.assertTrue(getattr(f1, "_cordis_fixture", False))
        self.assertTrue(getattr(f2, "_cordis_fixture", False))

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (root / "test_with_fixture.py").write_text(
                "import pytest\n"
                "from calc import add\n\n"
                "@pytest.fixture\n"
                "def base_val():\n"
                "    return 2\n\n"
                "def test_add_with_fixture(base_val):\n"
                "    assert add(base_val, 3) == 5\n",
                encoding="utf-8",
            )
            (root / "test_with_partial_param.py").write_text(
                "import pytest\n"
                "from calc import add\n\n"
                "@pytest.mark.parametrize('x', [1, 2])\n"
                "def test_partial(x, missing_fix):\n"
                "    assert add(x, 1) == x + 1\n",
                encoding="utf-8",
            )
            (root / "test_with_param_ok.py").write_text(
                "import pytest\n"
                "from calc import add\n\n"
                "@pytest.mark.parametrize('a,b,expected', [(1, 2, 3), (4, 5, 9)])\n"
                "def test_param_ok(a, b, expected):\n"
                "    assert add(a, b) == expected\n",
                encoding="utf-8",
            )

            real_run = subprocess.run

            def _force_no_pytest(cmd, *args, **kwargs):
                # Force has_pytest = False so _shims/pytest.py fallback runner executes
                if len(cmd) >= 3 and cmd[1] == "-c" and "_cordis_shim" in cmd[2]:
                    return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="no pytest")
                return real_run(cmd, *args, **kwargs)

            with patch("cordis.mutator.subprocess.run", side_effect=_force_no_pytest):
                for tf in ("test_with_fixture.py", "test_with_partial_param.py"):
                    buf = io.StringIO()
                    with redirect_stdout(buf):
                        rep = run_repo_mutation_gate(
                            repo_root=root,
                            source_rel_path="calc.py",
                            test_rel_path=tf,
                            target_function=None,
                            max_mutants=2,
                        )
                    self.assertFalse(rep.passed, f"Missing fixture in {tf} must fail closed")
                    self.assertEqual(rep.killed_mutants, 0)
                    self.assertFalse(rep.target_executed)
                    self.assertIn("SKIPPED", buf.getvalue())

                # Valid parametrized test without missing fixtures still passes under shim
                rep_ok = run_repo_mutation_gate(
                    repo_root=root,
                    source_rel_path="calc.py",
                    test_rel_path="test_with_param_ok.py",
                    target_function=None,
                    max_mutants=2,
                )
                self.assertTrue(rep_ok.passed)
                self.assertGreater(rep_ok.killed_mutants, 0)


if __name__ == "__main__":
    unittest.main()
