# Release v[VERSION]

**Release Date:** `YYYY-MM-DD`
**Semver Scope:** Minor (+0.1.0) | Major (+1.0.0) | Patch (+0.0.1)
**Disclosure Tier:** `public-safe`

## Summary of Changes

* **Feature or Change 1:** Summarize what shipped cleanly without implementation leaks.
* **Fix or Improvement 2:** Describe user visible behavior or reliability improvement.

## Visual Proof

![Application Demo](demo.gif)

![Splash Screen](demo_splash.png)

![Main View](demo_main.png)

![Final State](demo_final.png)

## Decisions (Why X over Y)

Full history lives in [`../decisions.md`](../decisions.md). Include either new `DEC` entries introduced in this release or an explicit no decision attestation:

* **`DEC-NNN` Title (`v[VERSION]`):**
  * **Status:** Accepted
  * **Context:** Why this choice arose in this release.
  * **Chosen:** Option X and why it satisfies the drivers.
  * **Rejected:** Option Y (and Z) plus concrete rejection rationale.
  * **Consequences:** Good, because ... Bad, because ...
  * **Revisit Trigger:** Threshold or condition that triggers re evaluation.

## Page Map and Blast Radius Delta

Full living system topology and runbook live in [`../page-map.md`](../page-map.md).

* **Surfaces Added or Changed:** Note any new or updated routes and views (`splash`, `main`, `final`, or additional screens), or state `No route or screen changes.`
* **Connections Added or Changed:** Note any new upstream/downstream integrations (`P0 Hard`, `P1 Degraded`, `P2 Optional`) and confirm Blast Radius plus Section 5 probes were updated, or state `No integration changes.`
* **New Failure Modes and Workarounds:** Summarize any newly introduced degraded mode bypasses or validation checks.

## Verification and Sanitization

* Media byte scan and visual inspection completed with zero leaked usernames, local paths, tokens, or private endpoints.
* Document validation gate executed: `node .skills/changelog-plus/scripts/validate-release-docs.cjs --release-dir project_details/changelog/v[VERSION] --decisions project_details/changelog/decisions.md --page-map project_details/changelog/page-map.md`
