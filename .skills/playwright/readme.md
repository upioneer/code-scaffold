# Playwright Plus

**Version:** 7

**Target:** `.skills/playwright`

**Category:** Web Automation & Scraping

**Keywords:** `playwright`, `browser-automation`, `e2e-testing`, `mobile-viewports`, `layout-overflow`, `visual-qa`, `yaml-workflows`, `run-recording`, `browser-testing`, `cross-browser`, `screenshot-testing`, `trace-viewer`, `headless-chromium`, `test-automation`, `responsive-testing`

## Description
Browser automation and end to end testing with Playwright

## Capabilities & Use Cases
* **Intelligent Dev Server Detection**: Automatically queries and targets active local development environments before initiating headless or visible test suites.
* **Declarative Workflow Orchestration**: Authors strict, parseable YAML workflows (modeled on the SkillForge Swamp Protocol) rather than executing opaque javascript scripts, guaranteeing deterministic execution and zero-trust boundaries.
* **Mobile Viewport & Overflow Testing**: Automatically asserts zero horizontal overflow and rendering integrity across mobile (iPhone 14, Pixel 7), tablet (iPad), and desktop viewports via `scripts/test-responsive.js`.
* **Responsive Visual Validation**: Executes automated multi-viewport regression tests (Mobile/Desktop) and captures timestamped full-page screenshots.
* **Complex State Testing**: Automates and verifies deep application states including multi-step login flows, persistent cookie banners, and dynamic form submissions.
* **Network & DOM Diagnostics**: Scans and parses the DOM to aggressively validate HTTP status codes across all anchor links to detect dead pathways.
* **Custom Header Injection**: Spoofs or enforces custom HTTP headers (e.g. `X-Automated-By`) to bypass bot protections or request LLM-optimized backend payloads.
* **Real YAML Workflow Dispatcher**: Executes declarative workflows through `workflows/run.cjs` against a strict method allowlist, with environment and base URL substitution and zero arbitrary code evaluation.
* **Run Recording**: Job level `record` blocks capture full run video with optional ffmpeg conversion to gif for release evidence.

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v7** : Upgraded CI workflow example in API_REFERENCE.md to Node.js 24-native actions/checkout@v7 and actions/setup-node@v7 with node-version 24.
* **v6** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v5** : Renamed to Playwright Plus. Added the real declarative workflow dispatcher (`workflows/run.cjs`) with strict method allowlist, job level run recording with gif conversion, and a maintained selftest.
* **v4** : Added automated mobile responsive viewport validation and overflow checker (`scripts/test-responsive.js`).
* **v3** : Massive rewrite adhering to the SkillForge Declarative Workflow mandate. The agent now orchestrates browser automation by authoring rigid YAML workflows (with CEL expression injection for zero-trust secrets) instead of raw Javascript scripts.
* **v2** : Expanded capability descriptions
* **v1** : Add Playwright skill and update documentation to v2.7.0
