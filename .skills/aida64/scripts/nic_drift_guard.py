#!/usr/bin/env python3
"""
AIDA64 NIC Drift Guard (Code Scaffold)
Permanently eliminates AIDA64 NIC1..NIC8 numbering drift after cold boots / reboots!

Pins your physical daily NIC by permanent MAC address (or active default-route physical adapter)
and optionally publishes live DL/UL Mbps into AIDA64's official ImportValues registry keys:
  HKCU\\Software\\FinalWire\\AIDA64\\ImportValues
    DW1  = Download Mbps (integer)
    DW2  = Upload Mbps (integer)
    Str1 = Pinned adapter name
    Str2 = "<dl> / <ul> Mbps"

Bind native .axlcd / .sensorpanel items to SIMPORTDW1 / SIMPORTDW2 so reboots never break them.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import probe_workstation  # noqa: E402


def write_import_values(dl_mbps: float, ul_mbps: float, adapter_name: str) -> None:
    import winreg  # type: ignore

    key_path = r"Software\FinalWire\AIDA64\ImportValues"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
        winreg.SetValueEx(key, "DW1", 0, winreg.REG_DWORD, max(0, int(round(dl_mbps))))
        winreg.SetValueEx(key, "DW2", 0, winreg.REG_DWORD, max(0, int(round(ul_mbps))))
        winreg.SetValueEx(key, "Str1", 0, winreg.REG_SZ, adapter_name)
        winreg.SetValueEx(key, "Str2", 0, winreg.REG_SZ, f"{dl_mbps:.1f} / {ul_mbps:.1f} Mbps")


def select_nic(mac_filter: str | None) -> dict | None:
    net = probe_workstation.probe_nics()
    if mac_filter:
        norm = mac_filter.lower().replace(":", "-")
        for a in net["adapters"]:
            if a["mac"].lower().replace(":", "-") == norm:
                return a
    return net.get("dailyNic")


def main() -> int:
    parser = argparse.ArgumentParser(description="AIDA64 NIC Drift Guard (ImportValues bridge)")
    parser.add_argument("--mac", type=str, default=None, help="Pin specific physical NIC by MAC address")
    parser.add_argument("--interval", type=float, default=1.0, help="Polling interval in seconds")
    parser.add_argument("--once", action="store_true", help="Sample once and exit")
    parser.add_argument("--write-registry", action="store_true", help="Write DW1/DW2/Str1/Str2 to HKCU ImportValues")
    parser.add_argument("--print-startup-task", action="store_true", help="Print optional Task Scheduler command")
    args = parser.parse_args()

    if args.print_startup_task:
        script = str(pathlib.Path(__file__).resolve())
        print(
            f'schtasks /Create /SC ONLOGON /TN "AIDA64_NIC_Drift_Guard" '
            f'/TR "pythonw.exe \\"{script}\\" --write-registry" /F'
        )
        return 0

    prev = select_nic(args.mac)
    if not prev:
        print("Error: no active physical NIC detected.", file=sys.stderr)
        return 1

    prev_t = time.monotonic()
    while True:
        time.sleep(max(0.25, args.interval))
        cur = select_nic(args.mac)
        now = time.monotonic()
        if not cur:
            continue
        dt = max(0.1, now - prev_t)
        dl_mbps = max(0.0, ((cur["rxBytes"] - prev["rxBytes"]) * 8.0) / (dt * 1_000_000.0))
        ul_mbps = max(0.0, ((cur["txBytes"] - prev["txBytes"]) * 8.0) / (dt * 1_000_000.0))
        prev, prev_t = cur, now
        if args.write_registry:
            write_import_values(dl_mbps, ul_mbps, cur["name"])
        print(json.dumps({"adapter": cur["name"], "mac": cur["mac"], "dlMbps": round(dl_mbps, 2), "ulMbps": round(ul_mbps, 2), "registryWritten": args.write_registry}), flush=True)
        if args.once:
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
