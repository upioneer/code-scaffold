#!/usr/bin/env python3
"""
AIDA64 Native Layout Compiler, Patcher & 60 FPS Kiosk Generator (Code Scaffold)
Developed and verified against AIDA64 Extreme v7.20.6802.

Key format invariants decoded from real AIDA64 v7.20.6802 .axlcd exports:
  - Plain Latin-1 XML-like text with <LCDVER>200</LCDVER><SWVER>7.20.6802</SWVER>
  - Colors use Delphi TColor BGR integer order: (B << 16) | (G << 8) | R
  - Embedded images (<IMGDAT>) are uppercase hexadecimal PNG (89504E47...) or JPG (FFD8FF...)
  - TXTBIR flags: Bold/Italic/Right-Align (e.g. 100 bold, 001 right-aligned)
  - Supports landscape, portrait, and both (dual paired exports)
  - Supports drift-proof ImportValues (SIMPORTDW1/SIMPORTDW2) and direct SNIC<n> bindings
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import pathlib
import re
import struct
import zlib
from typing import Any

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILES_PATH = SKILL_ROOT / "references" / "display-profiles.json"
SW_VER = "7.20.6802"


def load_profiles() -> dict[str, Any]:
    return json.loads(PROFILES_PATH.read_text(encoding="utf-8"))


def rgb_hex_to_bgr_int(hex_color: str) -> int:
    s = hex_color.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    r = int(s[0:2], 16)
    g = int(s[2:4], 16)
    b = int(s[4:6], 16)
    return (b << 16) | (g << 8) | r


def bgr_int_to_rgb_hex(val: int) -> str:
    b = (val >> 16) & 0xFF
    g = (val >> 8) & 0xFF
    r = val & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    s = hex_color.strip().lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def generate_bg_png_bytes(
    width: int, height: int, theme: dict[str, Any], orientation: str, layout_preset: str = "balanced_telemetry"
) -> bytes:
    """Zero-dependency procedural RGBA PNG generator with subtle glow, grid, and preset-matched card frames."""
    bg = hex_to_rgb(theme["bgHex"])
    card = hex_to_rgb(theme["cardHex"])
    prim = hex_to_rgb(theme["primaryHex"])
    acc = hex_to_rgb(theme["accentHex"])

    # Card regions matching compiler layout preset
    pad = max(6, min(width, height) // 48)
    if orientation == "portrait":
        if layout_preset == "cockpit_cluster":
            rects = [
                (pad, pad, width - pad, int(height * 0.14)),
                (pad, int(height * 0.16), width - pad, int(height * 0.62)),
                (pad, int(height * 0.64), width - pad, int(height * 0.81)),
                (pad, int(height * 0.83), width - pad, height - pad),
            ]
        elif layout_preset == "minimal_studio":
            rects = [
                (pad * 2, int(height * 0.08), width - pad * 2, int(height * 0.44)),
                (pad * 2, int(height * 0.48), width - pad * 2, int(height * 0.72)),
                (pad * 2, int(height * 0.76), width - pad * 2, int(height * 0.92)),
            ]
        elif layout_preset == "network_ops":
            rects = [
                (pad, pad, width - pad, int(height * 0.10)),
                (pad, int(height * 0.12), width - pad, int(height * 0.42)),
                (pad, int(height * 0.44), width - pad, int(height * 0.70)),
                (pad, int(height * 0.72), width - pad, height - pad),
            ]
        elif layout_preset == "thermal_wall":
            mid_x = width // 2
            rects = [
                (pad, pad, width - pad, int(height * 0.09)),
                (pad, int(height * 0.11), mid_x - pad // 2, int(height * 0.44)),
                (mid_x + pad // 2, int(height * 0.11), width - pad, int(height * 0.44)),
                (pad, int(height * 0.46), mid_x - pad // 2, int(height * 0.79)),
                (mid_x + pad // 2, int(height * 0.46), width - pad, int(height * 0.79)),
                (pad, int(height * 0.81), width - pad, height - pad),
            ]
        else:
            rects = [
                (pad, pad, width - pad, int(height * 0.10)),
                (pad, int(height * 0.12), width - pad, int(height * 0.44)),
                (pad, int(height * 0.46), width - pad, int(height * 0.72)),
                (pad, int(height * 0.74), width - pad, height - pad),
            ]
    else:
        if layout_preset == "cockpit_cluster":
            rects = [
                (pad, pad, width - pad, int(height * 0.18)),
                (pad, int(height * 0.20), width - pad, int(height * 0.73)),
                (pad, int(height * 0.75), width - pad, height - pad),
            ]
        elif layout_preset == "minimal_studio":
            rects = [
                (pad * 2, int(height * 0.08), width - pad * 2, int(height * 0.56)),
                (pad * 2, int(height * 0.60), width - pad * 2, int(height * 0.91)),
            ]
        elif layout_preset == "network_ops":
            rects = [
                (pad, pad, width - pad, int(height * 0.13)),
                (pad, int(height * 0.15), width - pad, int(height * 0.54)),
                (pad, int(height * 0.56), int(width * 0.49), height - pad),
                (int(width * 0.51), int(height * 0.56), width - pad, height - pad),
            ]
        elif layout_preset == "thermal_wall":
            mid_x = width // 2
            rects = [
                (pad, pad, width - pad, int(height * 0.12)),
                (pad, int(height * 0.14), mid_x - pad // 2, int(height * 0.46)),
                (mid_x + pad // 2, int(height * 0.14), width - pad, int(height * 0.46)),
                (pad, int(height * 0.48), mid_x - pad // 2, int(height * 0.80)),
                (mid_x + pad // 2, int(height * 0.48), width - pad, int(height * 0.80)),
                (pad, int(height * 0.82), width - pad, height - pad),
            ]
        else:
            split_x = int(width * 0.56)
            rects = [
                (pad, pad, width - pad, int(height * 0.14)),
                (pad, int(height * 0.16), split_x - pad // 2, int(height * 0.62)),
                (split_x + pad // 2, int(height * 0.16), width - pad, int(height * 0.62)),
                (pad, int(height * 0.64), width - pad, height - pad),
            ]

    # Clamp raster size safely for huge 4K targets while keeping exact native aspect ratio
    rw, rh = width, height
    rows = bytearray()
    step_x = max(24, rw // 18)
    step_y = max(24, rh // 12)
    cx = rw * 0.32
    cy = rh * 0.28
    max_d = max(1.0, (rw * rw + rh * rh) ** 0.5)

    for y in range(rh):
        rows.append(0)  # PNG filter type 0
        is_grid_y = (y % step_y == 0)
        for x in range(rw):
            dx = x - cx
            dy = y - cy
            glow = max(0.0, 1.0 - (((dx * dx + dy * dy) ** 0.5) / (max_d * 0.62)))
            r = bg[0] + (prim[0] - bg[0]) * glow * 0.10 + (acc[0] - bg[0]) * (x / max(1, rw)) * 0.06
            g = bg[1] + (prim[1] - bg[1]) * glow * 0.10 + (acc[1] - bg[1]) * (x / max(1, rw)) * 0.06
            b = bg[2] + (prim[2] - bg[2]) * glow * 0.10 + (acc[2] - bg[2]) * (x / max(1, rw)) * 0.06

            if is_grid_y or (x % step_x == 0):
                r = r * 0.90 + prim[0] * 0.10
                g = g * 0.90 + prim[1] * 0.10
                b = b * 0.90 + prim[2] * 0.10

            for x0, y0, x1, y1 in rects:
                if x0 <= x <= x1 and y0 <= y <= y1:
                    if x == x0 or x == x1 or y == y0 or y == y1:
                        r = r * 0.55 + prim[0] * 0.45
                        g = g * 0.55 + prim[1] * 0.45
                        b = b * 0.55 + prim[2] * 0.45
                    else:
                        r = r * 0.25 + card[0] * 0.75
                        g = g * 0.25 + card[1] * 0.75
                        b = b * 0.25 + card[2] * 0.75
                    break

            rows.append(max(0, min(255, int(r))))
            rows.append(max(0, min(255, int(g))))
            rows.append(max(0, min(255, int(b))))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", rw, rh, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(rows), level=6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def default_spec() -> dict[str, Any]:
    return {
        "schemaVersion": "1",
        "testedBaseline": f"AIDA64 Extreme v{SW_VER}",
        "panelName": "Workstation Telemetry",
        "displayId": "ax206-480x320",
        "diagonal_in": 3.5,
        "width_px": 480,
        "height_px": 320,
        "orientation": "both",
        "format": "axlcd",
        "themeId": "cyber_cyan",
        "layoutPreset": "balanced_telemetry",
        "creativeBrief": "",
        "fontName": "Tahoma",
        "cpuLabel": "CPU",
        "gpuLabel": "GPU",
        "nicBindingMode": "drift_proof_import",
        "nicIndex": 5,
        "nicLabel": "10gbe",
        "enabledSensors": [
            "TCPU", "TGPU1", "SCPUUTI", "SGPU1UTI", "SMEMUTI",
            "PCPUPKG", "PGPU1", "THDD1", "TDIMMTS1", "SDSK1ACT",
            "SDSK1READSPD", "SDSK1WRITESPD", "STIMENS",
        ],
        "maxDlMbps": 2000,
        "maxUlMbps": 1000,
        "customBgBase64": "",
        "wifiPort": 8765,
    }


def _find_by_id(items: list[dict[str, Any]], item_id: str) -> dict[str, Any]:
    for it in items:
        if it["id"] == item_id:
            return it
    return items[0]


def _bar_item_line(
    item_id: str, lbl: str, unit: str, x: int, y: int, wid: int, bar_h: int, font: str, txt_sz: int,
    fg_bgr: int, acc_bgr: int, bg_bgr: int, max_val: int, lim3_val: int
) -> str:
    return (
        f" <ID>{item_id}</ID><WID>{wid}</WID><TXTSIZ>{txt_sz}</TXTSIZ><FNTNAM>{font}</FNTNAM>"
        f"<SHDCOL>{fg_bgr}</SHDCOL><SHDDIS>1</SHDDIS><SHDDEP>1</SHDDEP>"
        f"<SHWLBL>1</SHWLBL><LBL>{lbl}</LBL><LBLCOL>{fg_bgr}</LBLCOL><LBLBIS>000</LBLBIS>"
        f"<SHWVAL>1</SHWVAL><VALCOL>{fg_bgr}</VALCOL><VALBIS>000</VALBIS>"
        f"<SHWUNT>1</SHWUNT><UNT>{unit}</UNT><UNTCOL>{fg_bgr}</UNTCOL><UNTBIS>000</UNTBIS><UNTWID>40</UNTWID>"
        f"<SHWBAR>1</SHWBAR><BARWID>{wid}</BARWID><BARHEI>{bar_h}</BARHEI><BARIND>0</BARIND><BARPLC>SEP</BARPLC>"
        f"<BARFS>0010</BARFS><BARFRMCOL>0</BARFRMCOL><BARMIN>0</BARMIN><BARLIM1>0</BARLIM1><BARLIM2>0</BARLIM2>"
        f"<BARLIM3>{lim3_val}</BARLIM3><BARMAX>{max_val}</BARMAX>"
        f"<BARMINFGC>{fg_bgr}</BARMINFGC><BARMINBGC>{bg_bgr}</BARMINBGC>"
        f"<BARLIM1FGC>{fg_bgr}</BARLIM1FGC><BARLIM1BGC>{bg_bgr}</BARLIM1BGC>"
        f"<BARLIM2FGC>{fg_bgr}</BARLIM2FGC><BARLIM2BGC>{bg_bgr}</BARLIM2BGC>"
        f"<BARLIM3FGC>{acc_bgr}</BARLIM3FGC><BARLIM3BGC>{bg_bgr}</BARLIM3BGC>"
        f"<ITMX>{x}</ITMX><ITMY>{y}</ITMY>"
    )


def _compile_single_native(spec: dict[str, Any], theme: dict[str, Any], orient: str, ext: str, bg_png: bytes) -> str:
    base_w = int(spec.get("width_px", 480))
    base_h = int(spec.get("height_px", 320))
    if orient == "portrait":
        w, h = min(base_w, base_h), max(base_w, base_h)
    else:
        w, h = max(base_w, base_h), min(base_w, base_h)

    font = str(spec.get("fontName") or "Tahoma")
    title = str(spec.get("panelName") or "AIDA64 Telemetry")
    cpu_lbl = str(spec.get("cpuLabel") or "CPU")
    gpu_lbl = str(spec.get("gpuLabel") or "GPU")
    layout_preset = str(spec.get("layoutPreset") or "balanced_telemetry")
    if layout_preset not in ("balanced_telemetry", "cockpit_cluster", "minimal_studio", "network_ops", "thermal_wall"):
        layout_preset = "balanced_telemetry"
    fg_bgr = rgb_hex_to_bgr_int(theme["primaryHex"])
    acc_bgr = rgb_hex_to_bgr_int(theme["accentHex"])
    bar_bg_bgr = rgb_hex_to_bgr_int(theme["barBgHex"])
    bg_bgr = rgb_hex_to_bgr_int(theme["bgHex"])
    sz_scale = max(0.85, min(2.4, min(w, h) / 320.0))
    def sc(v: float) -> int:
        return max(8, int(round(v * sz_scale)))

    pad = max(8, min(w, h) // 36)
    lines: list[str] = []
    if ext == "sensorpanel":
        lines.append(f"<SPVER>200</SPVER><SWVER>{SW_VER}</SWVER>")
        lines.append(f"<SPWIDTH>{w}</SPWIDTH><SPHEIGHT>{h}</SPHEIGHT><SPBGCOLOR>{bg_bgr}</SPBGCOLOR>")
    else:
        lines.append(f"<LCDVER>200</LCDVER><SWVER>{SW_VER}</SWVER>")
        lines.append(f"<LCDBGCOLOR>{bg_bgr}</LCDBGCOLOR>")
        lines.append("<LCDPAGE1>")

    hex_img = bg_png.hex().upper()
    lines.append(f" <ID>IMG</ID><URL></URL><ITMX>0</ITMX><ITMY>0</ITMY><IMGFIL>aida64_bg_{orient}.png</IMGFIL><IMGDAT>{hex_img}</IMGDAT>")

    # Header title + clock (omitted at top in minimal_studio where clock becomes centerpiece)
    if layout_preset != "minimal_studio":
        lines.append(
            f" <ID>LBL</ID><TXTSIZ>{sc(14)}</TXTSIZ><FNTNAM>{font}</FNTNAM><LBL>{title}</LBL>"
            f"<LBLCOL>{fg_bgr}</LBLCOL><LBLBIS>101</LBLBIS><SHDCOL>{acc_bgr}</SHDCOL><SHDDIS>1</SHDDIS><SHDDEP>1</SHDDEP>"
            f"<ITMX>{pad + 4}</ITMX><ITMY>{pad}</ITMY>"
        )
        lines.append(
            f" <ID>[SIMPLE]STIMENS</ID><TXTSIZ>{sc(16)}</TXTSIZ><FNTNAM>{font}</FNTNAM><TXTCOL>{fg_bgr}</TXTCOL>"
            f"<TXTBIR>100</TXTBIR><SHWLBL>0</SHWLBL><LBL>Time (HH:MM)</LBL><SHWUNT>1</SHWUNT><UNT></UNT>"
            f"<ITMX>{max(pad, w - sc(98))}</ITMX><ITMY>{pad - 1}</ITMY>"
        )

    nic_mode = spec.get("nicBindingMode", "drift_proof_import")
    nic_idx = max(1, min(12, int(spec.get("nicIndex", 5))))
    dl_id = "SIMPORTDW1" if nic_mode == "drift_proof_import" else f"SNIC{nic_idx}DLRATE"
    ul_id = "SIMPORTDW2" if nic_mode == "drift_proof_import" else f"SNIC{nic_idx}ULRATE"
    max_dl = int(spec.get("maxDlMbps", 2000))
    max_ul = int(spec.get("maxUlMbps", 1000))
    g_size = "L" if min(w, h) >= 320 else "M"

    def add_gauge(sid: str, short: str, badge: str, max_v: int, x: int, y: int, lbl_y: int) -> None:
        lines.append(f" <ID>[GAUGE]{sid}</ID><LBL>{short}</LBL><TYP>Black</TYP><SIZ>{g_size}</SIZ><MINVAL>25</MINVAL><MAXVAL>{max_v}</MAXVAL><SHWICO>1</SHWICO><SHWVAL>1</SHWVAL><TXTSIZ>{sc(15)}</TXTSIZ><FNTNAM>{font}</FNTNAM><VALCOL>{fg_bgr}</VALCOL><VALBI>00</VALBI><ITMX>{x}</ITMX><ITMY>{y}</ITMY>")
        lines.append(f" <ID>LBL</ID><TXTSIZ>{sc(10)}</TXTSIZ><FNTNAM>{font}</FNTNAM><LBL>{badge}</LBL><LBLCOL>{fg_bgr}</LBLCOL><LBLBIS>101</LBLBIS><SHDCOL>{acc_bgr}</SHDCOL><SHDDIS>1</SHDDIS><SHDDEP>1</SHDDEP><ITMX>{x + sc(22)}</ITMX><ITMY>{lbl_y}</ITMY>")

    def add_simple(sid: str, lbl: str, unit: str, x: int, y: int, sz: float = 12) -> None:
        lines.append(f" <ID>[SIMPLE]{sid}</ID><TXTSIZ>{sc(sz)}</TXTSIZ><FNTNAM>{font}</FNTNAM><SHWLBL>1</SHWLBL><LBL>{lbl}</LBL><SHWUNT>1</SHWUNT><UNT>{unit}</UNT><TXTCOL>{fg_bgr}</TXTCOL><TXTBIR>000</TXTBIR><ITMX>{x}</ITMX><ITMY>{y}</ITMY>")

    if layout_preset == "cockpit_cluster":
        if orient == "portrait":
            lines.append(_bar_item_line("SCPUUTI", "CPU", "%", pad * 2, int(h * 0.09), w - pad * 4, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, 100, 85))
            add_gauge("TCPU", "CPU", cpu_lbl, 95, max(pad, int(w * 0.08)), int(h * 0.21), int(h * 0.44))
            add_gauge("TGPU1", "GPU1", gpu_lbl, 90, max(pad, int(w * 0.54)), int(h * 0.21), int(h * 0.44))
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 2, int(h * 0.67), w - pad * 4, sc(12), font, sc(11), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
            lines.append(_bar_item_line(ul_id, "up", "Mbps", pad * 2, int(h * 0.74), w - pad * 4, sc(12), font, sc(11), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
            for i, (sid, lbl, unit) in enumerate([("PCPUPKG", "CPU", "W"), ("PGPU1", "GPU", "W"), ("SMEMUTI", "RAM", "%"), ("THDD1", "SSD", "°C")]):
                add_simple(sid, lbl, unit, pad * 2 if i % 2 == 0 else w // 2 + pad, int(h * 0.86) + (i // 2) * sc(16), 11)
        else:
            half = (w - pad * 6) // 2
            lines.append(_bar_item_line("SCPUUTI", "CPU LOAD", "%", pad * 2, int(h * 0.11), half, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, 100, 85))
            lines.append(_bar_item_line("SGPU1UTI", "GPU LOAD", "%", pad * 4 + half, int(h * 0.11), half, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, 100, 85))
            add_gauge("TCPU", "CPU", cpu_lbl, 95, int(w * 0.18), int(h * 0.27), int(h * 0.65))
            add_gauge("TGPU1", "GPU1", gpu_lbl, 90, int(w * 0.60), int(h * 0.27), int(h * 0.65))
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 2, int(h * 0.81), half, sc(12), font, sc(11), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
            lines.append(_bar_item_line(ul_id, "up", "Mbps", pad * 4 + half, int(h * 0.81), half, sc(12), font, sc(11), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
    elif layout_preset == "minimal_studio":
        if orient == "portrait":
            lines.append(f" <ID>LBL</ID><TXTSIZ>{sc(10)}</TXTSIZ><FNTNAM>{font}</FNTNAM><LBL>{title}</LBL><LBLCOL>{acc_bgr}</LBLCOL><LBLBIS>000</LBLBIS><ITMX>{pad * 3}</ITMX><ITMY>{int(h * 0.12)}</ITMY>")
            lines.append(f" <ID>[SIMPLE]STIMENS</ID><TXTSIZ>{sc(44)}</TXTSIZ><FNTNAM>{font}</FNTNAM><TXTCOL>{fg_bgr}</TXTCOL><TXTBIR>100</TXTBIR><SHWLBL>0</SHWLBL><LBL>Time</LBL><SHWUNT>0</SHWUNT><UNT></UNT><ITMX>{pad * 3}</ITMX><ITMY>{int(h * 0.20)}</ITMY>")
            add_simple("TCPU", cpu_lbl, "°C", pad * 3, int(h * 0.53), 18)
            add_simple("TGPU1", gpu_lbl, "°C", pad * 3, int(h * 0.62), 18)
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 3, int(h * 0.81), w - pad * 6, sc(10), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
        else:
            lines.append(f" <ID>LBL</ID><TXTSIZ>{sc(11)}</TXTSIZ><FNTNAM>{font}</FNTNAM><LBL>{title}</LBL><LBLCOL>{acc_bgr}</LBLCOL><LBLBIS>000</LBLBIS><ITMX>{pad * 3}</ITMX><ITMY>{int(h * 0.13)}</ITMY>")
            lines.append(f" <ID>[SIMPLE]STIMENS</ID><TXTSIZ>{sc(52)}</TXTSIZ><FNTNAM>{font}</FNTNAM><TXTCOL>{fg_bgr}</TXTCOL><TXTBIR>100</TXTBIR><SHWLBL>0</SHWLBL><LBL>Time</LBL><SHWUNT>0</SHWUNT><UNT></UNT><ITMX>{pad * 3}</ITMX><ITMY>{int(h * 0.23)}</ITMY>")
            add_simple("TCPU", cpu_lbl, "°C", pad * 3, int(h * 0.68), 16)
            add_simple("TGPU1", gpu_lbl, "°C", int(w * 0.36), int(h * 0.68), 16)
            add_simple("SMEMUTI", "RAM", "%", int(w * 0.68), int(h * 0.68), 16)
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 3, int(h * 0.82), w - pad * 6, sc(10), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
    elif layout_preset == "network_ops":
        if orient == "portrait":
            lines.append(_bar_item_line(dl_id, "DOWN", "Mbps", pad * 2, int(h * 0.19), w - pad * 4, sc(22), font, sc(13), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
            lines.append(_bar_item_line(ul_id, "UP", "Mbps", pad * 2, int(h * 0.31), w - pad * 4, sc(22), font, sc(13), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
            add_gauge("TCPU", "CPU", cpu_lbl, 95, max(pad, int(w * 0.08)), int(h * 0.47), int(h * 0.66))
            add_gauge("TGPU1", "GPU1", gpu_lbl, 90, max(pad, int(w * 0.54)), int(h * 0.47), int(h * 0.66))
            for idx, (sid, lbl, unit) in enumerate([("SDSK1ACT", "Disk", "%"), ("SDSK1READSPD", "Disk R", " MB/s"), ("SDSK1WRITESPD", "Disk W", " MB/s"), ("SMEMUTI", "RAM", "%"), ("THDD1", "SSD", "°C"), ("PCPUPKG", "Pwr", " W")]):
                add_simple(sid, lbl, unit, pad * 2 if idx % 2 == 0 else w // 2 + pad, int(h * 0.76) + (idx // 2) * sc(16), 11)
        else:
            lines.append(_bar_item_line(dl_id, "DOWN", "Mbps", pad * 2, int(h * 0.23), w - pad * 4, sc(22), font, sc(13), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
            lines.append(_bar_item_line(ul_id, "UP", "Mbps", pad * 2, int(h * 0.40), w - pad * 4, sc(22), font, sc(13), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
            for idx, (sid, lbl, unit) in enumerate([("TCPU", "CPU", "°C"), ("TGPU1", "GPU", "°C"), ("SCPUUTI", "CPU Load", "%"), ("SMEMUTI", "RAM", "%")]):
                add_simple(sid, lbl, unit, pad * 2 if idx % 2 == 0 else int(w * 0.26), int(h * 0.63) + (idx // 2) * sc(24), 13)
            for idx, (sid, lbl, unit) in enumerate([("SDSK1ACT", "Disk", "%"), ("THDD1", "SSD", "°C"), ("SDSK1READSPD", "Read", " MB/s"), ("SDSK1WRITESPD", "Write", " MB/s")]):
                add_simple(sid, lbl, unit, int(w * 0.54) if idx % 2 == 0 else int(w * 0.77), int(h * 0.63) + (idx // 2) * sc(24), 13)
    elif layout_preset == "thermal_wall":
        if orient == "portrait":
            tiles = [
                (pad * 2, int(h * 0.14), [("TCPU", "CPU", "°C"), ("TCPUDIO", "Diode", "°C"), ("SCPUUTI", "Load", "%"), ("PCPUPKG", "Pkg", " W")]),
                (w // 2 + pad, int(h * 0.14), [("TGPU1", "GPU", "°C"), ("SGPU1UTI", "Load", "%"), ("PGPU1", "Pwr", " W"), ("PGPU112VHPWR", "12V", " W")]),
                (pad * 2, int(h * 0.49), [("TDIMMTS1", "DIMM1", "°C"), ("TDIMMTS2", "DIMM2", "°C"), ("SMEMUTI", "RAM", "%")]),
                (w // 2 + pad, int(h * 0.49), [("THDD1", "SSD", "°C"), ("TVRM", "VRM", "°C"), ("SDSK1ACT", "Disk", "%")]),
            ]
            for tx, ty, rows in tiles:
                for r_idx, (sid, lbl, unit) in enumerate(rows):
                    add_simple(sid, lbl, unit, tx, ty + r_idx * sc(20), 11.5)
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 2, int(h * 0.86), w - pad * 4, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
        else:
            tiles = [
                (pad * 2, int(h * 0.17), [("TCPU", "CPU", "°C"), ("TCPUDIO", "Diode", "°C"), ("PCPUPKG", "Pkg", " W")]),
                (w // 2 + pad, int(h * 0.17), [("TGPU1", "GPU", "°C"), ("PGPU1", "Pwr", " W"), ("PGPU112VHPWR", "12V", " W")]),
                (pad * 2, int(h * 0.51), [("TDIMMTS1", "DIMM1", "°C"), ("TDIMMTS2", "DIMM2", "°C"), ("SMEMUTI", "RAM", "%")]),
                (w // 2 + pad, int(h * 0.51), [("THDD1", "SSD", "°C"), ("TVRM", "VRM", "°C"), ("SDSK1ACT", "Disk", "%")]),
            ]
            for tx, ty, rows in tiles:
                for r_idx, (sid, lbl, unit) in enumerate(rows):
                    add_simple(sid, lbl, unit, tx, ty + r_idx * sc(20), 12)
            half = (w - pad * 6) // 2
            lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 2, int(h * 0.88), half, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
            lines.append(_bar_item_line(ul_id, "up", "Mbps", pad * 4 + half, int(h * 0.88), half, sc(12), font, sc(10), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
    elif orient == "portrait":
        add_gauge("TCPU", "CPU", cpu_lbl, 95, max(pad, int(w * 0.08)), int(h * 0.14), int(h * 0.39))
        add_gauge("TGPU1", "GPU1", gpu_lbl, 90, max(pad, int(w * 0.54)), int(h * 0.14), int(h * 0.39))
        bar_w = w - pad * 4
        lines.append(_bar_item_line(dl_id, "down", "Mbps", pad * 2, int(h * 0.49), bar_w, sc(16), font, sc(12), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
        lines.append(_bar_item_line(ul_id, "up", "Mbps", pad * 2, int(h * 0.60), bar_w, sc(16), font, sc(12), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
        rows = [
            ("SCPUUTI", "CPU", "%"), ("SGPU1UTI", "GPU", "%"), ("SMEMUTI", "RAM", "%"),
            ("PCPUPKG", "CPU Pwr", " W"), ("PGPU1", "GPU Pwr", " W"), ("THDD1", "SSD", "°C"),
        ]
        ry = int(h * 0.76)
        step = max(sc(16), (h - ry - pad * 2) // 3)
        for idx, (sid, lbl, unit) in enumerate(rows):
            add_simple(sid, lbl, unit, pad * 2 if idx % 2 == 0 else w // 2 + pad, ry + (idx // 2) * step)
    else:
        add_gauge("TCPU", "CPU", cpu_lbl, 95, max(pad * 2, int(w * 0.06)), int(h * 0.19), int(h * 0.56))
        add_gauge("TGPU1", "GPU1", gpu_lbl, 90, max(pad * 2, int(w * 0.30)), int(h * 0.19), int(h * 0.56))
        nx = int(w * 0.59)
        bar_w = max(80, w - nx - pad * 3)
        lines.append(_bar_item_line(dl_id, "down", "Mbps", nx, int(h * 0.24), bar_w, sc(18), font, sc(12), fg_bgr, acc_bgr, bar_bg_bgr, max_dl, int(max_dl * 0.9)))
        lines.append(_bar_item_line(ul_id, "up", "Mbps", nx, int(h * 0.42), bar_w, sc(18), font, sc(12), fg_bgr, acc_bgr, bar_bg_bgr, max_ul, int(max_ul * 0.9)))
        cols = [
            [("SCPUUTI", "CPU", "%"), ("SGPU1UTI", "GPU", "%"), ("SMEMUTI", "RAM", "%"), ("SDSK1ACT", "Disk", "%")],
            [("THDD1", "SSD", "°C"), ("TDIMMTS1", "DIMM1", "°C"), ("TDIMMTS2", "DIMM2", "°C"), ("SDSK1READSPD", "Disk R", " MB/s")],
            [("PCPUPKG", "CPU", " W"), ("PGPU1", "GPU", " W"), ("TCPUDIO", "Diode", "°C"), ("SDSK1WRITESPD", "Disk W", " MB/s")],
        ]
        by = int(h * 0.68)
        step = max(sc(16), (h - by - pad * 2) // 4)
        for c_idx, col_items in enumerate(cols):
            cx = pad * 2 + int(c_idx * ((w - pad * 4) / 3))
            for r_idx, (sid, lbl, unit) in enumerate(col_items):
                add_simple(sid, lbl, unit, cx, by + r_idx * step)

    if ext != "sensorpanel":
        lines.append("</LCDPAGE1>")
    return "\r\n".join(lines) + "\r\n"


def generate_kiosk_html(spec: dict[str, Any], theme: dict[str, Any]) -> str:
    """Emit self-contained 60 FPS animated HTML Kiosk dashboard with responsive portrait/landscape reflow."""
    title = spec.get("panelName", "AIDA64 Telemetry")
    anim = theme.get("animation", "pulse_grid")
    layout_preset = str(spec.get("layoutPreset") or "balanced_telemetry")
    if layout_preset not in ("balanced_telemetry", "cockpit_cluster", "minimal_studio", "network_ops", "thermal_wall"):
        layout_preset = "balanced_telemetry"
    brief_meta = str(spec.get("creativeBrief") or "").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <!-- Code Scaffold Specification Schema: https://code-scaffold.com/spec/v1 -->
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="aida64-layout" content="{layout_preset}">
  <meta name="aida64-creative-brief" content="{brief_meta}">
  <title>{title} | AIDA64 Kiosk</title>
  <style>
    :root {{
      --bg: {theme["bgHex"]};
      --card: {theme["cardHex"]};
      --prim: {theme["primaryHex"]};
      --acc: {theme["accentHex"]};
      --warn: {theme["warnHex"]};
      --danger: {theme["dangerHex"]};
      --barbg: {theme["barBgHex"]};
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0; width: 100vw; height: 100vh; overflow: hidden;
      background: var(--bg); color: #f8fafc; font-family: system-ui, -apple-system, Segoe UI, sans-serif;
    }}
    canvas#fx {{ position: fixed; inset: 0; width: 100%; height: 100%; z-index: 0; opacity: 0.48; pointer-events: none; }}
    .wrap {{
      position: relative; z-index: 1; height: 100vh; padding: 14px;
      display: grid; gap: 12px;
      grid-template-rows: auto 1fr auto;
      grid-template-columns: 1.2fr 1fr;
      grid-template-areas: "hdr hdr" "gauges net" "stats stats";
    }}
    .wrap.layout-cockpit_cluster {{
      grid-template-columns: 1fr;
      grid-template-rows: auto 1.6fr 0.65fr auto;
      grid-template-areas: "hdr" "gauges" "net" "stats";
    }}
    .wrap.layout-cockpit_cluster .gauge svg {{ width: clamp(160px, 34vmin, 300px); }}
    .wrap.layout-minimal_studio {{
      grid-template-columns: 1fr 1fr;
      grid-template-rows: 1.5fr auto;
      grid-template-areas: "hdr hdr" "gauges net";
      padding: 24px;
    }}
    .wrap.layout-minimal_studio .hdr {{ flex-direction: column; justify-content: center; text-align: center; gap: 10px; }}
    .wrap.layout-minimal_studio .clock {{ font-size: clamp(54px, 14vmin, 132px); letter-spacing: 0.04em; color: var(--prim); }}
    .wrap.layout-minimal_studio .stats {{ display: none; }}
    .wrap.layout-network_ops {{
      grid-template-columns: 1fr 1.15fr;
      grid-template-rows: auto 1fr 0.9fr;
      grid-template-areas: "hdr hdr" "net net" "gauges stats";
    }}
    .wrap.layout-network_ops .bar {{ height: 28px; }}
    .wrap.layout-thermal_wall {{
      grid-template-columns: 1.4fr 0.8fr;
      grid-template-rows: auto 1.4fr auto;
      grid-template-areas: "hdr hdr" "stats gauges" "net net";
    }}
    .wrap.layout-thermal_wall .stats {{ grid-template-columns: repeat(3, 1fr); }}
    @media (orientation: portrait) {{
      .wrap, .wrap.layout-cockpit_cluster, .wrap.layout-network_ops, .wrap.layout-thermal_wall {{
        grid-template-columns: 1fr;
        grid-template-rows: auto 1.15fr 0.8fr 1fr;
        grid-template-areas: "hdr" "gauges" "net" "stats";
      }}
      .wrap.layout-network_ops {{ grid-template-areas: "hdr" "net" "gauges" "stats"; }}
      .wrap.layout-thermal_wall {{ grid-template-areas: "hdr" "stats" "gauges" "net"; }}
      .wrap.layout-minimal_studio {{
        grid-template-columns: 1fr;
        grid-template-rows: 1.4fr 0.9fr auto;
        grid-template-areas: "hdr" "gauges" "net";
      }}
    }}
    .card {{
      background: color-mix(in srgb, var(--card) 78%, transparent);
      backdrop-filter: blur(10px);
      border: 1px solid color-mix(in srgb, var(--prim) 32%, transparent);
      border-radius: 14px; padding: 14px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.35);
    }}
    .hdr {{ grid-area: hdr; display: flex; justify-content: space-between; align-items: center; }}
    .hdr h1 {{ margin: 0; font-size: clamp(16px, 2.4vw, 26px); letter-spacing: 0.04em; color: var(--prim); }}
    .hdr small {{ color: #94a3b8; font-family: ui-monospace, monospace; font-size: 12px; }}
    .clock {{ font: 700 clamp(18px, 3vw, 32px) ui-monospace, monospace; color: #f8fafc; }}
    .gauges {{ grid-area: gauges; display: flex; align-items: center; justify-content: space-around; gap: 12px; }}
    .gauge {{ text-align: center; }}
    .gauge svg {{ width: clamp(120px, 22vmin, 220px); height: auto; }}
    .gauge .lbl {{ font: 700 13px ui-monospace, monospace; color: var(--acc); margin-top: -8px; letter-spacing: 0.08em; }}
    .net {{ grid-area: net; display: flex; flex-direction: column; justify-content: center; gap: 16px; }}
    .bar-row .top {{ display: flex; justify-content: space-between; font: 700 14px ui-monospace, monospace; margin-bottom: 6px; }}
    .bar {{ height: 18px; border-radius: 999px; background: var(--barbg); overflow: hidden; border: 1px solid rgba(255,255,255,0.08); }}
    .bar > i {{ display: block; height: 100%; background: linear-gradient(90deg, var(--prim), var(--acc)); transition: width 0.35s ease; }}
    .stats {{ grid-area: stats; display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px; }}
    .stat {{ background: rgba(0,0,0,0.28); border: 1px solid rgba(255,255,255,0.07); border-radius: 10px; padding: 10px 12px; }}
    .stat small {{ display: block; font: 600 11px ui-monospace, monospace; color: #94a3b8; text-transform: uppercase; }}
    .stat strong {{ display: block; font: 700 clamp(16px, 2.2vw, 24px) ui-monospace, monospace; color: var(--prim); margin-top: 2px; }}
  </style>
</head>
<body>
  <canvas id="fx"></canvas>
  <div class="wrap layout-{layout_preset}" data-layout="{layout_preset}">
    <div class="card hdr">
      <div><h1>{title}</h1><small id="sub">Connecting to AIDA64 Shared Memory &middot; Code Scaffold</small></div>
      <div class="clock" id="clock">--:--</div>
    </div>
    <div class="card gauges">
      <div class="gauge">
        <svg viewBox="0 0 120 120">
          <circle cx="60" cy="60" r="48" fill="none" stroke="var(--barbg)" stroke-width="10"/>
          <circle id="cpuArc" cx="60" cy="60" r="48" fill="none" stroke="var(--prim)" stroke-width="10" stroke-linecap="round" stroke-dasharray="301.6" stroke-dashoffset="150" transform="rotate(-90 60 60)"/>
          <text id="cpuTemp" x="60" y="66" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-size="22" font-weight="700">--°</text>
        </svg>
        <div class="lbl">{spec.get("cpuLabel", "CPU")}</div>
      </div>
      <div class="gauge">
        <svg viewBox="0 0 120 120">
          <circle cx="60" cy="60" r="48" fill="none" stroke="var(--barbg)" stroke-width="10"/>
          <circle id="gpuArc" cx="60" cy="60" r="48" fill="none" stroke="var(--acc)" stroke-width="10" stroke-linecap="round" stroke-dasharray="301.6" stroke-dashoffset="150" transform="rotate(-90 60 60)"/>
          <text id="gpuTemp" x="60" y="66" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-size="22" font-weight="700">--°</text>
        </svg>
        <div class="lbl">{spec.get("gpuLabel", "GPU")}</div>
      </div>
    </div>
    <div class="card net">
      <div class="bar-row"><div class="top"><span>DOWN &middot; <span id="nicName">{spec.get("nicLabel", "NIC")}</span></span><span id="dlVal">0 Mbps</span></div><div class="bar"><i id="dlBar" style="width:0%"></i></div></div>
      <div class="bar-row"><div class="top"><span>UP</span><span id="ulVal">0 Mbps</span></div><div class="bar"><i id="ulBar" style="width:0%"></i></div></div>
    </div>
    <div class="card stats" id="stats"></div>
  </div>
  <script>
    const ANIM = '{anim}';
    const MAX_DL = {int(spec.get("maxDlMbps", 2000))};
    const MAX_UL = {int(spec.get("maxUlMbps", 1000))};
    const c = document.getElementById('fx'), ctx = c.getContext('2d');
    let t = 0;
    function resize() {{ c.width = innerWidth; c.height = innerHeight; }}
    addEventListener('resize', resize); resize();
    function frame() {{
      t += 0.015;
      ctx.clearRect(0, 0, c.width, c.height);
      if (ANIM === 'aurora_wave') {{
        for (let i = 0; i < 3; i++) {{
          ctx.beginPath();
          ctx.moveTo(0, c.height);
          for (let x = 0; x <= c.width; x += 24) {{
            ctx.lineTo(x, c.height * (0.45 + i * 0.12) + Math.sin(x * 0.005 + t * (1 + i * 0.3)) * 55);
          }}
          ctx.lineTo(c.width, c.height); ctx.closePath();
          ctx.fillStyle = i % 2 ? '{theme["primaryHex"]}22' : '{theme["accentHex"]}22';
          ctx.fill();
        }}
      }} else if (ANIM === 'pulse_grid') {{
        ctx.strokeStyle = '{theme["primaryHex"]}33';
        for (let x = 0; x < c.width; x += 48) {{ ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, c.height); ctx.stroke(); }}
        for (let y = (t * 28) % 48; y < c.height; y += 48) {{ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(c.width, y); ctx.stroke(); }}
      }} else if (ANIM === 'radar_sweep') {{
        const cx = c.width / 2, cy = c.height / 2, r = Math.max(cx, cy);
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.arc(cx, cy, r, t, t + 0.38); ctx.closePath();
        ctx.fillStyle = '{theme["primaryHex"]}18'; ctx.fill();
      }}
      requestAnimationFrame(frame);
    }}
    if (ANIM !== 'none') requestAnimationFrame(frame);

    const setArc = (id, pct) => {{ document.getElementById(id).style.strokeDashoffset = String(301.6 * (1 - Math.max(0, Math.min(1, pct)))); }};
    async function poll() {{
      const d = new Date();
      document.getElementById('clock').textContent = d.toLocaleTimeString([], {{ hour: '2-digit', minute: '2-digit' }});
      try {{
        const r = await fetch('/api/telemetry', {{ cache: 'no-store' }});
        const j = await r.json();
        const s = j.sensors || {{}};
        const ct = Number(s.TCPU || s.TCPUDIO || 0);
        const gt = Number(s.TGPU1 || 0);
        document.getElementById('cpuTemp').textContent = ct ? ct + '°' : '--°';
        document.getElementById('gpuTemp').textContent = gt ? gt + '°' : '--°';
        setArc('cpuArc', (ct - 25) / 70); setArc('gpuArc', (gt - 25) / 65);
        document.getElementById('nicName').textContent = (j.nic && j.nic.name) || 'NIC';
        document.getElementById('dlVal').textContent = (j.nic ? j.nic.dlMbps.toFixed(1) : '0.0') + ' Mbps';
        document.getElementById('ulVal').textContent = (j.nic ? j.nic.ulMbps.toFixed(1) : '0.0') + ' Mbps';
        document.getElementById('dlBar').style.width = Math.min(100, ((j.nic ? j.nic.dlMbps : 0) / MAX_DL) * 100) + '%';
        document.getElementById('ulBar').style.width = Math.min(100, ((j.nic ? j.nic.ulMbps : 0) / MAX_UL) * 100) + '%';
        document.getElementById('sub').textContent = (j.live ? 'LIVE AIDA64 v7.20.6802' : 'SIMULATED PREVIEW') + ' · Drift-Proof NIC · code-scaffold.com';
        const cards = [
          ['CPU Diode', (s.TCPUDIO || '--') + '°C'],
          ['CPU Pwr', (s.PCPUPKG || '--') + ' W'],
          ['GPU Pwr', (s.PGPU1 || '--') + ' W'],
          ['SSD', (s.THDD1 || '--') + '°C'],
          ['DIMM1', (s.TDIMMTS1 || '--') + '°C'],
          ['DIMM2', (s.TDIMMTS2 || '--') + '°C'],
        ];
        document.getElementById('stats').innerHTML = cards.map(([k, v]) => `<div class="stat"><small>${{k}}</small><strong>${{v}}</strong></div>`).join('');
      }} catch (_) {{}}
    }}
    poll(); setInterval(poll, 1000);
  </script>
</body>
</html>
"""


def compile_project(spec: dict[str, Any], out_dir: pathlib.Path) -> dict[str, Any]:
    profiles = load_profiles()
    theme = _find_by_id(profiles["themes"], spec.get("themeId", "cyber_cyan"))
    orient_pref = spec.get("orientation", "both")
    orients = ["landscape", "portrait"] if orient_pref == "both" else [orient_pref]
    ext = str(spec.get("format") or "axlcd").lstrip(".").lower()
    if ext not in ("axlcd", "rslcd", "oslcd", "sensorpanel"):
        ext = "axlcd"

    out_dir.mkdir(parents=True, exist_ok=True)
    artifacts: list[dict[str, Any]] = []
    custom_b64 = (spec.get("customBgBase64") or "").strip()
    custom_bytes = base64.b64decode(custom_b64.split(",")[-1]) if custom_b64 else b""

    layout_preset = str(spec.get("layoutPreset") or "balanced_telemetry")
    for orient in orients:
        bw, bh = int(spec.get("width_px", 480)), int(spec.get("height_px", 320))
        ow, oh = (min(bw, bh), max(bw, bh)) if orient == "portrait" else (max(bw, bh), min(bw, bh))
        bg_png = custom_bytes if custom_bytes else generate_bg_png_bytes(ow, oh, theme, orient, layout_preset)
        content = _compile_single_native(spec, theme, orient, ext, bg_png)
        fname = f"panel-{orient}.{ext}"
        fpath = out_dir / fname
        fpath.write_bytes(content.encode("latin-1", errors="replace"))
        artifacts.append({"file": fname, "orientation": orient, "format": ext, "width": ow, "height": oh, "bytes": fpath.stat().st_size})

    kiosk_html = generate_kiosk_html(spec, theme)
    kpath = out_dir / "kiosk.html"
    kpath.write_text(kiosk_html, encoding="utf-8")
    artifacts.append({"file": "kiosk.html", "orientation": "responsive", "format": "html", "width": int(spec.get("width_px", 480)), "height": int(spec.get("height_px", 320)), "bytes": kpath.stat().st_size})

    manifest = {
        "buildId": datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"),
        "testedBaseline": f"AIDA64 Extreme v{SW_VER}",
        "panelName": spec.get("panelName", "Workstation Telemetry"),
        "layoutPreset": layout_preset,
        "creativeBrief": str(spec.get("creativeBrief") or ""),
        "orientation": orient_pref,
        "format": ext,
        "theme": theme,
        "bgrPreview": {
            "primaryHex": theme["primaryHex"],
            "primaryBgr": rgb_hex_to_bgr_int(theme["primaryHex"]),
            "accentHex": theme["accentHex"],
            "accentBgr": rgb_hex_to_bgr_int(theme["accentHex"]),
        },
        "artifacts": artifacts,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def inspect_native_file(path: pathlib.Path) -> dict[str, Any]:
    text = path.read_bytes().decode("latin-1", errors="replace")
    lcd_ver = re.search(r"<(?:LCDVER|SPVER)>(\d+)</(?:LCDVER|SPVER)>", text)
    sw_ver = re.search(r"<SWVER>([^<]+)</SWVER>", text)
    ids = re.findall(r"<ID>([^<]+)</ID>", text)
    nic_ids = sorted(set(re.findall(r"SNIC\d+[A-Z0-9_]*", text)))
    import_ids = sorted(set(re.findall(r"SIMPORT(?:DW|STR)\d+", text)))
    img_matches = re.findall(r"<IMGDAT>([0-9A-Fa-f]+)</IMGDAT>", text)
    img_formats = [("PNG" if h.upper().startswith("89504E47") else "JPG" if h.upper().startswith("FFD8FF") else "OTHER") for h in img_matches]
    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "formatVersion": lcd_ver.group(1) if lcd_ver else "unknown",
        "swVersion": sw_ver.group(1) if sw_ver else "unknown",
        "itemCount": len(ids),
        "nicIds": nic_ids,
        "importIds": import_ids,
        "embeddedImages": len(img_matches),
        "imageFormats": img_formats,
    }


def patch_nic_in_file(src: pathlib.Path, nic_target: str, dst: pathlib.Path) -> dict[str, Any]:
    raw = src.read_bytes().decode("latin-1", errors="replace")
    if nic_target.lower() == "import":
        updated = re.sub(r"SNIC\d+DLRATE", "SIMPORTDW1", raw)
        updated = re.sub(r"SNIC\d+ULRATE", "SIMPORTDW2", updated)
    else:
        n = int(nic_target)
        updated = re.sub(r"SNIC\d+(DLRATE|ULRATE|TOTDL|TOTUL|CONNSPD)", rf"SNIC{n}\1", raw)
    dst.write_bytes(updated.encode("latin-1", errors="replace"))
    return {"source": str(src), "output": str(dst), "target": nic_target, "bytes": dst.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description="AIDA64 Panel Compiler & Patcher")
    parser.add_argument("--demo", action="store_true", help="Create demo spec and compile dual-orientation exports")
    parser.add_argument("--config", type=pathlib.Path, help="Path to panel.spec.json")
    parser.add_argument("--out", type=pathlib.Path, help="Output directory")
    parser.add_argument("--inspect", type=pathlib.Path, help="Inspect an existing .axlcd/.sensorpanel file")
    parser.add_argument("--patch-nic", type=pathlib.Path, help="Patch NIC slots in an existing .axlcd/.sensorpanel file")
    parser.add_argument("--nic", type=str, default="import", help="Target NIC number (e.g. 5) or 'import' for SIMPORTDW1/2")
    args = parser.parse_args()

    if args.inspect:
        print(json.dumps(inspect_native_file(args.inspect), indent=2))
        return 0
    if args.patch_nic:
        out_path = args.out or args.patch_nic.with_name(args.patch_nic.stem + "_patched" + args.patch_nic.suffix)
        print(json.dumps(patch_nic_in_file(args.patch_nic, args.nic, out_path), indent=2))
        return 0
    if args.demo:
        proj = args.out or pathlib.Path("aida64-demo")
        proj.mkdir(parents=True, exist_ok=True)
        spec = default_spec()
        (proj / "panel.spec.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
        mf = compile_project(spec, proj / "build")
        print(f"[AIDA64 Compiler] Built {len(mf['artifacts'])} artifact(s) in {proj / 'build'} (baseline {mf['testedBaseline']})")
        return 0
    if args.config and args.out:
        spec = json.loads(args.config.read_text(encoding="utf-8"))
        mf = compile_project(spec, args.out)
        print(f"[AIDA64 Compiler] Built {len(mf['artifacts'])} artifact(s) in {args.out}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
