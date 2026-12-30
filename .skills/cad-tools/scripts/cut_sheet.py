#!/usr/bin/env python3
"""Canonical part deduplication and multi-quantity cut sheet generator.

Identifies rigidly congruent (translation + rotation invariant) parts across
JSON assemblies and exported STL directories while preserving chiral (handed
LH/RH mirror) pairs as distinct canonical files. Emits clean Cut Sheets /
Print Manifests showing exact `Qty to Make` and placement roles.

Usage:
    python scripts/cut_sheet.py from-json assembly.json [--format md|csv|json] [--out FILE]
    python scripts/cut_sheet.py audit-stl cad/output/ [--format md|csv|json] [--out FILE]
    python scripts/cut_sheet.py --self-test
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
import re
import struct
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

EXIT_OK, EXIT_FAIL, EXIT_USAGE = 0, 1, 2

POSITIONAL_TOKENS = {
    "upper", "lower", "top", "bottom", "front", "rear", "back",
    "left", "right", "inner", "outer", "middle", "mid", "center",
    "lh", "rh", "cw", "ccw", "nw", "ne", "sw", "se", "side",
}


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s or "part"


def canonical_part_name(names: list[str]) -> str:
    """Derive a role-neutral canonical name from one or more instance names."""
    if not names:
        return "Part"
    if len(names) == 1:
        raw = re.sub(r"\s+", " ", names[0]).strip()
        return raw.title() if raw.islower() else raw

    stripped_lists = []
    for raw in names:
        clean = re.sub(r"#\s*\d+\b", "", raw)
        tokens = re.findall(r"[A-Za-z0-9_-]+", clean)
        kept = []
        for tok in tokens:
            low = tok.lower().strip("_-")
            if not low or low.isdigit():
                continue
            if re.fullmatch(r"p?\d+", low):
                continue
            if low in POSITIONAL_TOKENS:
                continue
            kept.append(tok)
        stripped_lists.append(kept)

    # Prefer tokens shared by all stripped names (preserving first-seen order)
    if stripped_lists and stripped_lists[0]:
        common = []
        other_sets = [{t.lower() for t in lst} for lst in stripped_lists[1:]]
        for tok in stripped_lists[0]:
            if all(tok.lower() in os_set for os_set in other_sets):
                common.append(tok)
        if common:
            res = " ".join(common)
            return res.title() if res.islower() else res
        # Fallback: first non-empty stripped name
        non_empty = [lst for lst in stripped_lists if lst]
        if non_empty:
            res = " ".join(non_empty[0])
            return res.title() if res.islower() else res

    # Fallback: common word prefix across original names (e.g. "front left", "front right" -> "Front")
    raw_lists = [re.findall(r"[A-Za-z0-9_-]+", n) for n in names]
    if raw_lists and raw_lists[0]:
        prefix = []
        for i, tok in enumerate(raw_lists[0]):
            if tok.isdigit():
                break
            if all(i < len(r) and r[i].lower() == tok.lower() for r in raw_lists[1:]):
                prefix.append(tok)
            else:
                break
        if prefix:
            res = " ".join(prefix)
            return res.title() if res.islower() else res

    return names[0].title() if names[0].islower() else names[0]


# ─── 2D Polygon Congruence & Chirality (Plates) ──────────────────────────────

def _signed_area(pts: list[tuple[float, float]]) -> float:
    s = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return 0.5 * s


def _ensure_ccw(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return list(pts) if _signed_area(pts) >= 0 else list(reversed(pts))


def _poly_cyclic_sig(pts: list[tuple[float, float]]) -> tuple[tuple[float, float], ...]:
    """SO(2) rotation+translation-invariant cyclic (edge_len, turn_deg) signature."""
    ccw = _ensure_ccw([(float(p[0]), float(p[1])) for p in pts])
    n = len(ccw)
    if n < 3:
        return ()
    seq = []
    for i in range(n):
        p0 = ccw[i]
        p1 = ccw[(i + 1) % n]
        p2 = ccw[(i + 2) % n]
        v1 = (p1[0] - p0[0], p1[1] - p0[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(v1[0], v1[1])
        l2 = math.hypot(v2[0], v2[1])
        if l1 < 1e-6 or l2 < 1e-6:
            ang = 0.0
        else:
            cross = v1[0] * v2[1] - v1[1] * v2[0]
            dot = v1[0] * v2[0] + v1[1] * v2[1]
            ang = math.degrees(math.atan2(cross, dot))
        seq.append((round(l1, 2), round(ang, 1)))
    # Normalize to lexicographically smallest cyclic rotation
    return min(tuple(seq[i:] + seq[:i]) for i in range(len(seq)))


def _hole_signature(holes: list) -> tuple[tuple[float, int], ...]:
    sigs = []
    for h in holes or []:
        pts = [(float(p[0]), float(p[1])) for p in h]
        sigs.append((round(abs(_signed_area(pts)), 2), len(pts)))
    return tuple(sorted(sigs))


def _part_dims_mm(part: dict) -> tuple[float, float, float]:
    kind = part.get("kind", "box")
    if kind == "cyl":
        d = round(2.0 * float(part["r"]), 2)
        h = round(float(part["h"]), 2)
        return tuple(sorted((d, d, h), reverse=True))
    if kind == "plate":
        pts = part.get("outline", [])
        if not pts:
            return (0.0, 0.0, round(float(part.get("t", 0.0)), 2))
        xs = [float(p[0]) for p in pts]
        zs = [float(p[1]) for p in pts]
        w = round(max(xs) - min(xs), 2)
        d = round(max(zs) - min(zs), 2)
        t = round(float(part.get("t", 0.0)), 2)
        return tuple(sorted((w, d, t), reverse=True))
    sx, sy, sz = (round(float(v), 2) for v in part.get("size", [0, 0, 0]))
    return tuple(sorted((sx, sy, sz), reverse=True))


def _json_part_signature(part: dict) -> tuple[tuple, tuple | None, bool]:
    """Return (rigid_sig, mirrored_sig_or_None, is_symmetric)."""
    kind = part.get("kind", "box")
    mat = str(part.get("material", "unspecified"))
    if kind == "box":
        dims = tuple(sorted(round(float(v), 2) for v in part.get("size", [0, 0, 0])))
        sig = ("box", mat, dims)
        return sig, sig, True
    if kind == "cyl":
        sig = ("cyl", mat, round(float(part["r"]), 2), round(float(part["h"]), 2))
        return sig, sig, True
    if kind == "plate":
        t = round(float(part.get("t", 0.0)), 2)
        outline = [(float(p[0]), float(p[1])) for p in part.get("outline", [])]
        holes_sig = _hole_signature(part.get("holes", []))
        poly_sig = _poly_cyclic_sig(outline)
        mirrored_outline = [(-x, z) for x, z in outline]
        mirror_poly_sig = _poly_cyclic_sig(mirrored_outline)
        sig = ("plate", mat, t, holes_sig, poly_sig)
        msig = ("plate", mat, t, holes_sig, mirror_poly_sig)
        return sig, msig, (sig == msig)
    dims = _part_dims_mm(part)
    sig = (kind, mat, dims)
    return sig, sig, True


def build_cut_sheet_from_json(data: dict) -> dict:
    """Deduplicate parts in a JSON assembly and emit a canonical cut sheet."""
    parts = data.get("parts", [])
    groups: dict[tuple, dict] = {}
    mirror_lookup: dict[tuple, tuple] = {}

    for p in parts:
        sig, msig, is_sym = _json_part_signature(p)
        if sig not in groups:
            groups[sig] = {
                "sig": sig,
                "msig": msig,
                "is_symmetric": is_sym,
                "material": str(p.get("material", "unspecified")),
                "dims": _part_dims_mm(p),
                "kind": p.get("kind", "box"),
                "names": [],
            }
            if msig is not None and not is_sym:
                mirror_lookup[sig] = msig
        groups[sig]["names"].append(str(p.get("name", "part")))

    # Assign Part IDs sorted by Qty descending, then canonical name
    entries = list(groups.values())
    entries.sort(key=lambda g: (-len(g["names"]), canonical_part_name(g["names"]).lower()))

    sig_to_id: dict[tuple, str] = {}
    rows = []
    for idx, g in enumerate(entries, start=1):
        pid = f"P{idx:02d}"
        sig_to_id[g["sig"]] = pid
        cname = canonical_part_name(g["names"])
        qty = len(g["names"])
        d0, d1, d2 = g["dims"]
        rows.append({
            "part_id": pid,
            "canonical_name": cname,
            "file": f"{_slugify(cname)}.stl",
            "qty": qty,
            "dims_mm": f"{d0:g} x {d1:g} x {d2:g}",
            "material": g["material"],
            "symmetry": "Symmetric" if g["is_symmetric"] else "Chiral",
            "positions": ", ".join(g["names"]),
            "notes": "",
            "_sig": g["sig"],
            "_msig": g["msig"],
            "_is_symmetric": g["is_symmetric"],
        })

    # Tag handed mirror pairs that MUST remain distinct canonical files
    handed_pairs = []
    seen_pairs = set()
    for row in rows:
        if row["_is_symmetric"]:
            if row["qty"] > 1:
                row["symmetry"] = f"Identical x{row['qty']}"
            else:
                row["symmetry"] = "Symmetric (unique)"
            continue
        msig = row["_msig"]
        partner_id = sig_to_id.get(msig)
        if partner_id and partner_id != row["part_id"]:
            row["symmetry"] = "Handed Mirror Pair"
            row["notes"] = f"Mirror of {partner_id}: keep separate LH/RH file"
            pair_key = tuple(sorted((row["part_id"], partner_id)))
            if pair_key not in seen_pairs:
                seen_pairs.add(pair_key)
                handed_pairs.append(pair_key)
        else:
            row["symmetry"] = f"Chiral (Identical x{row['qty']})" if row["qty"] > 1 else "Chiral (unique)"

    for row in rows:
        row.pop("_sig", None)
        row.pop("_msig", None)
        row.pop("_is_symmetric", None)

    total_instances = len(parts)
    unique_parts = len(rows)
    return {
        "model": data.get("name") or data.get("slug") or "Assembly",
        "total_instances": total_instances,
        "unique_parts": unique_parts,
        "duplicates_eliminated": total_instances - unique_parts,
        "handed_pairs": [list(p) for p in handed_pairs],
        "rows": rows,
    }


# ─── STL Parsing & 3D Rigid Congruence / Chirality Audit ─────────────────────

def _parse_stl_tris(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    data = path.read_bytes()
    if len(data) >= 84:
        n_tris = struct.unpack_from("<I", data, 80)[0]
        if 84 + n_tris * 50 == len(data):
            tris = []
            off = 84
            for _ in range(n_tris):
                v0 = struct.unpack_from("<fff", data, off + 12)
                v1 = struct.unpack_from("<fff", data, off + 24)
                v2 = struct.unpack_from("<fff", data, off + 36)
                tris.append((v0, v1, v2))
                off += 50
            return tris

    text = data.decode("utf-8", errors="ignore")
    tris = []
    cur = []
    for line in text.splitlines():
        s = line.strip()
        if s.lower().startswith("vertex "):
            parts = s.split()
            if len(parts) >= 4:
                cur.append((float(parts[1]), float(parts[2]), float(parts[3])))
                if len(cur) == 3:
                    tris.append(tuple(cur))
                    cur = []
    return tris


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _jacobi_eigen_3x3(m: list[list[float]]) -> tuple[list[float], list[tuple[float, float, float]]]:
    """Jacobi eigendecomposition for a 3x3 symmetric matrix."""
    a = [row[:] for row in m]
    v = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    for _ in range(40):
        # Find largest off-diagonal element
        p, q, max_val = 0, 1, abs(a[0][1])
        for i, j in ((0, 2), (1, 2)):
            if abs(a[i][j]) > max_val:
                p, q, max_val = i, j, abs(a[i][j])
        if max_val < 1e-12:
            break
        diff = a[q][q] - a[p][p]
        if abs(diff) < 1e-12:
            theta = math.pi / 4.0
        else:
            theta = 0.5 * math.atan2(2.0 * a[p][q], diff)
        c, s = math.cos(theta), math.sin(theta)
        for i in range(3):
            if i != p and i != q:
                aip, aiq = a[i][p], a[i][q]
                a[i][p] = a[p][i] = c * aip - s * aiq
                a[i][q] = a[q][i] = s * aip + c * aiq
        app, aqq, apq = a[p][p], a[q][q], a[p][q]
        a[p][p] = c * c * app - 2.0 * s * c * apq + s * s * aqq
        a[q][q] = s * s * app + 2.0 * s * c * apq + c * c * aqq
        a[p][q] = a[q][p] = 0.0
        for i in range(3):
            vip, viq = v[i][p], v[i][q]
            v[i][p] = c * vip - s * viq
            v[i][q] = s * vip + c * viq

    pairs = []
    for k in range(3):
        vec = (v[0][k], v[1][k], v[2][k])
        pairs.append((a[k][k], vec))
    pairs.sort(key=lambda item: item[0], reverse=True)
    return [p[0] for p in pairs], [p[1] for p in pairs]


def _stl_signature(path: Path) -> dict:
    """Compute rigid-invariant signature and chirality indicator for an STL."""
    tris = _parse_stl_tris(path)
    if not tris:
        return {"path": str(path), "name": path.name, "tri_count": 0, "rigid_sig": (0,), "chirality": 0.0, "dims_mm": "0 x 0 x 0"}

    area = 0.0
    signed_vol = 0.0
    cx = cy = cz = 0.0
    centroids = []
    areas = []
    for v0, v1, v2 in tris:
        c = _cross(_sub(v1, v0), _sub(v2, v0))
        tri_a = 0.5 * math.sqrt(_dot(c, c))
        signed_vol += _dot(v0, _cross(v1, v2)) / 6.0
        cent = ((v0[0] + v1[0] + v2[0]) / 3.0, (v0[1] + v1[1] + v2[1]) / 3.0, (v0[2] + v1[2] + v2[2]) / 3.0)
        centroids.append(cent)
        areas.append(tri_a)
        area += tri_a
        cx += cent[0] * tri_a
        cy += cent[1] * tri_a
        cz += cent[2] * tri_a

    inv_a = 1.0 / area if area > 1e-12 else 0.0
    com = (cx * inv_a, cy * inv_a, cz * inv_a)

    # Covariance matrix of area-weighted triangle centroids
    cov = [[0.0, 0.0, 0.0] for _ in range(3)]
    for cent, tri_a in zip(centroids, areas):
        d = _sub(cent, com)
        for i in range(3):
            for j in range(3):
                cov[i][j] += tri_a * inv_a * d[i] * d[j]

    evals, evecs = _jacobi_eigen_3x3(cov)

    # Right-handed frame using 3rd-moment skewness to detect handedness
    e1, e2 = evecs[0], evecs[1]
    s1 = sum(tri_a * inv_a * (_dot(_sub(cent, com), e1) ** 3) for cent, tri_a in zip(centroids, areas))
    if s1 < -1e-6:
        e1 = (-e1[0], -e1[1], -e1[2])
    s2 = sum(tri_a * inv_a * (_dot(_sub(cent, com), e2) ** 3) for cent, tri_a in zip(centroids, areas))
    if s2 < -1e-6:
        e2 = (-e2[0], -e2[1], -e2[2])
    e3 = _cross(e1, e2)
    distinct = (
        len(evals) == 3
        and abs(evals[0] - evals[1]) > 1e-3 * max(1.0, abs(evals[0]))
        and abs(evals[1] - evals[2]) > 1e-3 * max(1.0, abs(evals[1]))
    )
    skew3 = 0.0
    if distinct and abs(s1) > 1e-6 and abs(s2) > 1e-6:
        skew3 = sum(tri_a * inv_a * (_dot(_sub(cent, com), e3) ** 3) for cent, tri_a in zip(centroids, areas))

    # Quantized sorted centroid radial distances (rotation+translation invariant)
    dists = sorted(round(math.sqrt(_dot(_sub(c, com), _sub(c, com))), 2) for c in centroids)
    step = max(1, len(dists) // 16)
    radial_sig = tuple(dists[::step][:16])

    # Axis-aligned bbox extents (for human display only)
    xs = [v[0] for t in tris for v in t]
    ys = [v[1] for t in tris for v in t]
    zs = [v[2] for t in tris for v in t]
    dims = sorted((round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)), reverse=True)

    rigid_sig = (
        len(tris),
        round(area, 2),
        round(abs(signed_vol), 2),
        tuple(round(ev, 2) for ev in evals),
        radial_sig,
    )
    return {
        "path": str(path),
        "name": path.name,
        "tri_count": len(tris),
        "area_mm2": round(area, 2),
        "volume_mm3": round(abs(signed_vol), 2),
        "dims_mm": f"{dims[0]:g} x {dims[1]:g} x {dims[2]:g}",
        "rigid_sig": rigid_sig,
        "chirality": round(skew3, 2),
        "chiral_reliable": distinct and abs(skew3) > 1e-3,
    }


def audit_stl_directory(stl_dir: Path) -> dict:
    """Scan a directory of STLs for duplicate rigid geometry and mirror pairs."""
    files = sorted(p for p in stl_dir.rglob("*.stl") if p.is_file())
    buckets: dict[tuple, list[dict]] = defaultdict(list)
    for f in files:
        info = _stl_signature(f)
        buckets[info["rigid_sig"]].append(info)

    rows = []
    findings = []
    for idx, (_sig, items) in enumerate(sorted(buckets.items(), key=lambda kv: (-len(kv[1]), kv[1][0]["name"].lower())), start=1):
        # Sub-group by chirality sign when asymmetric
        if len(items) > 1 and any(it["chiral_reliable"] for it in items):
            pos = [it for it in items if it["chirality"] >= 0]
            neg = [it for it in items if it["chirality"] < 0]
            if pos and neg:
                findings.append({
                    "status": "HANDED_MIRROR_PAIR",
                    "files": [it["name"] for it in items],
                    "message": "Keep separate LH/RH canonical files (reflection is not a rigid rotation).",
                })
                for sub_idx, sub in enumerate((pos, neg)):
                    tag = "LH" if sub_idx == 0 else "RH"
                    cname = canonical_part_name([Path(i["name"]).stem for i in sub])
                    rows.append({
                        "part_id": f"P{idx:02d}{tag}",
                        "canonical_name": f"{cname} ({tag})",
                        "file": sub[0]["name"],
                        "qty": len(sub),
                        "dims_mm": sub[0]["dims_mm"],
                        "material": "STL mesh",
                        "symmetry": "Handed Mirror Pair",
                        "positions": ", ".join(i["name"] for i in sub),
                        "notes": "Keep separate LH/RH file",
                    })
                continue

        if len(items) > 1:
            findings.append({
                "status": "DUPLICATE_STL",
                "canonical_file": items[0]["name"],
                "redundant_files": [it["name"] for it in items[1:]],
                "qty": len(items),
                "message": f"Collapse {len(items)} rigidly identical STLs into 1 canonical file with Qty: {len(items)}.",
            })

        cname = canonical_part_name([Path(i["name"]).stem for i in items])
        rows.append({
            "part_id": f"P{idx:02d}",
            "canonical_name": cname,
            "file": items[0]["name"],
            "qty": len(items),
            "dims_mm": items[0]["dims_mm"],
            "material": "STL mesh",
            "symmetry": f"Identical x{len(items)}" if len(items) > 1 else "Unique",
            "positions": ", ".join(i["name"] for i in items),
            "notes": f"Collapse duplicates into {items[0]['name']}" if len(items) > 1 else "",
        })

    total_files = len(files)
    unique_parts = len(rows)
    return {
        "model": stl_dir.name,
        "total_instances": total_files,
        "unique_parts": unique_parts,
        "duplicates_eliminated": total_files - unique_parts,
        "findings": findings,
        "rows": rows,
    }


# ─── Formatting ──────────────────────────────────────────────────────────────

def format_report(sheet: dict, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(sheet, indent=2)
    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["PartID", "CanonicalPart", "File", "QtyToMake", "Dims_mm", "Material", "Symmetry", "Positions", "Notes"])
        for r in sheet["rows"]:
            writer.writerow([r["part_id"], r["canonical_name"], r["file"], r["qty"], r["dims_mm"], r["material"], r["symmetry"], r["positions"], r["notes"]])
        return buf.getvalue()

    lines = [
        f"# Cut Sheet: {sheet['model']}",
        "",
        "| Part ID | Canonical Part | File | Qty to Make | Dims (mm) | Material | Symmetry / Handedness | Positions / Roles | Notes |",
        "| :--- | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in sheet["rows"]:
        lines.append(
            f"| {r['part_id']} | {r['canonical_name']} | `{r['file']}` | **{r['qty']}** | "
            f"{r['dims_mm']} | {r['material']} | {r['symmetry']} | {r['positions']} | {r['notes']} |"
        )
    lines.extend([
        "",
        f"**Summary:** Total Instances: **{sheet['total_instances']}** | "
        f"Unique Canonical Parts: **{sheet['unique_parts']}** | "
        f"Duplicate Files Eliminated: **{sheet['duplicates_eliminated']}**",
    ])
    return "\n".join(lines) + "\n"


def _write_box_stl(path: Path, sx: float, sy: float, sz: float, tx: float = 0.0, ty: float = 0.0, tz: float = 0.0, rot_z_90: bool = False) -> None:
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    verts = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    def xform(v):
        x, y, z = v
        if rot_z_90:
            x, y = -y, x
        return (x + tx, y + ty, z + tz)
    vs = [xform(v) for v in verts]
    faces = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    buf = bytearray(84 + len(faces) * 50)
    struct.pack_into("<I", buf, 80, len(faces))
    off = 84
    for i0, i1, i2 in faces:
        p0, p1, p2 = vs[i0], vs[i1], vs[i2]
        n = _cross(_sub(p1, p0), _sub(p2, p0))
        nl = math.sqrt(_dot(n, n)) or 1.0
        struct.pack_into("<3f3f3f3fH", buf, off, n[0]/nl, n[1]/nl, n[2]/nl, *p0, *p1, *p2, 0)
        off += 50
    path.write_bytes(buf)


def self_test() -> int:
    passed = 0
    total = 0

    def check(label: str, cond: bool) -> None:
        nonlocal passed, total
        total += 1
        if not cond:
            raise AssertionError(f"self-test failed: {label}")
        passed += 1

    # 1. Four rotated identical corner brackets collapse into Qty: 4
    brackets = {
        "name": "Bracket Test",
        "parts": [
            {"name": "upper left bracket", "kind": "box", "material": "petg", "size": [40, 20, 10], "rot_y": 0},
            {"name": "upper right bracket", "kind": "box", "material": "petg", "size": [20, 40, 10], "rot_y": 90},
            {"name": "lower left bracket", "kind": "box", "material": "petg", "size": [40, 10, 20], "rot_y": 180},
            {"name": "lower right bracket", "kind": "box", "material": "petg", "size": [10, 40, 20], "rot_y": 270},
        ],
    }
    sheet = build_cut_sheet_from_json(brackets)
    check("4 brackets -> 1 unique row", sheet["unique_parts"] == 1)
    check("4 brackets -> qty 4", sheet["rows"][0]["qty"] == 4)
    check("4 brackets -> canonical name Bracket", sheet["rows"][0]["canonical_name"] == "Bracket")
    check("4 brackets -> all 4 positions listed", "lower right bracket" in sheet["rows"][0]["positions"])

    # 2. Asymmetric chiral L-plates (mirror images) MUST stay separate
    lh_outline = [[0, 0], [50, 0], [50, 12], [20, 12], [20, 30], [0, 30]]
    rh_outline = [[-x, z] for x, z in lh_outline]
    chiral = {
        "name": "Handed Plates",
        "parts": [
            {"name": "bracket_lh", "kind": "plate", "material": "aluminum", "t": 4.0, "outline": lh_outline, "holes": []},
            {"name": "bracket_rh", "kind": "plate", "material": "aluminum", "t": 4.0, "outline": rh_outline, "holes": []},
        ],
    }
    cs = build_cut_sheet_from_json(chiral)
    check("chiral plates stay separate", cs["unique_parts"] == 2)
    check("chiral plates tagged mirror pair", all(r["symmetry"] == "Handed Mirror Pair" for r in cs["rows"]))
    check("chiral pair recorded", len(cs["handed_pairs"]) == 1)

    # 3. All 6 demo models deduplicate cleanly (unique < total)
    models_dir = Path(__file__).resolve().parent.parent / "models"
    model_files = sorted(models_dir.glob("*.json"))
    check("6 demo json files found", len(model_files) == 6)
    for mf in model_files:
        data = json.loads(mf.read_text(encoding="utf-8"))
        ms = build_cut_sheet_from_json(data)
        check(f"{mf.stem} deduplicates", 0 < ms["unique_parts"] < ms["total_instances"])

    # 4. Binary STL directory audit detects rotated+translated duplicate
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        _write_box_stl(td / "upper_left.stl", 40, 20, 12)
        _write_box_stl(td / "upper_right.stl", 40, 20, 12, tx=100.0, ty=-35.0, tz=22.0, rot_z_90=True)
        _write_box_stl(td / "center_brace.stl", 60, 18, 12)
        aud = audit_stl_directory(td)
        check("stl audit finds 1 duplicate group", len(aud["findings"]) == 1 and aud["findings"][0]["status"] == "DUPLICATE_STL")
        check("stl audit unique count == 2", aud["unique_parts"] == 2)
        check("stl audit eliminated == 1", aud["duplicates_eliminated"] == 1)

    print(f"SELF TEST PASSED ({passed}/{total})")
    return EXIT_OK


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    if len(argv) < 2 or argv[0] not in ("from-json", "audit-stl"):
        print("usage: cut_sheet.py from-json <assembly.json> | audit-stl <stl_dir> [--format md|csv|json] [--out FILE] | --self-test")
        return EXIT_USAGE

    cmd = argv[0]
    target = Path(argv[1])
    fmt = "md"
    if "--format" in argv:
        fi = argv.index("--format")
        if fi + 1 >= len(argv) or argv[fi + 1] not in ("md", "csv", "json"):
            print("invalid --format (expected md, csv, or json)", file=sys.stderr)
            return EXIT_USAGE
        fmt = argv[fi + 1]
    out_path = None
    if "--out" in argv:
        oi = argv.index("--out")
        if oi + 1 >= len(argv):
            print("missing path after --out", file=sys.stderr)
            return EXIT_USAGE
        out_path = Path(argv[oi + 1])

    if not target.exists():
        print(f"target not found: {target}", file=sys.stderr)
        return EXIT_FAIL

    if cmd == "from-json":
        data = json.loads(target.read_text(encoding="utf-8"))
        sheet = build_cut_sheet_from_json(data)
    else:
        sheet = audit_stl_directory(target)

    text = format_report(sheet, fmt)
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8", newline="\n")
        print(f"Wrote cut sheet ({sheet['unique_parts']} unique / {sheet['total_instances']} total) -> {out_path}")
    else:
        print(text, end="")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
