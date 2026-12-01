"""Regression tests: `cordis demo` must work from an installed wheel.

The published 0.4.0 wheel excluded `experiments/`, so `_import_experiment` failed
and `cordis demo` exited 1. The fixtures now also ship as `cordis.demo_fixtures`.
"""
from __future__ import annotations

import importlib
import os
import tempfile
import unittest
from unittest import mock

from cordis import cli, demo_fixtures

FIXTURE_NAMES = (
    "OLD_BUGGY_SOURCE",
    "REFERENCE_CORRECT_SOURCE",
    "BAD_AGENT_PATCH_SOURCE",
    "OLD_TEST_SOURCE",
    "BAD_AGENT_TEST_SOURCE",
    "GOOD_AGENT_TEST_SOURCE",
)


_REAL_IMPORT = importlib.import_module


def _import_without_experiments(name: str, package: str | None = None):
    if name == "experiments" or name.startswith("experiments."):
        raise ModuleNotFoundError(f"No module named '{name}'", name=name)
    return _REAL_IMPORT(name, package)


class TestBundledDemoFixtures(unittest.TestCase):
    def test_package_module_exposes_all_fixtures(self) -> None:
        for name in FIXTURE_NAMES:
            self.assertIsInstance(getattr(demo_fixtures, name), str, name)

    def test_source_copy_matches_bundled_copy(self) -> None:
        source_copy = importlib.import_module("experiments.demo_fixtures")
        for name in FIXTURE_NAMES:
            self.assertEqual(
                getattr(source_copy, name),
                getattr(demo_fixtures, name),
                f"{name} drifted between experiments/ and cordis/",
            )

    def test_import_experiment_falls_back_to_bundled_module(self) -> None:
        with mock.patch("importlib.import_module", side_effect=_import_without_experiments):
            module = cli._import_experiment("demo_fixtures", "demo")
        self.assertIs(module, demo_fixtures)

    def test_run_demo_succeeds_without_experiments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            with mock.patch(
                "importlib.import_module", side_effect=_import_without_experiments
            ):
                exit_code = cli.run_demo(
                    output_html=os.path.join(tmp_dir, "report.html"),
                    output_md=os.path.join(tmp_dir, "report.md"),
                )
            self.assertTrue(os.path.exists(os.path.join(tmp_dir, "report.html")))
        self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
