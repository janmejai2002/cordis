# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.3.x` | Yes |
| `< 0.3.0` | No |

## Runtime Security & Privacy Properties

The `cordis-verify` core engine is built to audit untrusted code changes locally without external exposure:

- **Zero hard runtime dependencies**: `pyproject.toml` declares `dependencies = []`. On Python 3.11+, Cordis uses only the Python standard library (`ast`, `hashlib`, `sqlite3`, `subprocess`, `tomllib`, etc.). On Python 3.10 where stdlib `tomllib` is absent, `cordis/config.py` optionally imports `tomli` if installed and otherwise falls back to a built-in minimal TOML subset parser.
- **No network calls**: The `cordis` Python package makes zero outbound network requests and zero LLM API calls. All AST analysis, mutation testing, fuzzing, and hook checks execute locally. (If you enable PR commenting in GitHub Actions via `.github/workflows/cordis.yml`, the workflow's `actions/github-script` step posts the generated Markdown report using your workflow's `GITHUB_TOKEN`.)
- **No remote data retention**: Cordis does not transmit source code, diffs, or telemetry off-machine. Local files are created only when explicitly invoked or configured:
  - `--output-md` / `--output-html` (or `cordis demo`, which writes `cordis_report.html` in the working directory)
  - `.cordis_memory.db` when `cordis memory-inject` or the episodic memory ledger is used
  - `.cordis_attestation.json` when `cordis hooks stop-gate` writes a local attestation receipt
  - Temporary `.cordis.bak` backup files created during in-place Gate 2 mutation and cleaned up via `try`/`finally` and `atexit` recovery

## Execution Threat Model

- **Code execution during Gate 2 & Gate 3A**: Gate 2 (`cordis/mutator.py`) executes your repository's test suite (`pytest` / `test_command` or in-memory test compilation), and Gate 3A (`cordis/fuzzer.py`) imports and executes modified Python functions in-process. Gate 1 (`cordis/ast_gate.py`) parses ASTs statically without executing code.
- **Untrusted PRs**: Because running tests or fuzzing untrusted PR code executes code from the diff, always run CI verification on untrusted external pull requests inside an isolated, least-privilege CI runner or container rather than a privileged developer machine.

## Reporting a Vulnerability

If you discover a security vulnerability or gate bypass (such as an AST/hook firewall evasion, fail-open condition, path traversal, or unsafe execution path in `cordis/`), please report it privately rather than opening a public issue:

- Email **janmejai2002@gmail.com** with a description of the issue and a minimal reproduction diff or script.

We will acknowledge receipt within 48 hours and coordinate a fix and disclosure timeline.
