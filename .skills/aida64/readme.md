# AIDA64 Telemetry Studio

**Version:** 1

**Target:** `.skills/aida64`

**Category:** Animation & Graphics

**Keywords:** `aida64`, `sensorpanel`, `axlcd`, `rslcd`, `oslcd`, `ax206-lcd`, `smartcool-lcd`, `samsung-spf`, `zadig-libusb`, `shared-memory`, `nic-drift-fix`, `importvalues-bridge`, `delphi-bgr`, `hardware-telemetry`, `pc-stats-dashboard`, `wifi-kiosk`, `kindle-fire-dashboard`, `ipad-telemetry`, `portrait-landscape`, `windows-firewall-report`, `remotesensor-sse`, `usb-lcd-driver`, `live-proof-preview`, `custom-gauges`, `system-monitoring`, `connected-displays`, `hdmi-chassis-screen`, `secondary-monitor`

## Description

AIDA64 Telemetry Studio automates designing, discovering live workstation sensors, fixing reboot NIC drift, previewing at 1:1 bezel fidelity, and exporting telemetry dashboards for **connected displays** (secondary desktop monitors, mini HDMI chassis screens, ultrawide bar LCDs), **AIDA64 USB & OEM LCD devices** (`.axlcd`, `.rslcd`, `.oslcd`, `.sensorpanel`), and **Wi-Fi / LAN networked devices** (60 FPS animated HTML Kiosk on Kindle Fire, iPad, Android tablets, and phones). Developed and tested against **AIDA64 Extreme v7.20.6802**.

## Capabilities & Use Cases

* **Three Supported Display Families:**
  * **Connected Displays:** Secondary desktop monitors, mini HDMI chassis screens (`5"`, `7"`), ultrawide case bar LCDs (`8.8"`, `12.6"`), and Raspberry Pi touch screens (`.sensorpanel` or fullscreen Kiosk).
  * **AIDA64 USB & OEM LCD Devices:** AX206 / SmartCool 3.5" USB LCDs, Samsung SPF photo frames, Turing Smart Screens, G.Skill WigiDash, and OLED displays (`.axlcd`, `.rslcd`, `.oslcd`).
  * **Wi-Fi / LAN Networked Devices:** Amazon Kindle Fire tablets, Apple iPads, Samsung Galaxy Tabs, Pixel Tablet, phones, and any browser on the local network (60 FPS animated HTML Kiosk).

* **Live AIDA64 Shared Memory Discovery (No Admin Required to Read):** Reads `AIDA64_SensorValues` directly through Win32 `OpenFileMappingW` even when AIDA64 runs elevated, surfacing active temperatures, power, voltages, system sensors, and actionable hints when `sys` or `SNIC*` checkboxes are unchecked.
* **Permanent NIC Drift Elimination:** Detects the true daily physical NIC by filtering out WSL, Hyper-V, Tailscale, and Bluetooth virtual adapters. Offers three fixes: drift-proof `HKCU\Software\FinalWire\AIDA64\ImportValues` bridge (`scripts/nic_drift_guard.py` + `SIMPORTDW1/DW2`), direct Windows adapter stats in Wi-Fi Kiosk mode, and a 1-click legacy `.axlcd`/`.sensorpanel` NIC patcher.
* **Native Byte-Accurate Compiler (`scripts/aida64_compiler.py`):** Emits `.axlcd`, `.rslcd`, `.oslcd`, and `.sensorpanel` layouts verified against AIDA64 Extreme `v7.20.6802` with exact Delphi `TColor` BGR integer encoding, 4-zone threshold bars, built-in gauges, and pure-Python procedural uppercase-hex PNG backgrounds embedded in `<IMGDAT>`.
* **First-Class Orientation Reflow (`landscape`, `portrait`, `both`):** Automatically reflows card grids, gauges, and bars for horizontal or vertical screens. In `both` mode, compiles paired `panel-landscape.<ext>` and `panel-portrait.<ext>` native files plus a single responsive `@media (orientation)` animated `kiosk.html`.
* **27 Baked-In Display & Tablet Profiles (`references/display-profiles.json`):** Covers AX206 (`480x320`), Samsung SPF/SmartCool (`800x480`), Turing, HDMI mini screens (`5"`, `7"`, `8.8"`/`12.6"` bars), WigiDash, Amazon Fire 7/HD 8/HD 10/Max 11 by model year, Apple iPads, Samsung Galaxy Tabs, Pixel Tablet, Raspberry Pi 7", and custom diagonal + resolution entries.
* **Wi-Fi Kiosk LAN Server & Firewall Report (`scripts/panel_server.py --lan`):** Serves live 60 FPS animated telemetry to tablets and phones over Wi-Fi, audits Windows Firewall profiles and active network category (`Private` vs. `Public`), outputs exact single-port Private allow-rule PowerShell commands, and shares practical Wi-Fi/DHCP/Stay-Awake guidance.
* **Branded 5-Tab Live HTML Proof Studio & Standalone Sandbox:** Real-time auto-refreshing workbench (`templates/studio.html` & `sandbox/index.html`) linking to Code Scaffold with live Shared Memory vs. Stress Simulator load preview, 5 creative direction layout starting points (`Balanced Telemetry Deck`, `Sim-Rig / Motorsport Cluster`, `Minimalist Desk Monolith`, `Network & Homelab NOC`, `Overclocker Thermal Matrix`), freeform Creative Direction Brief notes, Delphi BGR preview, custom background image upload, and installed Windows font/DPI checks.
* **AX206 / SmartCool / Zadig Driver Reference (`references/driver-setup.md`):** Preserves field-tested USB LCD installation steps from [upioneer/AIDA64](https://github.com/upioneer/AIDA64) (`samsung_spf.inf`, `installer_x64.exe`, `zadig-2.8.exe` with `libusb-win32 v1.2.7.3`).

## Usage

Discover live sensors, compile dual-orientation outputs, and start the live proof studio:

```bash
python .skills/aida64/scripts/probe_workstation.py --summary --firewall-port 8765
python .skills/aida64/scripts/aida64_compiler.py --demo --out ./my-panel
python .skills/aida64/scripts/panel_server.py --project ./my-panel --port 0
```

Add `--lan` to `panel_server.py` to serve the animated Kiosk dashboard to tablets, Kindle Fires, iPads, or phones on the same Wi-Fi network.

## Changelog

* **v1** : Initial SkillForge release verified against AIDA64 Extreme v7.20.6802 with Win32 `OpenFileMappingW` Shared Memory reader, physical daily NIC detection and drift-proof `ImportValues` bridge, Delphi BGR native `.axlcd`/`.rslcd`/`.oslcd`/`.sensorpanel` compiler and patcher, procedural hex-PNG generator, `landscape`/`portrait`/`both` orientation reflow, 27 baked-in USB/HDMI/tablet display profiles, 5 curated creative direction layout presets with freeform Creative Direction Brief, Wi-Fi Kiosk `--lan` server with Windows Firewall expectation report, AX206/SmartCool/Zadig driver guide from `github.com/upioneer/AIDA64`, and branded 5-tab live HTML proof studio and standalone sandbox.
