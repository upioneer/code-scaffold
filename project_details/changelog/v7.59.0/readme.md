# Code Scaffold v7.59.0 Release Walkthrough

**Release Version:** `v7.59.0`

**Type:** Minor Release (+0.1.0)

**Date:** December 2026

## Overview
Code Scaffold `v7.59.0` bundles **CAD Tools `v21`** (Canonical Part Deduplication, Multi Quantity Fabrication & Cut Sheets with chiral mirror pair detection) alongside hardened out of the box agent governance rules in `.templates/agent.md` and `.agents/AGENTS.md` (automatic release screenshots and `README.md` sync without confirmation friction, plus a strict Dev & Preview Server Shutdown Protocol with child PID and zero listener port verification).

---

## Visual Demonstration

![Code Scaffold v7.59.0 TUI Demo](demo.gif)

### Interactive TUI Visuals
![Code Scaffold v7.59.0 Deployment Target](demo_splash.png)
![Code Scaffold v7.59.0 Deployment Report](demo_report_full.png)

---

## Key Features and Enhancements

### 1. CAD Tools v21 (`.skills/cad-tools`)
* **Canonical Part Deduplication & STL Duplicate Audit (`scripts/cut_sheet.py`):** Added a zero dependency Python CLI supporting `from-json`, `audit-stl`, and `--self-test` (`17/17` passing). Deduplicates rigidly congruent (`SO(3)` translation + rotation invariant) `box`, `cyl`, and `plate` parts into role neutral canonical entries with exact `Qty to Make` counts and placement lists, while detecting asymmetric chiral (`LH/RH`) mirror pairs so reflection only parts remain separate canonical files. Scans exported STL directories via principal axis skewness chirality checks to flag `DUPLICATE_STL` vs `HANDED_MIRROR_PAIR`.
* **Canonical Part Reuse Rules (`SKILL.md`):** Added **Section 23.6: Canonical Part Deduplication, Multi Quantity Fabrication & Cut Sheets** and the **Canonical Part Reuse & Cut Sheet Multiplicity** directive enforcing *Model Once, Fabricate `Qty: N`* and banning redundant positional files (`upper_left.stl`, `upper_right.stl`, etc.). Updated Station `03` and `04` documentation (Section 2), `cad/bom/cut_sheet.csv` and `cut_sheet.md` project structure (Section 9), and Cut List Reconciliation (Section 23.3).
* **Live 3D Part Studio Cut Sheet (`templates/studio.html` & `sandbox/index.html`):** Added a **Cut Sheet / Print Manifest (`Qty to Make`)** card to Station `04 Assembly & BOM` with live unique vs total badges, grouped `ID / Canonical Part / Qty / Size (mm) / Positions` table, and CSV export (`${modelKey}_cut_sheet.csv`). Updated Station `03 Build Plate & Export` to display `Unique parts: X (Y total prints)` and wired live refresh on part visibility and dimension edits.
* **Metadata, Provenance & Registry Sync:** Updated `meta.json`, `skill-manifest.json` (scoped `integrity` recomputed), `readme.md`, and `.skills/README.md` (`v21`, all `77/77` skills compliant).

### 2. Out of the Box Agent Rules Upgrade (`.templates/agent.md` & `.agents/AGENTS.md`)
* **Automatic Release Screenshots & README Sync:** Added to `.templates/agent.md` and refined inside `.agents/AGENTS.md` `Order of Operations (History Docs)` so UI, visual, and TUI release screenshots/media and root `README.md` image links are captured and updated automatically without asking the user. Live app captures prefer isolated demo or mock data (restoring toggled flags in a `finally` block), and every PNG/GIF is visually inspected before committing.
* **Dev & Preview Server Shutdown Protocol:** Added to `.templates/agent.md` and hardened inside `.agents/AGENTS.md` to require loopback binding (`127.0.0.1`), exact port and underlying child server PID tracking, automatic teardown after review/capture and before every commit or release, termination of the actual child server process (not just a parent shell wrapper), explicit verification of `0` remaining listeners, and strict scoping so unrelated project servers remain undisturbed.

---

## Decisions (Why X over Y)

### DEC-001: Rigid Congruence (`SO(3)`) Deduplication With Chiral Mirror Pair Preservation
* **Status:** Accepted
* **Context:** Generating duplicate positional files (`upper_left.stl`, `upper_right.stl`, `lower_left.stl`, `lower_right.stl`) wastes tokens, compute, and shop floor clarity, while blindly collapsing mirrored asymmetric parts causes broken LH/RH assembly fits.
* **Chosen:** Compute translation and rotation invariant signatures for `box`, `cyl`, `plate`, and STL meshes while explicitly testing chirality (cyclic outline reflection for plates and principal axis 3rd moment skewness for 3D STLs) so identical parts collapse into `Qty: N` and handed mirror pairs stay separate.
* **Rejected:** Emitting one file per placement instance or collapsing mirror pairs without chirality checks.
* **Consequences:** Good, because fabrication outputs shrink dramatically (for example `enclosure.json` reduces `26` instances to `10` canonical files with `16` duplicates eliminated) without mislabeling handed parts; bad, because complex symmetric/degenerate curved meshes still warrant human verification on handedness notes.
* **Confirmation:** Verified via `cut_sheet.py --self-test` (`17/17` passed) covering 4 rotated brackets, asymmetric chiral L plates, all 6 demo assemblies, and binary STL duplicate detection.
* **Revisit Trigger:** Revisit if exact vertex ICP matching is needed for high polygon imported STEP/STL scans.

### DEC-002: Enforce Child PID Termination and Zero Listener Port Verification
* **Status:** Accepted
* **Context:** Stopping only a parent shell wrapper on Windows can leave detached child `python` or `node` preview servers orphaned and holding localhost ports open across commits.
* **Chosen:** Track the actual child server PID and listening port(s), terminate the child server process directly, and confirm `0` listeners remain before committing or releasing, scoped strictly to the active project.
* **Rejected:** Relying solely on shell task termination or broad process kills that could disrupt concurrent projects.
* **Consequences:** Good, because orphaned local preview servers are reliably cleaned up without disturbing unrelated workspace tools; bad, because agents must capture PID and port metadata when launching previews.
* **Confirmation:** Verified directly when terminating the detached `workbench_server.py` PID (`33260`) on port `64476` and confirming `0` remaining listeners.
* **Revisit Trigger:** Revisit if preview tooling adds automatic PID lockfile cleanup on SIGINT/SIGTERM.

---

## Page Map and Blast Radius Delta

* **Surfaces Added or Changed:** Added `scripts/cut_sheet.py` and the Station `04` Cut Sheet card across `.skills/cad-tools/templates/studio.html` and `.skills/cad-tools/sandbox/index.html`. Updated `.templates/agent.md`, `.agents/AGENTS.md`, `.skills/README.md`, and root `README.md` release images.
* **Connections Added or Changed:** No new network endpoints or runtime dependencies in `scaffold-tui`. `cut_sheet.py` runs strictly offline using the Python standard library.
* **New Failure Modes and Workarounds:** None. If a user edits a part's dimensions inside Station `01`, the live Cut Sheet recalculates canonical groups immediately.

---

## Verification and Compliance Summary

* **CAD Tools Python Self Tests:** `cut_sheet.py --self-test` (`17/17` passed), `enclosure.json` deduplication check (`26` instances -> `10` unique canonical parts), `demo_models.py`, `joint_audit.py`, `topo_engine.py`, and `cad_intake.py` passed.
* **Rule Budgets & Typography:** `.templates/agent.md` (`12,779` bytes, `53.2%` of `24 KB` limit, `0` em/en dashes) and `.agents/AGENTS.md` (`19,006` bytes, `79.2%` of `24 KB` limit). Zero em/en dashes in `project_details/changelog/v7.59.0/readme.md`.
* **Keyword Sync:** `sync_skill_keywords.js --check` confirms zero drift across all `77` skills.
* **SkillForge Compliance:** `verify_skills.js` reports `77 passed, 0 failed`.
* **Rust Code Hygiene:** `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` executed cleanly with zero warnings.
* **Release Media Capture:** Headless WSL VHS capture generated `demo.gif`, `demo_splash.png`, `demo_deploy.png`, `demo_report.png`, and `demo_report_full.png` against `v7.59.0`; visually inspected for crisp rendering (`Code Scaffold TUI v7.59.0`) and zero PII.
