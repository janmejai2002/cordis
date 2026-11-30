"""Deterministic verification for the Cordis baked optical-bench sequence.

Checks, without any third-party dependency:
  1. Exactly 48 files matching ``frame-###.webp`` under ``web/assets/3d/bench/``,
     with contiguous indices 0..47.
  2. Each frame <= 40 KB (40,960 bytes) and starts with ``RIFF....WEBP``.
  3. Total bytes across all 48 frames <= 1,400 KB (1,433,600 bytes).
  4. ``poster.webp`` exists, starts with ``RIFF....WEBP``, and <= 130 KB.
  5. ``poster.jpg`` exists, starts with JPEG magic ``FF D8``, and <= 160 KB.
  6. ``gates.json`` parses, has exact keys ``g0, g1, g2, g3a``, and each
     entry has numeric ``x, y`` in ``[0, 1]``.

Usage:  python web/scripts/verify_frames.py
Exit code 0 on success, 1 on any failure.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

EXPECTED_FRAME_COUNT = 48
MAX_FRAME_BYTES = 40 * 1024
MAX_TOTAL_BYTES = 1400 * 1024
MAX_POSTER_WEBP_BYTES = 130 * 1024
MAX_POSTER_JPG_BYTES = 160 * 1024
REQUIRED_GATES = ("g0", "g1", "g2", "g3a")
FRAME_NAME_RE = re.compile(r"^frame-(\d{3})\.webp$")


def _is_webp(data: bytes) -> bool:
    return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"


def _is_jpeg(data: bytes) -> bool:
    return len(data) >= 3 and data[:2] == b"\xff\xd8" and data[2] == 0xFF


def _is_unit_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0.0 <= float(value) <= 1.0


def verify_bench_dir(bench_dir: pathlib.Path) -> tuple[bool, list[str], list[str]]:
    """Verify baked bench assets in ``bench_dir``.

    Returns ``(ok, rows, failures)`` where ``rows`` are formatted table lines.
    """
    rows: list[str] = []
    failures: list[str] = []

    if not bench_dir.is_dir():
        failures.append(f"Directory missing: {bench_dir}")
        return False, rows, failures

    matched_frames: dict[int, pathlib.Path] = {}
    extra_frame_files: list[str] = []
    for entry in sorted(bench_dir.iterdir()):
        if not entry.is_file():
            continue
        m = FRAME_NAME_RE.match(entry.name)
        if m:
            idx = int(m.group(1))
            matched_frames[idx] = entry
        elif entry.name.startswith("frame-") and entry.suffix.lower() == ".webp":
            extra_frame_files.append(entry.name)

    if extra_frame_files:
        failures.append(f"Unexpected frame files: {extra_frame_files}")

    expected_indices = list(range(EXPECTED_FRAME_COUNT))
    actual_indices = sorted(matched_frames.keys())
    if len(actual_indices) != EXPECTED_FRAME_COUNT or actual_indices != expected_indices:
        missing = sorted(set(expected_indices) - set(actual_indices))
        unexpected = sorted(set(actual_indices) - set(expected_indices))
        failures.append(
            f"Frame set mismatch: found {len(actual_indices)} files "
            f"(missing={missing[:8]}, unexpected={unexpected[:8]})"
        )

    total_bytes = 0
    max_frame_bytes = 0
    bad_magic: list[str] = []
    oversized: list[str] = []

    for idx in expected_indices:
        fpath = matched_frames.get(idx)
        if fpath is None:
            continue
        data = fpath.read_bytes()
        size = len(data)
        total_bytes += size
        if size > max_frame_bytes:
            max_frame_bytes = size
        if not _is_webp(data):
            bad_magic.append(fpath.name)
        if size > MAX_FRAME_BYTES:
            oversized.append(f"{fpath.name} ({size:,} B)")

    if bad_magic:
        failures.append(f"Invalid RIFF/WEBP header in frames: {bad_magic}")
    if oversized:
        failures.append(f"Frames exceeding {MAX_FRAME_BYTES:,} B: {oversized}")
    if total_bytes > MAX_TOTAL_BYTES:
        failures.append(f"Total frame bytes {total_bytes:,} exceeds {MAX_TOTAL_BYTES:,}")

    frame_count = len(matched_frames)
    avg_bytes = total_bytes / frame_count if frame_count else 0.0
    rows.append(
        f"{'frames (000..047)':<24} | {'OK' if not (bad_magic or oversized or len(actual_indices) != EXPECTED_FRAME_COUNT or total_bytes > MAX_TOTAL_BYTES) else 'FAIL':<4} | "
        f"{frame_count:>2} files, total {total_bytes:>9,} B (avg {avg_bytes:,.0f} B, max {max_frame_bytes:,} B)"
    )

    # Check poster.webp
    poster_webp = bench_dir / "poster.webp"
    if not poster_webp.is_file():
        failures.append("poster.webp: missing")
        rows.append(f"{'poster.webp':<24} | FAIL | missing")
    else:
        pw_data = poster_webp.read_bytes()
        pw_ok = _is_webp(pw_data) and len(pw_data) <= MAX_POSTER_WEBP_BYTES
        if not _is_webp(pw_data):
            failures.append("poster.webp: invalid RIFF/WEBP magic")
        if len(pw_data) > MAX_POSTER_WEBP_BYTES:
            failures.append(f"poster.webp: {len(pw_data):,} B exceeds {MAX_POSTER_WEBP_BYTES:,} B")
        rows.append(f"{'poster.webp':<24} | {'OK' if pw_ok else 'FAIL':<4} | {len(pw_data):>9,} B / {MAX_POSTER_WEBP_BYTES:,} B max")

    # Check poster.jpg
    poster_jpg = bench_dir / "poster.jpg"
    if not poster_jpg.is_file():
        failures.append("poster.jpg: missing")
        rows.append(f"{'poster.jpg':<24} | FAIL | missing")
    else:
        pj_data = poster_jpg.read_bytes()
        pj_ok = _is_jpeg(pj_data) and len(pj_data) <= MAX_POSTER_JPG_BYTES
        if not _is_jpeg(pj_data):
            failures.append("poster.jpg: invalid JPEG magic")
        if len(pj_data) > MAX_POSTER_JPG_BYTES:
            failures.append(f"poster.jpg: {len(pj_data):,} B exceeds {MAX_POSTER_JPG_BYTES:,} B")
        rows.append(f"{'poster.jpg':<24} | {'OK' if pj_ok else 'FAIL':<4} | {len(pj_data):>9,} B / {MAX_POSTER_JPG_BYTES:,} B max")

    # Check gates.json
    gates_path = bench_dir / "gates.json"
    if not gates_path.is_file():
        failures.append("gates.json: missing")
        rows.append(f"{'gates.json':<24} | FAIL | missing")
    else:
        gates_ok = True
        try:
            gates_obj = json.loads(gates_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - verifier must report parse failures cleanly
            failures.append(f"gates.json: invalid JSON ({exc})")
            gates_ok = False
            gates_obj = None

        if isinstance(gates_obj, dict):
            if set(gates_obj.keys()) != set(REQUIRED_GATES):
                failures.append(
                    f"gates.json: keys must be exactly {list(REQUIRED_GATES)}, got {sorted(gates_obj.keys())}"
                )
                gates_ok = False
            for gate_key in REQUIRED_GATES:
                coords = gates_obj.get(gate_key)
                if not isinstance(coords, dict) or not _is_unit_number(coords.get("x")) or not _is_unit_number(coords.get("y")):
                    failures.append(f"gates.json[{gate_key!r}]: expected {{x, y}} in [0, 1], got {coords!r}")
                    gates_ok = False
        elif gates_obj is not None:
            failures.append("gates.json: top-level JSON must be an object")
            gates_ok = False

        summary_str = ", ".join(
            f"{k}=({gates_obj[k]['x']:.3f},{gates_obj[k]['y']:.3f})"
            for k in REQUIRED_GATES
            if isinstance(gates_obj, dict) and isinstance(gates_obj.get(k), dict) and _is_unit_number(gates_obj[k].get("x")) and _is_unit_number(gates_obj[k].get("y"))
        )
        rows.append(f"{'gates.json':<24} | {'OK' if gates_ok else 'FAIL':<4} | {summary_str or 'invalid'}")

    return len(failures) == 0, rows, failures


def main() -> int:
    bench_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "3d" / "bench"
    ok, rows, failures = verify_bench_dir(bench_dir)
    print(f"{'Asset':<24} | {'Stat':<4} | Details")
    print("-" * 78)
    for row in rows:
        print(row)
    if not ok:
        print("\nFAILURES:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
