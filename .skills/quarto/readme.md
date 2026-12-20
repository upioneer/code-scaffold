# Quarto Scientific Publishing

**Version:** 4

**Target:** `.skills/quarto`

**Category:** Publishing & Documentation

**Keywords:** `quarto`, `scientific-publishing`, `computational-notebooks`, `r-python-julia`, `dashboards`, `academic-docs`, `quarto-books`, `quarto-websites`, `jupyter-notebooks`, `reproducible-research`, `executable-documents`, `scientific-writing`, `observable-js`, `pdf-latex`, `technical-reports`

## Description
A comprehensive automation skill for Quarto, the open source scientific and technical publishing system built on Pandoc. It empowers agents to dynamically weave together narrative text and code to produce elegantly formatted HTML, PDF, Word, ePub, Reveal.js slides, and interactive dashboards.

## Capabilities & Use Cases
* **Polyglot Code Execution** : Seamlessly orchestrates Python, R, Julia, and Observable JS within a single markdown document to generate dynamic computational narratives.
* **Complex Artifact Generation** : Compiles structured markdown into beautiful interactive websites, academic books, scientific manuscripts, and data dashboards.
* **Automated Data Pipelines** : Enables agents to act as autonomous data scientists by generating analytical notebooks (`.qmd`), executing the embedded computational cells, and exporting the final rendered artifacts for the user.
* **Curated CI/CD Integration** : Bundled with zero configuration GitHub Actions workflow templates to instantly deploy Quarto websites and books to GitHub Pages.
* **Observable JS Dashboards** : Scaffolds interactive client side data dashboards without requiring a backend server, utilizing the Quarto dashboard architecture.
* **Semantic Cross Referencing** : Automates the generation of complex academic cross references, citations, footnotes, and mathematical equations (via LaTeX/MathJax).

## Usage
Activate this skill when an agent needs to generate high fidelity data reports, build scientific documentation websites, scaffold interactive data dashboards, or publish computational notebooks using the Quarto CLI.

## Changelog
* **v4** : Upgraded templates/quarto-publish.yml to Node.js 24-native actions/checkout@v7.
* **v3** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v2** : Standardized ASCII art logo to uniform 6-line ANSI Shadow format.
* **v1** : Initial implementation of the curated Quarto skill, including CI/CD templates and AI optimized workflow instructions.
