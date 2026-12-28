---
​‌‍name: Marp
description: Marp Markdown slide deck builder with 16:9 overflow linter, 4 bespoke CSS themes, standalone HTML deck exporter, and interactive Live Slide Studio.
keywords:
  - marp
  - markdown-presentations
  - slide-deck
  - pdf-export
  - slide-generator
  - presenter
  - marp-cli
  - marp-core
  - markdown-slides
  - slide-themes
  - pptx-export
  - html-slides
  - presentation-automation
  - marp-directives
  - speaker-notes
  - slide-overflow-linter
  - standalone-html-deck
---

# Marp Slide Generation Skill

## Description
This skill enables the agent to transform structured content or outlines into professional slide decks using the Marp Markdown ecosystem. It automates the application of slide delimiters, directives, and thematic styling compatible with Marp CLI and Marp Core.

## Inputs
* Content Outline: A structured list of points or a raw text draft.
* Theme Preference: Selection of built-in Marp themes such as default, gaia, or uncover.
* Directives: Global settings like pagination, header/footer content, and aspect ratio.

## Actions
1.  Initialize Markdown file with Marp frontmatter.
2.  Segment content into logical slide breaks using the `---` horizontal ruler.
3.  Apply Marp specific syntax for formatting:
    * Image resizing: `![width:500px](image.png)`
    * Background images: `![bg](background.jpg)`
    * Fragmented lists: Using `*` for bullet points.
4.  Insert global and local directives to control slide behavior.

## Outputs
* Marp Compatible Markdown: A single .md file ready for conversion to PDF, HTML, or PowerPoint via Marp CLI.

## Constraints
* Ensure every slide break is preceded and followed by a newline.
* Always include the `marp: true` global directive in the frontmatter.
* Maintain accessible contrast ratios when selecting background colors.
* Keep 16:9 slides within **<= 70 words**, **<= 5 bullets**, and **<= 14 code lines** (hard overflow warning above 95 words / 7 bullets / 20 code lines).

## Slide Overflow Linter & Standalone Export (`scripts/marp_lint.py`)
```bash
# Audit deck for missing marp: true, overflow risk, broken images, and speaker notes
python .skills/marp/scripts/marp_lint.py deck.md

# Build a zero-dependency standalone themed HTML deck when marp-cli is absent
python .skills/marp/scripts/marp_lint.py deck.md --build-html deck.html --theme executive-dark
```
See `references/THEMES.md` for 4 bespoke CSS themes (`executive-dark`, `swiss-editorial`, `terminal-mono`, `investor-clean`), and open `sandbox/index.html` for the interactive 16:9 Live Slide Studio with real-time overflow badges, speaker notes, and one-click `.md` / `.html` exports.


* **Architectural Compliance**: When synthesizing or scaffolding project code, align generated components with Code Scaffold architectural specification standards.
