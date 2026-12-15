# Changelog Plus

**Version:** 7

**Target:** `.skills/changelog-plus`

**Category:** Publishing & Documentation

**Keywords:** `changelog-plus`, `release-notes`, `version-history`, `decision-records`, `page-map`, `immutable-history`, `architecture-decisions`, `why-x-over-y`, `system-topology`, `blast-radius`, `failure-modes`, `dependency-mapping`, `validation-probes`, `degraded-mode`, `operational-runbook`, `public-repo-redaction`, `disclosure-tiers`, `terminal-capture`, `tape-recorder`, `release-automation`, `web-capture`, `viewport-matrix`, `route-manifest`, `changelog-generator`, `screenshot-automation`, `readme-sync`

## Description
Automated immutable release history, architectural decision ledger (why X over Y), and living operational page map pipeline that authors versioned changelog folders, captures headless terminal and web media with mandatory failure gates, tracks component blast radius and health probes with public safe disclosure controls, and synchronizes the root README on every release.

## Capabilities & Use Cases
* Authors self contained versioned history folders (`readme.md`, `demo.gif`, splash, main, and final screenshots, plus release decision and topology deltas) under a configurable changelog root defaulting to `project_details/changelog`.
* Maintains a living append only architectural decision ledger (`decisions.md`) capturing structured `DEC` records explaining why option X beat rejected alternatives (Y and Z), including context drivers, tradeoffs, confirmation probes, and measurable revisit triggers.
* Maintains a six section living operational page map (`page-map.md`) documenting what the application does, its full page and route inventory mapped to capture slots, upstream/downstream integration criticality (`P0 Hard`, `P1 Degraded`, `P2 Optional`), and `.env.example` config keys.
* Prompts once at initialization and before releases for output directory preference plus repository disclosure tier (`public-safe`, `internal-team`, or `local-ops` split overlay) to prevent leaking internal hosts, IPs, org identifiers, or credentials to public repositories.
* Enforces 100% blast radius mapping for every `P0` and `P1` dependency alongside positive health validation probes ("silence is not health") and step by step degraded mode navigation, recovery replay, and rollback criteria.
* Ships ready to adapt templates (`decisions.template.md`, `page-map.template.md`, `release-readme.template.md`, `bump_version.ps1`, `routes.example.json`, `capture-web.yaml`) plus an automated validator (`scripts/validate-release-docs.cjs`) with fail closed schema and redaction checks.
* Executes four dimension pre bump agent interviews (changelog draft, semver justification, decision harvest, and page map disclosure check) inside the universal version bump routine.
* Runs headless terminal capture through a WSL POSIX PTY bridge on Windows and declarative web application capture via Playwright route manifests (`desktop`, `mobile`, or `both` viewports, ffmpeg gif conversion, authenticated state files).
* Enforces fail closed media sanitization (byte scans plus visual reads) and zero asset capture gates before allowing any release commit or root README synchronization.

## Usage
Invoke Changelog Plus when initializing project release documentation (`scripts/init-changelog-plus.ps1`), mapping an application's screens and failure modes into `page-map.md`, recording why architectural choice X beat alternative Y in `decisions.md`, or cutting a release with media capture and automated validation (`node .skills/changelog-plus/scripts/validate-release-docs.cjs --decisions project_details/changelog/decisions.md --page-map project_details/changelog/page-map.md --disclosure public-safe`).

## Changelog
* **v7** : Added structured architectural decision ledger (why X over Y with rejected alternatives, tradeoffs, confirmation probes, and revisit triggers), living six section operational page map with public safe vs internal disclosure interviews and fail closed leak scanning, P0 and P1 blast radius coverage enforcement, positive validation probes, degraded mode navigation playbooks, starter templates, and automated document validator
* **v6** : Added fail closed capture sanitization gate (needles, tape rules, double byte scans, visual reads, web profile checks, waiver protocol) plus checklist enforcement
* **v5** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v4** : Added universal adaptable version bump script template with multi stack manifest synchronization and baked in user interview protocols
* **v3** : Added the declarative capture workflow template backed by the Playwright Plus dispatcher
* **v2** : Added first class web application capture with route manifests, run recording to gif conversion, viewport matrix proof, and a maintained selftest
* **v1** : Initial implementation of the immutable release history pipeline with headless capture, failure gates, and directory preference init
