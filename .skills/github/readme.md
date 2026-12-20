# GitHub

**Version:** 10

**Target:** `.skills/github`

**Category:** DevOps & Infrastructure

**Keywords:** `github`, `git`, `issue-templates`, `issue-forms`, `triage`, `definition-of-ready`, `github-actions`, `node24-actions`, `docker-publish`, `cicd`, `pull-requests`, `releases`, `repo-management`, `gh-cli`, `branch-protection`, `codeowners`, `dependabot`, `release-tagging`, `workflow-automation`

## Description
GitHub repository management, Node.js 24-native GitHub Actions CI/CD blueprints and workflow audits, structured issue intake forms, .env-based identity, and pre-commit hygiene.

## Capabilities & Use Cases
* Enforces automated `.env` self-healing by injecting missing GitHub credentials (`GITHUB_USER`, `GITHUB_EMAIL`, `GITHUB_REMOTE_URL`, `GITHUB_VISIBILITY`, `GITHUB_BRANCH`) directly into the project configuration.
* Defends local environments against credential leaks by rigorously validating `.gitignore` implementations.
* Provisions and enforces structured GitHub Issue Forms (YAML based intake forms) across bug reports and feature requests, with comprehensive cross-platform environments covering Windows, Linux, macOS, iOS, and Android to guarantee reproducible diagnostic context.
* Disables unstructured blank issues via `config.yml` gatekeeping while cleanly directing community queries to GitHub Discussions.
* Implements Definition of Ready (DoR) triage protocols, mandating strict triage labels (`needs-triage`), scope boundaries, and verifiable acceptance criteria checklists.
* Automates issue triage and labeling workflows via GitHub Actions and GitHub Script automation.
* Enforces Node.js 24-native GitHub Actions pins across all scaffolded and audited workflows via a live-verified 22-action pin matrix, eliminating `Node.js 20 is deprecated` runner warnings off the jump.
* Provides a mandatory pre-commit GitHub Actions workflow audit gate scanning `.github/workflows/*.yml` and `*.yaml` for deprecated Node.js 20 tags (including `actions/setup-node@v4`, `actions/checkout@v4`, `actions/upload-artifact@v4`, `actions/github-script@v7`, and legacy Docker action majors) and remediating them before pushing.
* Ships complete Node.js 24-native CI/CD pipeline blueprints for web/Node deploys (`deploy.yml`), multi-arch Docker Build and Publish (`docker-publish.yml` with BuildKit GHA cache), Android (Gradle assembly, unit tests, linting), iOS (Xcodebuild test matrix, SwiftPM resolution, simulator execution), and automated issue triage (`issue-triage.yml`).
* Analyzes local vs remote git statuses to gracefully halt and handle edge-case mismatches (diverging branches, rebasing, forced resets).
* Mandates aggressive pre-commit code hygiene by executing language-specific formatters (e.g., `cargo fmt`, `clippy`, and `test`) to prevent CI/CD pipeline failures.
* Validates aesthetic repository presentation by demanding rich metadata badges in the root `README.md`.
* Executes safe authentication and push procedures while wrapping the operation in background subagent polling.
* Generates versioned, immutable documentation walkthroughs with screenshot capabilities before committing, bundled into the same atomic release commit.
* Presents a mandatory pre-push verification summary (commit SHA, tag, remote, tests, build, fork audit, server state) and pauses for explicit authorization, including release tag creation and tag push.
* Enforces strict UI documentation protocols and semantic versioning structures across the `project_details/changelog/` directory.

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v10** : Added mandatory Node.js 24-native GitHub Actions pin matrix (22 verified actions), pre-commit `.github/workflows/` Node 20 deprecation audit gate, Node 24-native `docker-publish.yml` multi-arch blueprint, and upgraded `deploy.yml`, `android.yml`, `ios.yml`, and `issue-triage.yml` to Node.js 24-native majors (`actions/checkout@v7`, `actions/setup-node@v7`, `actions/upload-artifact@v7`, `actions/github-script@v9`, `actions/setup-java@v6`, `gradle/actions/setup-gradle@v6`, `docker/*` v4/v6/v7).
* **v9** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v8** : Introduced structured YAML Issue Forms intake (.github/ISSUE_TEMPLATE/) with cross-platform targets including iOS and Android, blank issue suppression (config.yml), Definition of Ready (DoR) triage gatekeeping, automated issue triage workflow reference, and mobile CI/CD pipeline blueprints for Android and iOS
* **v7** : Skill owns the CI workflow reference and GitHub configuration outright replacing retired deploy.yml and github.md artifacts, with scaffold time .env key seeding
* **v6** : Two gate release authorization with pre-push verification summary, release tag handling, pre-commit release verification, walkthrough before commit ordering, and defect root cause plus resolution pattern
* **v5** : Expanded capability descriptions
* **v4** : Added CI/CD pipeline validation step, mandating the use of a background subagent polling at 30 second intervals.
* **v3** : Add code hygiene step to github skill workflow
* **v2** : Feat(github): merge github.md into skill with .env based config
* **v1** : Update firebase and github skill configurations
