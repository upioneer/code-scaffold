# Code Scaffold v7.57.0 Release Walkthrough

**Release Version:** `v7.57.0`

**Type:** Minor Release (+0.1.0)

**Date:** December 2026

## Overview
Code Scaffold `v7.57.0` introduces **AIDA64 Telemetry Studio v1** (`.skills/aida64`), a complete hardware telemetry dashboard skill developed and verified against **AIDA64 Extreme v7.20.6802** supporting connected displays, dedicated AIDA64 USB and OEM LCD devices, and 60 FPS animated Wi-Fi Kiosk displays, paired with live Shared Memory discovery, permanent reboot NIC drift elimination, 5 curated Creative Direction layout starting points, a branded 5 tab live HTML Proof Studio, standalone CDN sandbox, and SkillForge visual topology `v8`.

---

## Visual Demonstration

![Code Scaffold v7.57.0 TUI Demo](demo.gif)

### Interactive TUI Visuals
![Code Scaffold v7.57.0 Splash Screen](demo_splash.png)
![Code Scaffold v7.57.0 Deploy Configuration](demo_deploy.png)
![Code Scaffold v7.57.0 Deployment Report](demo_report_full.png)

---

## Key Features and Enhancements

### 1. New Skill: AIDA64 Telemetry Studio v1 (`.skills/aida64`)
* **Three Supported Display Families:**
  * **Connected Displays:** Secondary desktop monitors, mini HDMI chassis screens (`5"`, `7"`), ultrawide case bar LCDs (`8.8"`, `12.6"`), and Raspberry Pi touch screens (`.sensorpanel` or fullscreen Kiosk).
  * **AIDA64 USB & OEM LCD Devices:** AX206 / SmartCool 3.5" USB LCDs, Samsung SPF photo frames, Turing Smart Screens, G.Skill WigiDash, and OLED displays (`.axlcd`, `.rslcd`, `.oslcd`).
  * **Wi-Fi / LAN Networked Devices:** Amazon Kindle Fire tablets, Apple iPads, Samsung Galaxy Tabs, Pixel Tablet, phones, and any browser on the local network (60 FPS animated HTML Kiosk).
* **Live Shared Memory Discovery (No Elevation Required to Read):** `scripts/probe_workstation.py` reads `AIDA64_SensorValues` directly through Win32 `OpenFileMappingW` even when AIDA64 runs elevated, ranks the true daily physical NIC over virtual adapters (WSL, Hyper-V, Tailscale, Bluetooth PAN), enumerates monitors/DPI/installed Windows fonts, and audits Windows Firewall state and network profile (`Private` vs. `Public`).
* **Permanent NIC Drift Elimination:** Provides three remedies for Windows boot time adapter renumbering: a drift proof `HKCU\Software\FinalWire\AIDA64\ImportValues` bridge (`scripts/nic_drift_guard.py` binding `SIMPORTDW1` / `SIMPORTDW2` by MAC or default route), direct physical adapter stats in Wi-Fi Kiosk mode, and a legacy `.axlcd` / `.sensorpanel` NIC slot patcher preserving embedded `<IMGDAT>` images.
* **Byte Accurate Native Compiler & 60 FPS Responsive Kiosk (`scripts/aida64_compiler.py`):** Emits `.axlcd`, `.rslcd`, `.oslcd`, and `.sensorpanel` exports verified against AIDA64 Extreme `v7.20.6802` with Delphi `TColor` BGR integer encoding, 4 zone threshold bars, built in gauges, procedural uppercase hex PNG backgrounds (`<IMGDAT>`), first class `landscape` / `portrait` / `both` orientation reflow, and self contained responsive `kiosk.html` dashboards.
* **5 Creative Direction Layout Presets & Freeform Brief:** Ships `balanced_telemetry` (`Balanced Telemetry Deck`), `cockpit_cluster` (`Sim-Rig / Motorsport Cluster` with `CPU LOAD` / `GPU LOAD` `%` bars), `minimal_studio` (`Minimalist Desk Monolith`), `network_ops` (`Network & Homelab NOC`), and `thermal_wall` (`Overclocker Thermal Matrix`) with inline wireframe SVG previews, optional recommended theme pairing, and a freeform Creative Direction Brief (`creativeBrief`) with quick append chips persisted in `panel.spec.json`.
* **27 Baked In Display Profiles, Live Proof Studio & Driver Guide:** Includes `references/display-profiles.json`, `references/driver-setup.md` (preserving field tested AX206 / SmartCool / Samsung SPF / Zadig `libusb-win32 v1.2.7.3` install steps from `github.com/upioneer/AIDA64`), `scripts/panel_server.py` (localhost `127.0.0.1:0` default and optional `--lan` Wi-Fi Kiosk streaming with firewall expectation reporting), `templates/studio.html`, and zero backend `sandbox/index.html`.

### 2. Registry, Keywords & SkillForge Topology v8
* **Keyword Contract & Registry Sync:** Added `aida64` with 28 curated discovery keywords (including `connected-displays`, `hdmi-chassis-screen`, and `secondary-monitor`), synced across `.skills/README.md`, `SKILL.md`, `readme.md`, and root `manifest.json` (77 skills total).
* **Topology v8:** Generated `project_details/skillforge/diagrams/topology_v8.mmd`, `topology_v8.svg`, and updated `project_details/skillforge/topology.svg`.

---

## Decisions (Why X over Y)

### DEC-001: Read AIDA64 Shared Memory via Win32 `OpenFileMappingW`
* **Status:** Accepted
* **Context:** Standard Python `mmap` throws `[WinError 5] Access is denied` when AIDA64 runs elevated while CLI tooling runs as a standard user.
* **Chosen:** Call Win32 `OpenFileMappingW(FILE_MAP_READ, False, "AIDA64_SensorValues")` with `MapViewOfFile` via `ctypes` inside `probe_workstation.py`.
* **Rejected:** Requiring every AI agent session or preview server to elevate to Administrator merely to read telemetry sensors.
* **Consequences:** Good, because sensor discovery works seamlessly in standard user shells; bad, because this code path is Windows specific.
* **Confirmation:** Verified live against running AIDA64 Extreme `v7.20.6802` returning active sensor categories without admin rights.
* **Revisit Trigger:** Revisit if a future AIDA64 release alters Shared Memory ACLs or naming.

### DEC-002: Eliminate NIC Numbering Drift via `ImportValues` Pinning
* **Status:** Accepted
* **Context:** Windows races virtual network adapters against physical NICs during cold boots, shifting AIDA64's sequential `NIC1..NICN` indices and breaking hardcoded `SNIC#` bindings.
* **Chosen:** Pin throughput reading to permanent MAC / active default route in `nic_drift_guard.py`, publish live DL/UL Mbps into `HKCU\Software\FinalWire\AIDA64\ImportValues` (`DW1`/`DW2`), and bind native layouts to `SIMPORTDW1`/`SIMPORTDW2`.
* **Rejected:** Hardcoding `SNIC1` or `SNIC5` directly in templates and instructing users to edit panels manually after reboots.
* **Consequences:** Good, because native panels remain immune to adapter ordering shifts and Kiosk mode avoids `NIC#` entirely; bad, because native drift protection requires running the lightweight companion guard script.
* **Confirmation:** Verified `--patch-nic` migration from `SNIC5*` to `SIMPORTDW1/2` preserving embedded PNG images and live `nic_drift_guard.py` dry run sampling.
* **Revisit Trigger:** Revisit if AIDA64 adds native MAC pinned network sensors.

### DEC-003: Unified Zero Dependency HTML Studio & Static CDN Sandbox
* **Status:** Accepted
* **Context:** Users benefit from both an auto refreshing local proof workbench connected to `panel.spec.json` and a zero backend interactive Skill Sandbox served over static CDN.
* **Chosen:** Build one self contained 5 tab HTML/CSS/JS workbench (`templates/studio.html`) with inlined `display-profiles.json` and generate `sandbox/index.html` by flipping `IS_STATIC_SANDBOX`.
* **Rejected:** Maintaining divergent live and sandbox codebases with external CDN dependencies.
* **Consequences:** Good, because both experiences stay visually and functionally identical with zero JS runtime failures; bad, because inlined profile data raises single file size to roughly 83 KB.
* **Confirmation:** Verified zero JS syntax errors and HTTP `200` responses on `/`, `/sandbox/`, `/kiosk`, and `/api/state`.
* **Revisit Trigger:** Revisit if the display profile catalog grows substantially beyond 100 entries.

---

## Page Map and Blast Radius Delta

* **Surfaces Added or Changed:** Added `.skills/aida64/templates/studio.html` (local 5 tab live proof studio), `.skills/aida64/sandbox/index.html` (zero backend CDN sandbox), `.skills/aida64/scripts/panel_server.py` (localhost `127.0.0.1:0` default and optional `--lan` kiosk server), and generated `kiosk.html` responsive dashboard outputs. Updated root `README.md` release screenshots to `v7.57.0`.
* **Connections Added or Changed:** Studio binds strictly to `127.0.0.1` unless `--lan` is passed explicitly; links out to `https://code-scaffold.com` and documents `https://github.com/upioneer/AIDA64` for driver setup. No new runtime dependencies in `scaffold-tui`.
* **New Failure Modes and Workarounds:** When AIDA64 Shared Memory is unavailable, the Studio and Kiosk degrade smoothly to Stress Simulator / animated preview telemetry; when Windows Private Firewall blocks `--lan`, Tab 04 prints an explicit copy paste PowerShell rule scoped strictly to `Private` without modifying firewall state automatically.

---

## Verification and Compliance Summary

* **Keyword Sync:** `sync_skill_keywords.js --check` confirms zero drift across all 77 skills.
* **SkillForge Compliance:** All 77 skills pass `verify_skills.js` with zero errors.
* **AIDA64 Studio Checks:** JS syntax verified on `studio.html` and `sandbox/index.html`, all 5 layout presets compiled cleanly across both landscape and portrait orientations, `CPU LOAD` / `GPU LOAD` `%` labels verified, and live HTTP/API endpoints returned `200`.
* **Rust Code Hygiene:** `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` executed and passed with zero warnings.
* **Release Media Capture:** Automated headless VHS capture via WSL generated `demo.gif`, `demo_splash.png`, `demo_deploy.png`, `demo_report.png`, and `demo_report_full.png` against the `v7.57.0` binary; visually verified clean rendering and zero PII (`demo_splash.png` captured the initial payload sync step).
* **Typographic Invariants:** Strictly zero en/em dashes and no hyphens used as punctuation across all documentation files.
