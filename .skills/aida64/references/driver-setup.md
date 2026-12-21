# AIDA64 Driver, Setup & Troubleshooting Guide

**Tested Baseline:** AIDA64 Extreme `v7.20.6802` (`<LCDVER>200</LCDVER><SWVER>7.20.6802</SWVER>`)

**Field Install Reference:** [upioneer/AIDA64](https://github.com/upioneer/AIDA64)

## AX206 / SmartCool / Samsung SPF USB LCD Driver Install

These steps are verified across multiple Windows workstations for USB photo-frame and AX206/SmartCool chassis displays (`480x320` and `800x480`):

* Download `samsung_spf_lcd_driver.zip` from [upioneer/AIDA64](https://github.com/upioneer/AIDA64) and extract it.
* Install `samsung_spf_lcd_driver\new driver (2021)\samsung_spf.inf` (right click the `.inf` file and click **Install**).
* Run `samsung_spf_lcd_driver\old driver (2014)\installer_x64.exe`.
* Download and launch `zadig-2.8.exe` from [upioneer/AIDA64](https://github.com/upioneer/AIDA64):
  * Select your USB display from the device drop down.
  * Choose `libusb-win32 (v1.2.7.3)` as the target driver.
  * Click **Install WCID Driver**.
* Install **AIDA64 Extreme** (`v7.20.6802` recommended baseline if you want exact parity with this skill's exported XML tags).
* Open **AIDA64 > File > Preferences > LCD** and enable:
  * **Enable AX206 LCD support**
  * **Enable SmartCool LCD support**

## Shared Memory Setup (Required for Live Discovery & Kiosk Telemetry)

* Run AIDA64 as **Administrator** so its dynamic kernel driver (`AIDA64.sys`) can query Super I/O, SMBus, PCI, and MSR registers.
* Go to **File > Preferences > Hardware Monitoring > External Applications**.
* Check **Enable shared memory** (`AIDA64_SensorValues`).
* Note: AIDA64 only publishes sensor items whose checkboxes are enabled inside External Applications. If CPU/GPU usage (`SCPUUTI`, `SGPU1UTI`) or disk/NIC metrics are missing from live telemetry, enable them there.
* Reading `AIDA64_SensorValues` from standard user scripts uses Win32 `OpenFileMappingW(FILE_MAP_READ, False, "AIDA64_SensorValues")` (Python's cross-privilege `mmap` raises `WinError 5` when AIDA64 runs elevated).

## Solving NIC Drift Across Reboots Permanently

### Why NIC Numbers Drift
Windows initializes virtual adapters (`vEthernet (WSL)`, `vEthernet (Default Switch)`, `Tailscale`, `Bluetooth PAN`) and physical adapters (`Realtek 2.5GbE`, `Killer Wi-Fi`, `Marvell AQtion 10Gbit`) in a non-deterministic race on cold boots and reboots. AIDA64 numbers `NIC1..NIC8` sequentially in whatever order Windows registers them on that boot, breaking hardcoded `SNIC3DLRATE` or `SNIC5DLRATE` bindings.

### Cure 1: Drift-Proof Registry Bridge (Native `.axlcd` / `.sensorpanel`)
* Run `scripts/nic_drift_guard.py --write-registry` (or schedule it at logon).
* It pins your real physical NIC by permanent MAC address (or active `0.0.0.0/0` default route) and publishes live DL/UL Mbps directly into `HKCU\Software\FinalWire\AIDA64\ImportValues` (`DW1`, `DW2`, `Str1`, `Str2`).
* Bind native panels to `SIMPORTDW1` / `SIMPORTDW2` so rebooting or swapping rigs never breaks network metrics again.

### Cure 2: Wi-Fi / HTML Kiosk Mode (Zero Drift Built In)
* `scripts/panel_server.py` streams live DL/UL Mbps directly from Windows physical adapter statistics pinned to your real daily NIC. It never depends on AIDA64's drifting `NIC#` slot.

### Cure 3: 1-Click Legacy File Patcher
* Run `python scripts/aida64_compiler.py --patch-nic old.axlcd --nic 5 --out fixed.axlcd` (or `--nic import` to migrate to `SIMPORTDW1`/`DW2`) while preserving embedded hex images untouched.

## Windows Display Scaling & Font Traps

* Keep Windows DPI scaling at **100%** on secondary HDMI mini screens running native `.sensorpanel` windows; `125%`/`150%` scaling causes clipping and coordinate shift.
* Native `.axlcd` and `.sensorpanel` only render fonts installed in `C:\Windows\Fonts`. Check `probe_workstation.py` before picking a font so AIDA64 does not silently fall back to `Arial`.

## Wi-Fi Kiosk Networking & Firewall Checklist

* Ensure the tablet/Kindle Fire/iPad/phone is connected to the **same LAN subnet and Wi-Fi SSID** as the workstation (disable Guest Network and AP Client Isolation on the router).
* Confirm Windows marks the workstation's active connection as **Private** rather than **Public**.
* Because Windows Firewall blocks unsolicited inbound TCP connections by default, add a single-port Private rule via elevated PowerShell when launching `panel_server.py --lan`:
  ```powershell
  New-NetFirewallRule -DisplayName "AIDA64 Kiosk LAN" -Direction Inbound -Protocol TCP -LocalPort <PORT> -Profile Private -Action Allow
  ```
* Optionally assign a **DHCP Reservation** for the workstation MAC address in your router so the tablet bookmark never changes IP.
* On **Amazon Fire tablets**, enable Developer Options > **Stay Awake** while charging (or use Fully Kiosk Browser) to keep the screen lit 24/7.
