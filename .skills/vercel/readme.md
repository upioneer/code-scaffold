# Vercel Deployment Routine

**Version:** 6

**Target:** `.skills/vercel`

**Category:** DevOps & Infrastructure

**Keywords:** `vercel`, `edge-deployments`, `nextjs-hosting`, `serverless-functions`, `domain-management`, `vercel-cli`, `preview-deployments`, `environment-variables`, `edge-functions`, `nextjs-deployment`, `serverless-hosting`, `custom-domains`, `vercel-json`, `ci-deploy`, `zero-config-deploy`

## Description
Configuration and deployment routines for Vercel hosting.

## Capabilities & Use Cases
* **Optimization Matrix Integration:** Validates build configurations conform to the `vercel.json` serverless execution matrices
* **Edge Deployment Orchestration:** Coordinates builds and deployments globally across Vercel edge nodes via the CLI tool set
* **Security & Scope Enforcement:** Enforces strict caching boundaries and injects robust security headers for protected API scopes
* **Preflight Diagnostics:** Validates Vercel specific configuration presence (`VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`, and `vercel.json`) prior to runtime execution
* **Dynamic Routing:** Manages execution routing rules and proactively asserts live deployment URL success statuses

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v6** : Removed orphaned duplicate name and description frontmatter lines leaked into the SKILL.md body.
* **v5** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v4** : Skill owns the vercel.json deployment configuration reference, .env first checks with scaffold time key seeding, replacing the retired standalone artifact
* **v3** : Standardized ASCII art logo to uniform 6-line ANSI Shadow format.
* **v2** : Expanded capability descriptions
* **v1** : Introduce Clerk Auth, Upstash Redis, and Vercel Deployment skills and templates v3.7.0
