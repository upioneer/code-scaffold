#!/usr/bin/env python3
"""
Code Scaffold 3D Part Studio Live Server (.skills/cad-tools)
Zero-dependency ThreadingHTTPServer bound strictly to 127.0.0.1:<free-port>.

Endpoints:
  GET  /                       -> templates/studio.html
  GET  /sandbox/               -> sandbox/index.html
  GET  /demo_models.js         -> sandbox/demo_models.js
  GET  /api/state              -> live project state, workshop profile, spatial pins, profiles, detected kernels
  POST /api/topo/solve         -> real Q4 SIMP topology optimization via topo_engine.py
  POST /api/pins               -> persist spatial pin annotations to cad/pin_feedback.json
  POST /api/workshop           -> persist lockable workshop profile to cad/workshop.json
  POST /api/intake             -> inspect uploaded CAD file bytes via cad_intake.py
  GET  /api/export/<name>      -> serve compiled artifacts from <project>/cad/output/
"""

from __future__ import annotations

import argparse
import base64
import http.server
import importlib.util
import json
import os
import pathlib
import shutil
import socketserver
import sys
import threading
import urllib.parse

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import cad_intake  # noqa: E402
import topo_engine  # noqa: E402


def detect_kernels() -> dict[str, bool]:
    return {
        "build123d": importlib.util.find_spec("build123d") is not None,
        "cadquery": importlib.util.find_spec("cadquery") is not None,
        "openscad": shutil.which("openscad") is not None,
        "freecad": any(shutil.which(b) for b in ("FreeCADCmd", "freecadcmd", "FreeCAD", "freecad")),
        "pali_ijo": shutil.which("pali_ijo") is not None,
    }


def format_pin_brief(pins: list[dict]) -> str:
    if not pins:
        return "No spatial pins placed."
    lines = ["Spatial Edit Brief (Code Scaffold 3D Part Studio):"]
    for p in pins:
        pos = p.get("position", [0, 0, 0])
        lines.append(
            f"- Pin #{p.get('id', '?')} on `{p.get('partName', 'Part')}` "
            f"@ ({pos[0]:.1f}, {pos[1]:.1f}, {pos[2]:.1f}) mm: {p.get('note', '')}"
        )
    return "\n".join(lines)


class StudioState:
    def __init__(self, project_dir: pathlib.Path, sandbox_path: pathlib.Path | None) -> None:
        self.project_dir = project_dir.resolve()
        self.cad_dir = self.project_dir / "cad"
        self.models_dir = self.cad_dir / "models"
        self.output_dir = self.cad_dir / "output"
        self.workshop_path = self.cad_dir / "workshop.json"
        self.pins_path = self.cad_dir / "pin_feedback.json"
        self.studio_html = SKILL_ROOT / "templates" / "studio.html"
        self.sandbox_html = sandbox_path.resolve() if sandbox_path else (SKILL_ROOT / "sandbox" / "index.html")
        self.demo_js = SKILL_ROOT / "sandbox" / "demo_models.js"
        self.profiles = json.loads((SKILL_ROOT / "references" / "printer-profiles.json").read_text(encoding="utf-8"))
        self.kernels = detect_kernels()
        self.lock = threading.Lock()
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _build_id(self) -> str:
        mtimes = []
        for p in sorted(self.models_dir.glob("*")):
            if p.is_file():
                mtimes.append(f"{p.name}:{int(p.stat().st_mtime_ns)}")
        for p in (self.workshop_path, self.pins_path):
            if p.exists():
                mtimes.append(f"{p.name}:{int(p.stat().st_mtime_ns)}")
        return "|".join(mtimes) or "initial"

    def get_state(self) -> dict:
        with self.lock:
            workshop = json.loads(self.workshop_path.read_text(encoding="utf-8")) if self.workshop_path.exists() else {}
            pins = json.loads(self.pins_path.read_text(encoding="utf-8")) if self.pins_path.exists() else []
            exports = sorted(p.name for p in self.output_dir.glob("*") if p.is_file())
            return {
                "live": True,
                "buildId": self._build_id(),
                "workshop": workshop,
                "pins": pins,
                "pinBrief": format_pin_brief(pins),
                "profiles": self.profiles,
                "availableKernels": self.kernels,
                "exports": exports,
            }

    def save_pins(self, pins: list[dict]) -> dict:
        with self.lock:
            self.pins_path.write_text(json.dumps(pins, indent=2) + "\n", encoding="utf-8")
            return {"ok": True, "pins": pins, "pinBrief": format_pin_brief(pins), "buildId": self._build_id()}

    def save_workshop(self, profile: dict) -> dict:
        with self.lock:
            self.workshop_path.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
            return {"ok": True, "workshop": profile, "buildId": self._build_id()}


def make_handler(state: StudioState):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send(self, code: int, body: bytes, content_type: str, download: str | None = None) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if download:
                self.send_header("Content-Disposition", f'attachment; filename="{download}"')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            if path in ("/", "/index.html", "/studio", "/studio/"):
                self._send(200, state.studio_html.read_bytes(), "text/html; charset=utf-8")
                return
            if path in ("/sandbox", "/sandbox/", "/sandbox/index.html"):
                self._send(200, state.sandbox_html.read_bytes(), "text/html; charset=utf-8")
                return
            if path in ("/demo_models.js", "/sandbox/demo_models.js"):
                self._send(200, state.demo_js.read_bytes(), "application/javascript; charset=utf-8")
                return
            if path == "/api/state":
                self._send(200, json.dumps(state.get_state()).encode("utf-8"), "application/json; charset=utf-8")
                return
            if path.startswith("/api/export/"):
                fname = pathlib.Path(path).name
                target = (state.output_dir / fname).resolve()
                if target.parent == state.output_dir.resolve() and target.exists():
                    self._send(200, target.read_bytes(), "application/octet-stream", fname)
                else:
                    self._send(404, b'{"error":"export not found"}', "application/json")
                return
            self._send(404, b"Not found", "text/plain")

        def do_POST(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                self._send(400, b'{"error":"invalid json"}', "application/json")
                return

            if path == "/api/topo/solve":
                try:
                    if payload.get("auto_solve_fs"):
                        res = topo_engine.auto_solve_for_fs(
                            load_case_id=str(payload.get("load_case", "cantilever_tip")),
                            material_id=str(payload.get("material", "al10")),
                            load_n=float(payload.get("load_n", 1800)),
                            target_fs=float(payload.get("target_fs", 1.5)),
                            infill_pct=payload.get("infill_pct"),
                            orientation=str(payload.get("orientation", "xy_flat")),
                            filter_radius=float(payload.get("filter_radius", 1.5)),
                            iterations=int(payload.get("iterations", 18)),
                        )
                    else:
                        solver = topo_engine.SIMPTopologySolver(
                            load_case_id=str(payload.get("load_case", "cantilever_tip")),
                            material_id=str(payload.get("material", "al10")),
                            volume_fraction=float(payload.get("volume_fraction", 0.45)),
                            load_n=float(payload.get("load_n", 1800)),
                            target_fs=float(payload.get("target_fs", 1.5)),
                            infill_pct=payload.get("infill_pct"),
                            orientation=str(payload.get("orientation", "xy_flat")),
                            filter_radius=float(payload.get("filter_radius", 1.5)),
                            iterations=int(payload.get("iterations", 20)),
                        )
                        res = solver.solve()
                    self._send(200, json.dumps(res).encode("utf-8"), "application/json; charset=utf-8")
                except Exception as exc:
                    self._send(500, json.dumps({"error": str(exc)}).encode("utf-8"), "application/json")
                return

            if path == "/api/pins":
                pins = payload.get("pins", []) if isinstance(payload, dict) else []
                self._send(200, json.dumps(state.save_pins(pins)).encode("utf-8"), "application/json; charset=utf-8")
                return

            if path == "/api/workshop":
                profile = payload.get("workshop", payload) if isinstance(payload, dict) else {}
                self._send(200, json.dumps(state.save_workshop(profile)).encode("utf-8"), "application/json; charset=utf-8")
                return

            if path == "/api/intake":
                try:
                    fname = str(payload.get("filename", "upload.stl"))
                    b64 = str(payload.get("data_base64", "")).split(",")[-1]
                    brief = cad_intake.inspect_bytes(fname, base64.b64decode(b64))
                    self._send(200, json.dumps(brief).encode("utf-8"), "application/json; charset=utf-8")
                except Exception as exc:
                    self._send(400, json.dumps({"error": str(exc)}).encode("utf-8"), "application/json")
                return

            self._send(404, b'{"error":"unknown endpoint"}', "application/json")

    return Handler


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold 3D Part Studio Server")
    parser.add_argument("--project", type=pathlib.Path, required=True, help="Project directory containing cad/")
    parser.add_argument("--sandbox", type=pathlib.Path, default=None, help="Optional static sandbox index.html path")
    parser.add_argument("--port", type=int, default=0, help="TCP port (0 = OS-assigned free port)")
    args = parser.parse_args()

    state = StudioState(args.project, args.sandbox)
    server = ReusableTCPServer(("127.0.0.1", args.port), make_handler(state))
    actual_port = server.server_address[1]
    print(f"READY http://127.0.0.1:{actual_port}/ PID={os.getpid()}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
