#!/usr/bin/env python3
"""
4-Part Dynamic Joint Audit & SHA-256 Retrofit Immutability Guard (Code Scaffold)
Zero-dependency Python stdlib verifier for binary/ASCII STL mating joints.

Subcommands:
  hash-lock <stl...> --manifest <path>     Lock SHA-256 hashes of already-printed STLs
  hash-verify --manifest <path>            Assert byte-for-byte identity of locked STLs
  dynamic-audit --host <h.stl> --companion <c.stl> [options]
                                           Run all 4 dynamic fit/retention checks + ov > 50 deg
  --self-test                              Run synthetic verification suite
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import re
import struct
import tempfile
from typing import Any

Tri = tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]

AXIS_VEC = {
    "+x": (1.0, 0.0, 0.0), "-x": (-1.0, 0.0, 0.0),
    "+y": (0.0, 1.0, 0.0), "-y": (0.0, -1.0, 0.0),
    "+z": (0.0, 0.0, 1.0), "-z": (0.0, 0.0, -1.0),
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_stl_triangles(path: pathlib.Path) -> list[Tri]:
    data = path.read_bytes()
    if len(data) >= 84:
        n_tris = struct.unpack_from("<I", data, 80)[0]
        if 84 + n_tris * 50 == len(data):
            tris: list[Tri] = []
            off = 84
            for _ in range(n_tris):
                v = struct.unpack_from("<9f", data, off + 12)
                tris.append(((v[0], v[1], v[2]), (v[3], v[4], v[5]), (v[6], v[7], v[8])))
                off += 50
            return tris
    text = data.decode("utf-8", errors="replace")
    verts = [(float(m.group(1)), float(m.group(2)), float(m.group(3))) for m in re.finditer(r"vertex\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)", text)]
    return [(verts[i], verts[i + 1], verts[i + 2]) for i in range(0, len(verts) - 2, 3)]


def translate_tris(tris: list[Tri], dx: float, dy: float, dz: float) -> list[Tri]:
    return [((a[0] + dx, a[1] + dy, a[2] + dz), (b[0] + dx, b[1] + dy, b[2] + dz), (c[0] + dx, c[1] + dy, c[2] + dz)) for a, b, c in tris]


def bbox_of_tris(tris: list[Tri]) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def overhang_gt50_cm2(tris: list[Tri]) -> float:
    """Compute downward-facing surface area steeper than 50 deg from vertical (nz < -cos(40 deg))."""
    limit = -math.cos(math.radians(40.0))  # downward slope > 50 deg from vertical build axis
    area_mm2 = 0.0
    for a, b, c in tris:
        abx, aby, abz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        acx, acy, acz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx = aby * acz - abz * acy
        ny = abz * acx - abx * acz
        nz = abx * acy - aby * acx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        if ln > 1e-12:
            # Exclude bottom build-plate contact faces at z=0
            if max(a[2], b[2], c[2]) <= 1e-4:
                continue
            if (nz / ln) < limit:
                area_mm2 += 0.5 * ln
    return round(area_mm2 / 100.0, 4)


def _point_in_poly_2d(px: float, py: float, segs: list[tuple[float, float, float, float]]) -> bool:
    inside = False
    for x1, y1, x2, y2 in segs:
        if (y1 > py) != (y2 > py):
            xi = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xi:
                inside = not inside
    return inside


def slice_segments_at_z(tris: list[Tri], z: float) -> list[tuple[float, float, float, float]]:
    """Intersect triangles with horizontal plane Z=z, returning 2D segments."""
    segs: list[tuple[float, float, float, float]] = []
    eps = 1e-7
    for t in tris:
        pts: list[tuple[float, float]] = []
        for i in range(3):
            p1, p2 = t[i], t[(i + 1) % 3]
            d1, d2 = p1[2] - z, p2[2] - z
            if abs(d1) <= eps and abs(d2) <= eps:
                continue
            if (d1 < -eps and d2 > eps) or (d1 > eps and d2 < -eps):
                u = -d1 / (d2 - d1)
                pts.append((p1[0] + u * (p2[0] - p1[0]), p1[1] + u * (p2[1] - p1[1])))
            elif abs(d1) <= eps:
                pts.append((p1[0], p1[1]))
        # Deduplicate close points
        uniq: list[tuple[float, float]] = []
        for p in pts:
            if not any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-5 for q in uniq):
                uniq.append(p)
        if len(uniq) >= 2:
            segs.append((uniq[0][0], uniq[0][1], uniq[1][0], uniq[1][1]))
    return segs


def _x_span_at_y(segs: list[tuple[float, float, float, float]], y: float) -> list[float]:
    xs: list[float] = []
    for x1, y1, x2, y2 in segs:
        if (y1 <= y < y2) or (y2 <= y < y1):
            t = (y - y1) / (y2 - y1)
            xs.append(x1 + t * (x2 - x1))
    xs.sort()
    return xs


def _estimate_overlap_volume_mm3(host_tris: list[Tri], comp_tris: list[Tri], z_slices: int = 12, grid_n: int = 24) -> float:
    """Fast deterministic slice-grid overlap volume estimate between two closed STL meshes."""
    hmin, hmax = bbox_of_tris(host_tris)
    cmin, cmax = bbox_of_tris(comp_tris)
    x0, x1 = max(hmin[0], cmin[0]), min(hmax[0], cmax[0])
    y0, y1 = max(hmin[1], cmin[1]), min(hmax[1], cmax[1])
    z0, z1 = max(hmin[2], cmin[2]), min(hmax[2], cmax[2])
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return 0.0
    dz = (z1 - z0) / z_slices
    dx = (x1 - x0) / grid_n
    dy = (y1 - y0) / grid_n
    cell_vol = dx * dy * dz
    hits = 0
    for iz in range(z_slices):
        z = z0 + (iz + 0.5) * dz
        h_segs = slice_segments_at_z(host_tris, z)
        c_segs = slice_segments_at_z(comp_tris, z)
        if not h_segs or not c_segs:
            continue
        for iy in range(grid_n):
            y = y0 + (iy + 0.5) * dy
            for ix in range(grid_n):
                x = x0 + (ix + 0.5) * dx
                if _point_in_poly_2d(x, y, h_segs) and _point_in_poly_2d(x, y, c_segs):
                    hits += 1
    return round(hits * cell_vol, 3)


def _lateral_clearance_at_z(host_segs: list[tuple[float, float, float, float]], comp_segs: list[tuple[float, float, float, float]], y: float) -> float | None:
    """Measure lateral X gap between companion outer walls and host inner slot walls at station Y."""
    c_xs = _x_span_at_y(comp_segs, y)
    h_xs = _x_span_at_y(host_segs, y)
    if len(c_xs) < 2 or len(h_xs) < 4:
        return None
    c_left, c_right = c_xs[0], c_xs[-1]
    # Find host inner void walls enclosing companion center
    h_left_wall = max((x for x in h_xs if x <= c_left + 1e-3), default=None)
    h_right_wall = min((x for x in h_xs if x >= c_right - 1e-3), default=None)
    # Use inner cavity boundary (second/third intersection for U/channel host)
    if h_left_wall is None or h_right_wall is None:
        return -1.0  # Interpenetration or outside cavity
    return min(c_left - h_left_wall, h_right_wall - c_right)


def run_dynamic_audit(
    host_path: pathlib.Path,
    comp_path: pathlib.Path,
    clearance_mm: float = 0.40,
    insert_axis: str = "+z",
    pullout_axis: str = "+y",
    stations: int = 6,
    bevel_z_mm: float = 0.35,
    pullout_dist_mm: float = 4.0,
    min_bite_mm3: float = 1.0,
) -> dict[str, Any]:
    host_tris = load_stl_triangles(host_path)
    comp_tris = load_stl_triangles(comp_path)
    stations = max(6, int(stations))
    hmin, hmax = bbox_of_tris(host_tris)
    cmin, cmax = bbox_of_tris(comp_tris)

    ov_host = overhang_gt50_cm2(host_tris)
    ov_comp = overhang_gt50_cm2(comp_tris)

    # 1. Station-by-Station Clearance Profile (mid-body vs bottom bevel rim)
    z_mid = 0.5 * (cmin[2] + cmax[2])
    z_bev = cmin[2] + min(bevel_z_mm, 0.25 * (cmax[2] - cmin[2]))
    h_mid_segs = slice_segments_at_z(host_tris, z_mid)
    c_mid_segs = slice_segments_at_z(comp_tris, z_mid)
    h_bev_segs = slice_segments_at_z(host_tris, z_bev)
    c_bev_segs = slice_segments_at_z(comp_tris, z_bev)

    y_start = cmin[1] + 0.08 * (cmax[1] - cmin[1])
    y_end = cmax[1] - 0.08 * (cmax[1] - cmin[1])
    station_results = []
    min_mid_clr = float("inf")
    min_bev_clr = float("inf")
    for i in range(stations):
        y = y_start + (i / max(1, stations - 1)) * (y_end - y_start)
        mc = _lateral_clearance_at_z(h_mid_segs, c_mid_segs, y)
        bc = _lateral_clearance_at_z(h_bev_segs, c_bev_segs, y)
        if mc is not None:
            min_mid_clr = min(min_mid_clr, mc)
        if bc is not None:
            min_bev_clr = min(min_bev_clr, bc)
        station_results.append({
            "station": i + 1,
            "y_mm": round(y, 2),
            "mid_clearance_mm": round(mc, 3) if mc is not None else None,
            "bevel_clearance_mm": round(bc, 3) if bc is not None else None,
        })
    if min_mid_clr == float("inf"):
        min_mid_clr = 0.0
    if min_bev_clr == float("inf"):
        min_bev_clr = 0.0
    station_ok = (min_mid_clr >= clearance_mm * 0.70) and (min_bev_clr + 0.01 >= min_mid_clr)

    # 2. Lateral & Longitudinal Wiggle-Envelope Test (+/- 85% target clearance)
    w = clearance_mm * 0.85
    wiggle_checks = []
    for label, dx, dy in (
        ("-X", -w, 0.0), ("+X", w, 0.0), ("-Y", 0.0, -w), ("+Y", 0.0, w),
    ):
        vol = _estimate_overlap_volume_mm3(host_tris, translate_tris(comp_tris, dx, dy, 0.0))
        wiggle_checks.append({"dir": label, "shift_mm": round(w, 3), "overlap_mm3": vol, "passed": vol == 0.0})
    wiggle_ok = all(chk["passed"] for chk in wiggle_checks)

    # 3. Full Physical Insertion-Path Sweep Test
    ivx, ivy, ivz = AXIS_VEC[insert_axis]
    span = max(hmax[0] - hmin[0], hmax[1] - hmin[1], hmax[2] - hmin[2])
    sweep_steps = []
    for frac in (0.0, 0.25, 0.50, 0.75, 1.0):
        dist = frac * span * 0.8
        vol = _estimate_overlap_volume_mm3(host_tris, translate_tris(comp_tris, ivx * dist, ivy * dist, ivz * dist))
        sweep_steps.append({"offset_mm": round(dist, 2), "overlap_mm3": vol, "passed": vol == 0.0})
    sweep_ok = all(st["passed"] for st in sweep_steps)

    # 4. Functional Retention / Pullout-Lock Bite Test
    pvx, pvy, pvz = AXIS_VEC[pullout_axis]
    bite_vol = _estimate_overlap_volume_mm3(host_tris, translate_tris(comp_tris, pvx * pullout_dist_mm, pvy * pullout_dist_mm, pvz * pullout_dist_mm))
    retention_ok = bite_vol >= min_bite_mm3

    all_passed = station_ok and wiggle_ok and sweep_ok and retention_ok and ov_comp == 0.0
    return {
        "host": str(host_path),
        "companion": str(comp_path),
        "target_clearance_mm": clearance_mm,
        "ov_gt50_cm2_host": ov_host,
        "ov_gt50_cm2_companion": ov_comp,
        "checks": {
            "station_clearance": {
                "passed": station_ok,
                "min_mid_body_mm": round(min_mid_clr, 3),
                "min_bottom_bevel_mm": round(min_bev_clr, 3),
                "stations": station_results,
            },
            "wiggle_envelope": {"passed": wiggle_ok, "tests": wiggle_checks},
            "insertion_sweep": {"passed": sweep_ok, "axis": insert_axis, "steps": sweep_steps},
            "pullout_retention": {"passed": retention_ok, "axis": pullout_axis, "pullout_mm": pullout_dist_mm, "bite_volume_mm3": bite_vol},
            "overhang_check": {"passed": ov_comp == 0.0, "ov_gt50_cm2": ov_comp},
        },
        "passed": all_passed,
    }


def _box_tris(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> list[Tri]:
    faces = [
        ((x0, y0, z0), (x1, y1, z0), (x1, y0, z0)), ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1)), ((x0, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1)), ((x0, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        ((x0, y1, z0), (x1, y1, z1), (x1, y1, z0)), ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
        ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), ((x0, y0, z0), (x0, y1, z1), (x0, y1, z0)),
        ((x1, y0, z0), (x1, y1, z1), (x1, y0, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),
    ]
    return faces


def _prism_loft_tris(bot: list[tuple[float, float]], z0: float, top: list[tuple[float, float]], z1: float, cap_bot: bool = True, cap_top: bool = True) -> list[Tri]:
    """Closed watertight loft between two matching convex/concave 2D rings (CCW)."""
    n = len(bot)
    tris: list[Tri] = []
    # Side quads
    for i in range(n):
        j = (i + 1) % n
        b0 = (bot[i][0], bot[i][1], z0)
        b1 = (bot[j][0], bot[j][1], z0)
        t0 = (top[i][0], top[i][1], z1)
        t1 = (top[j][0], top[j][1], z1)
        tris.append((b0, b1, t1))
        tris.append((b0, t1, t0))
    bcx = sum(p[0] for p in bot) / n
    bcy = sum(p[1] for p in bot) / n
    tcx = sum(p[0] for p in top) / n
    tcy = sum(p[1] for p in top) / n
    for i in range(n):
        j = (i + 1) % n
        if cap_bot:
            tris.append(((bcx, bcy, z0), (bot[j][0], bot[j][1], z0), (bot[i][0], bot[i][1], z0)))
        if cap_top:
            tris.append(((tcx, tcy, z1), (top[i][0], top[i][1], z1), (top[j][0], top[j][1], z1)))
    return tris


def _write_binary_stl(path: pathlib.Path, tris: list[Tri]) -> None:
    buf = bytearray(b"Code Scaffold joint_audit synthetic STL".ljust(80, b" "))
    buf += struct.pack("<I", len(tris))
    for a, b, c in tris:
        buf += struct.pack("<12fH", 0, 0, 0, *a, *b, *c, 0)
    path.write_bytes(bytes(buf))


def cmd_hash_lock(files: list[pathlib.Path], manifest: pathlib.Path) -> int:
    entries = {}
    for p in files:
        rp = p.resolve()
        entries[str(p)] = {"sha256": sha256_file(rp), "bytes": rp.stat().st_size}
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({"locked_files": entries}, indent=2) + "\n", encoding="utf-8")
    print(f"[joint_audit] Locked {len(entries)} STL hash(es) -> {manifest}")
    return 0


def cmd_hash_verify(manifest: pathlib.Path) -> int:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    locked = data.get("locked_files", {})
    ok = True
    for p_str, meta in locked.items():
        p = pathlib.Path(p_str)
        if not p.exists():
            print(f"[FAIL] Missing locked STL: {p_str}")
            ok = False
            continue
        cur = sha256_file(p)
        if cur != meta["sha256"]:
            print(f"[FAIL] SHA-256 mismatch on printed STL {p_str}: expected {meta['sha256'][:12]}..., got {cur[:12]}...")
            ok = False
        else:
            print(f"[OK] Unchanged printed STL: {p_str} ({cur[:12]}...)")
    return 0 if ok else 1


def run_self_test() -> int:
    print("[joint_audit] Running 4-Part Dynamic Joint & SHA-256 Guard self-tests...")
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        # Host socket: U-channel with hard back stop wall at y=20..24
        host_tris = (
            _box_tris(-14, 0, 0, -5.4, 24, 12) +   # left wall (inner face x=-5.4)
            _box_tris(5.4, 0, 0, 14, 24, 12) +     # right wall (inner face x=+5.4)
            _box_tris(-5.4, 20, 0, 5.4, 24, 12)    # rear back-stop wall (creates pullout interlock bite!)
        )
        # Clean companion tongue: 0.40 mm clearance per side (x in [-5.0, +5.0], y in [0, 19.4]), exact inward 0.6x45 deg bottom bevel
        mid_ring = [(-5.0, 0.0), (5.0, 0.0), (5.0, 19.4), (-5.0, 19.4)]
        bev_ring = [(-4.4, 0.6), (4.4, 0.6), (4.4, 18.8), (-4.4, 18.8)]
        good_comp = _prism_loft_tris(bev_ring, 0.0, mid_ring, 0.6, cap_bot=True, cap_top=False) + _prism_loft_tris(mid_ring, 0.6, mid_ring, 12.0, cap_bot=False, cap_top=True)

        # Bad companion with protruding bottom fin (simulates hull() bridging across a concave neck and pinching gap!)
        fin_ring = [(-5.35, 0.0), (5.35, 0.0), (5.35, 19.4), (-5.35, 19.4)]
        bad_comp = _prism_loft_tris(fin_ring, 0.0, mid_ring, 0.6, cap_bot=True, cap_top=False) + _prism_loft_tris(mid_ring, 0.6, mid_ring, 12.0, cap_bot=False, cap_top=True)

        host_p, good_p, bad_p = tmp / "host.stl", tmp / "good_comp.stl", tmp / "bad_comp.stl"
        _write_binary_stl(host_p, host_tris)
        _write_binary_stl(good_p, good_comp)
        _write_binary_stl(bad_p, bad_comp)

        r_good = run_dynamic_audit(host_p, good_p, clearance_mm=0.40, insert_axis="+z", pullout_axis="+y")
        assert r_good["passed"], f"Clean joint should PASS: {json.dumps(r_good, indent=2)}"
        print(f"  [OK] Clean miter-beveled joint PASSED (mid={r_good['checks']['station_clearance']['min_mid_body_mm']}mm, bev={r_good['checks']['station_clearance']['min_bottom_bevel_mm']}mm, bite={r_good['checks']['pullout_retention']['bite_volume_mm3']}mm3, ov={r_good['ov_gt50_cm2_companion']}cm2)")

        r_bad = run_dynamic_audit(host_p, bad_p, clearance_mm=0.40, insert_axis="+z", pullout_axis="+y")
        assert not r_bad["passed"] and not r_bad["checks"]["station_clearance"]["passed"], f"Pinched bottom fin should FAIL: {r_bad}"
        print(f"  [OK] Pinched bottom-fin joint CAUGHT (mid={r_bad['checks']['station_clearance']['min_mid_body_mm']}mm > bev={r_bad['checks']['station_clearance']['min_bottom_bevel_mm']}mm)")

        # SHA-256 hash-lock / hash-verify guard
        mf = tmp / "printed_locks.sha256.json"
        assert cmd_hash_lock([host_p], mf) == 0
        assert cmd_hash_verify(mf) == 0
        host_p.write_bytes(host_p.read_bytes() + b"\x00")
        assert cmd_hash_verify(mf) == 1, "hash-verify must fail on mutated STL!"
        print("  [OK] SHA-256 retrofit lock passed unchanged & caught 1-byte mutation")

    print("[joint_audit] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="4-Part Dynamic Joint Audit & SHA-256 Retrofit Guard")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic self-tests")
    sub = parser.add_subparsers(dest="cmd")

    p_lock = sub.add_parser("hash-lock", help="Lock SHA-256 hashes of already-printed STLs")
    p_lock.add_argument("files", nargs="+", type=pathlib.Path)
    p_lock.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path("cad/printed_locks.sha256.json"))

    p_ver = sub.add_parser("hash-verify", help="Verify locked STLs are byte-for-byte unchanged")
    p_ver.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path("cad/printed_locks.sha256.json"))

    p_aud = sub.add_parser("dynamic-audit", help="Run 4-Part Dynamic Joint Audit on host + companion STLs")
    p_aud.add_argument("--host", required=True, type=pathlib.Path)
    p_aud.add_argument("--companion", required=True, type=pathlib.Path)
    p_aud.add_argument("--clearance", type=float, default=0.40)
    p_aud.add_argument("--insert-axis", choices=list(AXIS_VEC.keys()), default="+z")
    p_aud.add_argument("--pullout-axis", choices=list(AXIS_VEC.keys()), default="+y")
    p_aud.add_argument("--stations", type=int, default=6)
    p_aud.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if args.cmd == "hash-lock":
        return cmd_hash_lock(args.files, args.manifest)
    if args.cmd == "hash-verify":
        return cmd_hash_verify(args.manifest)
    if args.cmd == "dynamic-audit":
        res = run_dynamic_audit(args.host, args.companion, args.clearance, args.insert_axis, args.pullout_axis, args.stations)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"Dynamic Joint Audit: {'PASS' if res['passed'] else 'FAIL'} | ov>50deg={res['ov_gt50_cm2_companion']} cm2")
            for k, v in res["checks"].items():
                print(f"  - {k}: {'PASS' if v['passed'] else 'FAIL'}")
        return 0 if res["passed"] else 1
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
