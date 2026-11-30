"""Project configuration loader for optional ``cordis.toml``."""
from __future__ import annotations

import ast
import fnmatch
import re
import shlex
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover - Python 3.10 fallback
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ModuleNotFoundError:
        tomllib = None  # type: ignore[assignment]


DEFAULT_ENABLED_GATES: tuple[str, ...] = ("gate0", "gate1", "gate2", "gate3a")

_KNOWN_CONFIG_KEYS: frozenset[str] = frozenset({"exclude_paths", "mar_threshold", "test_command", "enabled_gates"})

_GATE_ALIASES: dict[str, str] = {
    "gate0": "gate0",
    "0": "gate0",
    "forge": "gate0",
    "forgeguard": "gate0",
    "gate1": "gate1",
    "1": "gate1",
    "ast": "gate1",
    "astgate": "gate1",
    "tampering": "gate1",
    "gate2": "gate2",
    "2": "gate2",
    "mutation": "gate2",
    "mutator": "gate2",
    "gate3a": "gate3a",
    "3a": "gate3a",
    "fuzz": "gate3a",
    "fuzzer": "gate3a",
    "fuzzing": "gate3a",
    "gate3b": "gate3b",
    "3b": "gate3b",
    "bench": "gate3b",
    "benchmark": "gate3b",
}


def normalize_gate_name(name: str) -> str:
    """Normalize a gate identifier (e.g. 'Gate 2', 'mutation', 'gate_2') to canonical form."""
    cleaned = re.sub(r"[\s_\-]+", "", name.strip().lower())
    return _GATE_ALIASES.get(cleaned, cleaned)


def _strip_toml_comment(line: str) -> str:
    """Strip trailing `# ...` comments outside of quoted strings."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "'" and not in_double:
            in_single = not in_single
        elif ch == "#" and not in_single and not in_double:
            return line[:idx]
    return line


def _parse_toml_fallback(text: str) -> dict[str, Any]:
    """Minimal zero-dependency TOML subset parser for Python 3.10 without tomli."""
    data: dict[str, Any] = {}
    current: dict[str, Any] = data
    pending_key: str | None = None
    pending_buf: list[str] = []

    def _eval_value(raw: str) -> Any:
        val = raw.strip()
        if val == "true":
            return True
        if val == "false":
            return False
        # Replace standalone TOML booleans inside lists
        py_expr = re.sub(r"\btrue\b", "True", val)
        py_expr = re.sub(r"\bfalse\b", "False", py_expr)
        return ast.literal_eval(py_expr)

    for raw_line in text.splitlines():
        line = _strip_toml_comment(raw_line).strip()
        if not line:
            continue
        if pending_key is not None:
            pending_buf.append(line)
            joined = " ".join(pending_buf)
            if joined.count("[") <= joined.count("]"):
                current[pending_key] = _eval_value(joined)
                pending_key = None
                pending_buf = []
            continue

        if line.startswith("[") and line.endswith("]"):
            section_path = [p.strip().strip('"').strip("'") for p in line[1:-1].split(".")]
            target = data
            for part in section_path:
                if part:
                    target = target.setdefault(part, {})
            current = target
            continue

        if "=" in line:
            key, val_part = line.split("=", 1)
            key = key.strip().strip('"').strip("'")
            val_part = val_part.strip()
            if val_part.startswith("[") and val_part.count("[") > val_part.count("]"):
                pending_key = key
                pending_buf = [val_part]
            else:
                current[key] = _eval_value(val_part)

    if pending_key is not None:
        current[pending_key] = _eval_value(" ".join(pending_buf))
    return data


def _parse_toml_bytes(raw: bytes) -> dict[str, Any]:
    if tomllib is not None:
        return tomllib.loads(raw.decode("utf-8"))
    return _parse_toml_fallback(raw.decode("utf-8"))


@dataclass
class CordisConfig:
    """Configuration loaded from an optional repository-root ``cordis.toml``."""

    exclude_paths: list[str] = field(default_factory=list)
    mar_threshold: float = 0.25
    test_command: list[str] | None = None
    enabled_gates: list[str] = field(default_factory=lambda: list(DEFAULT_ENABLED_GATES))
    config_path: str | None = None
    parse_error: str | None = None
    validation_errors: list[str] = field(default_factory=list)

    def is_gate_enabled(self, gate: str) -> bool:
        """Return True if the specified gate is enabled in ``enabled_gates``."""
        target = normalize_gate_name(gate)
        enabled_set = {normalize_gate_name(g) for g in self.enabled_gates}
        return target in enabled_set

    def is_excluded(self, rel_path: str) -> bool:
        """Return True if ``rel_path`` matches any pattern in ``exclude_paths``."""
        norm_path = rel_path.replace("\\", "/").lstrip("./")
        if not norm_path:
            return False
        posix_path = PurePosixPath(norm_path)
        for pattern in self.exclude_paths:
            pat = pattern.replace("\\", "/").strip()
            if not pat:
                continue
            if pat.startswith("./"):
                pat = pat[2:]
            if pat.endswith("/"):
                if norm_path.startswith(pat) or f"/{pat}" in f"/{norm_path}":
                    return True
                continue
            has_wildcard = any(ch in pat for ch in ("*", "?", "["))
            if not has_wildcard:
                if norm_path == pat or norm_path.startswith(pat + "/"):
                    return True
            if fnmatch.fnmatch(norm_path, pat):
                return True
            if "/**/" in pat and fnmatch.fnmatch(norm_path, pat.replace("/**/", "/")):
                return True
            try:
                if posix_path.match(pat):
                    return True
            except ValueError:
                pass
        return False


def _extract_section(data: dict[str, Any]) -> dict[str, Any]:
    """Merge top-level, ``[tool.cordis]``, and ``[cordis]`` keys (highest priority last)."""
    merged: dict[str, Any] = {}
    for k, v in data.items():
        if not isinstance(v, dict):
            merged[k] = v
    tool_tbl = data.get("tool")
    if isinstance(tool_tbl, dict) and isinstance(tool_tbl.get("cordis"), dict):
        merged.update(tool_tbl["cordis"])
    cordis_tbl = data.get("cordis")
    if isinstance(cordis_tbl, dict):
        merged.update(cordis_tbl)
    return merged


def load_config(repo_dir: str | Path = ".") -> CordisConfig:
    """Load optional ``cordis.toml`` from ``repo_dir``.

    Returns default ``CordisConfig`` when ``cordis.toml`` does not exist or cannot be parsed.
    """
    cfg_path = Path(repo_dir) / "cordis.toml"
    if not cfg_path.is_file():
        return CordisConfig()

    try:
        raw_data = _parse_toml_bytes(cfg_path.read_bytes())
    except Exception as exc:
        msg = f"Failed to parse {cfg_path}: {exc}"
        sys.stderr.write(
            f"🛑 [Cordis Config Error]: {msg}. Config settings IGNORED; falling back to defaults.\n"
        )
        return CordisConfig(config_path=str(cfg_path), parse_error=msg)

    section = _extract_section(raw_data)

    # Schema validation: unknown keys and wrong types become actionable errors.
    validation_errors: list[str] = []
    for key in section:
        if key not in _KNOWN_CONFIG_KEYS:
            validation_errors.append(
                f"Unknown key '{key}' in cordis.toml (supported: {', '.join(sorted(_KNOWN_CONFIG_KEYS))})"
            )
    if "exclude_paths" in section and not isinstance(section["exclude_paths"], (str, list)):
        validation_errors.append(
            f"exclude_paths must be a string or list of strings (got {type(section['exclude_paths']).__name__})"
        )
    if "mar_threshold" in section and (
        not isinstance(section["mar_threshold"], (int, float)) or isinstance(section["mar_threshold"], bool)
    ):
        validation_errors.append(
            f"mar_threshold must be a non-negative number (got {section['mar_threshold']!r})"
        )
    if "test_command" in section and not isinstance(section["test_command"], (str, list)):
        validation_errors.append(
            f"test_command must be a string or list of strings (got {type(section['test_command']).__name__})"
        )
    if "enabled_gates" in section and not isinstance(section["enabled_gates"], list):
        validation_errors.append(
            f"enabled_gates must be a list of strings (got {type(section['enabled_gates']).__name__})"
        )

    if validation_errors:
        for err in validation_errors:
            sys.stderr.write(f"⚠️ [Cordis Config Warning]: {err}\n")

    # exclude_paths
    raw_excludes = section.get("exclude_paths", [])
    exclude_paths: list[str] = []
    if isinstance(raw_excludes, str):
        if raw_excludes.strip():
            exclude_paths = [raw_excludes.strip()]
    elif isinstance(raw_excludes, list):
        exclude_paths = [str(p).strip() for p in raw_excludes if isinstance(p, str) and p.strip()]

    # mar_threshold
    raw_mar = section.get("mar_threshold", 0.25)
    if isinstance(raw_mar, (int, float)) and not isinstance(raw_mar, bool) and raw_mar >= 0:
        mar_threshold = float(raw_mar)
    else:
        mar_threshold = 0.25

    # test_command
    raw_cmd = section.get("test_command", None)
    test_command: list[str] | None = None
    if isinstance(raw_cmd, list):
        cleaned = [str(tok) for tok in raw_cmd if str(tok).strip()]
        test_command = cleaned if cleaned else None
    elif isinstance(raw_cmd, str) and raw_cmd.strip():
        test_command = shlex.split(raw_cmd.strip())

    # enabled_gates
    if "enabled_gates" in section and isinstance(section["enabled_gates"], list):
        enabled_gates = [
            normalize_gate_name(str(g))
            for g in section["enabled_gates"]
            if isinstance(g, str) and g.strip()
        ]
    else:
        enabled_gates = list(DEFAULT_ENABLED_GATES)

    return CordisConfig(
        exclude_paths=exclude_paths,
        mar_threshold=mar_threshold,
        test_command=test_command,
        enabled_gates=enabled_gates,
        config_path=str(cfg_path),
        validation_errors=validation_errors,
    )
