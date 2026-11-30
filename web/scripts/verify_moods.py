"""Deterministic verification for the Cordis 3D art-direction mood stills.

Checks, without any third-party dependency:
  1. ``web/assets/3d/moods/`` exists and contains exactly the 6 expected mood
     ``<mood>.webp`` files plus ``manifest.json``.
  2. Each WebP still starts with ``RIFF....WEBP``, decodes bitstream dimensions
     equal to 1440x960, is within [10 KB, 160 KB], and all 6 stills have
     distinct SHA-256 hashes.
  3. Total payload across all 6 stills <= 720 KB.
  4. ``manifest.json`` parses cleanly, matches disk byte counts, records a valid
     render backend, and contains valid normalized gate pins (``g0, g1, g2, g3a``)
     in ``[0, 1]``.
  5. ``web/scripts/render_bench_sequence.py`` exposes ``--mood`` and ``--frames``
     and registers all 6 mood keys.
  6. ``docs/audits/3D_ART_DIRECTION.md`` exists and documents all 6 moods.

Usage:  python web/scripts/verify_moods.py
Exit code 0 on success, 1 on any failure.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import struct
import sys

EXPECTED_MOODS = (
    "obsidian-studio",
    "cleanroom-titanium",
    "quarantine-crimson",
    "verified-emerald",
    "volumetric-chamber",
    "editorial-monolith",
)
EXPECTED_WIDTH = 1440
EXPECTED_HEIGHT = 960
EXPECTED_FRAME = 24
MIN_STILL_BYTES = 10 * 1024
MAX_STILL_BYTES = 160 * 1024
MAX_TOTAL_BYTES = 720 * 1024
REQUIRED_GATES = ("g0", "g1", "g2", "g3a")


def _is_unit_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0.0 <= float(value) <= 1.0


def _parse_webp_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from a WebP bitstream, or None if invalid."""
    if len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None

    chunk_fourcc = data[12:16]
    if chunk_fourcc == b"VP8 ":
        if data[23:26] != b"\x9d\x01\x2a":
            return None
        w_raw, h_raw = struct.unpack_from("<HH", data, 26)
        return (w_raw & 0x3FFF, h_raw & 0x3FFF)

    if chunk_fourcc == b"VP8L":
        if data[20] != 0x2F:
            return None
        bits = struct.unpack_from("<I", data, 21)[0]
        width = (bits & 0x3FFF) + 1
        height = ((bits >> 14) & 0x3FFF) + 1
        return (width, height)

    if chunk_fourcc == b"VP8X":
        width = int.from_bytes(data[24:27], "little") + 1
        height = int.from_bytes(data[27:30], "little") + 1
        return (width, height)

    return None


def verify_moods(repo_root: pathlib.Path) -> tuple[bool, list[str], list[str]]:
    """Verify mood stills, manifest, script CLI flags, and art-direction doc."""
    moods_dir = repo_root / "web" / "assets" / "3d" / "moods"
    render_script = repo_root / "web" / "scripts" / "render_bench_sequence.py"
    audit_doc = repo_root / "docs" / "audits" / "3D_ART_DIRECTION.md"

    rows: list[str] = []
    failures: list[str] = []

    if not moods_dir.is_dir():
        failures.append(f"Directory missing: {moods_dir}")
        return False, rows, failures

    expected_files = {f"{mood}.webp" for mood in EXPECTED_MOODS}
    actual_webp_files = {p.name for p in moods_dir.iterdir() if p.is_file() and p.suffix.lower() == ".webp"}
    missing_webps = sorted(expected_files - actual_webp_files)
    extra_webps = sorted(actual_webp_files - expected_files)
    if missing_webps:
        failures.append(f"Missing mood WebP files: {missing_webps}")
    if extra_webps:
        failures.append(f"Unexpected WebP files in moods dir: {extra_webps}")

    # Load manifest.json
    manifest_path = moods_dir / "manifest.json"
    manifest: dict[str, object] | None = None
    manifest_by_mood: dict[str, dict[str, object]] = {}
    if not manifest_path.is_file():
        failures.append("manifest.json: missing")
        rows.append(f"{'manifest.json':<24} | FAIL | missing")
    else:
        try:
            parsed = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - report malformed JSON cleanly
            failures.append(f"manifest.json: invalid JSON ({exc})")
            parsed = None
        if isinstance(parsed, dict):
            manifest = parsed
            stills = parsed.get("stills")
            if isinstance(stills, list):
                for entry in stills:
                    if isinstance(entry, dict) and isinstance(entry.get("mood"), str):
                        manifest_by_mood[entry["mood"]] = entry
            m_ok = (
                parsed.get("schema_version") == 1
                and parsed.get("mood_count") == len(EXPECTED_MOODS)
                and parsed.get("still_count") == len(EXPECTED_MOODS)
                and len(manifest_by_mood) == len(EXPECTED_MOODS)
            )
            if not m_ok:
                failures.append("manifest.json: invalid counts or schema_version")
            rows.append(
                f"{'manifest.json':<24} | {'OK' if m_ok else 'FAIL':<4} | "
                f"{len(manifest_by_mood)}/{len(EXPECTED_MOODS)} moods indexed"
            )
        elif parsed is not None:
            failures.append("manifest.json: top-level JSON must be an object")
            rows.append(f"{'manifest.json':<24} | FAIL | non-object JSON")

    # Verify each of the 6 mood stills
    total_bytes = 0
    hashes: dict[str, str] = {}
    for mood in EXPECTED_MOODS:
        filename = f"{mood}.webp"
        fpath = moods_dir / filename
        if not fpath.is_file():
            rows.append(f"{filename:<24} | FAIL | missing")
            continue

        data = fpath.read_bytes()
        size = len(data)
        total_bytes += size
        digest = hashlib.sha256(data).hexdigest()
        hashes.setdefault(digest, mood)
        if hashes[digest] != mood:
            failures.append(f"{filename}: identical bytes to {hashes[digest]}.webp")

        dims = _parse_webp_dimensions(data)
        dims_ok = dims == (EXPECTED_WIDTH, EXPECTED_HEIGHT)
        if not dims_ok:
            failures.append(f"{filename}: expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} WebP, got {dims}")

        size_ok = MIN_STILL_BYTES <= size <= MAX_STILL_BYTES
        if size < MIN_STILL_BYTES:
            failures.append(f"{filename}: {size:,} B below minimum {MIN_STILL_BYTES:,} B")
        if size > MAX_STILL_BYTES:
            failures.append(f"{filename}: {size:,} B exceeds {MAX_STILL_BYTES:,} B")

        entry = manifest_by_mood.get(mood)
        entry_ok = True
        if entry is None:
            failures.append(f"manifest.json: missing entry for {mood!r}")
            entry_ok = False
        else:
            if entry.get("file") != filename:
                failures.append(f"manifest.json[{mood!r}]: file mismatch ({entry.get('file')!r})")
                entry_ok = False
            if entry.get("bytes") != size:
                failures.append(f"manifest.json[{mood!r}]: bytes {entry.get('bytes')} != disk {size}")
                entry_ok = False
            if entry.get("frame") != EXPECTED_FRAME:
                failures.append(f"manifest.json[{mood!r}]: frame {entry.get('frame')} != {EXPECTED_FRAME}")
                entry_ok = False
            if not isinstance(entry.get("backend"), str) or not str(entry.get("backend")).strip():
                failures.append(f"manifest.json[{mood!r}]: missing render backend")
                entry_ok = False
            gates = entry.get("gates")
            if not isinstance(gates, dict) or set(gates.keys()) != set(REQUIRED_GATES):
                failures.append(f"manifest.json[{mood!r}]: gates keys mismatch")
                entry_ok = False
            else:
                for gk in REQUIRED_GATES:
                    coords = gates.get(gk)
                    if (
                        not isinstance(coords, dict)
                        or not _is_unit_number(coords.get("x"))
                        or not _is_unit_number(coords.get("y"))
                    ):
                        failures.append(f"manifest.json[{mood!r}].gates[{gk!r}]: invalid coords {coords!r}")
                        entry_ok = False

        row_ok = dims_ok and size_ok and entry_ok
        dim_str = f"{dims[0]}x{dims[1]}" if dims else "invalid"
        backend_str = str(entry.get("backend", "?")) if entry else "?"
        rows.append(f"{filename:<24} | {'OK' if row_ok else 'FAIL':<4} | {size:>7,} B, {dim_str}, {backend_str}")

    if total_bytes > MAX_TOTAL_BYTES:
        failures.append(f"Total mood bytes {total_bytes:,} exceeds {MAX_TOTAL_BYTES:,}")
    if manifest is not None and manifest.get("total_bytes") != total_bytes:
        failures.append(f"manifest.json total_bytes ({manifest.get('total_bytes')}) != disk ({total_bytes})")
    rows.append(
        f"{'total (6 stills)':<24} | {'OK' if total_bytes <= MAX_TOTAL_BYTES else 'FAIL':<4} | "
        f"{total_bytes:>7,} B / {MAX_TOTAL_BYTES:,} B max"
    )

    # Verify render script CLI flags & mood registry presence
    if not render_script.is_file():
        failures.append(f"Missing render script: {render_script}")
        rows.append(f"{'render_bench_sequence':<24} | FAIL | missing")
    else:
        script_text = render_script.read_text(encoding="utf-8")
        has_flags = '"--mood"' in script_text and '"--frames"' in script_text
        missing_keys = [m for m in EXPECTED_MOODS if f'"{m}"' not in script_text]
        script_ok = has_flags and not missing_keys
        if not has_flags:
            failures.append("render_bench_sequence.py: missing --mood or --frames CLI flags")
        if missing_keys:
            failures.append(f"render_bench_sequence.py: missing mood presets {missing_keys}")
        rows.append(
            f"{'render_bench_sequence':<24} | {'OK' if script_ok else 'FAIL':<4} | "
            f"--mood & --frames, {len(EXPECTED_MOODS) - len(missing_keys)}/{len(EXPECTED_MOODS)} presets"
        )

    # Verify art-direction audit doc
    if not audit_doc.is_file():
        failures.append(f"Missing audit document: {audit_doc}")
        rows.append(f"{'3D_ART_DIRECTION.md':<24} | FAIL | missing")
    else:
        doc_text = audit_doc.read_text(encoding="utf-8")
        missing_doc_moods = [m for m in EXPECTED_MOODS if m not in doc_text]
        doc_ok = len(doc_text.strip()) >= 800 and not missing_doc_moods
        if missing_doc_moods:
            failures.append(f"docs/audits/3D_ART_DIRECTION.md: missing mood sections {missing_doc_moods}")
        if len(doc_text.strip()) < 800:
            failures.append("docs/audits/3D_ART_DIRECTION.md: document is too short")
        rows.append(
            f"{'3D_ART_DIRECTION.md':<24} | {'OK' if doc_ok else 'FAIL':<4} | "
            f"{len(doc_text):,} chars, {len(EXPECTED_MOODS) - len(missing_doc_moods)}/{len(EXPECTED_MOODS)} moods"
        )

    return len(failures) == 0, rows, failures


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    ok, rows, failures = verify_moods(repo_root)
    print(f"{'Asset / Check':<24} | {'Stat':<4} | Details")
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
