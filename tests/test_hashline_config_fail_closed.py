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

    def test_unknown_key_reported(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "cordis.toml").write_text("unknown_key = true\n", encoding="utf-8")
            cfg = load_config(repo)
            self.assertTrue(any("unknown_key" in e for e in cfg.validation_errors))

    def test_wrong_type_reported(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "cordis.toml").write_text('enabled_gates = "not-a-list"\n', encoding="utf-8")
            cfg = load_config(repo)
            self.assertTrue(any("enabled_gates" in e for e in cfg.validation_errors))

    def test_valid_config_produces_no_validation_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "cordis.toml").write_text(
                'exclude_paths = ["vendor", "generated"]\n'
                "mar_threshold = 0.4\n"
                'test_command = ["pytest", "-q"]\n'
                'enabled_gates = ["gate1", "gate2", "gate3a"]\n',
                encoding="utf-8",
            )
            cfg = load_config(repo)
            self.assertEqual(cfg.validation_errors, [])
            self.assertIsNone(cfg.parse_error)
            self.assertEqual(cfg.exclude_paths, ["vendor", "generated"])
            self.assertEqual(cfg.mar_threshold, 0.4)
            self.assertEqual(cfg.test_command, ["pytest", "-q"])
            self.assertEqual(cfg.enabled_gates, ["gate1", "gate2", "gate3a"])

    def test_empty_toml_uses_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            (repo / "cordis.toml").write_text("\n", encoding="utf-8")
            cfg = load_config(repo)
            self.assertIsNone(cfg.parse_error)
            self.assertEqual(cfg.validation_errors, [])
            self.assertEqual(cfg.mar_threshold, 0.25)
            self.assertEqual(cfg.enabled_gates, ["gate0", "gate1", "gate2", "gate3a"])
            self.assertIsNone(cfg.test_command)


if __name__ == "__main__":
    unittest.main()
