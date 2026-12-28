#!/usr/bin/env python3
"""
Multi-Format CAD Intake & Reverse-Engineering Inspector (Code Scaffold)
Zero-dependency Python stdlib inspector supporting:
  - .stl  (Binary and ASCII)
  - .obj  (Wavefront OBJ)
  - .3mf  (3D Manufacturing Format ZIP + 3D/3dmodel.model XML)
  - .step / .stp (ISO 10303-21 entity & schema summary)
  - .dxf  (Extents, layers, and entity histogram)
  - .svg  (ViewBox and vector primitive counts)
"""

from __future__ import annotations

import argparse
import io
import json
import math
import pathlib
import re
import struct
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from typing import Any


def _triangle_metrics(tris: list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]) -> dict[str, Any]:
    if not tris:
        return {"triangle_count": 0, "bbox_mm": None, "size_mm": [0, 0, 0], "volume_cm3": 0.0, "area_cm2": 0.0, "overhang_pct": 0.0}
    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")
    vol6 = 0.0
    area = 0.0
    overhang_area = 0.0

    for a, b, c in tris:
        for p in (a, b, c):
            if p[0] < min_x: min_x = p[0]
            if p[1] < min_y: min_y = p[1]
            if p[2] < min_z: min_z = p[2]
            if p[0] > max_x: max_x = p[0]
            if p[1] > max_y: max_y = p[1]
            if p[2] > max_z: max_z = p[2]
        abx, aby, abz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        acx, acy, acz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx = aby * acz - abz * acy
        ny = abz * acx - abx * acz
        nz = abx * acy - aby * acx
        cross_len = math.sqrt(nx * nx + ny * ny + nz * nz)
        tri_area = 0.5 * cross_len
        area += tri_area
        if cross_len > 1e-12 and (nz / cross_len) < -math.cos(math.radians(45.0)):
            overhang_area += tri_area
        vol6 += (
            a[0] * (b[1] * c[2] - b[2] * c[1]) +
            a[1] * (b[2] * c[0] - b[0] * c[2]) +
            a[2] * (b[0] * c[1] - b[1] * c[0])
        )

    return {
        "triangle_count": len(tris),
        "bbox_mm": {"min": [round(min_x, 2), round(min_y, 2), round(min_z, 2)], "max": [round(max_x, 2), round(max_y, 2), round(max_z, 2)]},
        "size_mm": [round(max_x - min_x, 2), round(max_y - min_y, 2), round(max_z - min_z, 2)],
        "volume_cm3": round(abs(vol6) / 6000.0, 3),
        "area_cm2": round(area / 100.0, 2),
        "overhang_pct": round((overhang_area / area) * 100.0, 1) if area > 0 else 0.0,
    }


def inspect_stl_bytes(data: bytes) -> dict[str, Any]:
    tris = []
    if len(data) >= 84:
        n_tris = struct.unpack_from("<I", data, 80)[0]
        if 84 + n_tris * 50 == len(data):
            off = 84
            for _ in range(n_tris):
                vals = struct.unpack_from("<9f", data, off + 12)
                tris.append(((vals[0], vals[1], vals[2]), (vals[3], vals[4], vals[5]), (vals[6], vals[7], vals[8])))
                off += 50
            return {"format": "stl-binary", **_triangle_metrics(tris)}
    text = data.decode("utf-8", errors="replace")
    verts = []
    for m in re.finditer(r"vertex\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)", text):
        verts.append((float(m.group(1)), float(m.group(2)), float(m.group(3))))
    for i in range(0, len(verts) - 2, 3):
        tris.append((verts[i], verts[i + 1], verts[i + 2]))
    return {"format": "stl-ascii", **_triangle_metrics(tris)}


def inspect_obj_bytes(data: bytes) -> dict[str, Any]:
    verts: list[tuple[float, float, float]] = []
    tris = []
    objects = []
    for line in data.decode("utf-8", errors="replace").splitlines():
        s = line.strip()
        if s.startswith("o ") or s.startswith("g "):
            objects.append(s[2:].strip())
        elif s.startswith("v "):
            parts = s.split()
            if len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif s.startswith("f "):
            idxs = [int(tok.split("/")[0]) - 1 for tok in s.split()[1:] if tok]
            for i in range(1, len(idxs) - 1):
                if 0 <= idxs[0] < len(verts) and 0 <= idxs[i] < len(verts) and 0 <= idxs[i + 1] < len(verts):
                    tris.append((verts[idxs[0]], verts[idxs[i]], verts[idxs[i + 1]]))
    return {"format": "obj", "vertex_count": len(verts), "objects": objects, **_triangle_metrics(tris)}


def inspect_3mf_bytes(data: bytes) -> dict[str, Any]:
    tris = []
    obj_names = []
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        model_paths = [n for n in zf.namelist() if n.lower().endswith(".model")]
        unit = "millimeter"
        for mp in model_paths:
            root = ET.fromstring(zf.read(mp))
            unit = root.attrib.get("unit", unit)
            for obj in root.iter():
                if obj.tag.endswith("object"):
                    obj_names.append(obj.attrib.get("name") or f"object-{obj.attrib.get('id', '?')}")
                    verts: list[tuple[float, float, float]] = []
                    for el in obj.iter():
                        if el.tag.endswith("vertex"):
                            verts.append((float(el.attrib["x"]), float(el.attrib["y"]), float(el.attrib["z"])))
                        elif el.tag.endswith("triangle"):
                            v1, v2, v3 = int(el.attrib["v1"]), int(el.attrib["v2"]), int(el.attrib["v3"])
                            if max(v1, v2, v3) < len(verts):
                                tris.append((verts[v1], verts[v2], verts[v3]))
    return {"format": "3mf", "unit": unit, "objects": obj_names, **_triangle_metrics(tris)}


def inspect_step_bytes(data: bytes) -> dict[str, Any]:
    text = data.decode("utf-8", errors="replace")
    schema_m = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", text)
    entities = Counter(re.findall(r"=\s*([A-Z0-9_]+)\s*\(", text))
    return {
        "format": "step",
        "schema": schema_m.group(1) if schema_m else "unknown",
        "entity_total": sum(entities.values()),
        "manifold_solids": entities.get("MANIFOLD_SOLID_BREP", 0),
        "advanced_faces": entities.get("ADVANCED_FACE", 0),
        "cylindrical_surfaces": entities.get("CYLINDRICAL_SURFACE", 0),
        "top_entities": dict(entities.most_common(10)),
        "size_bytes": len(data),
    }


def inspect_dxf_bytes(data: bytes) -> dict[str, Any]:
    lines = [ln.strip() for ln in data.decode("utf-8", errors="replace").splitlines()]
    layers = set()
    entities = Counter()
    in_entities = False
    xs: list[float] = []
    ys: list[float] = []
    for i in range(0, len(lines) - 1, 2):
        code, val = lines[i], lines[i + 1]
        if code == "2" and val == "ENTITIES":
            in_entities = True
        elif code == "0" and val == "ENDSEC":
            in_entities = False
        elif in_entities and code == "0":
            entities[val] += 1
        elif in_entities and code == "8":
            layers.add(val)
        elif in_entities and code in ("10", "11"):
            try:
                xs.append(float(val))
            except ValueError:
                pass
        elif in_entities and code in ("20", "21"):
            try:
                ys.append(float(val))
            except ValueError:
                pass
    size = [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)] if xs and ys else [0.0, 0.0]
    return {"format": "dxf", "layers": sorted(layers), "entity_counts": dict(entities), "extents_2d": size}


def inspect_svg_bytes(data: bytes) -> dict[str, Any]:
    root = ET.fromstring(data.decode("utf-8", errors="replace"))
    tags = Counter(el.tag.split("}")[-1].lower() for el in root.iter())
    return {
        "format": "svg",
        "viewBox": root.attrib.get("viewBox", ""),
        "width": root.attrib.get("width", ""),
        "height": root.attrib.get("height", ""),
        "primitives": {k: tags[k] for k in ("path", "rect", "circle", "ellipse", "line", "polyline", "polygon") if tags[k]},
    }


def inspect_bytes(filename: str, data: bytes) -> dict[str, Any]:
    ext = pathlib.Path(filename).suffix.lower()
    if ext == ".stl":
        res = inspect_stl_bytes(data)
    elif ext == ".obj":
        res = inspect_obj_bytes(data)
    elif ext == ".3mf":
        res = inspect_3mf_bytes(data)
    elif ext in (".step", ".stp"):
        res = inspect_step_bytes(data)
    elif ext == ".dxf":
        res = inspect_dxf_bytes(data)
    elif ext == ".svg":
        res = inspect_svg_bytes(data)
    else:
        raise ValueError(f"Unsupported CAD intake format: {ext}")
    res["filename"] = pathlib.Path(filename).name
    res["file_bytes"] = len(data)
    return res


def inspect_file(path: pathlib.Path) -> dict[str, Any]:
    return inspect_bytes(path.name, path.read_bytes())


def _cube_triangles(s: float = 10.0) -> list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]:
    p = [(0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0), (0, 0, s), (s, 0, s), (s, s, s), (0, s, s)]
    f = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    return [(p[a], p[b], p[c]) for a, b, c in f]


def run_self_test() -> int:
    print("[cad_intake] Running multi-format intake self-tests...")
    tris = _cube_triangles(10.0)
    buf = bytearray(b"Code Scaffold Test STL".ljust(80, b" "))
    buf += struct.pack("<I", len(tris))
    for a, b, c in tris:
        buf += struct.pack("<12fH", 0, 0, 0, *a, *b, *c, 0)
    r_stl = inspect_bytes("cube.stl", bytes(buf))
    assert r_stl["triangle_count"] == 12 and abs(r_stl["volume_cm3"] - 1.0) < 0.01
    print(f"  [OK] Binary STL: {r_stl['triangle_count']} tris, {r_stl['volume_cm3']} cm3")

    obj_txt = "o TestCube\n" + "\n".join(f"v {x} {y} {z}" for x, y, z in [(0,0,0),(10,0,0),(10,10,0),(0,10,0),(0,0,10),(10,0,10),(10,10,10),(0,10,10)]) + "\nf 1 3 2\nf 1 4 3\n"
    r_obj = inspect_bytes("cube.obj", obj_txt.encode("utf-8"))
    assert r_obj["triangle_count"] == 2 and r_obj["objects"] == ["TestCube"]
    print(f"  [OK] OBJ: {r_obj['triangle_count']} tris, objects={r_obj['objects']}")

    model_xml = '<model unit="millimeter"><resources><object id="1" name="Bracket"><mesh><vertices><vertex x="0" y="0" z="0"/><vertex x="20" y="0" z="0"/><vertex x="0" y="10" z="0"/></vertices><triangles><triangle v1="0" v2="1" v3="2"/></triangles></mesh></object></resources></model>'
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w") as zf:
        zf.writestr("3D/3dmodel.model", model_xml)
    r_3mf = inspect_bytes("part.3mf", zbuf.getvalue())
    assert r_3mf["triangle_count"] == 1 and r_3mf["objects"] == ["Bracket"]
    print(f"  [OK] 3MF: {r_3mf['triangle_count']} tris, objects={r_3mf['objects']}")

    stp = "HEADER;\nFILE_SCHEMA(('AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF'));\nENDSEC;\nDATA;\n#1=MANIFOLD_SOLID_BREP('S1',#2);\n#2=ADVANCED_FACE('',(),#3,.T.);\n#3=CYLINDRICAL_SURFACE('',#4,5.0);\nENDSEC;"
    r_stp = inspect_bytes("part.step", stp.encode("utf-8"))
    assert r_stp["manifold_solids"] == 1 and r_stp["cylindrical_surfaces"] == 1
    print(f"  [OK] STEP: schema={r_stp['schema']}, solids={r_stp['manifold_solids']}")

    dxf = "0\nSECTION\n2\nENTITIES\n0\nLINE\n8\nCUT\n10\n0\n20\n0\n11\n100\n21\n50\n0\nENDSEC\n"
    r_dxf = inspect_bytes("plate.dxf", dxf.encode("utf-8"))
    assert r_dxf["extents_2d"] == [100.0, 50.0] and r_dxf["layers"] == ["CUT"]
    print(f"  [OK] DXF: extents={r_dxf['extents_2d']}, layers={r_dxf['layers']}")

    svg = '<svg viewBox="0 0 100 50"><rect x="0" y="0" width="100" height="50"/><circle cx="50" cy="25" r="10"/></svg>'
    r_svg = inspect_bytes("profile.svg", svg.encode("utf-8"))
    assert r_svg["primitives"].get("rect") == 1 and r_svg["primitives"].get("circle") == 1
    print(f"  [OK] SVG: viewBox={r_svg['viewBox']}, primitives={r_svg['primitives']}")
    print("[cad_intake] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold Multi-Format CAD Intake Inspector")
    parser.add_argument("file", nargs="?", type=pathlib.Path, help="Input CAD file (.stl, .obj, .3mf, .step, .dxf, .svg)")
    parser.add_argument("--json", action="store_true", help="Emit JSON reverse-engineering brief")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic format inspection self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.file:
        parser.print_help()
        return 1

    res = inspect_file(args.file)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"File: {res['filename']} ({res['format']}, {res['file_bytes']} bytes)")
        for k, v in res.items():
            if k not in ("filename", "format", "file_bytes"):
                print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
