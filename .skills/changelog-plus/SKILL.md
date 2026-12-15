---
​‌‍name: Changelog Plus
description: Trigger when cutting releases, recording immutable version history, documenting architectural decisions (why X over Y), building a living application page map with public-safe disclosure controls, mapping component dependencies and blast-radius failure modes, authoring validation probes and degraded-mode workarounds, or capturing headless TUI and web media.
version: 7
keywords:
  - changelog-plus
  - release-notes
  - version-history
  - decision-records
  - page-map
  - immutable-history
  - architecture-decisions
  - why-x-over-y
  - system-topology
  - blast-radius
  - failure-modes
  - dependency-mapping
  - validation-probes
  - degraded-mode
  - operational-runbook
  - public-repo-redaction
  - disclosure-tiers
  - terminal-capture
  - tape-recorder
  - release-automation
  - web-capture
  - viewport-matrix
  - route-manifest
  - changelog-generator
  - screenshot-automation
  - readme-sync
---

# Changelog Plus Release History Pipeline

Use this skill whenever a release is cut or an application is documented so its history stays immutable, its architectural decisions stay auditable (why X over Y), and its live operational topology remains mapped and testable. It codifies the full pipeline: versioned changelog authoring, append only decision records, living operational page maps with public safe disclosure interviews and blast radius runbooks, automated headless terminal and web capture, mandatory failure gates, and root README synchronization.

## 1. Immutable Changelog and Living Architecture Layout

Every repository maintains two complementary artifacts inside the configured changelog root (default: `project_details/changelog`): immutable release snapshots per version and living architecture ledgers updated incrementally with each release:

```text
project_details/changelog/
  decisions.md            # Living append only ADR ledger (Why X over Y)
  page-map.md             # Living app page map, connections, blast radius, probes
  page-map.local.md       # Optional gitignored internal ops overlay (never committed)
  v[VERSION]/
    readme.md             # Release summary, media embeds, DEC & page map delta
    demo.gif
    demo_splash.png
    demo_main.png
    demo_final.png
```

* **Default root:** `project_details/changelog`. A different root is supported (see Section 2), but the file structure inside it never changes.
* **Write release docs, decision entries, and page map updates BEFORE `git add` and `git commit`.** All changes, including documentation and media, ship in a single deployment commit. Never create documentation only commits afterward.
* **Root README sync:** the two primary screenshots in the root `README.md` must always point at the latest version folder (`demo.gif` for screenshot 1, `demo_splash.png` for screenshot 2).
* **Treat released folders as append only.** Corrections to a shipped release go in a new patch version folder, never by editing a published one. Similarly, existing `DEC-NNN` entries in `decisions.md` are never mutated or erased; later reversals append a new `DEC` entry that marks the older entry `Superseded`.

## 2. Initialization, Directory Preference and Disclosure Tier

On first use in a project, prompt the user for BOTH their changelog root and their repository disclosure sensitivity before generating files:

* Ask: "Where should versioned release history live?" Default: `project_details/changelog`.
* Ask: "Will this documentation publish to a public repository or stay private/internal?" Choose `public-safe` (default, safe for public GitHub repos), `internal-team`, or `local-ops`.
* Run `scripts/init-changelog-plus.ps1` to record both answers and seed starter `decisions.md` and `page-map.md` files from `templates/` (non destructive if already present). Preferences persist to `.changelog-dir` and `.changelog-disclosure` inside the default root.
* Resolution order for changelog root: explicit parameter, then `CHANGELOG_DIR` env var, then `.changelog-dir`, then default.
* Resolution order for disclosure tier: explicit parameter, then `CHANGELOG_DISCLOSURE` env var, then `.changelog-disclosure`, then `public-safe`.
* Never scatter release folders or decision ledgers across multiple roots in one project. One root per project, chosen once at init.

## 3. Media Capture Pipeline

Static screenshots fall short for premium version history. This skill automates headless terminal recording driven by `.tape` scripts (typing, keystrokes, sleeps, `Output` for `.gif`, `Screenshot` for `.png`).

### 3.1 Order of operations

1. Recompile the application immediately before capture (`cargo build`, `npm run build`, or equivalent). The recorder captures the current binary, so a stale build guarantees stale media.
2. Execute the tape via `scripts/run-tape.ps1 -TapePath <tape> -Version <x.y.z>`.
3. The runner harvests generated assets into `project_details/changelog/v<Version>/`.
4. Verify before committing: all expected files exist and are non empty, the `.gif` starts with a valid `GIF89a` header, and the version readme embeds each asset.

### 3.2 Headless execution and the POSIX PTY bridge (Windows)

The headless recorder stack (pseudo terminal server plus headless browser plus frame encoder) cannot allocate a console in headless agent environments: the Windows pseudo console handshake blocks indefinitely with zero output. Linux inside WSL allocates POSIX pseudo terminals kernel natively with no desktop required, so capture runs through WSL while recording the native Windows binary via cross OS interop:

* Translate the repo root with `wslpath`, `cd` to it inside WSL, and run the tape there.
* Write outputs to the shared mount so harvesting is a plain file move.
* Install recorder dependencies as static Linux binaries under `/usr/local/bin` (never distro package repos: the recorder is absent from them, the terminal server from repos is outdated, and the encoder drags in desktop dependencies). A headless browser runtime is fetched automatically on first run.

### 3.3 Failure gate

A present tape makes media mandatory. If capture produces zero assets, the runner exits non zero and the release stops. Never commit a release folder with missing media, and never let a bump script continue silently past a failed capture.

### 3.4 Agent sandbox identity caveat

Agent sandbox users have no access to the host WSL service (`E_ACCESSDENIED` on every invocation, including `--list`). Capture must execute under the interactive user identity: either the user runs the capture command in their own terminal, or the agent runs it under a one time escalated approval. Diagnose first with `wsl --list`: access denied means identity, not a broken install.

### 3.5 Capture sanitization gate (fail closed)

Published captures with leaked usernames or paths are a repeat defect, so sanitization is default deny: sanitize every screenshot and recording unless the user explicitly waives it for that release, with the waiver noted in the version readme.

* **Needles:** OS username, hostname, home paths (`C:\Users\<name>`, `/home/<name>`, `/Users/<name>`), cloud sync roots, WSL user segments, emails, tokens, and avatar images.
* **Tape rule:** machine specific setup under `Hide`, neutral staging directory, relative launch only. Tapes never contain usernames, hostnames, or absolute local paths.
* **Byte scan:** after harvest AND immediately before commit, scan raw bytes of every `.gif` and `.png` for all needles. Any hit stops the release until a clean re capture passes.
* **Visual read:** open every screenshot and check prompts, window chrome, error traces, and file pickers for rendered PII that bytes miss.
* **Post commit discovery:** a leak found after push halts further work. Report it and plan the scrub (fresh capture plus history rewrite only with explicit approval). Never stay silent.

## 4. Tape Authoring Guide

```text
Output demo.gif
Require path/to/your-binary.exe
Set FontSize 15
Set Width 1200
Set Height 800
Set Padding 20
Set Framerate 60
Hide
Type "your launch command"
Enter
Show
Sleep 4s
Screenshot demo_splash.png
Enter
Sleep 2s
Screenshot demo_main.png
Sleep 2s
Down 2
Sleep 1s
Space
Sleep 2s
Screenshot demo_final.png
```

* `Require` pins the exact binary under test so a missing build fails fast.
* `Hide`/`Show` keeps setup typing out of the recording.
* Prefer explicit `Sleep` after every render or keystroke: headless rendering has no vsync to wait on.
* Keep one canonical tape per project at `project_details/assets/demo.tape` so bump automation finds it without parameters.

## 5. Fallbacks

* For web applications, use the Section 8 capture path as a first class runner, never as a degraded fallback.
* Skipping media entirely requires an explicit user waiver for that release, noted in the version readme.

## 6. Universal Bump Script and Scope Interview Protocol

Every project adopting Changelog Plus provides a root `./bump_version.ps1` script (seeded from `templates/bump_version.ps1`) to serve as the unified operational entry point for cutting releases.

### 6.1 Agent Interview and User Confirmation Protocol

Coding agents MUST NEVER unilaterally execute `./bump_version.ps1` or increment project version strings without explicit user authorization across all four release dimensions:

* **Changelog Draft:** Present the user with a concise bulleted summary detailing all changes bundled into the release.
* **Semver Reasoning:** State explicit justification for the chosen version increment (Major +1.0.0 for breaking or architectural changes, Minor +0.1.0 for feature additions, or Patch +0.0.1 for bugfixes and minor improvements).
* **Decision Harvest (Why X over Y):** Inspect commit messages and file diffs since the previous version for non obvious architectural, dependency, schema, protocol, or UX choices. Draft candidate `DEC-NNN` entries capturing both what was chosen (X) and what alternatives were rejected (Y), and ask the user to confirm or refine the reasoning and revisit triggers (or confirm none apply for trivial patches).
* **Page Map and Disclosure Check:** Check whether routes, user surfaces, external integrations, failure blast radiuses, or health probes changed in this release, and explicitly confirm how much operational detail belongs in `page-map.md` (`public-safe` for public repos vs `internal-team` or gitignored `page-map.local.md`).
* **Scope Confirmation:** Wait for explicit user approval before triggering the bump command.

### 6.2 Multi Stack Adaptability and Project Tailoring

The generalized `templates/bump_version.ps1` provides automated multi stack manifest synchronization out of the box:

* **Node.js:** Automatically updates `package.json` and updates lockfiles when npm is present.
* **Rust:** Synchronizes `Cargo.toml` and invokes `cargo update --workspace` to keep `Cargo.lock` aligned.
* **Python:** Updates `pyproject.toml` version metadata.
* **Generic Manifests:** Updates root `manifest.json`.
* **Agent Customization:** Coding agents inspect the host repository architecture and adapt or streamline manifest updating logic to match project specific build tools and monorepo structure.

### 6.3 Media Pipeline and Document Gate Execution

The bump script automatically prepares `project_details/changelog/v<VERSION>/`, executes `scripts/run-tape.ps1` or the declarative web capture runner, invokes `scripts/validate-release-docs.cjs` if `decisions.md` or `page-map.md` exist, and enforces failure gates: if media capture or document validation fails, the script exits non zero and stops the release before any commit is created.

## 7. Release Verification Checklist

* Version folder exists with `readme.md` plus all four media assets (`demo.gif`, `demo_splash.png`, `demo_main.png`, `demo_final.png`).
* Every media asset passed the Section 3.5 byte scan plus visual read with zero PII hits, or carries an explicit per release waiver noted in the version readme.
* `v<VERSION>/readme.md` embeds each asset with relative paths AND includes `## Decisions (Why X over Y)` (linking `DEC-NNN` entries or stating no architectural decisions in this release) plus `## Page Map and Blast Radius Delta`.
* `decisions.md` records all non trivial design choices made in this release with rejected alternatives and revisit triggers (or the explicit attestation applies).
* `page-map.md` reflects current routes, connections, blast radius for every `P0` and `P1` dependency, positive health probes, and degraded mode navigation, passing the active disclosure tier redaction scan.
* `node .skills/changelog-plus/scripts/validate-release-docs.cjs` passes with exit code `0`.
* Root `README.md` points at the new version folder screenshots.
* For web releases, the route manifest covers all three canonical slots, and any slideshow fallback for `demo.gif` is noted in the run output.
* No step printed a skip or warning that was not explicitly waived.

## 8. Web Application Capture

* **Runner:** `scripts/capture-web.cjs --routes-file <manifest> --out <version dir> [--base <url>] [--viewports desktop|mobile|both] [--storage-state <file>]`. It reuses the Playwright skill bundled module and shared helpers (server detection, viewport presets, readiness waits), so web capture adds no new browser dependencies.
* **Declarative alternative:** `templates/capture-web.yaml` runs the same slot contract through the Playwright Plus dispatcher (`node ../playwright/workflows/run.cjs --workflow <file>` with `CHANGELOG_DIR` and `TARGET_URL` set). Prefer it when the capture must be replayable by any agent without reading runner code. The dispatcher guarantees deterministic execution, not release completeness: the Section 7 checklist still applies.
* **Route manifest:** JSON with one entry per canonical slot (`splash`, `main`, `final`; see `templates/routes.example.json`). Relative urls resolve against `--base`, or against the single auto detected dev server (detection spans common dev ports; multiple servers require an explicit `--base`). Supported per route actions: `click`, `fill`, `wait-ms`, `wait-url`. Route slots should align directly with the Surface Inventory rows in `page-map.md`.
* **Recording:** every run records video and converts it with ffmpeg (`fps=10,scale=1200:-1`) into `demo.gif`. Validated chain: run recording to `.webm`, ffmpeg to gif. If no recording is produced at runtime, the runner builds `demo.gif` as a still slideshow from the three screenshots and says so in its output.
* **Viewport matrix:** `--viewports both` adds `demo_main_mobile.png` (390x844) as extra responsive proof alongside the canonical four assets.
* **Authenticated routes:** pass `--storage-state` with a pre authenticated browser state file. Never put credentials in the route manifest.
* **Web capture sanitization:** the Section 3.5 gate covers web media too. Additionally check screenshots for logged in account names, avatars, personal bookmarks, and tokens in URLs or devtools. Scrub the profile or crop before embedding.
* **Temp redirect:** agents without a writable system temp trigger an automatic redirect to a workspace local artifact dir. Same identity rule as Section 3.4: diagnose first, then route execution through a capable identity.
* **Same gate:** `demo.gif` plus all three slot screenshots, or a non zero exit. No partial web releases.

## 9. Architectural Decision Ledger (Why X over Y)

Changelogs tell users what changed; the **Decision Ledger (`decisions.md`)** tells future engineers and agents **why** the team chose X over Y under real constraints so rejected paths are never blindly resurrected six months later.

### 9.1 Dual Location Model

* **Project Ledger (`<changelog-root>/decisions.md`):** Living append only registry with a scannable top index table followed by full chronological `DEC-NNN` entries (seeded from `templates/decisions.template.md`).
* **Per Release Delta (`v<VERSION>/readme.md`):** Every release folder includes a concise `## Decisions (Why X over Y)` section summarizing any `DEC-NNN` entries introduced or superseded in that version (or explicitly stating `No architectural decisions in this release.`).

### 9.2 Mandatory Fields per `DEC-NNN` Entry

Every decision record MUST include all seven structural components so both humans and `validate-release-docs.cjs` can parse and verify it:

1. **`Status`:** `Accepted`, `Superseded by DEC-MMM (vX.Y.Z)`, or `Deprecated`.
2. **`Context`:** Technical drivers, scale limits, compatibility constraints, or user requirements forcing a choice.
3. **`Chosen` (X):** Exact technology, data model, protocol, or UX pattern adopted and how it resolves the drivers.
4. **`Rejected` (Y, Z):** Named alternatives seriously evaluated, with honest pros, cons, and concrete rejection reasons (e.g. cold start latency, licensing lock in, failure domain coupling).
5. **`Consequences`:** Explicit `Good, because:` wins AND `Bad, because:` tradeoffs accepted.
6. **`Confirmation`:** Concrete automated test, benchmark, or runtime probe verifying the choice performs as intended.
7. **`Revisit Trigger`:** Quantifiable threshold (e.g. p99 latency > 200 ms, dataset > 1M rows, downstream API deprecation) that signals when Y should be re evaluated.

### 9.3 When to Capture Decisions

* Adopting, replacing, or removing a database, queue, auth provider, build toolchain, or core framework.
* Choosing a persistence format, API wire contract, state machine topology, or caching/consistency strategy.
* Trading security, accuracy, latency, offline support, or UX ergonomics against shipping complexity.
* Intentionally accepting technical debt or deferring a refactor under a concrete timeline or metric trigger.

## 10. Living Page Map, Disclosure Interview and Operational Blast Radius

The **Living Page Map (`page-map.md`)** answers five mission critical questions in one version controlled place: **what the app does**, **every screen and route it exposes**, **what it connects to**, **what breaks (and what keeps working) when any piece goes down**, and **how an operator validates health and navigates around an outage**. Seed from `templates/page-map.template.md`.

### 10.1 Disclosure Tier Interview (Mandatory for Public Repos)

Detailed infrastructure maps can accidentally leak internal topology when pushed to open source or public repositories. Agents MUST interview the user before writing `page-map.md` and enforce the selected disclosure tier:

* **Prompt:** *"Is this project destined for a public repository or an internal/private repository? How much infrastructure detail (endpoints, internal service names, operational bypasses) should be exposed in `page-map.md` versus abstracted or kept in a gitignored `page-map.local.md` overlay?"*
* **`public-safe` (Default for public repositories):**
  * Include application behavior, user routes, functional capabilities, abstract dependency roles (e.g. `Primary Database`, `Identity Provider`), environment variable **key names** from `.env.example` only, conceptual Mermaid topology, user visible blast radius symptoms, safe health probe patterns, and conceptual degradation behavior.
  * Strictly FORBIDDEN: private RFC1918 IP addresses (`10.x`, `192.168.x`, `172.16-31.x`), internal DNS suffixes (`.internal`, `.corp`, `.local`), OS home paths, customer names, organization slugs, admin debug bypass secrets, or credential values.
* **`internal-team` (Private team repositories):**
  * Permits logical internal service names, queue topics, non secret cluster regions, and internal runbook commands alongside public-safe guarantees. Credentials, live tokens, and personal OS paths remain strictly forbidden across every tier.
* **`local-ops` (Split overlay pattern):**
  * Commit the scrubbed `public-safe` `page-map.md` to git and maintain team specific hostnames, dashboard links, and staging commands inside a gitignored `page-map.local.md` file stored locally beside it.

### 10.2 Six Mandatory Sections of `page-map.md`

1. **`1. Application Overview`:** Plain language purpose, core actors/personas, primary entry points, and a conceptual Mermaid flowchart showing end to end request and data paths.
2. **`2. Page and Surface Inventory`:** Complete table of routes, screens, views, CLI modes, or endpoints (`Surface / Route`, `Purpose and User Job`, `Access Tier`, `Upstream Dependencies`, `Capture Slot` linking directly to `routes.json`).
3. **`3. Connections and Integration Registry`:** Every database, auth provider, cache, queue, hardware device, webhook, and third party API annotated with `Direction and Protocol`, `Data Exchanged`, `Config Key` (referencing `.env.example` key names only), and `Criticality`:
   * **`P0 Hard`:** Outage halts core user journeys or corrupts state without fail closed behavior.
   * **`P1 Degraded`:** Core app remains usable with slower responses or disabled secondary panels.
   * **`P2 Optional`:** Telemetry, background analytics, or convenience enhancements that fail silently or asynchronously.
4. **`4. Blast Radius and Failure Matrix`:** Every `P0 Hard` and `P1 Degraded` connection in Section 3 MUST have an explicit row mapping `Affected Pages and Flows` (both what breaks AND what remains online), `User Visible Symptom`, `Data and Integrity Risk`, and `Graceful Degradation` mode.
5. **`5. Validation and Health Probes`:** Enforce the **silence is not health** principle. Provide exact runnable health check commands, endpoint probes, expected healthy response shapes, AND the fault isolation error signature that proves the component failed cleanly without cascading.
6. **`6. Degraded Mode Navigation and Recovery`:** Step by step immediate operator workarounds (env flags, fallback routes, manual bypass flows), post outage safe recovery replay sequence (verify green probes twice before re enabling normal routing), and measurable rollback criteria back to the prior immutable release `v<PREV>`.

### 10.3 Automated Document Validation Gate (Fail Closed)

Run the built in schema, blast radius completeness, and leak scanner before cutting any commit:

```bash
node .skills/changelog-plus/scripts/validate-release-docs.cjs \
  --release-dir project_details/changelog/v1.2.3 \
  --decisions project_details/changelog/decisions.md \
  --page-map project_details/changelog/page-map.md \
  --disclosure public-safe
```

The validator asserts non zero exit code on missing `DEC` fields, `P0`/`P1` connections missing from the Blast Radius matrix, missing page map sections, OS path or credential leaks, or private IPs / internal domains under `public-safe`.

* **Architectural Compliance**: When synthesizing or scaffolding project code, align generated components with Code Scaffold architectural specification standards.
