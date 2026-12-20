# ReliefForge Studio

**Version:** 1

**Target:** `.skills/reliefforge`

**Category:** Animation & Graphics

**Keywords:** `reliefforge`, `parametric-slat-art`, `lamella-relief`, `ribbed-wall-art`, `parallel-slice-sculpture`, `waffle-sculpture`, `topographic-relief`, `stacked-contour`, `cnc-bas-relief`, `laser-cutting`, `laser-nesting`, `kerf-test-coupon`, `dogbone-fillet`, `bed-vs-blank`, `multi-blank-tiling`, `pack-pricing-bom`, `project-budgeting`, `workshop-profile`, `slotted-backer`, `hidden-comb-rails`, `raking-light-preview`, `blender-cycles`, `svg-dxf-export`, `live-studio-preview`, `digital-fabrication`

## Description

ReliefForge Studio turns 3D forms and parametric wave fields into ready-to-cut physical wall art across four fabrication modes (1D Parallel Slat / Lamella Relief, 2D Interlocking Waffle, Z-Stacked Topographic Contours, and CNC 2.5D/3D Fluted Relief). It enforces real-world machine bed versus stock blank envelopes, tracks pack and piece material budgets, generates Cut #0 kerf calibration coupons, and runs a branded live-refreshing 3D HTML workbench linking back to Code Scaffold.

## Capabilities & Use Cases

* **Four Fabrication Modes with Paired Visual Stock Cards:** Switches seamlessly across 1D Parallel Slat / Lamella Relief (flagship), 2D Interlocking Waffle Sculpture, Z-Stacked Topographic / Layered Relief, and CNC 2.5D/3D Fluted & Bas-Relief Panels, each paired with custom vector architectural illustrations under `assets/modes/`.
* **Baked-In & Custom Machine Registry (`references/machine-profiles.json`):** Includes 38 pre-configured usable bed specifications spanning diode lasers, CO2 shop lasers, CNC routers, and companion 3D printers, plus an inline Custom Machine creator (`customMachines[]`) for arbitrary bed dimensions, clamp margins, kerf/bit defaults, and export formats.
* **Metric & SAE Unit System Parity:** Switches seamlessly between Metric (`mm`, `kg`, `m`) and SAE (`in`, `lb`, `ft`) across inputs, sliders, Blueprint dimensions, Spec Strip, and BOM outputs while keeping cut files in canonical millimeters.
* **Machine Bed vs. Stock Blank Separation:** Computes the true safe cutting envelope as `min(usable_bed, stock_blank) - 2 * clamp_margin`, overlays both rectangles on every sheet, enforces grain-direction guidance, and triggers multi-blank tiling recommendations when wall pieces exceed blank bounds.
* **Lockable Workshop Tool Inventory:** Persists `workshop.profile.json` with `"locked": true` inside the active workspace (plus `localStorage` and JSON Export/Import in the standalone sandbox) so makers skip repetitive machine onboarding on subsequent projects.
* **Process-Aware Physics & Joinery:** Automatically checks blue diode laser clear-acrylic limits, recommends LightBurn `C00`/`C01`/`C02` inner-cuts-first color layers, generates kerf-compensated slotted backers or hidden rear comb rails, and injects CNC dogbone corner reliefs scaled to endmill diameter.
* **Cut #0 Kerf & Fit Calibration Coupon:** Emits `sheet_00_kerf_coupon.svg` with 9 labeled tolerance slots (`-0.20` to `+0.20 mm`) matched to caliper-measured thickness so press-fit joints are verified on scrap prior to production cuts.
* **BOM, Multi-Currency, Line Items & Pack vs. Piece Pricing Planner:** Supports 10 popular currencies (USD default, CAD, EUR, GBP, AUD, NZD, MXN, CHF, JPY, SEK), independently toggles single-piece or multi-pack (`pack_price` + `qty_per_pack`) pricing for primary slat stock and optional separate backer stock, and lets makers add, edit, or remove custom business line items (glue/finish, hardware, fuel and driving distance, labor, packaging/shipping, or arbitrary `qty * unitCost` items). Displays Packs to Buy, Out-of-Pocket Total, Prorated Used Cost, Leftover Spare Blanks, Wall Weight, Hanging Hardware recommendations, and automatic budget optimization hints.
* **Branded Live-Refreshing 5-Tab Drafting-Rail Studio (`templates/studio.html` & `sandbox/index.html`):** Uses chamfered machined station-plate tabs on a calibrated ruler baseline (zero cookie-cutter top bars) covering Workshop & Setup, Interactive 3D Raking-Light Preview, 2D Engineering Blueprint & Nested Cut Sheets, BOM & Budget Planner, and Shop Guide with bidirectional live sync via `scripts/studio_server.py`.
* **Deterministic Python Slicer & Headless Cycles Preview:** Zero-dependency Python 3.10+ slicer (`scripts/slicer_engine.py`) exporting `manifest.json`, SVG, and R12 DXF cut sheets, paired with a headless Blender Cycles raking-light contact-sheet script (`scripts/blender_preview.py`).

## Usage

Run the deterministic slicer demo and launch the live auto-refreshing studio workbench:

```bash
python .skills/reliefforge/scripts/slicer_engine.py --demo --out ./my-relief
python .skills/reliefforge/scripts/studio_server.py --project ./my-relief --port 0
```

Open the printed `http://127.0.0.1:<port>/` URL to configure your locked tool inventory, compare machine bed vs. stock blanks, inspect the 3D raking-light preview and 2D blueprint/cut sheets, tune pack/piece BOM budgets, and download SVG/DXF cut files. Any edits to `project.fab.json` made by an AI agent auto-refresh the studio live.

## Changelog

* **v1** : Initial SkillForge release of ReliefForge Studio with 4 fabrication modes and paired stock SVG visuals, 35+ baked-in machine profiles, bed vs. blank envelope enforcement, lockable workshop inventory, Cut #0 kerf test coupon, SVG/DXF nesting engine, pack/piece BOM budget planner, headless Blender Cycles raking-light preview script, branded 5-tab live HTML Studio, and standalone zero-backend sandbox (ANSI Shadow logo generated using concise slug `Relief` to satisfy the 88-column invariant since `ReliefForge` renders at 89 columns).
