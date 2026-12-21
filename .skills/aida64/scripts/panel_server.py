#!/usr/bin/env python3
"""
AIDA64 Live Proof & Wi-Fi Kiosk Server (Code Scaffold)
Zero-dependency ThreadingHTTPServer:
  - Default binds strictly to 127.0.0.1:<free-port> for local proof review
  - Optional --lan binds 0.0.0.0:<port> so tablets, Kindle Fires, iPads & phones connect over Wi-Fi
  - Streams real AIDA64 Shared Memory (OpenFileMappingW) + drift-proof physical NIC Mbps
  - Auto-recompiles when panel.spec.json is modified externally by an AI agent
"""

from __future__ import annotations

import argparse
import http.server
import json
import math
import os
import pathlib
import socketserver
import sys
import threading
import time
import urllib.parse

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import aida64_compiler  # noqa: E402
import probe_workstation  # noqa: E402


class PanelState:
    def __init__(self, project_dir: pathlib.Path, sandbox_path: pathlib.Path | None, lan_mode: bool, port: int) -> None:
        self.project_dir = project_dir.resolve()
        self.build_dir = self.project_dir / "build"
        self.spec_path = self.project_dir / "panel.spec.json"
        self.studio_html = SKILL_ROOT / "templates" / "studio.html"
        self.sandbox_html = sandbox_path.resolve() if sandbox_path else (SKILL_ROOT / "sandbox" / "index.html")
        self.profiles = aida64_compiler.load_profiles()
        self.lan_mode = lan_mode
        self.port = port
        self.lock = threading.Lock()
        self.last_mtime = 0.0
        self.probe_cache = probe_workstation.full_probe(port or 8765)
        self.prev_nic_sample = None

        if not self.spec_path.exists():
            self.project_dir.mkdir(parents=True, exist_ok=True)
            spec = aida64_compiler.default_spec()
            daily = self.probe_cache["network"].get("dailyNic")
            if daily:
                spec["nicLabel"] = daily["name"]
            self.spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
        if not (self.build_dir / "manifest.json").exists():
            self._rebuild_locked()
        self.last_mtime = self.spec_path.stat().st_mtime

    def _rebuild_locked(self) -> dict:
        spec = json.loads(self.spec_path.read_text(encoding="utf-8"))
        manifest = aida64_compiler.compile_project(spec, self.build_dir)
        self.last_mtime = self.spec_path.stat().st_mtime
        return manifest

    def get_state(self) -> dict:
        with self.lock:
            cur_mtime = self.spec_path.stat().st_mtime
            if cur_mtime > self.last_mtime or not (self.build_dir / "manifest.json").exists():
                manifest = self._rebuild_locked()
            else:
                manifest = json.loads((self.build_dir / "manifest.json").read_text(encoding="utf-8"))
            spec = json.loads(self.spec_path.read_text(encoding="utf-8"))
            lan_ips = self.probe_cache["network"].get("lanIps") or []
            lan_urls = [f"http://{ip}:{self.port}/kiosk" for ip in lan_ips]
            return {
                "live": True,
                "lanMode": self.lan_mode,
                "port": self.port,
                "lanUrls": lan_urls,
                "buildId": manifest["buildId"],
                "spec": spec,
                "probe": self.probe_cache,
                "profiles": self.profiles,
                "manifest": manifest,
            }

    def update_config(self, payload: dict) -> dict:
        with self.lock:
            spec = json.loads(self.spec_path.read_text(encoding="utf-8"))
            spec.update(payload)
            self.spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
            manifest = self._rebuild_locked()
            lan_ips = self.probe_cache["network"].get("lanIps") or []
            return {
                "live": True,
                "lanMode": self.lan_mode,
                "port": self.port,
                "lanUrls": [f"http://{ip}:{self.port}/kiosk" for ip in lan_ips],
                "buildId": manifest["buildId"],
                "spec": spec,
                "probe": self.probe_cache,
                "profiles": self.profiles,
                "manifest": manifest,
            }

    def refresh_probe(self) -> dict:
        with self.lock:
            self.probe_cache = probe_workstation.full_probe(self.port or 8765)
            return self.probe_cache

    def get_telemetry(self) -> dict:
        shm = probe_workstation.read_aida64_shared_memory()
        sensors: dict[str, str] = {}
        for item in shm.get("sensors") or []:
            sensors[item["id"]] = item["value"]

        # Fallback simulated smooth values when AIDA64 Shared Memory is unavailable
        live = bool(shm.get("available"))
        t = time.time()
        if not live:
            sensors = {
                "TCPU": str(round(48 + 14 * abs(math.sin(t * 0.25)))),
                "TCPUDIO": str(round(54 + 16 * abs(math.sin(t * 0.25)))),
                "TGPU1": str(round(52 + 12 * abs(math.cos(t * 0.22)))),
                "PCPUPKG": str(round(38 + 42 * abs(math.sin(t * 0.3)))),
                "PGPU1": str(round(45 + 110 * abs(math.cos(t * 0.27)))),
                "THDD1": "42",
                "TDIMMTS1": "41",
                "TDIMMTS2": "39",
                "SCPUUTI": str(round(18 + 32 * abs(math.sin(t * 0.33)))),
                "SGPU1UTI": str(round(22 + 40 * abs(math.cos(t * 0.29)))),
                "SMEMUTI": "46",
            }

        daily = self.probe_cache["network"].get("dailyNic")
        dl_mbps = 0.0
        ul_mbps = 0.0
        now = time.monotonic()
        if daily and self.prev_nic_sample:
            prev_rx, prev_tx, prev_t = self.prev_nic_sample
            # Refresh stats lightly
            net_now = probe_workstation.probe_nics().get("dailyNic") or daily
            dt = max(0.25, now - prev_t)
            dl_mbps = max(0.0, ((net_now["rxBytes"] - prev_rx) * 8.0) / (dt * 1_000_000.0))
            ul_mbps = max(0.0, ((net_now["txBytes"] - prev_tx) * 8.0) / (dt * 1_000_000.0))
            self.prev_nic_sample = (net_now["rxBytes"], net_now["txBytes"], now)
            daily = net_now
        elif daily:
            self.prev_nic_sample = (daily["rxBytes"], daily["txBytes"], now)

        return {
            "live": live,
            "timestamp": time.time(),
            "sensors": sensors,
            "nic": {
                "name": daily["name"] if daily else "NIC",
                "description": daily["description"] if daily else "",
                "mac": daily["mac"] if daily else "",
                "ipv4": daily["ipv4"] if daily else "",
                "dlMbps": round(dl_mbps, 2),
                "ulMbps": round(ul_mbps, 2),
            },
        }


def make_handler(state: PanelState):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send(self, code: int, body: bytes, content_type: str, download_name: str | None = None) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if download_name:
                self.send_header("Content-Disposition", f'attachment; filename="{download_name}"')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path

            if path in ("/", "/index.html", "/studio", "/studio/"):
                self._send(200, state.studio_html.read_bytes(), "text/html; charset=utf-8")
                return
            if path in ("/sandbox", "/sandbox/", "/sandbox/index.html"):
                self._send(200, state.sandbox_html.read_bytes(), "text/html; charset=utf-8")
                return
            if path in ("/kiosk", "/kiosk/"):
                kf = state.build_dir / "kiosk.html"
                if kf.exists():
                    self._send(200, kf.read_bytes(), "text/html; charset=utf-8")
                else:
                    self._send(404, b"kiosk.html missing", "text/plain")
                return
            if path == "/api/state":
                self._send(200, json.dumps(state.get_state()).encode("utf-8"), "application/json; charset=utf-8")
                return
            if path == "/api/telemetry":
                self._send(200, json.dumps(state.get_telemetry()).encode("utf-8"), "application/json; charset=utf-8")
                return
            if path.startswith("/api/export/"):
                fname = pathlib.Path(path).name
                target = (state.build_dir / fname).resolve()
                if target.parent == state.build_dir.resolve() and target.exists():
                    ctype = "text/html; charset=utf-8" if fname.endswith(".html") else "application/octet-stream"
                    self._send(200, target.read_bytes(), ctype, fname)
                else:
                    self._send(404, b"export not found", "text/plain")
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
                self._send(200, json.dumps(state.update_config(payload)).encode("utf-8"), "application/json; charset=utf-8")
                return
            if parsed.path == "/api/refresh-probe":
                self._send(200, json.dumps(state.refresh_probe()).encode("utf-8"), "application/json; charset=utf-8")
                return
            self._send(404, b'{"error":"unknown endpoint"}', "application/json")

    return Handler


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    parser = argparse.ArgumentParser(description="AIDA64 Live Proof & Wi-Fi Kiosk Server")
    parser.add_argument("--project", type=pathlib.Path, required=True, help="Project directory containing panel.spec.json")
    parser.add_argument("--sandbox", type=pathlib.Path, default=None, help="Optional standalone sandbox index.html")
    parser.add_argument("--port", type=int, default=0, help="TCP port (0 for OS-assigned free port)")
    parser.add_argument("--lan", action="store_true", help="Bind 0.0.0.0 so Wi-Fi devices (Kindle Fire, iPad, phone) can connect")
    args = parser.parse_args()

    bind_host = "0.0.0.0" if args.lan else "127.0.0.1"
    state = PanelState(args.project, args.sandbox, args.lan, args.port)
    server = ReusableTCPServer((bind_host, args.port), make_handler(state))
    actual_port = server.server_address[1]
    state.port = actual_port
    state.probe_cache["firewall"] = probe_workstation.probe_firewall(actual_port)
    print(f"READY http://127.0.0.1:{actual_port}/ PID={os.getpid()} LAN={'ON' if args.lan else 'OFF'}", flush=True)
    if args.lan:
        for ip in state.probe_cache["network"].get("lanIps") or []:
            print(f"WIFI_KIOSK http://{ip}:{actual_port}/kiosk", flush=True)
        fw = state.probe_cache["firewall"]
        print(f"FIREWALL_STATUS {fw['verdict'].upper()} | {fw['allowCommand']}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
