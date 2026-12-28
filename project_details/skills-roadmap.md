# Skills Maintenance & Modernization Roadmap

Tracks remaining low-hanging-fruit hygiene, gatekeeper hardening, and thin-skill modernization opportunities identified during the 2026-12-19 audit across all 75 skills.

## Completed (Bundles 1, 2 & 4 Partial)

* **Node.js 24 GitHub Actions Sweep:** Upgraded `.github/workflows/release.yml`, `.github/workflows/publish-npm.yml`, `.github/workflows/issue-triage.yml`, plus `.skills/github` (v10), `.skills/playwright` (v7), `.skills/quarto` (v4), and `.skills/xcross` (v3) to Node.js 24-native action majors.
* **Text Corruption & Orphaned Frontmatter Cleanup:** Fixed newline-corrupted `npm` commands and Node 20 guidance in `.skills/node` (v6), fixed control-character escapes (`resend.md`, `to`, `from`) in `.skills/resend` (v4), and stripped orphaned duplicate frontmatter headers from `.skills/clerk` (v5), `.skills/resend` (v4), `.skills/supabase` (v4), `.skills/upstash` (v5), `.skills/vercel` (v6), and `.skills/website-deploy-linux` (v9).
* **Core Skill Modernization Wave (v7.58.0 Bundle):**
  * `.skills/cad-tools` (`v20`): Replaced heuristic Alien Meter with real iterative Q4 SIMP topology optimization, rebuilt 5-station 3D Part Studio with real binary STL/3MF/OBJ exports, multi-format `cad_intake.py`, live `workbench_server.py`, 25 printer profiles, and mandatory Joint Retention, Fastening & Adhesion Gate + 3-step Fit Test Coupon STL.
  * `.skills/supabase` (`v5`): Added `scripts/supabase_auditor.py` (RLS, `initPlan`, `SECURITY DEFINER`, unindexed FK, destructive SQL, client secret leak checks), `references/RLS_PATTERNS.md`, interactive Schema & RLS Policy Studio (`hasSandbox: true`), and `.env` hygiene.
  * `.skills/terraform` (`v4`): Added `scripts/tf_auditor.py` (HCL security + `tfplan.json` blast-radius checker), `references/MODERN_IAC_PATTERNS.md`, and interactive Plan & Blast-Radius Studio (`hasSandbox: true`).
  * `.skills/react-modernization` (`v3`): Removed deprecated `forwardRef` guidance, fixed `validatons` typo, added `scripts/react_audit.py`, `references/REACT19_MIGRATION.md`, and interactive React 19 Pattern Playground (`hasSandbox: true`).
  * `.skills/marp` (`v4`): Added `scripts/marp_lint.py` (16:9 overflow linter + standalone HTML deck export), `references/THEMES.md`, and interactive 16:9 Live Slide Studio (`hasSandbox: true`).

## Track A: Skill Metadata & Contract Hygiene (Bundle 3)

### 1. Stale `SKILL.md` Frontmatter `version:` Fields (3 Skills)
* `cad-tools`: frontmatter reports `16` vs `meta.json` `19`
* `ghostimprint`: frontmatter reports `6` vs `meta.json` `7`
* `tui-tools`: frontmatter reports `8` vs `meta.json` `9`

### 2. `Architectural Compliance` Directive Standardization (6 Skills)
* **Missing directive (4):** `artemis`, `mxc`, `open-weight-warden`, `tv-hacking`
* **Duplicate directive (2):** `ui-primitives`, `xcross` (note: `ghostimprint` references the term once in spec prose plus once as the required directive)

### 3. `meta.json` vs `skill-manifest.json` Description Drift (13 Skills)
* Align `description` identically across `meta.json` and `skill-manifest.json` for: `agentwire`, `artemis`, `cad-tools`, `cadence`, `firebase`, `floorplan-architect`, `mechanica`, `mxc`, `nexus-rsi`, `open-weight-warden`, `proxmox`, `sentinel-strike`, `ui-primitives`.

### 4. Stale `sandbox/index.html` Version Badges (33 Remaining Skills)
* Remaining mismatches after Bundles 1 & 2: `a2a` (v1 vs v2), `a2ui` (v1 vs v2), `ansible` (v2 vs v3), `code-scaffold` (v6 vs v8), `codebase-memory-mcp` (v1 vs v3), `cybersecurity-toolkit` (v7 vs v9), `firebase` (v5 vs v8), `firecrawl` (v2 vs v4), `hyperframes` (v2 vs v4), `lingo` (v4 vs v5), `marp` (v2 vs v3), `mcp-generator` (v3 vs v5), `mobile-pwa` (v1 vs v2), `officecli` (v1 vs v2), `open-design` (v2 vs v4), `opencli` (v2 vs v3), `playcanvas-editor` (v2 vs v4), `playcanvas-engine` (v2 vs v4), `playcanvas-supersplat` (v2 vs v4), `privacy-policy` (v5 vs v7), `proxmox` (v1 vs v4), `quiver` (v1 vs v3), `react-modernization` (v1 vs v2), `revealjs` (v2 vs v3), `rust` (v1 vs v2), `seo-geo-aeo-auditor` (v2 vs v6), `smart-home` (v1 vs v4), `stealth-browser` (v4 vs v6), `telegram` (v2 vs v3), `terraform` (v2 vs v3), `trackio` (v2 vs v4), `tui-tools` (v6 vs v9), `ui-primitives` (v4 vs v8).
* Note: Bundle these opportunistically as each skill is bumped, or execute in a single dedicated badge-sync pass.

### 5. Gatekeeper Hardening (`project_details/playbooks/verify_skills.js`)
Add automated assertions so resolved defects cannot regress:
* Reject ASCII control characters (`[\x00-\x08\x0B\x0C\x0E-\x1F]`) in `SKILL.md`.
* Reject orphaned `name:` / `description:` frontmatter blocks inside `SKILL.md` bodies.
* Validate `SKILL.md` frontmatter `version:` equals `meta.json` `version` whenever present.
* Validate `meta.description === manifest.description`.
* Validate `sandbox/index.html` header badge (`>vN</span>`) equals `meta.json` `version` when present.
* Reject deprecated Node.js 20 GitHub Action pins in skill workflow YAML templates (`actions/checkout@v1..v4`, `actions/setup-node@v1..v4`, `actions/upload-artifact@v1..v4`, `actions/github-script@v1..v7`, legacy `docker/*` majors).

## Track B: Thin Core Stack Skill Modernization (Bundle 4)

Prioritize expanding `<80`-line skills with current CLI/SDK patterns, troubleshooting playbooks, security guardrails, and modular `references/`:

* **High Priority (Core App Stack):**
  * `telegram` (38 lines)
  * `clerk` (44 lines)
  * `upstash` (44 lines)
  * `resend` (46 lines)
  * `firecrawl` (48 lines)
  * `supabase` (48 lines)
  * `vercel` (68 lines)
  * `node` (78 lines)
* **Medium Priority (Infrastructure & Docs):**
  * `open-design` (48 lines)
  * `marp` (51 lines)
  * `officecli` (52 lines)
  * `codebase-memory-mcp` (56 lines)
  * `excalidraw` (56 lines)
  * `mermaid` (59 lines)
  * `terraform` (72 lines)
  * `ansible` (74 lines)
* **Specialized / Creative Tools:**
  * `playcanvas-supersplat` (49 lines), `playcanvas-editor` (53 lines), `trackio` (55 lines), `p5js` (59 lines), `tldraw` (62 lines), `playcanvas-engine` (69 lines), `manim` (70 lines).
