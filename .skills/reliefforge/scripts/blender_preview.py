#!/usr/bin/env python3
"""
ReliefForge Headless Blender Cycles Raking-Light Renderer
Usage:
  blender --background --python blender_preview.py -- --manifest build/manifest.json --out renders/

Generates a 4-view gallery contact set (front, 3/4 left, 3/4 right, macro close-up)
with grazing overhead light to inspect slat shadow occlusion and finish before cutting stock.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Path to build/manifest.json")
    parser.add_argument("--out", required=True, help="Output directory for PNG renders")
    parser.add_argument("--samples", type=int, default=48, help="Cycles sample count")
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    try:
        import bpy  # type: ignore
    except ImportError:
        print("Error: run this script inside headless Blender (blender --background --python ...).", file=sys.stderr)
        return 1

    manifest = json.loads(pathlib.Path(args.manifest).read_text(encoding="utf-8"))
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800

    geom = manifest["geometry"]
    w = geom["pieceWidth_mm"] * 0.001
    h = geom["pieceHeight_mm"] * 0.001
    t = geom["measuredThickness_mm"] * 0.001
    slats = geom["slats"]
    pitch = (w / max(1, len(slats) - 1))

    # Material presets
    finish = manifest.get("finish", "raw_birch_char")
    mat_body = bpy.data.materials.new("ReliefBody")
    mat_body.use_nodes = True
    bsdf = mat_body.node_tree.nodes["Principled BSDF"]
    if finish == "monochrome_matte":
        bsdf.inputs["Base Color"].default_value = (0.86, 0.85, 0.82, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.82
    elif finish == "walnut_black":
        bsdf.inputs["Base Color"].default_value = (0.20, 0.11, 0.06, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.48
    else:
        bsdf.inputs["Base Color"].default_value = (0.76, 0.60, 0.40, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.62

    # Backer board
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    backer = bpy.context.active_object
    backer.scale = (w, t, h)
    backer.data.materials.append(mat_body)

    # Slat geometry
    for i, s in enumerate(slats):
        x = -w / 2.0 + i * pitch
        prof = s["profile_mm"]
        n = len(prof)
        verts = []
        faces = []
        for j, depth_mm in enumerate(prof):
            z = -h / 2.0 + (j / max(1, n - 1)) * h
            d = depth_mm * 0.001
            verts.append((x - t / 2.0, 0.0, z))
            verts.append((x + t / 2.0, 0.0, z))
            verts.append((x - t / 2.0, d, z))
            verts.append((x + t / 2.0, d, z))
        for j in range(n - 1):
            b0 = j * 4
            b1 = (j + 1) * 4
            faces.append((b0 + 2, b0 + 3, b1 + 3, b1 + 2))  # front contoured edge
            faces.append((b0 + 0, b0 + 2, b1 + 2, b1 + 0))  # left face
            faces.append((b0 + 1, b1 + 1, b1 + 3, b0 + 3))  # right face
            faces.append((b0 + 0, b1 + 0, b1 + 1, b0 + 1))  # rear edge
        mesh = bpy.data.meshes.new(f"Slat_{i+1:02d}")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(f"Slat_{i+1:02d}", mesh)
        obj.data.materials.append(mat_body)
        bpy.context.collection.objects.link(obj)

    # Overhead raking area light
    light_data = bpy.data.lights.new(name="RakingKey", type="AREA")
    light_data.energy = 18.0
    light_data.size = w * 1.15
    light_obj = bpy.data.objects.new(name="RakingKey", object_data=light_data)
    light_obj.location = (0.08, 0.22, h * 1.45)
    light_obj.rotation_euler = (math.radians(-62.0), 0.0, math.radians(-12.0))
    bpy.context.collection.objects.link(light_obj)

    # Camera views
    cam_data = bpy.data.cameras.new("StudioCam")
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        ("01_front.png", (0.0, w * 1.45, 0.0)),
        ("02_three_quarter_left.png", (-w * 0.95, w * 1.15, h * 0.12)),
        ("03_three_quarter_right.png", (w * 0.95, w * 1.15, h * 0.12)),
        ("04_macro_detail.png", (-w * 0.14, w * 0.45, h * 0.06)),
    ]
    for name, loc in views:
        cam_obj.location = loc
        direction = (-loc[0], -loc[1], -loc[2])
        cam_obj.rotation_euler = (
            math.atan2(math.sqrt(direction[0] ** 2 + direction[1] ** 2), -direction[2]),
            0.0,
            math.atan2(-direction[0], direction[1]),
        )
        scene.render.filepath = str(out_dir / name)
        bpy.ops.render.render(write_still=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
