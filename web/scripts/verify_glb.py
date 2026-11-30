"""Deterministic verification for the Cordis optical-bench GLB artefacts.

Checks, without any third-party dependency:
  1. both LOD files exist under web/assets/3d/
  2. each file starts with the glTF 2.0 magic
  3. each file respects its byte budget
  4. the embedded JSON chunk parses and contains the required node names

Usage:  python web/scripts/verify_glb.py
Exit code 0 on success, 1 with a human-readable reason on failure.
"""
from __future__ import annotations

import json
import pathlib
import struct
import sys

REQUIRED_NODES = [
    "Emitter_GitDiff",
    "Gate_0_Forge",
    "Gate_1_AST",
    "Probe_Coverage",
    "Gate_2_Mutation",
    "Gate_3A_Fuzz",
    "Gate_3B_Stat",
    "Quarantine_Trap",
    "Receipt_Seal",
    "Beam_Rail",
]

BUDGETS = {"cordis-bench-lod0.glb": 160 * 1024, "cordis-bench-lod1.glb": 65 * 1024}


def read_glb_json(path: pathlib.Path) -> dict:
    data = path.read_bytes()
    if data[:4] != b"glTF":
        raise ValueError(f"{path.name}: missing glTF magic bytes")
    if len(data) < 20:
        raise ValueError(f"{path.name}: file too small to be a GLB")
    # header: magic(4) version(4) length(4); chunk0: length(4) type(4) payload
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A:  # 'JSON'
        raise ValueError(f"{path.name}: first chunk is not JSON")
    return json.loads(data[20 : 20 + chunk_len].decode("utf-8"))


def main() -> int:
    root = pathlib.Path(__file__).resolve().parents[1] / "assets" / "3d"
    failures: list[str] = []
    for name, budget in BUDGETS.items():
        path = root / name
        if not path.exists():
            failures.append(f"{name}: missing")
            continue
        size = path.stat().st_size
        if size > budget:
            failures.append(f"{name}: {size} bytes exceeds {budget}")
        try:
            doc = read_glb_json(path)
        except Exception as exc:  # noqa: BLE001 - report, never crash the verifier
            failures.append(str(exc))
            continue
        names = {node.get("name") for node in doc.get("nodes", [])}
        missing = [node for node in REQUIRED_NODES if node not in names]
        if missing:
            failures.append(f"{name}: missing nodes {missing}")
        print(
            f"ok {name}: {size:,} bytes, {len(names)} nodes, "
            f"{len(doc.get('meshes', []))} meshes"
        )
    if failures:
        print("\n".join(f"FAIL {f}" for f in failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
