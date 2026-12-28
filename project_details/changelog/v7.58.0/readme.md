# Code Scaffold v7.58.0 Release Walkthrough

**Release Version:** `v7.58.0`

**Type:** Minor Release (+0.1.0)

**Date:** December 2026

## Overview
Code Scaffold `v7.58.0` delivers a major bundled upgrade across **5 skills**: **CAD Tools `v20`** (real iterative Q4 SIMP topology optimization, rebuilt 5 station 3D Part Studio, real binary `.STL` / `.3MF` / `.OBJ` exports, multi format CAD intake, live local server, Joint Retention & Adhesion Gate, 4 Part Dynamic Joint Audit, and SHA 256 Retrofit Immutability Guard), plus modernized **Supabase `v5`**, **Terraform `v4`**, **React Modernization `v3`**, and **Marp `v4`**, each equipped with a zero dependency Python CLI auditor/linter, reference guide, and interactive Studio sandbox.

---

## Visual Demonstration

![Code Scaffold v7.58.0 TUI Demo](demo.gif)

### Interactive TUI Visuals
![Code Scaffold v7.58.0 Splash Screen](demo_splash.png)
![Code Scaffold v7.58.0 Deploy Configuration](demo_deploy.png)
![Code Scaffold v7.58.0 Deployment Report](demo_report_full.png)

---

## Key Features and Enhancements

### 1. CAD Tools v20 (`.skills/cad-tools`)
* **Iterative Q4 SIMP Topology Optimization (`scripts/topo_engine.py`):** Replaced the heuristic Alien Meter slider everywhere with a zero dependency pure Python and browser Q4 plane stress finite element SIMP solver (`PCG` displacement solve, spatial sensitivity filter, Optimality Criteria volume bisection, real element Von Mises stress, FDM infill cellular scaling and `xy_flat` / `angled_45` / `z_upright` anisotropy knockdowns, `--auto-solve-fs`, and built in self tests).
* **5 Station 3D Part Studio (`templates/studio.html` & `sandbox/index.html`):** Rebuilt the workbench around 5 calibrated drafting rail stations (`01 Design & Inspect`, `02 Topology & Stress`, `03 Build Plate & Export`, `04 Assembly & BOM`, `05 Intake & Bridge`) with `X/Y/Z` section clipping planes, exploded view slider, 2 point 3D caliper measurement, click on mesh spatial pin annotations, direct part editing, primitive adder, snapshot rollback, neutral Structural Integrity readout, animated elastic bend, gravity/CoM stability check, kinematic joint sliders, 25 baked in printer profiles (`references/printer-profiles.json`), 2D multi plate bin packing, real binary `.STL` / valid multi object ZIP `.3MF` / `.OBJ` / `build123d` `.PY` exports, step by step assembly player, and multi currency editable BOM.
* **Joint Retention, Fastening & Adhesion Gate (`references/JOINT_RETENTION.md` & Section 23.4):** Mandates presenting tailored securing strategies (`heat_set_inserts`, `captive_nut_bolts`, `self_tapping_plastic`, `snap_fit_cantilever`, `dovetail_taper_lock`, `bayonet_twist_lock`, `friction_press_fit` with crush ribs, `adhesive_registered` with alignment keys and glue channels) with one Best Recommendation and explicit caveats before finalizing multi part assemblies, backed by an interactive Station `04` Advisor and real watertight 3 step binary `.STL` **Fit Test Coupon** exporter.
* **4 Part Dynamic Joint Audit & SHA 256 Retrofit Guard (`scripts/joint_audit.py` & Section 23.5):** Enforces station by station mid body vs bottom bevel clearance profiles (`>= 6` stations, `ov_gt50_cm2 == 0.00`), `+/- 85%` lateral and longitudinal wiggle envelope checks, physical insertion path sweeps, pullout lock bite volume tests, banned concave `hull()` bevel / dovetail tip chamfer / stair step rules, large bed PETG defaults, and byte for byte SHA 256 locking of already printed STLs during companion retrofits.
* **Multi Format CAD Intake & Live Server (`scripts/cad_intake.py` & `scripts/workbench_server.py`):** Zero dependency inspection of `.stl`, `.obj`, `.3mf`, `.step`/`.stp`, `.dxf`, and `.svg` files into agent ready JSON briefs plus a `127.0.0.1:0` local Studio server wiring `/api/topo/solve`, `/api/pins`, `/api/workshop`, and `/api/intake`.

### 2. Supabase v5 (`.skills/supabase`)
* Added zero dependency SQL, RLS, and secret leak auditor (`scripts/supabase_auditor.py`), `references/RLS_PATTERNS.md`, interactive **Schema & RLS Policy Studio** (`sandbox/index.html`, `hasSandbox: true`), and replaced legacy `supabase.md` references with strict `.env` hygiene.

### 3. Terraform v4 (`.skills/terraform`)
* Added zero dependency HCL security and `tfplan.json` blast radius auditor (`scripts/tf_auditor.py`), `references/MODERN_IAC_PATTERNS.md` (S3 native `use_lockfile = true`, `moved`/`import`/`removed`, `ephemeral` secrets, Node.js 24 OIDC CI), and interactive **Plan & Blast Radius Studio** (`sandbox/index.html`, `hasSandbox: true`).

### 4. React Modernization v3 (`.skills/react-modernization`)
* Removed outdated `React.forwardRef` guidance (updated to React 19 direct `ref` prop), fixed `validatons` typo, added `scripts/react_audit.py`, `references/REACT19_MIGRATION.md`, and interactive **React 19 Pattern Playground** (`sandbox/index.html`, `hasSandbox: true`).

### 5. Marp v4 (`.skills/marp`)
* Added zero dependency 16:9 overflow linter and standalone HTML deck exporter (`scripts/marp_lint.py`), `references/THEMES.md` (4 bespoke CSS themes), and interactive **16:9 Live Slide Studio** (`sandbox/index.html`, `hasSandbox: true`).

### 6. Registry & Roadmap Sync
* Updated `.skills/README.md`, root `manifest.json` (77 skills synced), scoped provenance hashes for all 5 upgraded skills, and `project_details/skills-roadmap.md`.

---

## Decisions (Why X over Y)

### DEC-001: Replace Heuristic Topology Sliders with Iterative Q4 SIMP FEA
* **Status:** Accepted
* **Context:** Aesthetic morphing sliders give the appearance of optimization without solving equilibrium equations or computing real stress against material yield.
* **Chosen:** Implement a zero dependency bilinear Q4 plane stress SIMP solver (`PCG` linear solver, spatial filter, `OC` update, FDM infill/orientation knockdowns) in both Python (`topo_engine.py`) and browser JS (`studio.html`).
* **Rejected:** Retaining heuristic curves disguised as structural telemetry.
* **Consequences:** Good, because Factor of Safety verdicts (`PASS`/`WARN`/`FAIL`) and `--auto-solve-fs` reflect real stiffness and stress trends; bad, because 2D linear elastic estimates still require explicit caveats and physical testing for safety critical parts.
* **Confirmation:** Verified compliance convergence, inverse load scaling, FDM Z axis knockdown, and `--auto-solve-fs` via `topo_engine.py --self-test`.
* **Revisit Trigger:** Revisit if optional local 3D CalculiX or FreeCAD FEM offloading is requested.

### DEC-002: Enforce 4 Part Dynamic Joint Audits and SHA 256 Retrofit Locks
* **Status:** Accepted
* **Context:** Nominal `0.000 mm^3` boolean collision checks pass pinched `0.10 mm` gaps and concave `hull()` lead in fins that jam on real PETG/FDM prints, wasting 18hr+ print jobs.
* **Chosen:** Require `scripts/joint_audit.py dynamic-audit` (station profile, wiggle envelope, insertion sweep, pullout bite, `ov_gt50_cm2 == 0.00`) plus `hash-lock` / `hash-verify` immutability checks on already printed STLs.
* **Rejected:** Relying solely on nominal static overlap checks or silent edits to shared socket parameters.
* **Consequences:** Good, because pinched bevels, tapered chamfer bugs, and accidental main body mutations fail before printing; bad, because authors must generate actual exported STLs before final sign off.
* **Confirmation:** Verified via `joint_audit.py --self-test` catching a synthetic pinched bottom fin and a 1 byte mutated locked STL.
* **Revisit Trigger:** Revisit if native B-Rep exact clearance profiling is added alongside STL slicing.

### DEC-003: Pair Zero Dependency Auditors with Offline Ready Studios Across Core Stack Skills
* **Status:** Accepted
* **Context:** Thin prompt only skills (`supabase`, `terraform`, `react-modernization`, `marp`) miss deterministic security, blast radius, deprecation, and overflow defects.
* **Chosen:** Equip each skill with a stdlib Python CLI auditor (`--self-test`), focused `references/*.md`, and zero CDN `sandbox/index.html` Studio.
* **Rejected:** Relying on external SaaS scanners or heavy npm build toolchains inside skill sandboxes.
* **Consequences:** Good, because every skill validates deterministically offline and renders instantaneously in any browser; bad, because static regex auditors complement rather than replace full native compilers (`terraform validate`, `tsc`, `psql`).
* **Confirmation:** All 4 Python `--self-test` suites passed and all 4 sandboxes passed JS syntax checks and HTTP `200` preview verification.
* **Revisit Trigger:** Revisit when remaining thin skills from `project_details/skills-roadmap.md` are scheduled.

---

## Page Map and Blast Radius Delta

* **Surfaces Added or Changed:** Added `cad-tools` 5 station live Studio (`templates/studio.html`, `sandbox/index.html`, `scripts/workbench_server.py`) plus interactive zero backend sandboxes for `supabase` (`v5`), `terraform` (`v4`), `react-modernization` (`v3`), and `marp` (`v4`). Updated root `README.md` release screenshots to `v7.58.0`.
* **Connections Added or Changed:** `workbench_server.py` binds strictly to `127.0.0.1:0` with no external network dependencies. No runtime dependency changes in `scaffold-tui`.
* **New Failure Modes and Workarounds:** If `workbench_server.py` is stopped, `cad-tools` `sandbox/index.html` runs the full Q4 SIMP solver, STL/3MF/OBJ exporters, and Fit Test Coupon generator entirely client side.

---

## Verification and Compliance Summary

* **Python Self Tests:** Passed for `topo_engine.py`, `cad_intake.py`, `demo_models.py` (36/36), `joint_audit.py`, `supabase_auditor.py`, `tf_auditor.py`, `react_audit.py`, and `marp_lint.py`.
* **Keyword Sync:** `sync_skill_keywords.js --check` confirms zero drift across all 77 skills.
* **SkillForge Compliance:** All 77 skills pass `verify_skills.js` with zero errors.
* **Rust Code Hygiene:** `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` executed and passed with zero warnings.
* **Release Media Capture:** Automated headless VHS capture via WSL generated `demo.gif`, `demo_splash.png`, `demo_deploy.png`, `demo_report.png`, and `demo_report_full.png` against the `v7.58.0` binary; visually verified clean rendering and zero PII.
* **Typographic Invariants:** Strictly zero en/em dashes and no hyphens used as punctuation across all documentation files.
