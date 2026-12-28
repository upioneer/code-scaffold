# Terraform

**Version:** 4

**Target:** `.skills/terraform`

**Category:** DevOps & Infrastructure

**Keywords:** `terraform`, `opentofu`, `infrastructure-as-code`, `hcl`, `aws-azure-gcp`, `state-management`, `terraform-modules`, `remote-state`, `plan-apply`, `cloud-provisioning`, `drift-detection`, `terraform-providers`, `iac-best-practices`, `multi-cloud`, `workspaces`, `blast-radius-audit`, `hcl-security`

## Description
Terraform and OpenTofu IaC provisioning, HCL security auditing, tfplan.json blast-radius analysis, modern state refactoring, OIDC CI, and interactive Plan Studio.

## Capabilities & Use Cases
* **HCL Security & Blast Radius Auditor (`scripts/tf_auditor.py`):** Zero dependency Python scanner detecting open sensitive ingress (`0.0.0.0/0` on SSH/RDP/DB), public bucket ACLs, disabled encryption, hardcoded credentials, missing `prevent_destroy`, and stateful `replace` / `destroy` traps in `tfplan.json`
* **Interactive Plan & Blast Radius Studio (`sandbox/index.html`):** Paste `tfplan.json` or `.tf` snippets to inspect color coded `CREATE` / `UPDATE` / `REPLACE` / `DESTROY` diffs, stateful blockers, security findings, and monthly cost estimates
* **Modern OpenTofu & Terraform Patterns (`references/MODERN_IAC_PATTERNS.md`):** Declarative `moved {}`, `import {}`, and `removed {}` refactoring, `ephemeral` secret values, S3 native `use_lockfile = true`, and Node.js 24 OIDC keyless GitHub Actions CI blueprints
* **Installation Verification:** Detects `terraform` or `tofu` binaries, verifies execution paths, and validates version compatibility
* **Directory Scaffolding:** Enforces strict best-practice directory structures including discrete files for `main.tf`, `variables.tf`, `outputs.tf`, `providers.tf`, and `terraform.tf`
* **HCLv2 Compliance & Formatting:** Generates strict HCLv2 code, explicitly defines provider constraints, utilizes variables instead of hardcoded strings, and automatically executes `terraform fmt`
* **Execution Orchestration:** Safely wraps core lifecycle commands (`init`, `plan`, `apply`, `validate`) with programmatic guardrails and explicit approval gates
* **State Management & Troubleshooting:** Exposes deep logging mechanisms (`TF_LOG`), orchestrates `terraform validate` dry-runs, and safely handles `.tfstate` lock resolution (`force-unlock`)

## Usage
This skill is built for the Code Scaffold engine. Please refer to the `SKILL.md` file inside this directory for the deep integration guidelines and agentic methodologies.

## Changelog
* **v4** : Added zero dependency HCL security and `tfplan.json` blast radius auditor (`scripts/tf_auditor.py` with self tests), `references/MODERN_IAC_PATTERNS.md` (S3 native lockfile, `moved`/`import`/`removed`, `ephemeral` secrets, Node.js 24 OIDC CI), and interactive Plan Studio (`sandbox/index.html`, `hasSandbox: true`).
* **v3** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v2** : Expanded capability descriptions
* **v1** : Add ansible and terraform skills, fix apps/packages deployment pathing
