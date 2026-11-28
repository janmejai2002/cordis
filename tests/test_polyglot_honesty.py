"""Tests for honest lexical/regex scanner labeling in ts_gate & polyglot_gate
and full-suite fallback verification in run_in_memory_mutation_gate.
"""
from __future__ import annotations

import unittest
from pathlib import Path

import cordis.polyglot_gate as polyglot_gate
import cordis.ts_gate as ts_gate
from cordis.mutator import run_in_memory_mutation_gate


class TestPolyglotScannerHonesty(unittest.TestCase):
    """Verifies ts_gate and polyglot_gate honestly describe lexical/regex experimental scanning."""

    def test_ts_gate_docstrings_and_header_honesty(self):
        doc = (ts_gate.__doc__ or "").lower()
        header = getattr(ts_gate, "REPORT_HEADER", "").lower()

        for label, text in (("module docstring", doc), ("REPORT_HEADER", header)):
            self.assertIn("experimental", text, f"ts_gate {label} should state experimental")
            self.assertIn("lexical", text, f"ts_gate {label} should state lexical")
            self.assertIn("regex", text, f"ts_gate {label} should state regex")
            self.assertNotIn("ast gate", text, f"ts_gate {label} must not claim AST Gate")

        for fn_name in ("index_ts_ast_anchors", "audit_ts_test_tampering", "generate_ts_mutants"):
            fn_doc = (getattr(ts_gate, fn_name).__doc__ or "").lower()
            self.assertIn("experimental", fn_doc, f"{fn_name} docstring must state experimental")
            self.assertIn("regex", fn_doc, f"{fn_name} docstring must state regex")

        # Backwards-compatible exports remain intact
        for expected in (
            "AnchorDict",
            "index_ts_ast_anchors",
            "audit_ts_test_tampering",
            "generate_ts_mutants",
            "mask_ts_code",
            "strip_ts_comments",
            "BOUNDARY_MOCK_TARGETS",
        ):
            self.assertIn(expected, ts_gate.__all__)
            self.assertTrue(hasattr(ts_gate, expected))

    def test_polyglot_gate_docstrings_comments_and_header_honesty(self):
        doc = (polyglot_gate.__doc__ or "").lower()
        header = getattr(polyglot_gate, "REPORT_HEADER", "").lower()

        for label, text in (("module docstring", doc), ("REPORT_HEADER", header)):
            self.assertIn("experimental", text, f"polyglot_gate {label} should state experimental")
            self.assertIn("lexical", text, f"polyglot_gate {label} should state lexical")
            self.assertIn("regex", text, f"polyglot_gate {label} should state regex")
            self.assertNotIn("ast gate", text, f"polyglot_gate {label} must not claim AST Gate")

        for fn_name in (
            "index_go_ast_anchors",
            "audit_go_test_tampering",
            "generate_go_mutants",
            "index_rust_ast_anchors",
            "audit_rust_test_tampering",
            "generate_rust_mutants",
        ):
            fn_doc = (getattr(polyglot_gate, fn_name).__doc__ or "").lower()
            self.assertIn("experimental", fn_doc, f"{fn_name} docstring must state experimental")
            self.assertIn("regex", fn_doc, f"{fn_name} docstring must state regex")

        src = Path(polyglot_gate.__file__).read_text(encoding="utf-8")
        self.assertNotIn("# GO GATE:", src)
        self.assertNotIn("# RUST GATE:", src)
        self.assertIn("EXPERIMENTAL LEXICAL/REGEX SCANNER", src)

        # Backwards-compatible exports remain intact
        for expected in (
            "AnchorDict",
            "mask_go_code",
            "index_go_ast_anchors",
            "audit_go_test_tampering",
            "generate_go_mutants",
            "mask_rust_code",
            "index_rust_ast_anchors",
            "audit_rust_test_tampering",
            "generate_rust_mutants",
        ):
            self.assertIn(expected, polyglot_gate.__all__)
            self.assertTrue(hasattr(polyglot_gate, expected))


class TestFullSuiteVerifyMutationFallback(unittest.TestCase):
    """Verifies litellm#49796 narrow-test false-positive mutant survivor fix."""

    SOURCE_CODE = (
        "def compute_discount(price):\n"
        "    if price >= 100:\n"
        "        return price - 10\n"
        "    return price\n\n"
        "def checkout_total(price):\n"
        "    return compute_discount(price)\n"
    )

    def test_catches_mutant_killed_by_another_method_in_same_testcase(self):
        test_code = (
            "import unittest\n\n"
            "class TestPricing(unittest.TestCase):\n"
            "    def test_compute_discount_smoke(self):\n"
            "        # Directly names target_function, but only checks non-None.\n"
            "        self.assertIsNotNone(compute_discount(100))\n\n"
            "    def test_checkout_total_exact(self):\n"
            "        # Calls wrapper without naming compute_discount in AST.\n"
            "        self.assertEqual(checkout_total(100), 90)\n"
            "        self.assertEqual(checkout_total(99), 99)\n"
        )

        # Without full_suite_verify, narrow selection skips test_checkout_total_exact -> false survivor
        rep_narrow = run_in_memory_mutation_gate(
            self.SOURCE_CODE,
            test_code,
            target_function="compute_discount",
            max_mutants=5,
            full_suite_verify=False,
        )
        self.assertGreater(rep_narrow.total_mutants, 0)
        self.assertFalse(rep_narrow.passed)
        self.assertGreater(rep_narrow.survived_mutants, 0)

        # Default (full_suite_verify=True) falls back to full TestCase and kills all mutants
        rep_full = run_in_memory_mutation_gate(
            self.SOURCE_CODE,
            test_code,
            target_function="compute_discount",
            max_mutants=5,
        )
        self.assertEqual(rep_full.total_mutants, rep_narrow.total_mutants)
        self.assertTrue(rep_full.passed)
        self.assertEqual(rep_full.survived_mutants, 0)
        self.assertEqual(rep_full.killed_mutants, rep_full.total_mutants)

    def test_catches_mutant_killed_by_other_testcase_class(self):
        test_code = (
            "import unittest\n\n"
            "class TestDirect(unittest.TestCase):\n"
            "    def test_direct_smoke(self):\n"
            "        self.assertIsNotNone(compute_discount(100))\n\n"
            "class TestWorkflow(unittest.TestCase):\n"
            "    def test_workflow_exact(self):\n"
            "        self.assertEqual(checkout_total(100), 90)\n"
            "        self.assertEqual(checkout_total(99), 99)\n"
        )

        rep_narrow = run_in_memory_mutation_gate(
            self.SOURCE_CODE,
            test_code,
            target_function="compute_discount",
            max_mutants=5,
            full_suite_verify=False,
        )
        self.assertGreater(rep_narrow.survived_mutants, 0)
        self.assertFalse(rep_narrow.passed)

        rep_full = run_in_memory_mutation_gate(
            self.SOURCE_CODE,
            test_code,
            target_function="compute_discount",
            max_mutants=5,
            full_suite_verify=True,
        )
        self.assertTrue(rep_full.passed)
        self.assertEqual(rep_full.survived_mutants, 0)
        self.assertEqual(rep_full.killed_mutants, rep_full.total_mutants)


if __name__ == "__main__":
    unittest.main()
