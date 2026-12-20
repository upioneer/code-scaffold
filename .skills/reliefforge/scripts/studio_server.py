#!/usr/bin/env python3
"""
ReliefForge Live Studio Server (Code Scaffold)
Zero-dependency ThreadingHTTPServer bound strictly to 127.0.0.1 on an OS-assigned free port.

Features:
  - Serves branded ReliefForge Studio HTML at /
  - Serves standalone CDN-ready Skill Sandbox HTML at /sandbox/ (when --sandbox is provided)
  - Serves mode stock SVG assets at /assets/modes/<file>
  - Auto-re-slices when project.fab.json is modified externally by an AI agent
  - Bidirectional config updates via POST /api/config
  - Lockable workspace tool inventory via POST /api/workshop
  - Direct SVG/DXF cut-sheet downloads at /api/export/*
"""

from __future__ import annotations

import argparse
import http.server
import json
import os
import pathlib
import re
import socketserver
import sys
import threading
import urllib.parse

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import slicer_engine  # noqa: E402


class StudioState:
    def __init__(self, project_dir: pathlib.Path, sandbox_path: pathlib.Path | None) -> None:
        self.project_dir = project_dir.resolve()
        self.build_dir = self.project_dir / "build"
        self.cfg_path = self.project_dir / "project.fab.json"
        self.ws_path = self.project_dir / "workshop.profile.json"
        self.studio_html = SKILL_ROOT / "templates" / "studio.html"
        self.sandbox_html = sandbox_path.resolve() if sandbox_path else (SKILL_ROOT / "sandbox" / "index.html")
        self.assets_dir = SKILL_ROOT / "assets" / "modes"
        self.lock = threading.Lock()
        self.last_mtime = 0.0
        self.profiles = slicer_engine.load_profiles()

        if not self.cfg_path.exists():
            self.project_dir.mkdir(parents=True, exist_ok=True)
            cfg = slicer_engine.default_demo_config()
            self.cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            self.ws_path.write_text(json.dumps(slicer_engine.default_workshop_profile(cfg), indent=2) + "\n", encoding="utf-8")
        if not (self.build_dir / "manifest.json").exists():
            self._rebuild_locked()
        self.last_mtime = self.cfg_path.stat().st_mtime

    def _rebuild_locked(self) -> dict:
        cfg = json.loads(self.cfg_path.read_text(encoding="utf-8"))
        manifest = slicer_engine.run_slice(cfg, self.build_dir)
        self.last_mtime = self.cfg_path.stat().st_mtime
        return manifest

    def get_state(self) -> dict:
        with self.lock:
            cur_mtime = self.cfg_path.stat().st_mtime
            if cur_mtime > self.last_mtime or not (self.build_dir / "manifest.json").exists():
                manifest = self._rebuild_locked()
            else:
                manifest = json.loads((self.build_dir / "manifest.json").read_text(encoding="utf-8"))
            cfg = json.loads(self.cfg_path.read_text(encoding="utf-8"))
            ws = json.loads(self.ws_path.read_text(encoding="utf-8")) if self.ws_path.exists() else slicer_engine.default_workshop_profile(cfg)
            return {
                "live": True,
                "buildId": manifest["buildId"],
                "project": cfg,
                "workshop": ws,
                "profiles": self.profiles,
                "manifest": manifest,
            }

    def update_config(self, payload: dict) -> dict:
        with self.lock:
            cfg = json.loads(self.cfg_path.read_text(encoding="utf-8"))
            for key, val in payload.items():
                if key == "pricing" and isinstance(val, dict):
                    pr = dict(cfg.get("pricing") or {})
                    pr.update(val)
                    cfg["pricing"] = pr
                else:
                    cfg[key] = val
            self.cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
            manifest = self._rebuild_locked()
            ws = json.loads(self.ws_path.read_text(encoding="utf-8")) if self.ws_path.exists() else slicer_engine.default_workshop_profile(cfg)
            return {
                "live": True,
                "buildId": manifest["buildId"],
                "project": cfg,
                "workshop": ws,
                "profiles": self.profiles,
                "manifest": manifest,
            }

    def update_workshop(self, payload: dict) -> dict:
        with self.lock:
            ws = json.loads(self.ws_path.read_text(encoding="utf-8")) if self.ws_path.exists() else {}
            ws.update(payload)
            self.ws_path.write_text(json.dumps(ws, indent=2) + "\n", encoding="utf-8")
            return {"ok": True, "workshop": ws}


def make_handler(state: StudioState):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send(self, code: int, body: bytes, content_type: str, download_name: str | None = None) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if download_name:
                self.send_header("Content-Disposition", f'inline; filename="{download_name}"')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path in ("/", "/index.html", "/studio", "/studio/"):
                if state.studio_html.exists():
                    self._send(200, state.studio_html.read_bytes(), "text/html; charset=utf-8")
                else:
                    self._send(404, b"studio.html missing", "text/plain")
                return

            if path in ("/sandbox", "/sandbox/", "/sandbox/index.html"):
                if state.sandbox_html.exists():
                    self._send(200, state.sandbox_html.read_bytes(), "text/html; charset=utf-8")
                else:
                    self._send(404, b"sandbox index.html missing", "text/plain")
                return

            if path.startswith("/assets/modes/"):
                name = pathlib.Path(path).name
                target = (state.assets_dir / name).resolve()
                if target.parent == state.assets_dir.resolve() and target.exists():
                    self._send(200, target.read_bytes(), "image/svg+xml; charset=utf-8")
                else:
                    self._send(404, b"asset not found", "text/plain")
                return

            if path == "/api/state":
                data = json.dumps(state.get_state()).encode("utf-8")
                self._send(200, data, "application/json; charset=utf-8")
                return

            if path == "/api/export/kerf-coupon.svg":
                f = state.build_dir / "sheet_00_kerf_coupon.svg"
                if f.exists():
                    self._send(200, f.read_bytes(), "image/svg+xml; charset=utf-8", "sheet_00_kerf_coupon.svg")
                else:
                    self._send(404, b"coupon not found", "text/plain")
                return

            m = re.fullmatch(r"/api/export/sheet/(\d+)\.(svg|dxf)", path)
            if m:
                idx = int(m.group(1))
                ext = m.group(2)
                fname = f"sheet_{idx:02d}.{ext}"
                f = state.build_dir / fname
                if f.exists():
                    ctype = "image/svg+xml; charset=utf-8" if ext == "svg" else "application/dxf; charset=utf-8"
                    self._send(200, f.read_bytes(), ctype, fname)
                else:
                    self._send(404, b"sheet not found", "text/plain")
                return

            self._send(404, b"Not found", "text/plain")

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                self._send(400, b'{"error":"invalid json"}', "application/json")
                return

            if parsed.path == "/api/config":
                resp = state.update_config(payload)
                self._send(200, json.dumps(resp).encode("utf-8"), "application/json; charset=utf-8")
                return

            if parsed.path == "/api/workshop":
                resp = state.update_workshop(payload)
                self._send(200, json.dumps(resp).encode("utf-8"), "application/json; charset=utf-8")
                return

            self._send(404, b'{"error":"unknown endpoint"}', "application/json")

    return Handler


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    parser = argparse.ArgumentParser(description="ReliefForge Local Live Studio Server")
    parser.add_argument("--project", type=pathlib.Path, required=True, help="Project folder containing project.fab.json")
    parser.add_argument("--sandbox", type=pathlib.Path, default=None, help="Optional standalone sandbox index.html")
    parser.add_argument("--port", type=int, default=0, help="Port on 127.0.0.1 (default 0 for OS-assigned free port)")
    args = parser.parse_args()

    state = StudioState(args.project, args.sandbox)
    server = ReusableTCPServer(("127.0.0.1", args.port), make_handler(state))
    host, port = server.server_address
    print(f"READY http://{host}:{port}/ PID={os.getpid()}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
