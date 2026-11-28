"""GitHub Actions workflow annotations and SARIF 2.1.0 exporter for Cordis findings.

Zero external dependencies (Python 3.11+ stdlib only).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cordis import __version__ as CORDIS_VERSION

SARIF_VERSION = "2.1.0"
SARIF_SCHEMA_URL = "https://json.schemastore.org/sarif-2.1.0.json"
TOOL_NAME = "Cordis"
TOOL_INFORMATION_URI = "https://github.com/Janmejai/cordis"
DEFAULT_RULE_ID = "CORDIS-001"

_ERROR_LEVELS = frozenset({
    "error",
    "err",
    "fatal",
    "critical",
    "high",
    "fail",
    "failed",
    "block",
    "blocked",
})
_WARNING_LEVELS = frozenset({
    "warning",
    "warn",
    "medium",
    "advisory",
})
_NOTE_LEVELS = frozenset({
    "notice",
    "note",
    "info",
    "informational",
    "low",
})

_LINE_HINT_RE = re.compile(r"\bline\s+(\d+)\b", re.IGNORECASE)
_G0_FAIL_RE = re.compile(r"^\s*\[Forge Guard\]\s+.*?FAIL:\s*(.+)$")
_G0_WARN_RE = re.compile(r"^\s*\[Forge Guard\]\s+.*?WARN:\s*(.+)$")
_G1_MAR_RE = re.compile(r"^\s*\[Gate 1 MAR Advisory\]\s+(.+?):\s+.*?WARN\s+(.+)$")
_G1_HEADER_RE = re.compile(r"^\s*\[Gate 1 Test-Tampering\]\s+(.+?):\s+")
_G2_HEADER_RE = re.compile(r"^\s*\[Gate 2 Mutation\]\s+(.+?)::(.+?):\s+")
_G3A_HEADER_RE = re.compile(r"^\s*\[Gate 3A Differential Fuzzing\]\s+(.+?)::(.+?):\s+")
_VIOLATION_RE = re.compile(r"^\s*-\s+Violation:\s*(.+)$")
_MUTANT_RE = re.compile(r"^\s*-\s+Surviving mutant:\s*(.+)$")
_FUZZ_CX_RE = re.compile(r"^\s*-\s+(Input args=.+)$")


@dataclass(frozen=True)
class Finding:
    """Normalized Cordis gate finding suitable for GitHub annotations and SARIF."""

    message: str
    file: str | None = None
    line: int | None = None
    end_line: int | None = None
    column: int | None = None
    end_column: int | None = None
    severity: str = "error"
    rule_id: str = DEFAULT_RULE_ID
    title: str | None = None
    gate: str | None = None


def _get_field(item: Any, *names: str, default: Any = None) -> Any:
    if isinstance(item, Mapping):
        for name in names:
            if name in item and item[name] is not None:
                return item[name]
        return default
    for name in names:
        value = getattr(item, name, None)
        if value is not None:
            return value
    return default


def _parse_positive_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value > 0 else None
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdigit():
            parsed = int(stripped)
            return parsed if parsed > 0 else None
    return None


def _normalize_path(raw: Any) -> str | None:
    if raw is None:
        return None
    text = str(raw).strip().replace("\\", "/")
    if text.startswith("./"):
        text = text[2:]
    return text or None


def _normalize_rule_id(raw_rule: Any, gate: str | None) -> str:
    if raw_rule is not None:
        cleaned = str(raw_rule).strip()
        if cleaned:
            return cleaned
    if gate:
        token = re.sub(r"[^A-Za-z0-9._-]+", "-", gate.strip()).strip("-").upper()
        if token:
            return f"CORDIS-{token}"
    return DEFAULT_RULE_ID


def _normalize_finding(item: Any) -> Finding:
    if isinstance(item, Finding):
        file_path = _normalize_path(item.file)
        line = _parse_positive_int(item.line)
        end_line = _parse_positive_int(item.end_line)
        if line is None or (end_line is not None and end_line < line):
            end_line = None
        column = _parse_positive_int(item.column)
        end_column = _parse_positive_int(item.end_column)
        if column is None or (end_column is not None and end_column < column):
            end_column = None
        return Finding(
            message=str(item.message),
            file=file_path,
            line=line,
            end_line=end_line,
            column=column,
            end_column=end_column,
            severity=str(item.severity or "error"),
            rule_id=_normalize_rule_id(item.rule_id, item.gate),
            title=str(item.title).strip() if item.title else None,
            gate=str(item.gate).strip() if item.gate else None,
        )

    raw_file = _get_field(item, "file", "file_path", "path", "filename", "uri")
    raw_line = _get_field(item, "line", "lineno", "start_line", "line_number")
    raw_end_line = _get_field(item, "end_line", "end_lineno")
    raw_col = _get_field(item, "col", "column", "start_column")
    raw_end_col = _get_field(item, "end_col", "end_column")
    raw_severity = _get_field(item, "severity", "level", "kind", default="error")
    raw_message = _get_field(item, "message", "description", "detail", "text", "reason", default="")
    raw_gate = _get_field(item, "gate", "category")
    gate = str(raw_gate).strip() if raw_gate is not None and str(raw_gate).strip() else None
    raw_rule = _get_field(item, "rule_id", "ruleId", "rule", "code", "id")
    raw_title = _get_field(item, "title", "rule_name", "short_description", "name")
    title = str(raw_title).strip() if raw_title is not None and str(raw_title).strip() else None

    line = _parse_positive_int(raw_line)
    end_line = _parse_positive_int(raw_end_line)
    if line is None or (end_line is not None and end_line < line):
        end_line = None

    column = _parse_positive_int(raw_col)
    end_column = _parse_positive_int(raw_end_col)
    if column is None or (end_column is not None and end_column < column):
        end_column = None

    return Finding(
        message=str(raw_message),
        file=_normalize_path(raw_file),
        line=line,
        end_line=end_line,
        column=column,
        end_column=end_column,
        severity=str(raw_severity).strip() if raw_severity is not None else "error",
        rule_id=_normalize_rule_id(raw_rule, gate),
        title=title,
        gate=gate,
    )


def _map_github_level(severity: str) -> str:
    norm = severity.strip().lower()
    if norm in _WARNING_LEVELS:
        return "warning"
    if norm in _NOTE_LEVELS:
        return "notice"
    if norm in _ERROR_LEVELS:
        return "error"
    return "error"


def _map_sarif_level(severity: str) -> str:
    norm = severity.strip().lower()
    if norm in _WARNING_LEVELS:
        return "warning"
    if norm in _NOTE_LEVELS:
        return "note"
    if norm == "none":
        return "none"
    if norm in _ERROR_LEVELS:
        return "error"
    return "error"


def _escape_github_data(value: str) -> str:
    """Escape GitHub Actions workflow command message data (%, \\r, \\n)."""
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _escape_github_property(value: str) -> str:
    """Escape GitHub Actions workflow command property values (%, \\r, \\n, :, ,)."""
    return (
        _escape_github_data(value)
        .replace(":", "%3A")
        .replace(",", "%2C")
    )


def format_github_annotations(findings: Iterable[Any]) -> str:
    """Format Cordis verify-git / gate findings into GitHub Actions workflow commands.

    Emits one command per finding (e.g. ``::error file=...,line=...::...`` or
    ``::warning file=...,line=...::...``), escaping ``%``, ``\\r``, and ``\\n``,
    and omitting missing line numbers or file paths cleanly.
    """
    lines: list[str] = []
    for raw in findings:
        finding = _normalize_finding(raw)
        level = _map_github_level(finding.severity)

        props: list[str] = []
        if finding.file:
            props.append(f"file={_escape_github_property(finding.file)}")
        if finding.line is not None:
            props.append(f"line={finding.line}")
            if finding.end_line is not None:
                props.append(f"endLine={finding.end_line}")
        if finding.column is not None:
            props.append(f"col={finding.column}")
            if finding.end_column is not None:
                props.append(f"endColumn={finding.end_column}")
        if finding.title:
            props.append(f"title={_escape_github_property(finding.title)}")

        escaped_msg = _escape_github_data(finding.message)
        if props:
            lines.append(f"::{level} {','.join(props)}::{escaped_msg}")
        else:
            lines.append(f"::{level}::{escaped_msg}")

    return "\n".join(lines)


def build_sarif_report(
    findings: Iterable[Any],
    tool_version: str = CORDIS_VERSION,
) -> dict[str, Any]:
    """Build a SARIF 2.1.0 JSON-serializable report dict from Cordis findings."""
    rules_by_id: dict[str, dict[str, Any]] = {}
    results: list[dict[str, Any]] = []

    for raw in findings:
        finding = _normalize_finding(raw)
        level = _map_sarif_level(finding.severity)

        if finding.rule_id not in rules_by_id:
            short_desc = finding.title or f"Cordis gate finding ({finding.rule_id})"
            rules_by_id[finding.rule_id] = {
                "id": finding.rule_id,
                "shortDescription": {"text": short_desc},
                "defaultConfiguration": {"level": level},
            }

        physical_location: dict[str, Any] = {
            "artifactLocation": {"uri": finding.file or ""},
        }
        if finding.line is not None:
            region: dict[str, Any] = {"startLine": finding.line}
            if finding.end_line is not None:
                region["endLine"] = finding.end_line
            if finding.column is not None:
                region["startColumn"] = finding.column
            if finding.end_column is not None:
                region["endColumn"] = finding.end_column
            physical_location["region"] = region

        results.append(
            {
                "ruleId": finding.rule_id,
                "level": level,
                "message": {"text": finding.message},
                "locations": [{"physicalLocation": physical_location}],
            }
        )

    return {
        "$schema": SARIF_SCHEMA_URL,
        "version": SARIF_VERSION,
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": TOOL_NAME,
                        "version": tool_version,
                        "informationUri": TOOL_INFORMATION_URI,
                        "rules": list(rules_by_id.values()),
                    }
                },
                "results": results,
            }
        ],
    }


def write_sarif_report(
    findings: Iterable[Any],
    output_path: str | Path,
    tool_version: str = CORDIS_VERSION,
) -> Path:
    """Serialize findings as a SARIF 2.1.0 JSON file and return its ``Path``."""
    report = build_sarif_report(findings, tool_version=tool_version)
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return dest


def _extract_line_hint(text: str) -> int | None:
    match = _LINE_HINT_RE.search(text)
    return int(match.group(1)) if match else None


def parse_verify_git_output(log_text: str) -> list[Finding]:
    """Extract structured findings from ``cordis verify-git`` console output."""
    findings: list[Finding] = []
    current_gate: str | None = None
    current_file: str | None = None
    current_fn: str | None = None

    for raw_line in log_text.splitlines():
        m_g0_fail = _G0_FAIL_RE.match(raw_line)
        if m_g0_fail:
            findings.append(
                Finding(
                    message=m_g0_fail.group(1).strip(),
                    severity="error",
                    rule_id="CORDIS-G0",
                    title="Forge Guard Violation",
                    gate="gate0",
                )
            )
            continue

        m_g0_warn = _G0_WARN_RE.match(raw_line)
        if m_g0_warn:
            findings.append(
                Finding(
                    message=m_g0_warn.group(1).strip(),
                    severity="warning",
                    rule_id="CORDIS-G0",
                    title="Forge Guard Advisory",
                    gate="gate0",
                )
            )
            continue

        m_mar = _G1_MAR_RE.match(raw_line)
        if m_mar:
            findings.append(
                Finding(
                    file=m_mar.group(1).strip(),
                    message=m_mar.group(2).strip(),
                    severity="warning",
                    rule_id="CORDIS-G1-MAR",
                    title="High Mock-to-Assertion Ratio",
                    gate="gate1",
                )
            )
            continue

        m_g1 = _G1_HEADER_RE.match(raw_line)
        if m_g1:
            current_gate = "gate1"
            current_file = m_g1.group(1).strip()
            current_fn = None
            continue

        m_g2 = _G2_HEADER_RE.match(raw_line)
        if m_g2:
            current_gate = "gate2"
            current_file = m_g2.group(1).strip()
            current_fn = m_g2.group(2).strip()
            continue

        m_g3a = _G3A_HEADER_RE.match(raw_line)
        if m_g3a:
            current_gate = "gate3a"
            current_file = m_g3a.group(1).strip()
            current_fn = m_g3a.group(2).strip()
            continue

        if current_gate == "gate1":
            m_viol = _VIOLATION_RE.match(raw_line)
            if m_viol:
                msg = m_viol.group(1).strip()
                findings.append(
                    Finding(
                        file=current_file,
                        line=_extract_line_hint(msg),
                        message=msg,
                        severity="error",
                        rule_id="CORDIS-G1",
                        title="AST Test-Tampering Violation",
                        gate="gate1",
                    )
                )
                continue

        if current_gate == "gate2":
            m_mut = _MUTANT_RE.match(raw_line)
            if m_mut:
                desc = m_mut.group(1).strip()
                prefix = f"{current_fn}: " if current_fn and current_fn != "<module>" else ""
                findings.append(
                    Finding(
                        file=current_file,
                        line=_extract_line_hint(desc),
                        message=f"{prefix}Surviving mutant: {desc}",
                        severity="error",
                        rule_id="CORDIS-G2",
                        title="Surviving AST Mutant",
                        gate="gate2",
                    )
                )
                continue

        if current_gate == "gate3a":
            m_cx = _FUZZ_CX_RE.match(raw_line)
            if m_cx:
                msg = m_cx.group(1).strip()
                prefix = f"{current_fn}: " if current_fn else ""
                findings.append(
                    Finding(
                        file=current_file,
                        message=f"{prefix}{msg}",
                        severity="error",
                        rule_id="CORDIS-G3A",
                        title="Differential Fuzzing Counterexample",
                        gate="gate3a",
                    )
                )
                continue

        if raw_line.strip() and not raw_line.startswith(" "):
            current_gate = None
            current_file = None
            current_fn = None

    return findings


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for converting Cordis verify-git logs into annotations and SARIF."""
    parser = argparse.ArgumentParser(
        description="Emit GitHub Actions annotations and SARIF 2.1.0 reports from Cordis findings."
    )
    parser.add_argument(
        "--from-log",
        default=None,
        help="Path to a cordis verify-git log file to parse findings from",
    )
    parser.add_argument(
        "--sarif-output",
        default=None,
        help="Optional path where the SARIF 2.1.0 report JSON will be written",
    )
    parser.add_argument(
        "--annotations",
        action="store_true",
        help="Print GitHub Actions workflow command annotations to stdout",
    )
    parser.add_argument(
        "--tool-version",
        default=CORDIS_VERSION,
        help=f"Tool version string recorded in SARIF output (default: {CORDIS_VERSION})",
    )
    args = parser.parse_args(argv)

    findings: list[Finding] = []
    if args.from_log:
        log_path = Path(args.from_log)
        if log_path.is_file():
            findings = parse_verify_git_output(log_path.read_text(encoding="utf-8", errors="replace"))

    if args.annotations:
        rendered = format_github_annotations(findings)
        if rendered:
            print(rendered)

    if args.sarif_output:
        write_sarif_report(findings, args.sarif_output, tool_version=args.tool_version)

    return 0


if __name__ == "__main__":
    sys.exit(main())
