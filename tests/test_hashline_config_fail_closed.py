"""Regression tests for hashline-guard and config fail-closed hardening (findings #20, #21)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from cordis.config import load_config
from cordis.hashline_guard import verify_collateral_ast_integrity


class TestHashlineTsSyntaxFailClosed(unittest.TestCase):
    def test_unbalanced_ts_fails_closed(self) -> None:
        old = "export function add(a: number, b: number): number {\n  return a + b;\n}\n"
        new = "export function add(a: number, b: number): number {\n  return a + b;\n"  # missing closing brace
        rep = verify_collateral_ast_integrity(old, new, ["add"], file_path="mod.ts")
        self.assertFalse(rep.syntax_valid)
        self.assertFalse(rep.passed)
        self.assertTrue(any("Unbalanced" in v for v in rep.violations))

    def test_balanced_ts_is_valid(self) -> None:
        old = "export function add(a: number, b: number): number {\n  return a + b;\n}\n"
        new = "export function add(a: number, b: number): number {\n  return a + b + 1;\n}\n"
        rep = verify_collateral_ast_integrity(old, new, ["add"], file_path="mod.ts")
        self.assertTrue(rep.syntax_valid)


class TestConfigParseErrorFailClosed(unittest.TestCase):
    def test_malformed_toml_sets_parse_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "cordis.toml").write_text("mar_threshold = [unclosed\n", encoding="utf-8")
            cfg = load_config(repo)
            self.assertIsNotNone(cfg.parse_error)
            self.assertIn("Failed to parse", cfg.parse_error)

    def test_missing_toml_is_clean_default(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = load_config(Path(td))
            self.assertIsNone(cfg.parse_error)


if __name__ == "__main__":
    unittest.main()
