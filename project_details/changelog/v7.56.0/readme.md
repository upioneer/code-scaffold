# Code Scaffold v7.56.0 Release Walkthrough

**Release Version:** `v7.56.0`

**Type:** Minor Release (+0.1.0)

**Date:** December 2026

## Overview
Code Scaffold `v7.56.0` introduces **ReliefForge Studio v1**, a complete parametric physical fabrication skill with a branded live refreshing 3D HTML Studio and standalone CDN sandbox, upgrades **GitHub skill to v10** alongside a full Node.js 24 GitHub Actions sweep across repository CI workflows and affected skills, repairs prompt encoding and orphaned frontmatter issues across 7 skills, adds the skills roadmap, and publishes SkillForge visual topology `v7`.

---

## Visual Demonstration

![Code Scaffold v7.56.0 TUI Demo](demo.gif)

### Interactive TUI Visuals
![Code Scaffold v7.56.0 Splash Screen](demo_splash.png)
![Code Scaffold v7.56.0 Deploy Configuration](demo_deploy.png)
![Code Scaffold v7.56.0 Deployment Report](demo_report_full.png)

---

## Key Features and Enhancements

### 1. New Skill: ReliefForge Studio v1 (`.skills/reliefforge`)
* **Four Fabrication Modes with Paired Vector Stock Art:** Supports 1D Parallel Slat / Lamella Relief (flagship), 2D Interlocking Waffle Sculpture, Z Stacked Topographic / Layered Relief, and CNC 2.5D/3D Fluted & Bas Relief Panels with custom architectural SVG stock illustrations under `assets/modes/`.
* **Baked In & Custom Machine Registry (`references/machine-profiles.json`):** Ships 38 pre configured usable bed specifications covering diode lasers, CO2 shop lasers, CNC routers, and companion 3D printers, plus an inline **Custom Machine Creator** (`customMachines[]`) for arbitrary bed dimensions, clamp margins, kerf or bit diameter, export formats, passthrough, and clear acrylic capabilities.
* **Metric & SAE Unit Parity + Lockable Workshop Inventory:** Toggles cleanly between Metric (`mm`, `kg`, `m`) and SAE (`in`, `lb`, `ft`) across inputs, readouts, blueprint dimensions, and BOM metrics while preserving canonical millimeter SVG and DXF exports. Persists `workshop.profile.json` with `"locked": true` inside the workspace (plus `localStorage` and JSON Export/Import in the standalone sandbox).
* **Bed vs. Stock Blank Enforcement & Cut #0 Kerf Coupon:** Computes `min(usable_bed, stock_blank) - 2 * clamp_margin`, displays both rectangles on cut sheets, triggers tiling recommendations for oversized wall pieces, injects CNC dogbone corner reliefs scaled to bit diameter, and emits `sheet_00_kerf_coupon.svg` with 9 tolerance slots.
* **Multi Currency Pack/Piece & Business Line Item BOM Planner:** Supports 10 popular currencies (USD default, CAD, EUR, GBP, AUD, NZD, MXN, CHF, JPY, SEK), independent per piece or per pack pricing for primary slat stock and optional separate backer stock, target budget tracking with pack threshold optimization hints, and dynamic add/edit/remove business line items (glue/finish, hardware, fuel and driving distance, labor, packaging/shipping, or custom `qty * unitCost` entries).
* **Branded 5 Tab Drafting Rail Live Studio & Standalone Sandbox:** Features chamfered station plate tabs on a calibrated ruler baseline, Radial Acoustic Ripple default subject, front facing right handed 3D projection with natural orbit and half space backer depth sorting, raking light controls, exploded assembly preview, finish presets, live auto refresh via `scripts/studio_server.py`, and headless Blender Cycles rendering via `scripts/blender_preview.py`.

### 2. GitHub Skill v10 & Node.js 24 CI Sweep (Bundled Since v7.55.0)
* **GitHub Skill v10 (`.skills/github`):** Adds a live verified 22 action Node.js 24 native pin matrix, mandatory pre commit `.github/workflows/` audit gate, new `docker-publish.yml` blueprint, and upgraded `issue-triage.yml`, `deploy.yml`, `android.yml`, and `ios.yml` blueprints.
* **Repository & Skill Workflow Upgrades:** Eliminated legacy Node.js 20 pins across `.github/workflows/release.yml`, `.github/workflows/publish-npm.yml`, `.github/workflows/issue-triage.yml`, `.skills/playwright` (v7), `.skills/quarto` (v4), and `.skills/xcross` (v3).

### 3. Skill Prompt Hygiene, Roadmap & Topology v7
* **Bundle 2 Prompt Repairs:** Repaired control character and newline corruptions and stripped orphaned duplicate frontmatter blocks across `node` (v6), `resend` (v4), `clerk` (v5), `supabase` (v4), `upstash` (v5), `vercel` (v6), and `website-deploy-linux` (v9).
* **Skills Roadmap:** Added `project_details/skills-roadmap.md` tracking remaining hygiene and modernization opportunities.
* **SkillForge Topology v7 & Registry Sync:** Registered `reliefforge` in `.skills/README.md` and `manifest.json`, and compiled `project_details/skillforge/diagrams/topology_v7.svg` linking ReliefForge Studio with CAD Tools, Floorplan Architect, Quiver, and GhostImprint.

---

## Decisions (Why X over Y)

### DEC-001: Separate machine bed size from stock blank size with canonical millimeter storage
* **Status:** Accepted
* **Context:** Real workshops frequently cut smaller multi pack stock blanks (for example 12 x 12 in birch) inside larger laser or CNC beds, and switch between Metric and SAE units when reviewing specs.
* **Chosen:** Track usable machine bed and stock blank dimensions independently, compute effective safe cut area from their intersection minus clamp margin, and store all geometry in canonical millimeters while converting UI inputs and readouts on demand.
* **Rejected:** Assuming blanks match machine bed size or storing mixed unit coordinates directly in cut files, which risks clipping cuts off stock or scaling SVG/DXF exports incorrectly.
* **Consequences:** Good, because exported SVG/DXF files stay scale accurate and sheets visually reveal bed versus blank constraints; bad, because UI conversions require disciplined rounding rules across Metric and SAE displays.
* **Confirmation:** Verified via live `POST /api/config` checks for `unitSystem: "sae"`, custom machine bounds, and canonical SVG/DXF outputs.
* **Revisit Trigger:** Revisit if a machine driver requires native inch DXF headers in addition to metric R12 export.

### DEC-002: Ship one zero dependency HTML Studio for both live server and static CDN sandbox
* **Status:** Accepted
* **Context:** Makers need both a live auto refreshing local workbench synced to `project.fab.json` and a zero backend browser sandbox hosted directly over jsDelivr on Code Scaffold.
* **Chosen:** Author a single self contained HTML5/CSS/JS workbench embedding `machine-profiles.json` and 4 inline mode SVG assets, toggling live polling via `IS_STATIC_SANDBOX`.
* **Rejected:** Maintaining separate React/Vite and local studio frontends, which introduces drift and heavy CDN build steps.
* **Consequences:** Good, because `templates/studio.html` and `sandbox/index.html` stay identical with zero external CDN failures; bad, because embedded JSON profiles increase single file size to roughly 159 KB.
* **Confirmation:** Verified zero JS syntax errors, HTTP 200 responses on both `/` and `/sandbox/`, and live `/api/config` round trips.
* **Revisit Trigger:** Revisit if the machine registry grows beyond 150 entries or full binary mesh import requires a WebAssembly parser.

### DEC-003: Pin verified Node.js 24 native GitHub Actions across CI and blueprints
* **Status:** Accepted
* **Context:** GitHub runners emit deprecation warnings and forced runtime overrides for older Node.js 20 actions such as `actions/checkout@v4` and `actions/setup-node@v4`.
* **Chosen:** Upgrade repository workflows, GitHub skill blueprints, and sibling skill templates directly to verified Node.js 24 native major action versions and document the pin matrix in `.skills/github/SKILL.md`.
* **Rejected:** Leaving `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24` environment workarounds in place over deprecated majors.
* **Consequences:** Good, because CI run #370 completed green with zero annotations; bad, because major action bumps require periodic pulse audits via SkillForge.
* **Confirmation:** Confirmed via GitHub Actions Run #370 (`50584668943`) on `e73dfa6` with 0 annotations across all 3 jobs.
* **Revisit Trigger:** Revisit when GitHub announces a future runner runtime deprecation beyond Node.js 24.

---

## Page Map and Blast Radius Delta

* **Surfaces Added or Changed:** Added `.skills/reliefforge/templates/studio.html` (local live studio), `.skills/reliefforge/sandbox/index.html` (zero backend CDN sandbox), and `.skills/reliefforge/scripts/studio_server.py` (localhost `127.0.0.1:0` server). Updated root `README.md` release screenshots to `v7.56.0`.
* **Connections Added or Changed:** Local studio binds strictly to `127.0.0.1` on an OS assigned free port; links out to `https://code-scaffold.com`. No new runtime network dependencies in `scaffold-tui`.
* **New Failure Modes and Workarounds:** If `studio_server.py` is not running, `studio.html` automatically degrades to client side slicing and `localStorage` inventory persistence with JSON export/import and `Copy project.fab.json`.

---

## Verification and Compliance Summary

* **Keyword Sync:** `sync_skill_keywords.js --check` confirms zero drift across all 76 skills.
* **SkillForge Compliance:** All 76 skills pass `verify_skills.js` with zero errors.
* **ReliefForge Studio Checks:** JS syntax verified on both HTML workbenches, all HTTP/API endpoints returned `200`, dynamic `lineItems[]`, `unitSystem: "sae"`, custom machine creation, multi currency formatting, and 3D half space depth sorting verified live.
* **Rust Code Hygiene:** `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` executed and passed with zero warnings.
* **Release Media Capture:** Automated headless VHS capture via WSL generated `demo.gif`, `demo_splash.png`, `demo_deploy.png`, `demo_report.png`, and `demo_report_full.png` against the `v7.56.0` binary; visually verified clean rendering and zero PII.
* **Typographic Invariants:** Strictly zero en/em dashes and no hyphens used as punctuation across all documentation files.
