"""Regression tests for Gate 3A/3B (cordis/fuzzer.py) fail-closed behavior.

Covers P0 audit findings #11 and #18:
- #11: load_repo_function_pair does not swallow exceptions silently; unloadable
  function pairs (SyntaxError, ImportError, missing target, timeout, dunder)
  cause run_repo_differential_fuzz_gate and run_repo_statistical_benchmark_gate
  to fail closed (passed=False) and print SKIPPED loudly. Zero-round / erroring
  run_statistical_benchmark_gate calls also fail closed.
- #18: Gate 3A (run_differential_fuzz_gate) does not treat identical exception
  types from bad fuzz args, signature binding failures, zero normal executions,
  majority-exception runs, or differing exception messages as passing behavior;
  legitimate identical domain exceptions alongside normal executions still pass.
"""
from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from cordis.fuzzer import (
    load_repo_function_pair,
    run_differential_fuzz_gate,
    run_repo_differential_fuzz_gate,
    run_repo_statistical_benchmark_gate,
    run_statistical_benchmark_gate,
)


def _init_repo(repo: Path) -> None:
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Dev"], cwd=repo, check=True, capture_output=True)


class TestFinding11RepoLoaderFailClosed(unittest.TestCase):
    """Finding #11: unloadable repo function pairs must never produce passed=True."""

    def test_syntax_error_in_working_tree_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod_a.py").write_text("def compute(x: int) -> int:\n    return x + 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v1"], cwd=repo, check=True, capture_output=True)
            (repo / "mod_a.py").write_text("def compute(x: int) -> int:\n    return x + 2\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v2"], cwd=repo, check=True, capture_output=True)

            # Introduce SyntaxError in working tree
            (repo / "mod_a.py").write_text("def compute(x: int -> int:\n    return x\n", encoding="utf-8")

            buf_load = io.StringIO()
            with redirect_stdout(buf_load):
                f_old, f_new = load_repo_function_pair(repo, "mod_a.py", "compute", base_ref="HEAD~1")
            self.assertIsNotNone(f_old)
            self.assertIsNone(f_new)
            self.assertIn("SKIPPED", buf_load.getvalue())
            self.assertIn("SyntaxError", buf_load.getvalue())

            buf_fuzz = io.StringIO()
            with redirect_stdout(buf_fuzz):
                fuzz_rep = run_repo_differential_fuzz_gate(repo, "mod_a.py", "compute", base_ref="HEAD~1", num_samples=20)
            self.assertFalse(fuzz_rep.passed)
            self.assertEqual(fuzz_rep.inputs_tested, 0)
            self.assertIn("SKIPPED", buf_fuzz.getvalue())
            self.assertIn("SKIPPED", fuzz_rep.note)

            buf_bench = io.StringIO()
            with redirect_stdout(buf_bench):
                bench_rep = run_repo_statistical_benchmark_gate(
                    repo, "mod_a.py", "compute", sample_args=(5,), base_ref="HEAD~1", rounds=5, iterations_per_round=10
                )
            self.assertFalse(bench_rep.passed)
            self.assertEqual(bench_rep.rounds, 0)
            self.assertIn("SKIPPED", buf_bench.getvalue())
            self.assertIn("SKIPPED", bench_rep.note)

    def test_import_error_in_old_ref_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod_b.py").write_text(
                "import nonexistent_dep_xyz_999\ndef fn(x: int) -> int:\n    return x\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v1"], cwd=repo, check=True, capture_output=True)
            (repo / "mod_b.py").write_text("def fn(x: int) -> int:\n    return x * 2\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v2"], cwd=repo, check=True, capture_output=True)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rep = run_repo_differential_fuzz_gate(repo, "mod_b.py", "fn", base_ref="HEAD~1", num_samples=20)
            self.assertFalse(rep.passed)
            self.assertIn("SKIPPED", buf.getvalue())
            self.assertIn("ModuleNotFoundError", buf.getvalue())

    def test_missing_file_and_dunder_method_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod_c.py").write_text("def ok(x: int) -> int:\n    return x\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v1"], cwd=repo, check=True, capture_output=True)

            buf_missing = io.StringIO()
            with redirect_stdout(buf_missing):
                rep_missing = run_repo_differential_fuzz_gate(repo, "does_not_exist.py", "ok", base_ref="HEAD")
            self.assertFalse(rep_missing.passed)
            self.assertIn("SKIPPED", buf_missing.getvalue())

            buf_dunder = io.StringIO()
            with redirect_stdout(buf_dunder):
                rep_dunder = run_repo_statistical_benchmark_gate(repo, "mod_c.py", "__init__", base_ref="HEAD")
            self.assertFalse(rep_dunder.passed)
            self.assertIn("SKIPPED", buf_dunder.getvalue())

    def test_git_show_timeout_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "mod_timeout.py").write_text("def fn(x: int) -> int:\n    return x\n", encoding="utf-8")
            with mock.patch(
                "cordis.fuzzer.subprocess.run",
                side_effect=subprocess.TimeoutExpired(cmd=["git", "show"], timeout=10),
            ):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rep = run_repo_differential_fuzz_gate(repo, "mod_timeout.py", "fn", base_ref="HEAD~1")
            self.assertFalse(rep.passed)
            self.assertIn("SKIPPED", buf.getvalue())
            self.assertIn("TimeoutExpired", buf.getvalue())

    def test_mocked_none_pair_fails_closed(self) -> None:
        with mock.patch("cordis.fuzzer.load_repo_function_pair", return_value=(None, lambda x: x)):
            buf_fuzz = io.StringIO()
            with redirect_stdout(buf_fuzz):
                fuzz_rep = run_repo_differential_fuzz_gate(".", "a.py", "fn")
            self.assertFalse(fuzz_rep.passed)
            self.assertIn("SKIPPED", buf_fuzz.getvalue())

            buf_bench = io.StringIO()
            with redirect_stdout(buf_bench):
                bench_rep = run_repo_statistical_benchmark_gate(".", "a.py", "fn")
            self.assertFalse(bench_rep.passed)
            self.assertIn("SKIPPED", buf_bench.getvalue())

    def test_zero_rounds_and_raising_benchmark_fail_closed(self) -> None:
        buf_zero = io.StringIO()
        with redirect_stdout(buf_zero):
            rep_zero = run_statistical_benchmark_gate(lambda: 1, lambda: 1, rounds=0, iterations_per_round=10)
        self.assertFalse(rep_zero.passed)
        self.assertIn("SKIPPED", buf_zero.getvalue())
        self.assertIn("SKIPPED", rep_zero.note)

        def boom() -> None:
            raise RuntimeError("broken benchmark target")

        buf_err = io.StringIO()
        with redirect_stdout(buf_err):
            rep_err = run_statistical_benchmark_gate(boom, lambda: 1, rounds=5, iterations_per_round=10)
        self.assertFalse(rep_err.passed)
        self.assertIn("SKIPPED", buf_err.getvalue())

    def test_valid_repo_pair_passes_differential_and_benchmark(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            (repo / "mod_ok.py").write_text("def double(x: int) -> int:\n    return x * 2\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v1"], cwd=repo, check=True, capture_output=True)
            (repo / "mod_ok.py").write_text("def double(x: int) -> int:\n    return x + x\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "v2"], cwd=repo, check=True, capture_output=True)

            fuzz_rep = run_repo_differential_fuzz_gate(repo, "mod_ok.py", "double", base_ref="HEAD~1", num_samples=30)
            self.assertTrue(fuzz_rep.passed)
            bench_rep = run_repo_statistical_benchmark_gate(
                repo, "mod_ok.py", "double", sample_args=(7,), base_ref="HEAD~1", rounds=6, iterations_per_round=20
            )
            self.assertEqual(bench_rep.rounds, 6)


class TestFinding18SameExceptionFailClosed(unittest.TestCase):
    """Finding #18: identical exception types from bad fuzz args must not silently pass."""

    def test_keyword_only_signature_typeerror_fails_closed(self) -> None:
        def old_fn(a: int, *, b: int) -> int:
            return a + b

        def new_fn(a: int, *, b: int) -> int:
            return a - b

        rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=20)
        self.assertFalse(rep.passed)
        self.assertGreater(len(rep.counterexamples), 0)

    def test_all_inputs_raising_same_typeerror_fails_closed(self) -> None:
        def old_fn(x: int) -> int:
            raise TypeError("bad fuzz input")

        def new_fn(x: int) -> int:
            raise TypeError("bad fuzz input")

        buf = io.StringIO()
        with redirect_stdout(buf):
            rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=20)
        self.assertFalse(rep.passed)
        self.assertIn("SKIPPED", buf.getvalue())
        self.assertGreater(len(rep.counterexamples), 0)

    def test_same_exception_type_with_different_messages_fails_closed(self) -> None:
        def old_fn(x: int) -> int:
            if x < 0:
                raise ValueError("negative amount")
            return x * 2

        def new_fn(x: int) -> int:
            if x < 0:
                raise ValueError("corrupted state")
            return x * 2

        rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=40)
        self.assertFalse(rep.passed)
        self.assertGreater(len(rep.counterexamples), 0)

    def test_majority_same_exception_unannotated_fails_closed(self) -> None:
        def old_fn(x):
            if x == 0:
                return 1
            return x["a"]

        def new_fn(x):
            if x == 0:
                return 1
            return x["a"]

        buf = io.StringIO()
        with redirect_stdout(buf):
            rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=50)
        self.assertFalse(rep.passed)
        self.assertIn("SKIPPED", buf.getvalue())

    def test_not_implemented_error_fails_closed(self) -> None:
        def old_fn(x: int) -> int:
            if x < 0:
                raise NotImplementedError("todo")
            return x

        def new_fn(x: int) -> int:
            if x < 0:
                raise NotImplementedError("todo")
            return x

        rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=30)
        self.assertFalse(rep.passed)

    def test_empty_samples_and_non_callable_fail_closed(self) -> None:
        buf_empty = io.StringIO()
        with redirect_stdout(buf_empty):
            rep_empty = run_differential_fuzz_gate(lambda x: x, lambda x: x, num_samples=0)
        self.assertFalse(rep_empty.passed)
        self.assertIn("SKIPPED", buf_empty.getvalue())

        buf_nc = io.StringIO()
        with redirect_stdout(buf_nc):
            rep_nc = run_differential_fuzz_gate(None, lambda x: x, num_samples=10)  # type: ignore[arg-type]
        self.assertFalse(rep_nc.passed)
        self.assertIn("SKIPPED", buf_nc.getvalue())

    def test_legitimate_identical_domain_exception_passes(self) -> None:
        def old_fn(amount: float) -> float:
            if amount < 0:
                raise ValueError("Negative amount not allowed")
            return 0.15 if amount >= 100.0 else 0.0

        def new_fn(amount: float) -> float:
            if amount < 0:
                raise ValueError("Negative amount not allowed")
            if amount >= 100.0:
                return 0.15
            return 0.0

        rep = run_differential_fuzz_gate(old_fn, new_fn, num_samples=100)
        self.assertTrue(rep.passed, f"Expected legitimate equivalence to pass, got {rep.counterexamples}")


if __name__ == "__main__":
    unittest.main()
