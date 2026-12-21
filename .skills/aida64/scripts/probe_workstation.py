#!/usr/bin/env python3
"""
AIDA64 Workstation Discovery Probe (Code Scaffold)
Zero-dependency Python 3.10+ probe for:
  - Live AIDA64 Shared Memory (AIDA64_SensorValues via Win32 OpenFileMappingW - no admin required!)
  - Real physical daily NIC detection (filters WSL/Hyper-V/Tailscale/Bluetooth virtual adapters)
  - Windows display topology, orientation, and DPI scaling audit
  - Installed Windows system fonts (prevents silent Arial fallback)
  - Windows Firewall & Wi-Fi Kiosk expectation report
"""

from __future__ import annotations

import argparse
import ctypes
import json
import platform
import re
import subprocess
import sys
from typing import Any


def read_aida64_shared_memory() -> dict[str, Any]:
    """Read AIDA64_SensorValues via Win32 OpenFileMappingW (works even when AIDA64 runs elevated)."""
    result: dict[str, Any] = {
        "available": False,
        "source": "none",
        "bytes": 0,
        "sensors": [],
        "categories": {},
        "nicSensors": [],
        "hints": [],
    }
    if platform.system() != "Windows":
        result["hints"].append("Live AIDA64 Shared Memory reading requires Windows.")
        return result

    try:
        k32 = ctypes.windll.kernel32
        FILE_MAP_READ = 0x0004
        k32.OpenFileMappingW.argtypes = [ctypes.c_uint32, ctypes.c_bool, ctypes.c_wchar_p]
        k32.OpenFileMappingW.restype = ctypes.c_void_p
        k32.MapViewOfFile.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_size_t]
        k32.MapViewOfFile.restype = ctypes.c_void_p
        k32.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
        k32.CloseHandle.argtypes = [ctypes.c_void_p]

        handle = k32.OpenFileMappingW(FILE_MAP_READ, False, "AIDA64_SensorValues")
        if not handle:
            err = k32.GetLastError()
            result["hints"].append(
                f"AIDA64_SensorValues shared memory not found (Win32 error {err}). "
                "Start AIDA64 as Admin and enable File > Preferences > Hardware Monitoring > External Applications > Enable shared memory."
            )
            return result

        try:
            ptr = k32.MapViewOfFile(handle, FILE_MAP_READ, 0, 0, 0)
            if not ptr:
                result["hints"].append(f"MapViewOfFile failed (Win32 error {k32.GetLastError()}).")
                return result
            try:
                raw = ctypes.string_at(ptr)
            finally:
                k32.UnmapViewOfFile(ptr)
        finally:
            k32.CloseHandle(handle)

        text = raw.decode("latin-1", errors="replace")
        entries = re.findall(r"<(\w+)><id>([^<]+)</id><label>([^<]+)</label><value>([^<]*)</value></\1>", text)
        sensors = []
        cats: dict[str, int] = {}
        nic_sensors = []
        for cat, sid, lbl, val in entries:
            rec = {"category": cat, "id": sid, "label": lbl, "value": val}
            sensors.append(rec)
            cats[cat] = cats.get(cat, 0) + 1
            if "NIC" in sid.upper():
                nic_sensors.append(rec)

        result.update({
            "available": True,
            "source": "shared_memory:AIDA64_SensorValues",
            "bytes": len(raw),
            "sensors": sensors,
            "categories": cats,
            "nicSensors": nic_sensors,
        })
        if "sys" not in cats:
            result["hints"].append(
                "Shared memory is live, but no 'sys' sensors (SCPUUTI, SGPU1UTI, SMEMUTI, SNIC*) are checked. "
                "AIDA64 only exports items enabled in Preferences > Hardware Monitoring > External Applications."
            )
        if not nic_sensors:
            result["hints"].append(
                "No SNIC* sensors are exported yet. Either enable NIC metrics in AIDA64 External Applications or use the drift-proof nic_drift_guard.py bridge (SIMPORTDW1/DW2)."
            )
    except Exception as exc:
        result["hints"].append(f"Shared memory probe error: {exc}")
    return result


def _run_ps_json(script: str, timeout: int = 12) -> Any:
    if platform.system() != "Windows":
        return None
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True, text=True, timeout=timeout, check=False,
        )
        out = proc.stdout.strip()
        if not out:
            return None
        return json.loads(out)
    except Exception:
        return None


def probe_nics() -> dict[str, Any]:
    ps = r"""
$routes = @(Get-NetRoute -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | Select-Object InterfaceIndex, RouteMetric, NextHop)
$ips = @(Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | Select-Object InterfaceIndex, IPAddress, PrefixLength)
$adapters = @(Get-NetAdapter -ErrorAction SilentlyContinue | Select-Object ifIndex, Name, InterfaceDescription, Status, LinkSpeed, MacAddress, Virtual)
$stats = @(Get-NetAdapterStatistics -ErrorAction SilentlyContinue | Select-Object Name, ReceivedBytes, SentBytes)
$profs = @(Get-NetConnectionProfile -ErrorAction SilentlyContinue | Select-Object InterfaceIndex, Name, NetworkCategory, IPv4Connectivity)
@{ routes = $routes; ips = $ips; adapters = $adapters; stats = $stats; profiles = $profs } | ConvertTo-Json -Depth 4 -Compress
"""
    data = _run_ps_json(ps)
    if not data:
        return {"adapters": [], "dailyNic": None, "lanIps": []}

    route_map = {r["InterfaceIndex"]: r for r in (data.get("routes") or [])}
    ip_map = {i["InterfaceIndex"]: i["IPAddress"] for i in (data.get("ips") or [])}
    stat_map = {s["Name"]: s for s in (data.get("stats") or [])}
    prof_map = {p["InterfaceIndex"]: p for p in (data.get("profiles") or [])}

    adapters = []
    for a in (data.get("adapters") or []):
        idx = a.get("ifIndex")
        name = a.get("Name", "")
        desc = a.get("InterfaceDescription", "")
        status = a.get("Status", "Unknown")
        is_virtual = bool(a.get("Virtual")) or any(
            tok in (name + " " + desc).lower()
            for tok in ("hyper-v", "vethernet", "tailscale", "bluetooth", "virtual", "loopback", "tap-", "tun")
        )
        has_default = idx in route_map
        ipv4 = ip_map.get(idx, "")
        st = stat_map.get(name, {})
        pr = prof_map.get(idx, {})
        score = 0
        if status == "Up":
            score += 40
        if not is_virtual:
            score += 35
        if has_default:
            score += 20
        if ipv4:
            score += 10
        if pr.get("IPv4Connectivity") == "Internet":
            score += 15
        adapters.append({
            "ifIndex": idx,
            "name": name,
            "description": desc,
            "status": status,
            "linkSpeed": a.get("LinkSpeed", ""),
            "mac": a.get("MacAddress", ""),
            "virtual": is_virtual,
            "hasDefaultRoute": has_default,
            "ipv4": ipv4,
            "networkCategory": pr.get("NetworkCategory", ""),
            "rxBytes": int(st.get("ReceivedBytes") or 0),
            "txBytes": int(st.get("SentBytes") or 0),
            "score": score,
            "recommendedDaily": False,
        })

    adapters.sort(key=lambda x: (-x["score"], x["virtual"], x["status"] != "Up", -x["rxBytes"]))
    daily = None
    if adapters and adapters[0]["status"] == "Up" and not adapters[0]["virtual"]:
        adapters[0]["recommendedDaily"] = True
        daily = adapters[0]
    elif adapters:
        adapters[0]["recommendedDaily"] = True
        daily = adapters[0]

    lan_ips = [a["ipv4"] for a in adapters if a["ipv4"] and not a["virtual"] and a["status"] == "Up"]
    return {"adapters": adapters, "dailyNic": daily, "lanIps": lan_ips}


def probe_displays_and_fonts() -> dict[str, Any]:
    ps = r"""
Add-Type -AssemblyName System.Windows.Forms
$screens = @([System.Windows.Forms.Screen]::AllScreens | ForEach-Object {
  @{
    device = $_.DeviceName
    primary = $_.Primary
    width = $_.Bounds.Width
    height = $_.Bounds.Height
    orientation = $(if ($_.Bounds.Height -gt $_.Bounds.Width) { 'portrait' } else { 'landscape' })
  }
})
$dpi = (Get-ItemProperty -Path 'HKCU:\Control Panel\Desktop\WindowMetrics' -Name AppliedDPI -ErrorAction SilentlyContinue).AppliedDPI
if (-not $dpi) { $dpi = 96 }
$fontNames = @()
try {
  $fp = Get-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts' -ErrorAction SilentlyContinue
  $fontNames = @($fp.PSObject.Properties | Where-Object { $_.Name -notlike 'PS*' } | ForEach-Object {
    ($_.Name -replace '\s*\((TrueType|OpenType)\)\s*$', '' -replace '\s+(Regular|Bold|Italic|Light|Medium|SemiBold).*$', '').Trim()
  } | Sort-Object -Unique)
} catch {}
@{ screens = $screens; dpi = [int]$dpi; scalePct = [int][Math]::Round(([int]$dpi / 96.0) * 100); fonts = $fontNames } | ConvertTo-Json -Depth 4 -Compress
"""
    data = _run_ps_json(ps)
    if not data:
        return {
            "screens": [],
            "dpi": 96,
            "scalePct": 100,
            "dpiWarning": False,
            "fonts": ["Tahoma", "Consolas", "Segoe UI", "Arial"],
        }
    scale_pct = int(data.get("scalePct") or 100)
    fonts = [f for f in (data.get("fonts") or []) if f]
    preferred = ["Tahoma", "Consolas", "Segoe UI", "Segoe UI Semibold", "Bahnschrift", "Cascadia Mono", "Verdana", "Arial"]
    ordered_fonts = [f for f in preferred if f in fonts] + [f for f in fonts if f not in preferred]
    return {
        "screens": data.get("screens") or [],
        "dpi": int(data.get("dpi") or 96),
        "scalePct": scale_pct,
        "dpiWarning": scale_pct > 100,
        "fonts": ordered_fonts[:120],
    }


def probe_firewall(port: int = 8765) -> dict[str, Any]:
    ps = f"""
$profiles = @(Get-NetFirewallProfile -ErrorAction SilentlyContinue | Select-Object Name, Enabled, DefaultInboundAction)
$conn = @(Get-NetConnectionProfile -ErrorAction SilentlyContinue | Select-Object Name, InterfaceAlias, NetworkCategory, IPv4Connectivity)
$rules = @(Get-NetFirewallRule -Direction Inbound -Action Allow -Enabled True -ErrorAction SilentlyContinue | Where-Object {{ $_.DisplayName -match 'AIDA64|Kiosk' }} | Select-Object DisplayName, Profile)
$portOpen = $false
try {{
  $pFilters = Get-NetFirewallPortFilter -Protocol TCP -ErrorAction SilentlyContinue | Where-Object {{ $_.LocalPort -eq '{port}' }}
  if ($pFilters) {{ $portOpen = $true }}
}} catch {{}}
@{{ firewallProfiles = $profiles; connections = $conn; matchingRules = $rules; portRuleFound = $portOpen }} | ConvertTo-Json -Depth 4 -Compress
"""
    data = _run_ps_json(ps)
    if not data:
        return {
            "port": port,
            "verdict": "unknown",
            "firewallProfiles": [],
            "connections": [],
            "allowCommand": f'New-NetFirewallRule -DisplayName "AIDA64 Kiosk LAN" -Direction Inbound -Protocol TCP -LocalPort {port} -Profile Private -Action Allow',
            "recommendations": ["Ensure tablet/device is on the same Wi-Fi network as this PC."],
        }

    fw_profs = data.get("firewallProfiles") or []
    conns = data.get("connections") or []
    private_enabled = any(p.get("Name") == "Private" and p.get("Enabled") for p in fw_profs)
    public_conn = any(c.get("NetworkCategory") == "Public" and c.get("IPv4Connectivity") == "Internet" for c in conns)
    port_open = bool(data.get("portRuleFound"))
    verdict = "allowed" if (port_open or not private_enabled) else "likely_blocked"
    recs = [
        "Connect your tablet/phone/Kindle Fire to the same LAN subnet and Wi-Fi SSID as this workstation.",
        "Disable Guest Network and AP Client Isolation on your router if the device cannot reach the PC IP.",
        "Assign a router DHCP reservation to your workstation MAC address so the Kiosk URL never changes.",
        "On Fire OS / Android tablets, enable Stay Awake while charging (or Fully Kiosk Browser) for 24/7 operation.",
    ]
    if public_conn:
        recs.insert(0, "WARNING: Active internet adapter is set to Public network profile. Switch it to Private before allowing LAN kiosk traffic.")
    if verdict == "likely_blocked":
        recs.insert(0, f"Windows Private Firewall is enabled with no allow rule for TCP port {port}. Run the Admin PowerShell command below to permit Wi-Fi devices.")

    return {
        "port": port,
        "verdict": verdict,
        "portRuleFound": port_open,
        "privateFirewallEnabled": private_enabled,
        "publicNetworkWarning": public_conn,
        "firewallProfiles": fw_profs,
        "connections": conns,
        "allowCommand": f'New-NetFirewallRule -DisplayName "AIDA64 Kiosk LAN" -Direction Inbound -Protocol TCP -LocalPort {port} -Profile Private -Action Allow',
        "recommendations": recs,
    }


def full_probe(firewall_port: int = 8765) -> dict[str, Any]:
    return {
        "testedBaseline": "AIDA64 Extreme v7.20.6802",
        "os": platform.platform(),
        "aida64": read_aida64_shared_memory(),
        "network": probe_nics(),
        "display": probe_displays_and_fonts(),
        "firewall": probe_firewall(firewall_port),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="AIDA64 Workstation Discovery Probe")
    parser.add_argument("--json", action="store_true", help="Output full JSON")
    parser.add_argument("--summary", action="store_true", help="Output human-readable summary")
    parser.add_argument("--firewall-port", type=int, default=8765, help="TCP port to check for Wi-Fi Kiosk")
    args = parser.parse_args()

    data = full_probe(args.firewall_port)
    if args.json or not args.summary:
        print(json.dumps(data, indent=2))
        return 0

    a = data["aida64"]
    print("=== AIDA64 WORKSTATION PROBE (Baseline: AIDA64 Extreme v7.20.6802) ===")
    print(f"Shared Memory: {'LIVE' if a['available'] else 'OFF'} | Sensors: {len(a['sensors'])} | Categories: {a['categories']}")
    for h in a["hints"]:
        print(f"  [!] {h}")
    daily = data["network"].get("dailyNic")
    if daily:
        print(f"Daily Physical NIC: {daily['name']} ({daily['description']}) | IP={daily['ipv4']} | Link={daily['linkSpeed']} | MAC={daily['mac']}")
    print(f"Adapters Found: {len(data['network']['adapters'])} total")
    print(f"Displays: {len(data['display']['screens'])} | DPI Scale: {data['display']['scalePct']}% | Installed Fonts: {len(data['display']['fonts'])}")
    fw = data["firewall"]
    print(f"Firewall (TCP {fw['port']}): {fw['verdict'].upper()} | Rule: {fw['allowCommand']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
