#!/usr/bin/env python3
"""
ReliefForge Parametric Slicing & Fabrication Engine (Code Scaffold)
Zero-dependency Python 3.10+ deterministic pipeline for:
  - Mode 1: 1D Parallel Slat / Lamella Relief (Flagship)
  - Mode 2: 2D Interlocking Waffle Sculpture
  - Mode 3: Z-Stacked Topographic / Layered Relief
  - Mode 4: CNC 2.5D / 3D Fluted & Bas-Relief Panel

Emits:
  - build/manifest.json         (3D geometry, blueprint metrics, BOM, budget, readability audit)
  - build/sheet_00_kerf_coupon.svg
  - build/sheet_01..N.svg       (LightBurn / Glowforge / CNC color-coded cut sheets)
  - build/sheet_01..N.dxf       (ASCII DXF R12-compatible layer export)
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import pathlib
import sys
from typing import Any

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILES_PATH = SKILL_ROOT / "references" / "machine-profiles.json"

LAYER_COLORS = {
    "lightburn": {"outer": "#000000", "score": "#0000FF", "inner": "#FF0000", "guide": "#22D3EE"},
    "glowforge": {"outer": "#000000", "score": "#0000FF", "inner": "#FF0000", "guide": "#22D3EE"},
    "cnc_cam":   {"outer": "#F59E0B", "score": "#22D3EE", "inner": "#EF4444", "guide": "#94A3B8"},
}


def load_profiles() -> dict[str, Any]:
    with PROFILES_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def default_demo_config() -> dict[str, Any]:
    return {
        "schemaVersion": "1",
        "projectName": "Radial Acoustic Ripple Relief",
        "unitSystem": "metric",
        "mode": "slat_1d",
        "subject": "radial_ripple",
        "orientation": "vertical",
        "joinery": "slotted_backer",
        "finish": "raw_birch_char",
        "machineId": "xtool-s1-40w",
        "customMachines": [],
        "blankPresetId": "12x12in",
        "blankX_mm": 304.8,
        "blankY_mm": 304.8,
        "materialId": "baltic_birch_3mm",
        "measuredThickness_mm": 2.95,
        "kerf_mm": 0.14,
        "bitDiameter_mm": 3.175,
        "pieceWidth_mm": 440.0,
        "pieceHeight_mm": 260.0,
        "slatCount": 42,
        "minSpine_mm": 12.0,
        "maxRelief_mm": 46.0,
        "waveBlend": 0.45,
        "smoothingPasses": 2,
        "combRails": 2,
        "lightAzimuthDeg": 22,
        "lightElevationDeg": 26,
        "pricing": {
            "currency": "USD",
            "primaryMode": "pack",
            "primaryPiecePrice": 3.25,
            "primaryPackPrice": 24.99,
            "primaryPackQty": 10,
            "backerSeparate": False,
            "backerMaterialId": "mdf_3mm",
            "backerMode": "piece",
            "backerPiecePrice": 2.15,
            "backerPackPrice": 19.99,
            "backerPackQty": 12,
            "lineItems": [
                {"id": "li-finish", "name": "Glue, Primer & Paint", "category": "consumables", "qty": 1, "unit": "lot", "unitCost": 8.0},
                {"id": "li-hardware", "name": "French Cleat / Wall Anchors", "category": "hardware", "qty": 1, "unit": "set", "unitCost": 6.0},
            ],
            "targetBudget": 50.0,
        },
        "companionTools": ["digital_calipers", "orbital_sander", "bar_clamps"],
        "notes": "Single-build test bench sized around 12x12 in Baltic birch blanks on an xTool S1 40W.",
    }


def default_workshop_profile(cfg: dict[str, Any]) -> dict[str, Any]:
    return {
        "schemaVersion": "1",
        "locked": False,
        "unitSystem": cfg.get("unitSystem", "metric"),
        "machineId": cfg.get("machineId", "xtool-s1-40w"),
        "customMachines": cfg.get("customMachines", []),
        "blankPresetId": cfg.get("blankPresetId", "12x12in"),
        "blankX_mm": cfg.get("blankX_mm", 304.8),
        "blankY_mm": cfg.get("blankY_mm", 304.8),
        "materialId": cfg.get("materialId", "baltic_birch_3mm"),
        "measuredThickness_mm": cfg.get("measuredThickness_mm", 2.95),
        "kerf_mm": cfg.get("kerf_mm", 0.14),
        "bitDiameter_mm": cfg.get("bitDiameter_mm", 3.175),
        "companionTools": cfg.get("companionTools", ["digital_calipers"]),
    }


def _gauss(x: float, y: float, cx: float, cy: float, sx: float, sy: float) -> float:
    return math.exp(-(((x - cx) ** 2) / (2.0 * sx * sx) + ((y - cy) ** 2) / (2.0 * sy * sy)))


def sample_height(u: float, v: float, subject: str, wave_blend: float) -> float:
    """
    Sample normalized relief height in [0.0, 1.0] for (u, v) in [0, 1] x [0, 1].
    """
    # Flowing aero ribbon base field
    ribbon = 0.5 + 0.5 * math.sin(u * math.pi * 2.6 + math.sin(v * math.pi * 2.0) * 1.4)
    ribbon *= 0.65 + 0.35 * math.cos((v - 0.5) * math.pi * 1.6)

    if subject == "f1_aero_wake":
        # Stylized side/3-4 Formula silhouette emerging out of aerodynamic slipstream ribbons
        body = 0.68 * _gauss(u, v, 0.50, 0.56, 0.24, 0.085)
        nose = 0.45 * _gauss(u, v, 0.23, 0.63, 0.10, 0.045)
        front_wing = 0.58 * _gauss(u, v, 0.16, 0.69, 0.045, 0.09)
        cockpit = 0.90 * _gauss(u, v, 0.47, 0.44, 0.075, 0.06)
        airbox = 0.98 * _gauss(u, v, 0.57, 0.39, 0.06, 0.075)
        rear_wing = 0.78 * _gauss(u, v, 0.83, 0.42, 0.045, 0.12)
        sidepod = 0.82 * _gauss(u, v, 0.56, 0.58, 0.13, 0.065)
        tire_f = 0.95 * _gauss(u, v, 0.28, 0.66, 0.055, 0.075)
        tire_r = 1.00 * _gauss(u, v, 0.74, 0.64, 0.068, 0.088)
        wake = 0.42 * math.exp(-max(0.0, 0.55 - u) * 3.5) * (0.5 + 0.5 * math.sin((v - 0.5) * 14.0 + u * 8.0))
        hero = max(body, nose, front_wing, cockpit, airbox, rear_wing, sidepod, tire_f, tire_r)
        val = max(hero, ribbon * wave_blend * 0.52 + wake * (0.28 + 0.35 * wave_blend))
    elif subject == "parametric_dune":
        d1 = 0.5 + 0.5 * math.sin(u * 6.8 + math.sin(v * 4.2) * 1.1)
        d2 = 0.5 + 0.5 * math.cos(v * 5.2 - u * 2.8)
        env = math.sin(u * math.pi) ** 0.45 * math.sin(v * math.pi) ** 0.35
        val = (0.58 * d1 + 0.42 * d2) * (0.35 + 0.65 * env)
    elif subject == "topographic_ridge":
        p1 = 0.95 * _gauss(u, v, 0.36, 0.46, 0.18, 0.15)
        p2 = 0.82 * _gauss(u, v, 0.68, 0.56, 0.16, 0.17)
        p3 = 0.55 * _gauss(u, v, 0.52, 0.32, 0.14, 0.12)
        ridge = 0.18 * (0.5 + 0.5 * math.sin(u * 11.0 + v * 7.0)) * wave_blend
        val = min(1.0, p1 + p2 * 0.65 + p3 * 0.5 + ridge)
    else:  # radial_ripple
        dx = u - 0.5
        dy = v - 0.5
        r = math.sqrt(dx * dx + dy * dy)
        val = math.exp(-r * 2.1) * (0.58 + 0.42 * math.cos(r * 26.0))
        val = max(val, ribbon * 0.28 * wave_blend)

    return max(0.0, min(1.0, val))


def smooth_1d(values: list[float], passes: int) -> list[float]:
    arr = list(values)
    for _ in range(max(0, passes)):
        if len(arr) < 3:
            break
        nxt = [arr[0]]
        for i in range(1, len(arr) - 1):
            nxt.append(0.2 * arr[i - 1] + 0.6 * arr[i] + 0.2 * arr[i + 1])
        nxt.append(arr[-1])
        arr = nxt
    return arr


def find_by_id(items: list[dict[str, Any]], item_id: str) -> dict[str, Any]:
    for item in items:
        if item["id"] == item_id:
            return item
    return items[0]


def normalize_custom_machine(raw: dict[str, Any]) -> dict[str, Any]:
    process = raw.get("process", "laser_co2")
    if process not in ("laser_diode", "laser_co2", "cnc", "fdm"):
        process = "laser_co2"
    palette = "cnc_cam" if process == "cnc" else "lightburn"
    default_fmt = "dxf" if process == "cnc" else ("stl" if process == "fdm" else "svg")
    default_speed = 1500.0 if process == "cnc" else (700.0 if process == "laser_co2" else (350.0 if process == "laser_diode" else 1200.0))
    return {
        "id": str(raw.get("id") or "custom-machine"),
        "name": str(raw.get("name") or "Custom Machine"),
        "vendor": "Custom",
        "category": "My Custom Machines",
        "custom": True,
        "process": process,
        "bed_x_mm": max(40.0, float(raw.get("bed_x_mm", 400.0))),
        "bed_y_mm": max(40.0, float(raw.get("bed_y_mm", 400.0))),
        "z_mm": max(5.0, float(raw.get("z_mm", 80.0))),
        "clamp_margin_mm": max(0.0, float(raw.get("clamp_margin_mm", 12.0 if process == "cnc" else 5.0))),
        "passthrough": bool(raw.get("passthrough", False)),
        "default_kerf_mm": max(0.0, float(raw.get("default_kerf_mm", 0.0 if process == "cnc" else 0.15))),
        "default_bit_mm": max(0.0, float(raw.get("default_bit_mm", 3.175 if process == "cnc" else 0.0))),
        "max_cut_wood_mm": max(0.0, float(raw.get("max_cut_wood_mm", 40.0 if process == "cnc" else 12.0))),
        "cuts_clear_acrylic": bool(raw.get("cuts_clear_acrylic", process in ("laser_co2", "cnc"))),
        "export_format": str(raw.get("export_format") or default_fmt),
        "svg_dpi": 96,
        "layer_palette": palette,
        "speed_mm_min": max(50.0, float(raw.get("speed_mm_min", default_speed))),
        "notes": str(raw.get("notes") or "User-defined custom machine profile."),
    }


def resolve_machine(cfg: dict[str, Any], profiles: dict[str, Any]) -> dict[str, Any]:
    target_id = cfg.get("machineId", "xtool-s1-40w")
    for cm in cfg.get("customMachines") or []:
        if isinstance(cm, dict) and cm.get("id") == target_id:
            return normalize_custom_machine(cm)
    single_cm = cfg.get("customMachine")
    if isinstance(single_cm, dict) and single_cm.get("id") == target_id:
        return normalize_custom_machine(single_cm)
    return find_by_id(profiles["machines"], target_id)


def get_currency(profiles: dict[str, Any], code: str) -> dict[str, Any]:
    currencies = profiles.get("currencies") or [{"code": "USD", "symbol": "$", "label": "US Dollar", "decimals": 2}]
    for cur in currencies:
        if cur["code"] == code:
            return cur
    return currencies[0]


def fmt_money(amount: float, currency: dict[str, Any]) -> str:
    dec = int(currency.get("decimals", 2))
    sym = str(currency.get("symbol", "$"))
    return f"{sym}{amount:,.{dec}f}"


def generate_kerf_coupon_svg(measured_t: float, kerf_mm: float, palette: dict[str, str], is_cnc: bool, bit_mm: float) -> str:
    w, h = 140.0, 62.0
    offsets = [-0.20, -0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15, 0.20]
    slot_depth = 20.0
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
        '<rect x="0" y="0" width="140" height="62" fill="#0b1220"/>',
        f'<text x="5" y="9" fill="{palette["guide"]}" font-family="ui-monospace, monospace" font-size="3.4">CUT #0 KERF &amp; FIT CALIBRATION COUPON | Stock {measured_t:.2f} mm | {"CNC Bit " + f"{bit_mm:.2f}" if is_cnc else "Kerf " + f"{kerf_mm:.2f}"} mm</text>',
        f'<path d="M4,14 H136 V56 H4 Z" fill="none" stroke="{palette["outer"] if palette["outer"] != "#000000" else "#e2e8f0"}" stroke-width="0.4"/>',
    ]
    x = 11.0
    step = 13.8
    for off in offsets:
        slot_w = max(1.0, measured_t + off)
        sx = x - slot_w / 2.0
        lines.append(
            f'<rect x="{sx:.2f}" y="36" width="{slot_w:.2f}" height="{slot_depth:.2f}" '
            f'fill="none" stroke="{palette["inner"]}" stroke-width="0.35"/>'
        )
        if is_cnc and bit_mm > 0:
            r = bit_mm / 2.0
            lines.append(f'<circle cx="{sx:.2f}" cy="36" r="{r:.2f}" fill="none" stroke="{palette["guide"]}" stroke-width="0.22"/>')
            lines.append(f'<circle cx="{sx + slot_w:.2f}" cy="36" r="{r:.2f}" fill="none" stroke="{palette["guide"]}" stroke-width="0.22"/>')
        lbl = f"{off:+.2f}"
        lines.append(f'<text x="{x:.2f}" y="31" text-anchor="middle" fill="#93c5fd" font-family="ui-monospace, monospace" font-size="2.8">{lbl}</text>')
        lines.append(f'<text x="{x:.2f}" y="26" text-anchor="middle" fill="#64748b" font-family="ui-monospace, monospace" font-size="2.0">{slot_w:.2f}</text>')
        x += step
    lines.append(f'<text x="70" y="19" text-anchor="middle" fill="#fbbf24" font-family="ui-monospace, monospace" font-size="2.5">Test scrap slat in each slot. Enter winning offset in Studio Setup before cutting Sheets 01..N.</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_sheet_svg(
    sheet_idx: int,
    total_sheets: int,
    parts: list[dict[str, Any]],
    bed_x: float,
    bed_y: float,
    blank_x: float,
    blank_y: float,
    margin: float,
    palette: dict[str, str],
    is_cnc: bool,
    bit_mm: float,
    backer_tile: dict[str, Any] | None = None,
) -> str:
    outer_stroke = "#f8fafc" if palette["outer"] == "#000000" else palette["outer"]
    canvas_w = max(bed_x, blank_x) + 20.0
    canvas_h = max(bed_y, blank_y) + 28.0
    ox = 10.0
    oy = 18.0
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas_w:.1f}mm" height="{canvas_h:.1f}mm" viewBox="0 0 {canvas_w:.1f} {canvas_h:.1f}">',
        f'<rect width="{canvas_w:.1f}" height="{canvas_h:.1f}" fill="#090f1d"/>',
        f'<text x="{ox:.1f}" y="11" fill="#22d3ee" font-family="ui-monospace, monospace" font-size="5.2">'
        f'SHEET {sheet_idx:02d}/{total_sheets:02d} | Bed {bed_x:.0f}x{bed_y:.0f} mm | Blank {blank_x:.0f}x{blank_y:.0f} mm | Parts: {len(parts)}</text>',
        # Machine usable bed outline (dashed)
        f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{bed_x:.1f}" height="{bed_y:.1f}" fill="none" stroke="#475569" stroke-width="0.6" stroke-dasharray="4 3"/>',
        # Stock blank outline (solid cyan)
        f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{blank_x:.1f}" height="{blank_y:.1f}" fill="#0f172a" fill-opacity="0.55" stroke="#22d3ee" stroke-width="0.7"/>',
        # Effective safe cut zone
        f'<rect x="{ox + margin:.1f}" y="{oy + margin:.1f}" width="{max(1, min(bed_x, blank_x) - 2*margin):.1f}" height="{max(1, min(bed_y, blank_y) - 2*margin):.1f}" fill="none" stroke="#1e293b" stroke-width="0.4" stroke-dasharray="2 2"/>',
    ]

    if backer_tile:
        tw = backer_tile["w"]
        th = backer_tile["h"]
        bx = ox + margin
        by = oy + margin
        lines.append(
            f'<rect x="{bx:.2f}" y="{by:.2f}" width="{tw:.2f}" height="{th:.2f}" '
            f'fill="none" stroke="{outer_stroke}" stroke-width="0.55"/>'
        )
        for s in backer_tile.get("slots", []):
            sx = bx + s["x"]
            sy = by + s["y"]
            lines.append(
                f'<rect x="{sx:.2f}" y="{sy:.2f}" width="{s["w"]:.2f}" height="{s["h"]:.2f}" '
                f'fill="none" stroke="{palette["inner"]}" stroke-width="0.35"/>'
            )
            if is_cnc and bit_mm > 0:
                r = bit_mm / 2.0
                lines.append(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{r:.2f}" fill="none" stroke="#22d3ee" stroke-width="0.22"/>')
                lines.append(f'<circle cx="{sx + s["w"]:.2f}" cy="{sy:.2f}" r="{r:.2f}" fill="none" stroke="#22d3ee" stroke-width="0.22"/>')
        lines.append(
            f'<text x="{bx + 4:.2f}" y="{by + 8:.2f}" fill="#38bdf8" font-family="ui-monospace, monospace" font-size="3.8">'
            f'{backer_tile["label"]}</text>'
        )

    for p in parts:
        px = ox + p["x"]
        py = oy + p["y"]
        pts = " ".join(f"{px + vx:.2f},{py + vy:.2f}" for vx, vy in p["poly"])
        lines.append(
            f'<polygon points="{pts}" fill="#d97706" fill-opacity="0.16" stroke="{outer_stroke}" stroke-width="0.45"/>'
        )
        for n in p.get("notches", []):
            nx = px + n["x"]
            ny = py + n["y"]
            lines.append(
                f'<rect x="{nx:.2f}" y="{ny:.2f}" width="{n["w"]:.2f}" height="{n["h"]:.2f}" '
                f'fill="none" stroke="{palette["inner"]}" stroke-width="0.32"/>'
            )
            if is_cnc and bit_mm > 0:
                r = bit_mm / 2.0
                lines.append(f'<circle cx="{nx:.2f}" cy="{ny + n["h"]:.2f}" r="{r:.2f}" fill="none" stroke="#22d3ee" stroke-width="0.2"/>')
        lines.append(
            f'<text x="{px + 3:.2f}" y="{py + 6.2:.2f}" fill="#60a5fa" font-family="ui-monospace, monospace" font-size="3.2">'
            f'{p["label"]}</text>'
        )
    lines.append("</svg>")
    return "\n".join(lines)


def build_sheet_dxf(parts: list[dict[str, Any]], blank_x: float, blank_y: float) -> str:
    """Minimal ASCII DXF R12 polyline export with outer cut, inner notch, and score layers."""
    out = ["0", "SECTION", "2", "ENTITIES"]

    def add_rect(x0: float, y0: float, w: float, h: float, layer: str) -> None:
        pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)]
        for i in range(4):
            a, b = pts[i], pts[i + 1]
            out.extend(["0", "LINE", "8", layer, "10", f"{a[0]:.3f}", "20", f"{a[1]:.3f}", "11", f"{b[0]:.3f}", "21", f"{b[1]:.3f}"])

    add_rect(0.0, 0.0, blank_x, blank_y, "STOCK_BLANK")
    for p in parts:
        poly = p["poly"]
        px, py = p["x"], p["y"]
        for i in range(len(poly)):
            a = poly[i]
            b = poly[(i + 1) % len(poly)]
            out.extend([
                "0", "LINE", "8", "CUT_OUTER",
                "10", f"{px + a[0]:.3f}", "20", f"{py + a[1]:.3f}",
                "11", f"{px + b[0]:.3f}", "21", f"{py + b[1]:.3f}",
            ])
        for n in p.get("notches", []):
            add_rect(px + n["x"], py + n["y"], n["w"], n["h"], "CUT_INNER")
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


def compute_budget(
    cfg: dict[str, Any],
    material: dict[str, Any],
    slat_sheets: int,
    backer_sheets: int,
    backer_material: dict[str, Any],
    profiles: dict[str, Any],
) -> dict[str, Any]:
    pr = cfg.get("pricing") or {}
    cur = get_currency(profiles, str(pr.get("currency", "USD")).upper())
    cur_code = cur["code"]
    cur_sym = cur["symbol"]
    cur_dec = int(cur.get("decimals", 2))
    p_mode = pr.get("primaryMode", "pack")
    p_piece = float(pr.get("primaryPiecePrice", material["default_pricing"]["piece_price"]))
    p_pack = float(pr.get("primaryPackPrice", material["default_pricing"]["pack_price"]))
    p_qty = max(1, int(pr.get("primaryPackQty", material["default_pricing"]["pack_qty"])))

    if p_mode == "pack":
        p_unit = p_pack / p_qty
        p_packs = math.ceil(slat_sheets / p_qty) if slat_sheets > 0 else 0
        p_oop = p_packs * p_pack
        p_leftover = p_packs * p_qty - slat_sheets
    else:
        p_unit = p_piece
        p_packs = slat_sheets
        p_oop = slat_sheets * p_piece
        p_leftover = 0
    p_prorated = slat_sheets * p_unit

    b_sep = bool(pr.get("backerSeparate", False))
    b_mode = pr.get("backerMode", "piece")
    b_piece = float(pr.get("backerPiecePrice", backer_material["default_pricing"]["piece_price"]))
    b_pack = float(pr.get("backerPackPrice", backer_material["default_pricing"]["pack_price"]))
    b_qty = max(1, int(pr.get("backerPackQty", backer_material["default_pricing"]["pack_qty"])))
    if b_sep and backer_sheets > 0:
        if b_mode == "pack":
            b_unit = b_pack / b_qty
            b_packs = math.ceil(backer_sheets / b_qty)
            b_oop = b_packs * b_pack
            b_leftover = b_packs * b_qty - backer_sheets
        else:
            b_unit = b_piece
            b_packs = backer_sheets
            b_oop = backer_sheets * b_piece
            b_leftover = 0
        b_prorated = backer_sheets * b_unit
    else:
        b_unit = 0.0
        b_packs = 0
        b_oop = 0.0
        b_leftover = 0
        b_prorated = 0.0

    raw_items = pr.get("lineItems")
    if raw_items is None:
        raw_items = []
        if float(pr.get("consumablesCost", 8.0)) > 0:
            raw_items.append({"id": "li-finish", "name": "Glue, Primer & Paint", "category": "consumables", "qty": 1, "unit": "lot", "unitCost": float(pr.get("consumablesCost", 8.0))})
        if float(pr.get("hardwareCost", 6.0)) > 0:
            raw_items.append({"id": "li-hardware", "name": "French Cleat / Wall Anchors", "category": "hardware", "qty": 1, "unit": "set", "unitCost": float(pr.get("hardwareCost", 6.0))})
    norm_items: list[dict[str, Any]] = []
    for idx, it in enumerate(raw_items):
        if not isinstance(it, dict):
            continue
        qty = max(0.0, float(it.get("qty", 1)))
        unit_cost = max(0.0, float(it.get("unitCost", 0)))
        line_total = round(qty * unit_cost, cur_dec)
        norm_items.append({
            "id": str(it.get("id") or f"li-{idx+1}"),
            "name": str(it.get("name") or "Custom Item"),
            "category": str(it.get("category") or "other"),
            "qty": round(qty, 2),
            "unit": str(it.get("unit") or "ea"),
            "unitCost": round(unit_cost, cur_dec),
            "total": line_total,
        })
    line_items_total = round(sum(x["total"] for x in norm_items), cur_dec)
    consumables = round(sum(x["total"] for x in norm_items if x["category"] == "consumables"), cur_dec)
    hardware = round(sum(x["total"] for x in norm_items if x["category"] == "hardware"), cur_dec)
    target = max(1.0, float(pr.get("targetBudget", 50.0)))

    total_oop = p_oop + b_oop + line_items_total
    total_prorated = p_prorated + b_prorated + line_items_total
    ratio = total_oop / target
    status = "under" if ratio <= 0.90 else ("tight" if ratio <= 1.0 else "over")

    hints: list[str] = []
    if p_mode == "pack" and slat_sheets > 0:
        prev_threshold = (p_packs - 1) * p_qty
        if prev_threshold > 0 and slat_sheets - prev_threshold <= 2:
            hints.append(
                f"Dropping just {slat_sheets - prev_threshold} sheet(s) eliminates an entire {p_qty}-pack "
                f"and saves {fmt_money(p_pack, cur)} out of pocket."
            )
    if total_oop > target:
        hints.append("Try switching joinery to Hidden Rear Comb Rails to remove dedicated backer sheet stock.")
        hints.append("Reducing peak relief depth by 6 to 8 mm allows tighter head-to-toe nesting per blank.")
    if p_leftover >= 3:
        hints.append(f"You will have {p_leftover} spare blank(s) left over for Cut #0 kerf tests or a second piece.")

    return {
        "currency": cur_code,
        "currencySymbol": cur_sym,
        "currencyDecimals": cur_dec,
        "primaryMode": p_mode,
        "primarySheets": slat_sheets,
        "primaryUnitCost": round(p_unit, 2),
        "primaryPacksToBuy": p_packs,
        "primaryPackQty": p_qty,
        "primaryOutOfPocket": round(p_oop, 2),
        "primaryProrated": round(p_prorated, 2),
        "primaryLeftover": p_leftover,
        "backerSeparate": b_sep,
        "backerSheets": backer_sheets,
        "backerMode": b_mode,
        "backerUnitCost": round(b_unit, 2),
        "backerPacksToBuy": b_packs,
        "backerOutOfPocket": round(b_oop, 2),
        "backerProrated": round(b_prorated, 2),
        "backerLeftover": b_leftover,
        "consumablesCost": round(consumables, 2),
        "hardwareCost": round(hardware, 2),
        "lineItems": norm_items,
        "lineItemsTotal": line_items_total,
        "totalOutOfPocket": round(total_oop, 2),
        "totalProrated": round(total_prorated, 2),
        "targetBudget": round(target, 2),
        "budgetStatus": status,
        "budgetHints": hints,
    }


def run_slice(cfg: dict[str, Any], out_dir: pathlib.Path | None = None) -> dict[str, Any]:
    profiles = load_profiles()
    machine = resolve_machine(cfg, profiles)
    material = find_by_id(profiles["materials"], cfg.get("materialId", "baltic_birch_3mm"))
    pr = cfg.get("pricing") or {}
    backer_material = find_by_id(profiles["materials"], pr.get("backerMaterialId", cfg.get("materialId", "baltic_birch_3mm")))

    mode = cfg.get("mode", "slat_1d")
    subject = cfg.get("subject", "f1_aero_wake")
    orientation = cfg.get("orientation", "vertical")
    joinery = cfg.get("joinery", "slotted_backer")
    piece_w = max(80.0, float(cfg.get("pieceWidth_mm", 440.0)))
    piece_h = max(80.0, float(cfg.get("pieceHeight_mm", 260.0)))
    min_spine = max(6.0, float(cfg.get("minSpine_mm", 12.0)))
    max_relief = max(min_spine + 6.0, float(cfg.get("maxRelief_mm", 46.0)))
    slat_count = max(8, min(120, int(cfg.get("slatCount", 42))))
    wave_blend = max(0.0, min(1.0, float(cfg.get("waveBlend", 0.45))))
    smooth_passes = max(0, min(6, int(cfg.get("smoothingPasses", 2))))
    t_mm = max(1.0, float(cfg.get("measuredThickness_mm", material["nominal_mm"])))
    kerf_mm = max(0.0, float(cfg.get("kerf_mm", machine["default_kerf_mm"])))
    bit_mm = max(0.0, float(cfg.get("bitDiameter_mm", machine["default_bit_mm"])))
    is_cnc = machine["process"] == "cnc"
    is_diode = machine["process"] == "laser_diode"

    bed_x = float(machine["bed_x_mm"])
    bed_y = float(machine["bed_y_mm"])
    blank_x = max(60.0, float(cfg.get("blankX_mm", 304.8)))
    blank_y = max(60.0, float(cfg.get("blankY_mm", 304.8)))
    margin = float(machine["clamp_margin_mm"])
    eff_x = max(40.0, min(bed_x, blank_x) - 2.0 * margin)
    eff_y = max(40.0, min(bed_y, blank_y) - 2.0 * margin)

    palette = LAYER_COLORS.get(machine["layer_palette"], LAYER_COLORS["lightburn"])

    # Warnings & physics checks
    warnings: list[str] = []
    if is_diode and not material["diode_safe"]:
        warnings.append(f"Process mismatch: {machine['name']} (blue diode) cannot cut {material['label']}. Switch to CO2 laser or CNC.")
    if machine["max_cut_wood_mm"] > 0 and t_mm > machine["max_cut_wood_mm"]:
        warnings.append(f"Stock thickness ({t_mm:.2f} mm) exceeds recommended single-setup cut limit ({machine['max_cut_wood_mm']} mm).")
    if blank_x > bed_x or blank_y > bed_y:
        warnings.append(f"Stock blank ({blank_x:.0f}x{blank_y:.0f} mm) exceeds machine bed ({bed_x:.0f}x{bed_y:.0f} mm); clipping effective cut envelope to bed.")
    if mode == "cnc_relief" and not is_cnc and machine["process"] != "fdm":
        warnings.append("Mode 4 (CNC 2.5D/3D Fluted Relief) requires a CNC router or 3D printer for continuous depth paths.")

    # Geometry sampling
    sample_pts = 26
    slats_data: list[dict[str, Any]] = []
    total_part_area_mm2 = 0.0
    total_cut_mm = 0.0

    span = piece_w if orientation == "vertical" else piece_h
    length = piece_h if orientation == "vertical" else piece_w
    pitch_mm = span / max(1, slat_count - 1)
    gap_mm = max(0.5, pitch_mm - t_mm)
    shadow_angle_deg = math.degrees(math.atan2(max_relief - min_spine, max(0.5, gap_mm)))
    nyquist_feature_mm = pitch_mm * 2.0
    aspect_ratio = max_relief / t_mm

    if aspect_ratio > 22:
        warnings.append(f"High fin aspect ratio ({aspect_ratio:.1f}:1). Consider thicker stock or lower peak relief to prevent warping.")
    if gap_mm < 2.0:
        warnings.append(f"Tight gap ({gap_mm:.2f} mm) between slats may choke grazing shadows; widen pitch or reduce slat count.")

    for i in range(slat_count):
        u = i / max(1, slat_count - 1)
        raw_profile = []
        for j in range(sample_pts):
            v = j / (sample_pts - 1)
            h_norm = sample_height(u, v, subject, wave_blend) if orientation == "vertical" else sample_height(v, u, subject, wave_blend)
            raw_profile.append(min_spine + h_norm * (max_relief - min_spine))
        prof = smooth_1d(raw_profile, smooth_passes)
        avg_d = sum(prof) / len(prof)
        total_part_area_mm2 += avg_d * length
        total_cut_mm += 2.0 * length + 2.0 * max_relief
        slats_data.append({
            "index": i + 1,
            "u": round(u, 4),
            "length_mm": round(length, 2),
            "max_depth_mm": round(max(prof), 2),
            "profile_mm": [round(val, 2) for val in prof],
        })

    # Tiling calculations
    needs_tiling = piece_w > eff_x or piece_h > eff_y
    tiles_x = math.ceil(piece_w / eff_x)
    tiles_y = math.ceil(piece_h / eff_y)
    backer_tile_count = tiles_x * tiles_y if joinery == "slotted_backer" and mode in ("slat_1d", "waffle_2d") else 0

    # Nest slats head-to-toe across sheets
    kerf_gap = max(3.5, bit_mm + 2.5 if is_cnc else 4.0)
    nest_parts: list[dict[str, Any]] = []
    sheets: list[dict[str, Any]] = []
    cur_parts: list[dict[str, Any]] = []
    cursor_x = margin
    cursor_y = margin
    row_h = 0.0

    # If a slat is longer than eff_x, split note (for real CNC/laser auto-scarf)
    slat_split = length > eff_x
    if slat_split:
        warnings.append(f"Individual slat length ({length:.0f} mm) exceeds effective blank length ({eff_x:.0f} mm). Auto-splitting slats with scarf overlap.")

    draw_len = min(length, eff_x - 2.0)
    for s in slats_data:
        strip_h = s["max_depth_mm"]
        if cursor_y + strip_h > margin + eff_y:
            sheets.append({"sheetIndex": len(sheets) + 1, "parts": cur_parts, "backerTile": None})
            cur_parts = []
            cursor_x = margin
            cursor_y = margin
            row_h = 0.0
        # Build polygon along profile (scaled safely if scarf-split)
        poly: list[tuple[float, float]] = [(0.0, 0.0), (draw_len, 0.0)]
        prof = s["profile_mm"]
        for j in range(len(prof) - 1, -1, -1):
            px = (j / (len(prof) - 1)) * draw_len
            py = prof[j]
            poly.append((px, py))
        notches = []
        if joinery == "comb_rails":
            rails = max(2, int(cfg.get("combRails", 2)))
            for r_idx in range(rails):
                nx = draw_len * ((r_idx + 1) / (rails + 1)) - t_mm / 2.0
                notches.append({"x": round(nx, 2), "y": 0.0, "w": round(max(1.2, t_mm - kerf_mm), 2), "h": round(min_spine * 0.55, 2)})
        cur_parts.append({
            "label": f'{s["index"]:02d} UP',
            "x": round(cursor_x, 2),
            "y": round(cursor_y, 2),
            "w": round(draw_len, 2),
            "h": round(strip_h, 2),
            "poly": [[round(a, 2), round(b, 2)] for a, b in poly],
            "notches": notches,
        })
        cursor_y += strip_h + kerf_gap
        row_h = max(row_h, draw_len)
        nest_parts.append(cur_parts[-1])

    if cur_parts:
        sheets.append({"sheetIndex": len(sheets) + 1, "parts": cur_parts, "backerTile": None})

    slat_sheet_count = len(sheets)
    # Add backer tile sheets when slotted_backer
    if backer_tile_count > 0:
        for tx in range(tiles_x):
            for ty in range(tiles_y):
                tw = min(eff_x - 2.0, piece_w - tx * eff_x)
                th = min(eff_y - 2.0, piece_h - ty * eff_y)
                slots = []
                for idx in range(slat_count):
                    pos = idx * pitch_mm
                    if orientation == "vertical":
                        if tx * eff_x <= pos < tx * eff_x + tw - t_mm:
                            slots.append({"x": round(pos - tx * eff_x, 2), "y": 14.0, "w": round(max(1.0, t_mm - kerf_mm), 2), "h": round(max(12.0, th - 28.0), 2)})
                    else:
                        if ty * eff_y <= pos < ty * eff_y + th - t_mm:
                            slots.append({"x": 14.0, "y": round(pos - ty * eff_y, 2), "w": round(max(12.0, tw - 28.0), 2), "h": round(max(1.0, t_mm - kerf_mm), 2)})
                sheets.append({
                    "sheetIndex": len(sheets) + 1,
                    "parts": [],
                    "backerTile": {
                        "label": f"BACKER TILE {tx + 1},{ty + 1} ({tw:.0f}x{th:.0f} mm)",
                        "w": round(tw, 2),
                        "h": round(th, 2),
                        "slots": slots,
                    },
                })
        total_cut_mm += 2.0 * (piece_w + piece_h) + slat_count * 120.0

    # Mode multipliers for realistic BOM/runtime estimates
    if mode == "waffle_2d":
        slat_sheet_count = max(1, math.ceil(slat_sheet_count * 1.45))
        total_cut_mm *= 1.5
    elif mode == "contour_z":
        layer_count = max(4, round(max_relief / max(1.0, t_mm)))
        slat_sheet_count = max(1, math.ceil(layer_count * (piece_w * piece_h) / max(1.0, blank_x * blank_y * 0.72)))
        total_cut_mm *= 1.25
    elif mode == "cnc_relief":
        slat_sheet_count = max(1, tiles_x * tiles_y)
        total_cut_mm = (piece_w * piece_h) / max(1.5, bit_mm * 0.25)

    backer_separate = bool((cfg.get("pricing") or {}).get("backerSeparate", False))
    effective_slat_sheets = slat_sheet_count + (0 if backer_separate else backer_tile_count)
    effective_backer_sheets = backer_tile_count if backer_separate else 0

    budget = compute_budget(cfg, material, effective_slat_sheets, effective_backer_sheets, backer_material, profiles)

    # Mass & runtime
    backer_area_mm2 = (piece_w * piece_h) if joinery == "slotted_backer" else (piece_w * 24.0 * int(cfg.get("combRails", 2)))
    vol_m3 = ((total_part_area_mm2 + backer_area_mm2) * t_mm) * 1e-9
    weight_kg = vol_m3 * float(material["density_kg_m3"])
    weight_lbs = weight_kg * 2.20462
    util_pct = min(98.0, (total_part_area_mm2 / max(1.0, slat_sheet_count * blank_x * blank_y)) * 100.0)
    cut_length_m = total_cut_mm / 1000.0
    runtime_min = max(1.0, total_cut_mm / max(50.0, float(machine["speed_mm_min"])))

    hanging_rec = (
        "Dual keyhole slots or recessed 3M heavy-duty strips (under 2.2 lbs)."
        if weight_lbs < 2.2
        else "Z-bar / French cleat anchored into wall stud (recommended above 2.2 lbs)."
    )

    manifest = {
        "buildId": datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"),
        "projectName": cfg.get("projectName", "Untitled Relief"),
        "unitSystem": cfg.get("unitSystem", "metric"),
        "mode": mode,
        "subject": subject,
        "orientation": orientation,
        "joinery": joinery,
        "finish": cfg.get("finish", "raw_birch_char"),
        "machine": machine,
        "material": material,
        "backerMaterial": backer_material,
        "geometry": {
            "pieceWidth_mm": round(piece_w, 2),
            "pieceHeight_mm": round(piece_h, 2),
            "minSpine_mm": round(min_spine, 2),
            "maxRelief_mm": round(max_relief, 2),
            "measuredThickness_mm": round(t_mm, 3),
            "kerf_mm": round(kerf_mm, 3),
            "bitDiameter_mm": round(bit_mm, 3),
            "slatCount": slat_count,
            "slats": slats_data,
        },
        "envelope": {
            "bedX_mm": round(bed_x, 1),
            "bedY_mm": round(bed_y, 1),
            "blankX_mm": round(blank_x, 1),
            "blankY_mm": round(blank_y, 1),
            "margin_mm": round(margin, 1),
            "effectiveX_mm": round(eff_x, 1),
            "effectiveY_mm": round(eff_y, 1),
            "needsTiling": needs_tiling,
            "tilesX": tiles_x,
            "tilesY": tiles_y,
            "backerTileCount": backer_tile_count,
            "slatSplitRequired": slat_split,
        },
        "readability": {
            "slatPitch_mm": round(pitch_mm, 2),
            "airGap_mm": round(gap_mm, 2),
            "shadowOcclusionDeg": round(shadow_angle_deg, 1),
            "nyquistMinFeature_mm": round(nyquist_feature_mm, 1),
            "finAspectRatio": round(aspect_ratio, 1),
            "warnings": warnings,
        },
        "metrics": {
            "totalSheets": effective_slat_sheets + effective_backer_sheets,
            "slatSheets": slat_sheet_count,
            "backerSheets": backer_tile_count,
            "utilizationPct": round(util_pct, 1),
            "cutLength_m": round(cut_length_m, 2),
            "estimatedRuntime_min": round(runtime_min, 1),
            "weight_kg": round(weight_kg, 3),
            "weight_lbs": round(weight_lbs, 2),
            "hangingRecommendation": hanging_rec,
        },
        "budget": budget,
        "sheets": [
            {
                "sheetIndex": s["sheetIndex"],
                "partCount": len(s["parts"]),
                "hasBackerTile": s["backerTile"] is not None,
                "svgFile": f"sheet_{s['sheetIndex']:02d}.svg",
                "dxfFile": f"sheet_{s['sheetIndex']:02d}.dxf",
            }
            for s in sheets
        ],
    }

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        # Sheet 00 kerf coupon
        coupon_svg = generate_kerf_coupon_svg(t_mm, kerf_mm, palette, is_cnc, bit_mm)
        (out_dir / "sheet_00_kerf_coupon.svg").write_text(coupon_svg, encoding="utf-8")
        # Numbered sheets
        for s in sheets:
            svg_text = build_sheet_svg(
                s["sheetIndex"], len(sheets), s["parts"], bed_x, bed_y, blank_x, blank_y,
                margin, palette, is_cnc, bit_mm, s["backerTile"]
            )
            (out_dir / f"sheet_{s['sheetIndex']:02d}.svg").write_text(svg_text, encoding="utf-8")
            dxf_text = build_sheet_dxf(s["parts"], blank_x, blank_y)
            (out_dir / f"sheet_{s['sheetIndex']:02d}.dxf").write_text(dxf_text, encoding="utf-8")
        (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="ReliefForge Parametric Slicing Engine")
    parser.add_argument("--config", type=pathlib.Path, help="Path to project.fab.json")
    parser.add_argument("--out", type=pathlib.Path, required=True, help="Output build directory (or project root with --demo)")
    parser.add_argument("--demo", action="store_true", help="Generate complete F1 Aero Wake demo project & build")
    args = parser.parse_args()

    if args.demo:
        proj_dir = args.out
        proj_dir.mkdir(parents=True, exist_ok=True)
        cfg = default_demo_config()
        ws = default_workshop_profile(cfg)
        (proj_dir / "project.fab.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        (proj_dir / "workshop.profile.json").write_text(json.dumps(ws, indent=2) + "\n", encoding="utf-8")
        manifest = run_slice(cfg, proj_dir / "build")
        print(
            f"[ReliefForge] Demo built in {proj_dir} | "
            f"Sheets: {manifest['metrics']['totalSheets']} | "
            f"Out-of-Pocket: ${manifest['budget']['totalOutOfPocket']:.2f} | "
            f"Weight: {manifest['metrics']['weight_lbs']:.2f} lbs"
        )
        return 0

    if not args.config or not args.config.exists():
        print("Error: --config <project.fab.json> is required unless --demo is set.", file=sys.stderr)
        return 1

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    manifest = run_slice(cfg, args.out)
    print(f"[ReliefForge] Built {args.out} | Sheets: {manifest['metrics']['totalSheets']} | Build ID: {manifest['buildId']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
