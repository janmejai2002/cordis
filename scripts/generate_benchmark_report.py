#!/usr/bin/env python3
"""Generate docs/benchmark/BENCHMARK_REPORT.md from `python -m cordis.cli benchmark`.

Zero external dependencies (Python standard library only). Never fabricates or
hardcodes benchmark numbers: every metric in the generated report comes
directly from the captured stdout of `python -m cordis.cli benchmark`.
"""
from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "docs" / "benchmark" / "BENCHMARK_REPORT.md"
BENCHMARK_CMD = ("-m", "cordis.cli", "benchmark")


def _get_git_head(repo_root: Path) -> str:
    """Return short git commit SHA if available, else 'unknown'."""
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except OSError:
        pass
    return "unknown"


def run_benchmark(repo_root: Path) -> subprocess.CompletedProcess[str]:
    """Execute `python -m cordis.cli benchmark` and capture exact stdout/stderr."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, *BENCHMARK_CMD],
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def build_report_markdown(
    captured_stdout: str,
    *,
    generated_at_utc: str,
    git_head: str,
    python_version: str,
    os_name: str,
) -> str:
    """Wrap exact captured benchmark stdout with reproduction metadata."""
    normalized_stdout = captured_stdout.replace("\r\n", "\n").strip("\n")
    return (
        "# Cordis Generated Benchmark Report (`cordis-verify`)\n\n"
        "> **Auto-generated artifact.** Do not hand-edit numbers in this file.  \n"
        "> Regenerate via `python scripts/generate_benchmark_report.py`, which runs "
        "`python -m cordis.cli benchmark` and embeds its exact captured stdout.\n\n"
        "## Execution Metadata\n\n"
        f"- **Command:** `python {' '.join(BENCHMARK_CMD)}`\n"
        "- **Exit Code:** `0`\n"
        f"- **Generated (UTC):** `{generated_at_utc}`\n"
        f"- **Git Commit:** `{git_head}`\n"
        f"- **Python:** `{python_version}`\n"
        f"- **Platform:** `{os_name}`\n"
        "- **Fixture Scope & Methodology:** The 5 archetypes are self-contained synthetic "
        "fixtures in [experiments/benchmark_suite.py](../../experiments/benchmark_suite.py). "
        "`Standard pytest / Codecov` and `Naive git revert (SWE-bench F2P)` are executed "
        "in-memory; `LLM PR Reviewers (CodeRabbit/Copilot)` is a methodological "
        "characterization (see [docs/CLAIMS.md](../CLAIMS.md) and "
        "[docs/BENCHMARKS.md](../BENCHMARKS.md)).\n\n"
        "---\n\n"
        f"{normalized_stdout}\n\n"
        "---\n\n"
        "<details>\n"
        "<summary>Exact captured stdout (<code>python -m cordis.cli benchmark</code>)</summary>\n\n"
        "```markdown\n"
        f"{normalized_stdout}\n"
        "```\n\n"
        "</details>\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run `python -m cordis.cli benchmark` and write a Markdown report."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Destination Markdown path (default: docs/benchmark/BENCHMARK_REPORT.md)",
    )
    args = parser.parse_args(argv)

    proc = run_benchmark(REPO_ROOT)
    if proc.returncode != 0:
        sys.stderr.write(
            f"Error: `python {' '.join(BENCHMARK_CMD)}` exited with code {proc.returncode}\n"
        )
        if proc.stderr:
            sys.stderr.write(proc.stderr)
        return proc.returncode

    if not proc.stdout.strip():
        sys.stderr.write("Error: benchmark command produced empty stdout.\n")
        return 1

    report = build_report_markdown(
        proc.stdout,
        generated_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        git_head=_get_git_head(REPO_ROOT),
        python_version=platform.python_version(),
        os_name=platform.platform(),
    )

    output_path = args.output if args.output.is_absolute() else (REPO_ROOT / args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8", newline="\n")
    print(f"Wrote benchmark report to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
