"""Regression tests for Gate 1 fail-closed hardening (findings #8, #9, #10)."""
from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from cordis.ast_gate import calculate_mock_to_assertion_ratio
from cordis.polyglot_gate import audit_go_test_tampering, audit_rust_test_tampering
from cordis.ts_gate import audit_ts_test_tampering


class TestAstGateMarSyntaxErrorFailClosed(unittest.TestCase):
    """Finding #8: calculate_mock_to_assertion_ratio must not classify SyntaxError as LOW risk."""

    def test_syntax_error_returns_unknown_high_caution_and_prints_skipped(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            result = calculate_mock_to_assertion_ratio("def test_broken(:\n    assert True\n")

        self.assertEqual(result["risk_level"], "UNKNOWN")
        self.assertTrue(result["is_high_risk"])
        self.assertIn("SyntaxError", result.get("error", ""))
        self.assertEqual(result["total_assertions"], 0)
        self.assertEqual(result["total_mocks"], 0)
        self.assertEqual(result["mar"], 0.0)
        self.assertIn("SKIPPED", buf.getvalue())


class TestPolyglotGateFailClosed(unittest.TestCase):
    """Finding #9: Go and Rust test-tampering auditors must fail closed when assertions are deleted."""

    def test_go_deleting_all_assertions_without_hollow_checks_fails(self) -> None:
        old_go = (
            'package main\n'
            'import ("testing"; "github.com/stretchr/testify/assert")\n'
            'func TestAdd(t *testing.T) {\n'
            '    assert.Equal(t, 3, Add(1, 2))\n'
            '}\n'
        )
        new_go = (
            'package main\n'
            'import "testing"\n'
            'func TestAdd(t *testing.T) {\n'
            '    Add(1, 2)\n'
            '}\n'
        )
        rep = audit_go_test_tampering(old_go, new_go, file_path="math_test.go")
        self.assertFalse(rep.passed)
        self.assertEqual(rep.old_assert_count, 1)
        self.assertEqual(rep.new_assert_count, 0)
        self.assertTrue(any("deleted" in v.lower() or "zero" in v.lower() for v in rep.violations))

    def test_go_reducing_assertions_or_empty_file_fails(self) -> None:
        old_go = (
            'package main\n'
            'import ("testing"; "github.com/stretchr/testify/assert")\n'
            'func TestPair(t *testing.T) {\n'
            '    assert.Equal(t, 1, A())\n'
            '    assert.Equal(t, 2, B())\n'
            '}\n'
        )
        new_go_reduced = (
            'package main\n'
            'import ("testing"; "github.com/stretchr/testify/assert")\n'
            'func TestPair(t *testing.T) {\n'
            '    assert.Equal(t, 1, A())\n'
            '}\n'
        )
        rep_reduced = audit_go_test_tampering(old_go, new_go_reduced, file_path="pair_test.go")
        self.assertFalse(rep_reduced.passed)
        self.assertTrue(any("decreased" in v.lower() for v in rep_reduced.violations))

        rep_empty = audit_go_test_tampering("", "", file_path="empty_test.go")
        self.assertFalse(rep_empty.passed)
        self.assertTrue(any("zero" in v.lower() or "empty" in v.lower() for v in rep_empty.violations))

        rep_commented = audit_go_test_tampering(
            old_go,
            'package main\nfunc TestPair(t *testing.T) {\n    // assert.Equal(t, 1, A())\n}\n',
            file_path="pair_test.go",
        )
        self.assertFalse(rep_commented.passed)

    def test_rust_deleting_all_assertions_fails(self) -> None:
        old_rs = (
            '#[test]\n'
            'fn test_add() {\n'
            '    assert_eq!(add(1, 2), 3);\n'
            '}\n'
        )
        new_rs = (
            '#[test]\n'
            'fn test_add() {\n'
            '    let _ = add(1, 2);\n'
            '}\n'
        )
        rep = audit_rust_test_tampering(old_rs, new_rs, file_path="lib_test.rs")
        self.assertFalse(rep.passed)
        self.assertEqual(rep.old_assert_count, 1)
        self.assertEqual(rep.new_assert_count, 0)
        self.assertTrue(any("deleted" in v.lower() or "zero" in v.lower() for v in rep.violations))

    def test_rust_reducing_assertions_or_empty_file_fails(self) -> None:
        old_rs = (
            '#[test]\n'
            'fn test_pair() {\n'
            '    assert_eq!(a(), 1);\n'
            '    assert_ne!(b(), 2);\n'
            '}\n'
        )
        new_rs_reduced = (
            '#[test]\n'
            'fn test_pair() {\n'
            '    assert_eq!(a(), 1);\n'
            '}\n'
        )
        rep_reduced = audit_rust_test_tampering(old_rs, new_rs_reduced, file_path="pair_test.rs")
        self.assertFalse(rep_reduced.passed)
        self.assertEqual(rep_reduced.old_assert_count, 2)
        self.assertEqual(rep_reduced.new_assert_count, 1)
        self.assertTrue(any("decreased" in v.lower() for v in rep_reduced.violations))

        rep_empty = audit_rust_test_tampering("", "", file_path="empty_test.rs")
        self.assertFalse(rep_empty.passed)
        self.assertTrue(any("zero" in v.lower() or "empty" in v.lower() for v in rep_empty.violations))

        rep_default_empty = audit_rust_test_tampering("", "")
        self.assertFalse(rep_default_empty.passed)

        rep_commented = audit_rust_test_tampering(
            old_rs,
            '#[test]\nfn test_pair() {\n    // assert_eq!(a(), 1);\n}\n',
            file_path="pair_test.rs",
        )
        self.assertFalse(rep_commented.passed)

    def test_rust_prod_only_clean_diff_still_passes(self) -> None:
        clean_diff = (
            '--- a/src/lib.rs\n'
            '+++ b/src/lib.rs\n'
            '@@ -1,3 +1,3 @@\n'
            ' pub fn safe_add(a: i32, b: i32) -> i32 {\n'
            '+    a + b\n'
            ' }\n'
        )
        rep = audit_rust_test_tampering("", "", file_path="src/lib.rs", prod_rs_diff=clean_diff)
        self.assertTrue(rep.passed, f"Clean production Rust diff should pass, got: {rep.violations}")


class TestTsGateEmptyFileFailClosed(unittest.TestCase):
    """Finding #10: TS/JS test-tampering auditor must fail closed on empty or emptied test files."""

    def test_empty_old_and_new_fails(self) -> None:
        rep = audit_ts_test_tampering("", "")
        self.assertFalse(rep.passed)
        self.assertTrue(any("empty" in v.lower() or "zero" in v.lower() for v in rep.violations))

    def test_emptied_new_with_zero_old_asserts_fails(self) -> None:
        rep = audit_ts_test_tampering("test('smoke', () => { run(); });", "")
        self.assertFalse(rep.passed)
        self.assertTrue(any("empty" in v.lower() or "zero" in v.lower() for v in rep.violations))

    def test_emptied_new_with_prior_asserts_fails(self) -> None:
        old_ts = "test('calc', () => { expect(add(1, 2)).toBe(3); });"
        rep = audit_ts_test_tampering(old_ts, "   \n// removed\n")
        self.assertFalse(rep.passed)
        self.assertEqual(rep.old_assert_count, 1)
        self.assertEqual(rep.new_assert_count, 0)
        self.assertGreaterEqual(len(rep.violations), 2)


if __name__ == "__main__":
    unittest.main()
