"""Unit tests for Cordis GitHub Actions annotations, SARIF 2.1.0 export, and action.yml wiring."""
from __future__ import annotations

import io
import json
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

from cordis import __version__
from cordis.annotations import (
    DEFAULT_RULE_ID,
    SARIF_SCHEMA_URL,
    SARIF_VERSION,
    Finding,
    build_sarif_report,
    format_github_annotations,
    main,
    parse_verify_git_output,
    write_sarif_report,
)


class TestGitHubAnnotations(unittest.TestCase):
    def test_empty_findings_returns_empty_string(self) -> None:
        self.assertEqual(format_github_annotations([]), "")
        self.assertEqual(format_github_annotations(iter(())), "")

    def test_formats_error_and_warning_with_file_and_line(self) -> None:
        findings = [
            {
                "file": "cordis/calc.py",
                "line": 42,
                "severity": "error",
                "message": "Surviving mutant: replaced > with >=",
            },
            {
                "file": "tests/test_calc.py",
                "line": 12,
                "severity": "warning",
                "message": "MAR=0.60 exceeds threshold 0.25",
            },
        ]
        output = format_github_annotations(findings)
        self.assertEqual(
            output,
            "\n".join(
                [
                    "::error file=cordis/calc.py,line=42::Surviving mutant: replaced > with >=",
                    "::warning file=tests/test_calc.py,line=12::MAR=0.60 exceeds threshold 0.25",
                ]
            ),
        )

    def test_escapes_percent_cr_lf_and_property_delimiters(self) -> None:
        findings = [
            {
                "file": "src/a:b,c%1.py",
                "line": 7,
                "severity": "error",
                "title": "Gate 2: 100%, failed\nnow",
                "message": "Kill rate 50% < 100%\r\nLine 2\nLine 3",
            }
        ]
        output = format_github_annotations(findings)
        self.assertEqual(
            output,
            "::error file=src/a%3Ab%2Cc%251.py,line=7,title=Gate 2%3A 100%25%2C failed%0Anow::"
            "Kill rate 50%25 < 100%25%0D%0ALine 2%0ALine 3",
        )
        # Ensure '%' was escaped first (no double-escaping of %0A / %0D)
        self.assertNotIn("%250A", output)
        self.assertNotIn("%250D", output)

    def test_handles_missing_or_invalid_line_numbers_and_missing_file(self) -> None:
        findings = [
            {"file": "tests/test_app.py", "severity": "warning", "message": "No line provided"},
            {"file": "tests/test_app.py", "line": None, "severity": "error", "message": "None line"},
            {"file": "tests/test_app.py", "line": 0, "severity": "error", "message": "Zero line"},
            {"file": "tests/test_app.py", "line": -5, "severity": "error", "message": "Negative line"},
            {"file": "tests/test_app.py", "line": True, "severity": "error", "message": "Bool line"},
            {"severity": "error", "message": "Repository-wide forge guard block"},
        ]
        lines = format_github_annotations(findings).splitlines()
        self.assertEqual(
            lines,
            [
                "::warning file=tests/test_app.py::No line provided",
                "::error file=tests/test_app.py::None line",
                "::error file=tests/test_app.py::Zero line",
                "::error file=tests/test_app.py::Negative line",
                "::error file=tests/test_app.py::Bool line",
                "::error::Repository-wide forge guard block",
            ],
        )

    def test_accepts_finding_dataclass_and_object_aliases_and_normalizes_paths(self) -> None:
        findings = [
            Finding(
                file=r".\cordis\mutator.py",
                line=10,
                end_line=15,
                column=4,
                end_column=20,
                severity="error",
                message="Mutant survived",
                title="Gate 2",
            ),
            SimpleNamespace(
                file_path=r"tests\test_mod.py",
                lineno=88,
                level="warn",
                description="Weakened assertion",
            ),
        ]
        lines = format_github_annotations(findings).splitlines()
        self.assertEqual(
            lines[0],
            "::error file=cordis/mutator.py,line=10,endLine=15,col=4,endColumn=20,title=Gate 2::Mutant survived",
        )
        self.assertEqual(
            lines[1],
            "::warning file=tests/test_mod.py,line=88::Weakened assertion",
        )


class TestSarifReport(unittest.TestCase):
    def test_empty_findings_produces_valid_sarif_2_1_0(self) -> None:
        report = build_sarif_report([])
        self.assertEqual(report["$schema"], SARIF_SCHEMA_URL)
        self.assertEqual(report["version"], SARIF_VERSION)
        self.assertEqual(len(report["runs"]), 1)

        driver = report["runs"][0]["tool"]["driver"]
        self.assertEqual(driver["name"], "Cordis")
        self.assertEqual(driver["version"], __version__)
        self.assertEqual(driver["rules"], [])
        self.assertEqual(report["runs"][0]["results"], [])

        # Must be JSON-serializable
        round_tripped = json.loads(json.dumps(report))
        self.assertEqual(round_tripped, report)

    def test_sarif_schema_structure_rules_dedup_and_locations(self) -> None:
        findings = [
            {
                "file": r"cordis\calc.py",
                "line": 21,
                "end_line": 24,
                "column": 5,
                "severity": "error",
                "rule_id": "CORDIS-G2",
                "title": "Surviving AST Mutant",
                "message": "Mutant #1 survived",
            },
            {
                "file": "cordis/calc.py",
                "line": 30,
                "severity": "error",
                "rule_id": "CORDIS-G2",
                "title": "Surviving AST Mutant",
                "message": "Mutant #2 survived",
            },
            {
                "file": "tests/test_calc.py",
                "severity": "warning",
                "gate": "gate1",
                "message": "High mock-to-assertion ratio",
            },
        ]

        report = build_sarif_report(findings, tool_version="0.3.1")
        self.assertEqual(report["version"], "2.1.0")
        self.assertEqual(report["$schema"], SARIF_SCHEMA_URL)

        run = report["runs"][0]
        driver = run["tool"]["driver"]
        self.assertEqual(driver["name"], "Cordis")
        self.assertEqual(driver["version"], "0.3.1")

        # Rules are deduplicated in first-seen order
        self.assertEqual([r["id"] for r in driver["rules"]], ["CORDIS-G2", "CORDIS-GATE1"])
        self.assertEqual(driver["rules"][0]["shortDescription"]["text"], "Surviving AST Mutant")
        self.assertEqual(driver["rules"][0]["defaultConfiguration"]["level"], "error")
        self.assertEqual(driver["rules"][1]["defaultConfiguration"]["level"], "warning")

        results = run["results"]
        self.assertEqual(len(results), 3)

        r0 = results[0]
        self.assertEqual(r0["ruleId"], "CORDIS-G2")
        self.assertEqual(r0["level"], "error")
        self.assertEqual(r0["message"]["text"], "Mutant #1 survived")
        phys0 = r0["locations"][0]["physicalLocation"]
        self.assertEqual(phys0["artifactLocation"]["uri"], "cordis/calc.py")
        self.assertEqual(phys0["region"], {"startLine": 21, "endLine": 24, "startColumn": 5})

        # Missing line omits region cleanly while keeping physicalLocation
        r2 = results[2]
        self.assertEqual(r2["ruleId"], "CORDIS-GATE1")
        self.assertEqual(r2["level"], "warning")
        phys2 = r2["locations"][0]["physicalLocation"]
        self.assertEqual(phys2["artifactLocation"]["uri"], "tests/test_calc.py")
        self.assertNotIn("region", phys2)

    def test_severity_mapping_across_github_and_sarif(self) -> None:
        cases = [
            ("error", "error", "error"),
            ("CRITICAL", "error", "error"),
            ("high", "error", "error"),
            ("fail", "error", "error"),
            ("blocked", "error", "error"),
            ("warning", "warning", "warning"),
            ("WARN", "warning", "warning"),
            ("medium", "warning", "warning"),
            ("advisory", "warning", "warning"),
            ("notice", "notice", "note"),
            ("note", "notice", "note"),
            ("info", "notice", "note"),
            ("low", "notice", "note"),
            ("unknown-level", "error", "error"),
        ]
        for raw_sev, expected_gh, expected_sarif in cases:
            with self.subTest(severity=raw_sev):
                finding = {"file": "a.py", "line": 1, "severity": raw_sev, "message": "msg"}
                gh = format_github_annotations([finding])
                self.assertTrue(gh.startswith(f"::{expected_gh} "), f"Got {gh!r}")
                sarif = build_sarif_report([finding])
                self.assertEqual(sarif["runs"][0]["results"][0]["level"], expected_sarif)
                self.assertEqual(sarif["runs"][0]["results"][0]["ruleId"], DEFAULT_RULE_ID)

    def test_write_sarif_report_creates_parents_and_writes_valid_json(self) -> None:
        findings = [
            Finding(
                file="src/engine.py",
                line=19,
                severity="error",
                rule_id="CORDIS-G2",
                message="Surviving mutant on line 19",
            )
        ]
        with tempfile.TemporaryDirectory() as td:
            out_path = Path(td) / "nested" / "reports" / "cordis.sarif"
            returned = write_sarif_report(findings, out_path, tool_version="0.3.0")

            self.assertIsInstance(returned, Path)
            self.assertEqual(returned, out_path)
            self.assertTrue(out_path.is_file())

            loaded = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded, build_sarif_report(findings, tool_version="0.3.0"))


class TestVerifyGitLogParserAndCli(unittest.TestCase):
    def test_parse_verify_git_output_and_cli_roundtrip(self) -> None:
        sample_log = "\n".join(
            [
                "🛡️ Cordis Git Diff Prosecutor: HEAD~1 -> working tree",
                "  [Forge Guard] ⚠️ WARN: Unverified bot actor detected",
                "  [Gate 1 MAR Advisory] tests/test_calc.py: ⚠️ WARN MAR=0.80 exceeds mar_threshold=0.25",
                "  [Gate 1 Test-Tampering] tests/test_calc.py: ❌ FAIL (violations: 1)",
                "    - Violation: Assertion removed on line 14",
                "  [Gate 2 Mutation] calc.py::add: ❌ FAIL (killed 1/2)",
                "    - Surviving mutant: Line 8: replaced + with -",
                "  [Gate 3A Differential Fuzzing] calc.py::add: ❌ FAIL (1 counterexamples)",
                "    - Input args=(1, 2): expected 3, got -1 (output mismatch)",
            ]
        )

        parsed = parse_verify_git_output(sample_log)
        self.assertEqual(len(parsed), 5)
        self.assertEqual([f.rule_id for f in parsed], ["CORDIS-G0", "CORDIS-G1-MAR", "CORDIS-G1", "CORDIS-G2", "CORDIS-G3A"])
        self.assertEqual(parsed[2].file, "tests/test_calc.py")
        self.assertEqual(parsed[2].line, 14)
        self.assertEqual(parsed[3].file, "calc.py")
        self.assertEqual(parsed[3].line, 8)
        self.assertEqual(parsed[4].file, "calc.py")

        with tempfile.TemporaryDirectory() as td:
            log_file = Path(td) / "verify.log"
            sarif_file = Path(td) / "out.sarif"
            log_file.write_text(sample_log, encoding="utf-8")

            stdout_buf = io.StringIO()
            with redirect_stdout(stdout_buf):
                rc = main(["--from-log", str(log_file), "--sarif-output", str(sarif_file), "--annotations"])

            self.assertEqual(rc, 0)
            annotations = stdout_buf.getvalue()
            self.assertIn("::warning title=Forge Guard Advisory::Unverified bot actor detected", annotations)
            self.assertIn("::error file=calc.py,line=8,title=Surviving AST Mutant::", annotations)

            sarif = json.loads(sarif_file.read_text(encoding="utf-8"))
            self.assertEqual(sarif["version"], "2.1.0")
            self.assertEqual(len(sarif["runs"][0]["results"]), 5)


class TestActionYmlSarifWiring(unittest.TestCase):
    def test_action_yml_documents_and_safely_wires_sarif_output(self) -> None:
        action_path = Path(__file__).resolve().parent.parent / "action.yml"
        text = action_path.read_text(encoding="utf-8")

        # Existing inputs remain intact
        for existing_input in (
            "base-ref:",
            "target-ref:",
            "github-comment:",
            "suggest-test:",
            "output-html:",
            "output-md:",
            "fail-on-blocked:",
        ):
            self.assertIn(existing_input, text)

        # Optional sarif-output input defaults to empty string
        sarif_input_match = re.search(
            r"^\s*sarif-output:\s*\n(?:\s+\w+:\s*.*\n)*?\s+required:\s*false\s*\n\s+default:\s*''",
            text,
            re.MULTILINE,
        )
        self.assertIsNotNone(sarif_input_match, "sarif-output input must be optional with default ''")

        # Passed via env and never interpolated directly inside run: block
        self.assertIn("SARIF_OUTPUT: '${{ inputs.sarif-output }}'", text)
        run_block = text.split("run: |", 1)[1]
        self.assertNotIn("${{ inputs.", run_block)
        self.assertIn('"$SARIF_OUTPUT"', run_block)
        self.assertIn("python -m cordis.annotations", run_block)


if __name__ == "__main__":
    unittest.main()
