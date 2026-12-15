# Code Scaffold v7.55.0 Release Walkthrough

**Release Version:** `v7.55.0`

**Type:** Minor Release (+0.1.0)

**Date:** December 2026

## Overview
Code Scaffold `v7.55.0` upgrades Changelog Plus to v7 with an append only Architectural Decision Ledger (`Why X over Y`) and a Living Operational Page Map with disclosure tier controls and blast radius runbooks, makes `changelog-plus` a default enabled and explicitly `Recommended` foundation skill across both the interactive TUI and headless CLI, and ships the `docker` v4 and `decipher` v4 skill upgrades.

---

## Visual Demonstration

![Code Scaffold v7.55.0 TUI Demo](demo.gif)

### Interactive TUI Visuals
![Code Scaffold v7.55.0 Splash Screen](demo_splash.png)
![Code Scaffold v7.55.0 Deploy Configuration](demo_deploy.png)
![Code Scaffold v7.55.0 Deployment Report](demo_report_full.png)

---

## Key Features and Enhancements

### 1. Changelog Plus v7: Decisions and Living Page Map
* **Architectural Decision Ledger (`decisions.md`):** Captures structured `DEC` entries documenting why option X was chosen over alternatives Y and Z, including decision drivers, tradeoffs, confirmation probes, and measurable revisit triggers.
* **Living Six Section Page Map (`page-map.md`):** Documents application behavior, route and surface inventory aligned with capture slots, integration criticality (`P0 Hard`, `P1 Degraded`, `P2 Optional`), complete blast radius failure coverage, positive validation probes ("silence is not health"), and degraded mode workarounds.
* **Public vs Private Disclosure Interview:** Prompts at initialization and release time for `public-safe`, `internal-team`, or gitignored `local-ops` tier, enforced by a fail closed validator (`scripts/validate-release-docs.cjs`) scanning for private IPs, internal hostnames, OS home paths, and tokens.
* **Templates, Bump Gate and Visual Topology:** Ships `decisions.template.md`, `page-map.template.md`, and `release-readme.template.md`, updates `init-changelog-plus.ps1` and `bump_version.ps1`, expands `changelog-plus-selftest.cjs` to 19 checks, and compiles `topology_v6.svg`.

### 2. Default Enabled Recommended Skill in TUI and CLI
* **Default Pre Selection on Clean Targets:** Both `Workspace::new` and `Workspace::detect_installed` pre select `changelog-plus` when initializing new projects while preserving detected installed selections on existing repositories.
* **Explicit Recommended Badge:** Updated workspace list rows from `Rec` to `★ Recommended` alongside the `★ Recommended Foundation` status line in the description pane.
* **Headless CLI Parity:** `--headless --help` now emits `recommended` and `default` fields per entry, and omitted `--skills` defaults cleanly to `changelog-plus` (explicit `--skills ""` opts out).

### 3. Bundled Skill Upgrades Since v7.54.0
* **Docker v4:** Adds microVM AI agent sandboxing primitives, Kits v3, declarative environment configuration, credential proxy and MCP gateway isolation, governance policies, and headless diagnostics.
* **Decipher v4:** Adds frame by frame UI motion and curve fitting, shader and uniform tracing under a deterministic virtual clock, clean room allowlist workflows, and cross build diffing.

---

## Decisions (Why X over Y)

### DEC-001: Pre select Changelog Plus on clean targets only while preserving existing repo state
* **Status:** Accepted
* **Context:** New projects should receive release history, decision records, and page map scaffolding by default, without unexpectedly mutating existing codebases during re runs.
* **Chosen:** Enable `changelog-plus` by default inside `Workspace::new`, the clean directory branch of `Workspace::detect_installed`, and omitted headless `--skills`, while letting `is_existing_codebase` continue syncing strictly from `exists_in_target`.
* **Rejected:** Unconditionally forcing `changelog-plus` on every run, which would overwrite intentional user removals in existing repositories.
* **Consequences:** Good, because every new Code Scaffold project starts with release governance enabled out of the box; bad, because existing pre `v7.55.0` repositories must explicitly opt in once if desired.
* **Confirmation:** Verified via `test_changelog_plus_default_enabled_and_recommended` and `test_detect_installed_manifest_matching` in `scaffold-tui`.
* **Revisit Trigger:** Revisit if a global user profile opt out flag is introduced for minimal single file projects.

### DEC-002: Default Living Page Maps to public-safe with an optional local overlay
* **Status:** Accepted
* **Context:** Repositories initialized with Code Scaffold frequently publish directly to public GitHub remotes where internal hosts or private IPs would expose infrastructure details.
* **Chosen:** Default `.changelog-disclosure` to `public-safe`, redact RFC1918 IPs, `.internal`/`.corp`/`.local` domains, OS paths, and tokens by default, and support a gitignored `page-map.local.md` overlay.
* **Rejected:** Recording raw internal hosts and operational secrets inline in `page-map.md`, or omitting dependency topology altogether.
* **Consequences:** Good, because public repos keep complete failure blast radius and health probe value without topology leaks; bad, because internal teams running `local-ops` split restricted notes across two files.
* **Confirmation:** Verified via `validate-release-docs.cjs` and 19 automated checks in `changelog-plus-selftest.cjs`.
* **Revisit Trigger:** Revisit if automatic repository visibility detection reliably distinguishes public vs enterprise private remotes before commit time.

---

## Page Map and Blast Radius Delta

* **Surfaces Added or Changed:** Interactive TUI Step 5 (`Agent Skills`) and `--headless --help` now surface `changelog-plus` as default enabled and `Recommended`.
* **Connections Added or Changed:** No new external runtime connections in `scaffold-tui`; `changelog-plus` adds local validation script `.skills/changelog-plus/scripts/validate-release-docs.cjs`.
* **New Failure Modes and Workarounds:** Misconfigured public page map disclosures fail closed during `validate-release-docs.cjs` before commit; operators can resolve flagged needles or move sensitive topology notes into a gitignored `page-map.local.md` overlay.

---

## Verification and Compliance Summary

* **Keyword Sync:** `sync_skill_keywords.js --check` confirms zero drift across all 75 skills.
* **SkillForge Compliance:** All 75 skills pass `verify_skills.js` with zero errors.
* **Changelog Plus Selftest:** `changelog-plus-selftest.cjs` passes all 19 contract and redaction checks.
* **Rust Code Hygiene:** `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` all pass with zero warnings (`65` tests passed).
* **Release Media Capture:** Automated headless VHS capture via WSL generated `demo.gif` and TUI snapshots against the `v7.55.0` binary; a raw byte scan and visual inspection of every asset confirmed zero PII.
* **Typographic Invariants:** Strictly zero en/em dashes and no hyphens used as punctuation across all documentation files.
