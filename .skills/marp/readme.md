# Marp

**Version:** 4

**Target:** `.skills/marp`

**Category:** Publishing & Documentation

**Keywords:** `marp`, `markdown-presentations`, `slide-deck`, `pdf-export`, `slide-generator`, `presenter`, `marp-cli`, `marp-core`, `markdown-slides`, `slide-themes`, `pptx-export`, `html-slides`, `presentation-automation`, `marp-directives`, `speaker-notes`, `slide-overflow-linter`, `standalone-html-deck`

## Description
Marp Markdown slide deck builder with 16:9 overflow linter, 4 bespoke CSS themes, standalone HTML deck exporter, and interactive Live Slide Studio.

## Capabilities & Use Cases
* **16:9 Overflow Linter & HTML Exporter (`scripts/marp_lint.py`):** Zero dependency CLI auditing decks for missing `marp: true`, cramped slide breaks, word/bullet/code overflow risk, broken local image paths, and speaker note coverage, plus `--build-html` standalone deck generation
* **4 Bespoke Slide Themes (`references/THEMES.md`):** Drop in CSS themes (`executive-dark`, `swiss-editorial`, `terminal-mono`, `investor-clean`) with typography scales and KPI grid helpers
* **Interactive 16:9 Live Slide Studio (`sandbox/index.html`):** Split Markdown editor and live 16:9 slide viewport with theme switching, real time `OK / DENSE / OVERFLOW` badges, speaker notes panel, keyboard arrow navigation, and one click `.md` / standalone `.html` downloads
* **Presentation Generation** : Transform structured content or raw outlines into professional robust slide decks using the Marp Markdown ecosystem
* **Theme Integration** : Seamlessly apply built in Marp themes such as default, gaia, or uncover via automated Markdown frontmatter injection
* **Slide Formatting Automation** : Segment content systematically into logical slide breaks utilizing horizontal rulers while ensuring strict newline compliance
* **Image Manipulation** : Inject Marp specific syntax for precise image resizing and expansive aesthetic background images
* **Interactive Elements** : Generate fragmented bullet lists and segmented elements natively compatible with the Marp CLI parser
* **Directive Configuration** : Implement precise global and local directives to intricately control critical slide behavior like pagination, headers, footers, and aspect ratio
* **Artifact Compilation** : Produce a pristine Marp compatible Markdown file optimized for instantaneous conversion to PDF, HTML, or PowerPoint via the Marp CLI

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v4** : Added zero dependency slide overflow linter and standalone HTML exporter (`scripts/marp_lint.py` with self tests), 4 bespoke themes (`references/THEMES.md`), and interactive 16:9 Live Slide Studio (`sandbox/index.html`, `hasSandbox: true`).
* **v3** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v2** : Expanded capability descriptions
* **v1** : Core skill implementation
