#!/usr/bin/env python3
"""Verify the STLs produced by scripts/export_stl.ps1 / export_stl.sh.

Checks, per file: the file exists and is non-empty, it parses as STL
(binary or ASCII), its bounding box matches the expected dimensions
for that model within 0.1 mm, and its mesh is closed (every undirected
edge is shared by exactly two triangles). A closed mesh is what a
slicer needs; the bounding-box check is what catches a part rendered
with the wrong part selector, a doubled translation, or a label
buried inside its block.

Usage: python3 scripts/check_stl.py [stl-dir]
The directory defaults to openscad_scripts/stls under the repo root.
Standard library only.
"""

from __future__ import annotations

import json
import struct
import sys
from collections import Counter
from pathlib import Path

TOLERANCE_MM = 0.1

# (min_x, min_y, min_z), (max_x, max_y, max_z), in millimetres.
EXPECTED = {
    "calibration_cube.stl": ((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0)),
    "temperature_tower.stl": ((-15.0, -15.8, 0.0), (15.0, 15.0, 70.0)),
    "tolerance_test-plate.stl": ((-60.0, -15.0, -3.0), (60.0, 15.0, 3.6)),
    "tolerance_test-pins.stl": ((-60.0, -8.0, -1.5), (60.0, 8.0, 7.5)),
    # Five 24 mm pads, quadrant centers at +/-80 mm, one layer tall.
    "first_layer_test.stl": ((-92.0, -92.0, 0.0), (92.0, 92.0, 0.2)),
    "zendrive_u9m_box-box.stl": ((0.0, 0.0, 0.0), (150.5, 175.0, 21.4)),
    "zendrive_u9m_box-lid.stl": ((0.0, 0.0, 0.0), (150.5, 171.6, 4.0)),
    "card_tray.stl": ((-116.5, -104.5, 0.0), (116.5, 104.5, 6.5)),
    # Box depth includes the snap tabs protruding from both long
    # sides (136.4 mm body + 1.2 mm tab each side).
    "figure_box-box.stl": ((-101.5, -69.4, 0.0), (101.5, 69.4, 80.0)),
    "figure_box-lid.stl": ((-103.8, -70.5, 0.0), (103.8, 70.5, 24.4)),
    "cd_box-box.stl": ((-63.9, -63.9, 0.0), (63.9, 63.9, 39.6)),
    # Lid diameter includes the outside grip ribs.
    "cd_box-lid.stl": ((-67.3, -67.3, 0.0), (67.3, 67.3, 37.6)),
    # Footprint is the base flange, wider than the tower.
    "jar_lid_dispenser.stl": ((-43.65, -43.65, 0.0), (43.65, 43.65, 100.0)),
    "mini_cd_plate.stl": ((-89.0, -89.0, 0.0), (89.0, 89.0, 8.0)),
    "phone_stand_card.stl": ((0.0, 0.0, 0.0), (85.0, 54.0, 1.6)),
    "money_box.stl": ((0.0, 0.0, 0.0), (161.2, 71.2, 17.6)),
    "money_box_lid.stl": ((0.0, 0.0, 0.0), (161.2, 71.2, 7.0)),
    "card_wallet.stl": ((0.0, 0.0, 0.0), (90.2, 58.6, 6.7)),
    "push_wallet.stl": ((0.0, 0.0, 0.0), (92.8, 13.0, 58.0)),
    "envelope_case-body.stl": ((0.0, 0.0, 0.0), (162.0, 72.0, 19.0)),
    "envelope_case-cap.stl": ((0.0, 0.0, 0.0), (166.6, 20.0, 23.6)),
    "infinity_cube.stl": ((0.0, -2.8, -2.8), (40.6, 43.4, 43.4)),
    # Footprint is the flared base, wider than the tube.
    "soak_tube-tube.stl": ((-38.5, -38.5, 0.0), (38.5, 38.5, 230.0)),
    "soak_tube-lid.stl": ((-30.3, -30.3, 0.0), (30.3, 30.3, 18.0)),
    "honeycomb_panel-panel.stl": ((0.0, 0.0, 0.0), (200.0, 200.0, 10.0)),
    "honeycomb_panel-hook.stl": ((-15.5, -15.5, 0.0), (15.5, 15.5, 53.0)),
    # Footprint is the resting flange; height includes the funnel.
    "cup_dispenser-tube.stl": ((-49.4, -49.4, 0.0), (49.4, 49.4, 230.0)),
    "cup_dispenser-stand.stl": ((-60.0, -60.0, 0.0), (60.0, 60.0, 127.0)),
    # Height includes the locking ridges.
    "track_connector.stl": ((0.0, 0.0, 0.0), (52.0, 30.0, 3.1)),
}


def read_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    """Parse an STL file into a list of triangles.

    Returns a list of (vertex, vertex, vertex) triples, vertex order
    as stored in the file. Binary STL is recognized by exact length
    (84-byte header + 50 bytes per triangle); anything else is parsed
    as ASCII. Raises ValueError on a malformed ASCII vertex line
    instead of silently dropping it, so the caller can report the
    file as unparseable rather than as empty.
    """
    data = path.read_bytes()
    if len(data) >= 84:
        count = struct.unpack("<I", data[80:84])[0]
        if count > 0 and len(data) == 84 + count * 50:
            triangles = []
            for i in range(count):
                vals = struct.unpack("<12fH", data[84 + i * 50 : 84 + (i + 1) * 50])
                triangles.append(
                    (
                        (vals[3], vals[4], vals[5]),
                        (vals[6], vals[7], vals[8]),
                        (vals[9], vals[10], vals[11]),
                    )
                )
            return triangles
    # ASCII STL fallback.
    triangles: list[tuple[tuple[float, float, float], ...]] = []
    current: list[tuple[float, float, float]] = []
    for line in data.decode("utf-8", "replace").splitlines():
        parts = line.split()
        if len(parts) == 4 and parts[0] == "vertex":
            current.append((float(parts[1]), float(parts[2]), float(parts[3])))
            if len(current) == 3:
                triangles.append(tuple(current))
                current = []
    return triangles


def check_file(path: Path, expected_min, expected_max) -> list[str]:
    """Check one STL file; return a list of error strings (empty = pass).

    Checks, in order: the file exists and is non-empty, it parses,
    its bounding box matches the expected box within TOLERANCE_MM,
    and every edge is shared by exactly two triangles (closed mesh).
    On success it prints a PASS line; it never raises for a bad file.
    """
    errors: list[str] = []
    if not path.is_file():
        return [f"missing: {path.name}"]
    if path.stat().st_size == 0:
        return [f"empty: {path.name}"]
    try:
        triangles = read_triangles(path)
    except ValueError as exc:
        return [f"unparseable: {path.name} ({exc})"]
    if not triangles:
        return [f"no triangles parsed: {path.name}"]
    vertices = [v for tri in triangles for v in tri]
    actual_min = tuple(min(v[i] for v in vertices) for i in range(3))
    actual_max = tuple(max(v[i] for v in vertices) for i in range(3))
    for axis, (actual, expected) in enumerate(zip(actual_min, expected_min)):
        if abs(actual - expected) > TOLERANCE_MM:
            errors.append(
                f"{path.name}: bbox min axis {axis} is {actual}, expected {expected}"
            )
    for axis, (actual, expected) in enumerate(zip(actual_max, expected_max)):
        if abs(actual - expected) > TOLERANCE_MM:
            errors.append(
                f"{path.name}: bbox max axis {axis} is {actual}, expected {expected}"
            )
    edges: Counter[frozenset[tuple[float, float, float]]] = Counter()
    for tri in triangles:
        keyed = [tuple(round(c, 4) for c in v) for v in tri]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edges[frozenset((keyed[a], keyed[b]))] += 1
    bad = [count for count in edges.values() if count != 2]
    if bad:
        errors.append(
            f"{path.name}: mesh is not closed: {len(bad)} of {len(edges)} edges "
            f"are shared by != 2 triangles"
        )
    if not errors:
        print(
            f"PASS {path.name}: {len(triangles)} triangles, "
            f"bbox {tuple(round(v, 2) for v in actual_min)}.."
            f"{tuple(round(v, 2) for v in actual_max)}"
        )
    return errors


def manifest_files() -> list[str]:
    """Return the output filenames listed in models.json, in order.

    models.json is the single render list shared by the export
    scripts; the checker uses it only to detect drift (see main).
    Raises OSError, ValueError, or KeyError on a missing, malformed,
    or misshapen manifest; the caller turns that into a FAIL line.
    """
    manifest_path = Path(__file__).resolve().parent.parent / "models.json"
    with manifest_path.open(encoding="utf-8") as f:
        manifest = json.load(f)
    return [
        output["file"]
        for model in manifest["models"]
        for output in model["outputs"]
    ]


def main(argv: list[str]) -> int:
    """Entry point. argv[1], if given, is the STL directory; the
    default is openscad_scripts/stls under the repo root. Returns a
    process exit code: 0 when every expected file passes, 1 otherwise.
    It also fails if models.json and EXPECTED disagree about which
    files exist (drift between the render list and the verification
    list). Extra STLs in the directory itself are still not checked.
    """
    stl_dir = Path(argv[1]) if len(argv) > 1 else (
        Path(__file__).resolve().parent.parent / "openscad_scripts" / "stls"
    )
    errors: list[str] = []
    try:
        manifest = manifest_files()
    except (OSError, ValueError, KeyError) as exc:
        errors.append(f"manifest unreadable: {exc}")
        manifest = []
    else:
        if len(manifest) != len(set(manifest)):
            errors.append("manifest lists a duplicate output file")
        manifest_only = sorted(set(manifest) - set(EXPECTED))
        expected_only = sorted(set(EXPECTED) - set(manifest))
        if manifest_only or expected_only:
            errors.append(
                "manifest/EXPECTED mismatch: manifest-only "
                f"{manifest_only}, EXPECTED-only {expected_only}"
            )
    for name, (expected_min, expected_max) in EXPECTED.items():
        errors.extend(check_file(stl_dir / name, expected_min, expected_max))
    for error in errors:
        print(f"FAIL {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
