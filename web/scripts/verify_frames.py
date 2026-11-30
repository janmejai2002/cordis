"""Deterministic verification for the Cordis Case File 3D bench and section stills.

Checks, without any third-party dependency:
  1. Exactly 48 files matching ``frame-###.webp`` under ``web/assets/3d/bench/``,
     with contiguous indices 0..47.
  2. Each frame is valid ``RIFF....WEBP`` at ``1280x800``.
  3. Average frame size <= 34 KB (34,816 B) and total across all 48 frames <= 1,400 KB (1,433,600 B).
  4. All three hero posters (``poster.webp``, ``poster.jpg``, ``poster.avif``) exist,
     match their format magic, decode to ``1600x1000``, and stay within byte budgets.
  5. ``gates.json`` parses, has exact keys ``g0, g1, g2, g3a``, and each entry has
     normalized ``x, y`` and ``box: {x, y, w, h}`` in ``[0, 1]``.
  6. Section stills ``architecture.{webp,jpg,avif}`` and ``security.{webp,jpg,avif}``
     under ``web/assets/3d/`` exist, decode to ``1440x960``, and each WebP <= 95 KB.

Usage:  python web/scripts/verify_frames.py
Exit code 0 on success, 1 on any failure.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

EXPECTED_FRAME_COUNT = 48
EXPECTED_FRAME_SIZE = (1280, 800)
EXPECTED_POSTER_SIZE = (1600, 1000)
EXPECTED_STILL_SIZE = (1440, 960)

MAX_AVG_FRAME_BYTES = 34 * 1024
MAX_FRAME_BYTES = 45 * 1024
MAX_TOTAL_BYTES = 1400 * 1024

MAX_POSTER_WEBP_BYTES = 130 * 1024
MAX_POSTER_JPG_BYTES = 160 * 1024
MAX_POSTER_AVIF_BYTES = 95 * 1024

MAX_STILL_WEBP_BYTES = 95 * 1024
MAX_STILL_JPG_BYTES = 180 * 1024
MAX_STILL_AVIF_BYTES = 95 * 1024

REQUIRED_GATES = ("g0", "g1", "g2", "g3a")
SECTION_STILLS = ("architecture", "security")
FRAME_NAME_RE = re.compile(r"^frame-(\d{3})\.webp$")


def _is_webp(data: bytes) -> bool:
    return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"


def _webp_size(data: bytes) -> tuple[int, int] | None:
    if not _is_webp(data) or len(data) < 30:
        return None
    chunk = data[12:16]
    if chunk == b"VP8 ":
        if data[23:26] != b"\x9d\x01\x2a":
            return None
        w = int.from_bytes(data[26:28], "little") & 0x3FFF
        h = int.from_bytes(data[28:30], "little") & 0x3FFF
        return (w, h)
    if chunk == b"VP8L":
        if data[20] != 0x2F:
            return None
        bits = int.from_bytes(data[21:25], "little")
        w = (bits & 0x3FFF) + 1
        h = ((bits >> 14) & 0x3FFF) + 1
        return (w, h)
    if chunk == b"VP8X":
        w = int.from_bytes(data[24:27], "little") + 1
        h = int.from_bytes(data[27:30], "little") + 1
        return (w, h)
    return None


def _is_jpeg(data: bytes) -> bool:
    return len(data) >= 3 and data[:2] == b"\xff\xd8" and data[2] == 0xFF


def _jpeg_size(data: bytes) -> tuple[int, int] | None:
    if not _is_jpeg(data):
        return None
    pos = 2
    n = len(data)
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while pos < n:
        while pos < n and data[pos] != 0xFF:
            pos += 1
        while pos < n and data[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = data[pos]
        pos += 1
        if marker in (0xD8, 0xD9, 0x00) or (0xD0 <= marker <= 0xD7):
            continue
        if pos + 2 > n:
            break
        seg_len = int.from_bytes(data[pos : pos + 2], "big")
        if seg_len < 2 or pos + seg_len > n:
            break
        if marker in sof_markers and pos + 7 <= n:
            h = int.from_bytes(data[pos + 3 : pos + 5], "big")
            w = int.from_bytes(data[pos + 5 : pos + 7], "big")
            return (w, h)
        pos += seg_len
    return None


def _is_avif(data: bytes) -> bool:
    if len(data) < 16 or data[4:8] != b"ftyp":
        return False
    ftyp_size = int.from_bytes(data[0:4], "big")
    if ftyp_size < 16 or ftyp_size > len(data):
        return False
    major = data[8:12]
    if major in (b"avif", b"avis"):
        return True
    brands = [data[i : i + 4] for i in range(16, ftyp_size, 4)]
    return b"avif" in brands or b"avis" in brands


def _find_ispe_size(data: bytes, start: int, end: int) -> tuple[int, int] | None:
    pos = start
    while pos + 8 <= end:
        box_size = int.from_bytes(data[pos : pos + 4], "big")
        box_type = data[pos + 4 : pos + 8]
        header_len = 8
        if box_size == 1:
            if pos + 16 > end:
                break
            box_size = int.from_bytes(data[pos + 8 : pos + 16], "big")
            header_len = 16
        elif box_size == 0:
            box_size = end - pos
        if box_size < header_len or pos + box_size > end:
            break

        payload_start = pos + header_len
        payload_end = pos + box_size
        if box_type == b"ispe" and payload_end - payload_start >= 12:
            w = int.from_bytes(data[payload_start + 4 : payload_start + 8], "big")
            h = int.from_bytes(data[payload_start + 8 : payload_start + 12], "big")
            return (w, h)
        if box_type == b"meta" and payload_end - payload_start >= 4:
            found = _find_ispe_size(data, payload_start + 4, payload_end)
            if found is not None:
                return found
        elif box_type in (b"iprp", b"ipco"):
            found = _find_ispe_size(data, payload_start, payload_end)
            if found is not None:
                return found

        pos = payload_end
    return None


def _avif_size(data: bytes) -> tuple[int, int] | None:
    if not _is_avif(data):
        return None
    return _find_ispe_size(data, 0, len(data))


def _is_unit_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0.0 <= float(value) <= 1.0


def _verify_image_file(
    path: pathlib.Path,
    label: str,
    fmt: str,
    expected_size: tuple[int, int],
    max_bytes: int,
    rows: list[str],
    failures: list[str],
) -> None:
    if not path.is_file():
        failures.append(f"{label}: missing")
        rows.append(f"{label:<24} | FAIL | missing")
        return

    data = path.read_bytes()
    if fmt == "webp":
        magic_ok = _is_webp(data)
        dims = _webp_size(data)
    elif fmt == "jpg":
        magic_ok = _is_jpeg(data)
        dims = _jpeg_size(data)
    elif fmt == "avif":
        magic_ok = _is_avif(data)
        dims = _avif_size(data)
    else:
        raise ValueError(f"Unsupported format {fmt!r}")

    size_ok = len(data) <= max_bytes
    dims_ok = dims == expected_size

    if not magic_ok:
        failures.append(f"{label}: invalid {fmt.upper()} magic")
    if not dims_ok:
        failures.append(f"{label}: expected {expected_size[0]}x{expected_size[1]}, got {dims}")
    if not size_ok:
        failures.append(f"{label}: {len(data):,} B exceeds {max_bytes:,} B")

    ok = magic_ok and dims_ok and size_ok
    dim_str = f"{dims[0]}x{dims[1]}" if dims else "?x?"
    rows.append(
        f"{label:<24} | {'OK' if ok else 'FAIL':<4} | {dim_str:<9} {len(data):>9,} B / {max_bytes:,} B max"
    )


def verify_bench_dir(bench_dir: pathlib.Path) -> tuple[bool, list[str], list[str]]:
    """Verify baked bench assets and section stills."""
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
    bad_dims: list[str] = []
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
        else:
            dims = _webp_size(data)
            if dims != EXPECTED_FRAME_SIZE:
                bad_dims.append(f"{fpath.name} ({dims})")
        if size > MAX_FRAME_BYTES:
            oversized.append(f"{fpath.name} ({size:,} B)")

    frame_count = len(matched_frames)
    avg_bytes = total_bytes / frame_count if frame_count else 0.0

    if bad_magic:
        failures.append(f"Invalid RIFF/WEBP header in frames: {bad_magic}")
    if bad_dims:
        failures.append(f"Frames not {EXPECTED_FRAME_SIZE[0]}x{EXPECTED_FRAME_SIZE[1]}: {bad_dims[:6]}")
    if oversized:
        failures.append(f"Frames exceeding {MAX_FRAME_BYTES:,} B: {oversized}")
    if avg_bytes > MAX_AVG_FRAME_BYTES:
        failures.append(f"Average frame bytes {avg_bytes:,.1f} exceeds {MAX_AVG_FRAME_BYTES:,}")
    if total_bytes > MAX_TOTAL_BYTES:
        failures.append(f"Total frame bytes {total_bytes:,} exceeds {MAX_TOTAL_BYTES:,}")

    frames_ok = not (
        bad_magic
        or bad_dims
        or oversized
        or len(actual_indices) != EXPECTED_FRAME_COUNT
        or avg_bytes > MAX_AVG_FRAME_BYTES
        or total_bytes > MAX_TOTAL_BYTES
    )
    rows.append(
        f"{'frames (000..047)':<24} | {'OK' if frames_ok else 'FAIL':<4} | "
        f"{frame_count:>2}x {EXPECTED_FRAME_SIZE[0]}x{EXPECTED_FRAME_SIZE[1]}, "
        f"total {total_bytes:>9,} B (avg {avg_bytes:,.0f} B, max {max_frame_bytes:,} B)"
    )

    # Check all three poster formats at 1600x1000
    _verify_image_file(bench_dir / "poster.webp", "poster.webp", "webp", EXPECTED_POSTER_SIZE, MAX_POSTER_WEBP_BYTES, rows, failures)
    _verify_image_file(bench_dir / "poster.jpg", "poster.jpg", "jpg", EXPECTED_POSTER_SIZE, MAX_POSTER_JPG_BYTES, rows, failures)
    _verify_image_file(bench_dir / "poster.avif", "poster.avif", "avif", EXPECTED_POSTER_SIZE, MAX_POSTER_AVIF_BYTES, rows, failures)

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
                if not isinstance(coords, dict) or set(coords.keys()) != {"x", "y", "box"}:
                    failures.append(f"gates.json[{gate_key!r}]: expected exact keys {{x, y, box}}, got {coords!r}")
                    gates_ok = False
                    continue
                if not _is_unit_number(coords.get("x")) or not _is_unit_number(coords.get("y")):
                    failures.append(f"gates.json[{gate_key!r}]: expected x, y in [0, 1], got {coords!r}")
                    gates_ok = False
                box = coords.get("box")
                if not isinstance(box, dict) or set(box.keys()) != {"x", "y", "w", "h"}:
                    failures.append(f"gates.json[{gate_key!r}].box: expected exact keys {{x, y, w, h}}, got {box!r}")
                    gates_ok = False
                    continue
                if not all(_is_unit_number(box.get(k)) for k in ("x", "y", "w", "h")):
                    failures.append(f"gates.json[{gate_key!r}].box: all fields must be in [0, 1], got {box!r}")
                    gates_ok = False
                elif float(box["w"]) <= 0.0 or float(box["h"]) <= 0.0:
                    failures.append(f"gates.json[{gate_key!r}].box: w and h must be > 0, got {box!r}")
                    gates_ok = False
                elif float(box["x"]) + float(box["w"]) > 1.0 + 1e-4 or float(box["y"]) + float(box["h"]) > 1.0 + 1e-4:
                    failures.append(f"gates.json[{gate_key!r}].box: box exceeds [0, 1] bounds, got {box!r}")
                    gates_ok = False
        elif gates_obj is not None:
            failures.append("gates.json: top-level JSON must be an object")
            gates_ok = False

        summary_str = ", ".join(
            f"{k}=({gates_obj[k]['x']:.3f},{gates_obj[k]['y']:.3f})"
            for k in REQUIRED_GATES
            if isinstance(gates_obj, dict)
            and isinstance(gates_obj.get(k), dict)
            and _is_unit_number(gates_obj[k].get("x"))
            and _is_unit_number(gates_obj[k].get("y"))
        )
        rows.append(f"{'gates.json':<24} | {'OK' if gates_ok else 'FAIL':<4} | {summary_str or 'invalid'}")

    # Check Case File section stills (architecture & security) at 1440x960
    assets_3d_dir = bench_dir.parent
    for stem in SECTION_STILLS:
        _verify_image_file(assets_3d_dir / f"{stem}.webp", f"{stem}.webp", "webp", EXPECTED_STILL_SIZE, MAX_STILL_WEBP_BYTES, rows, failures)
        _verify_image_file(assets_3d_dir / f"{stem}.jpg", f"{stem}.jpg", "jpg", EXPECTED_STILL_SIZE, MAX_STILL_JPG_BYTES, rows, failures)
        _verify_image_file(assets_3d_dir / f"{stem}.avif", f"{stem}.avif", "avif", EXPECTED_STILL_SIZE, MAX_STILL_AVIF_BYTES, rows, failures)

    return len(failures) == 0, rows, failures


def main() -> int:
    bench_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "3d" / "bench"
    ok, rows, failures = verify_bench_dir(bench_dir)
    print(f"{'Asset':<24} | {'Stat':<4} | Details")
    print("-" * 86)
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
