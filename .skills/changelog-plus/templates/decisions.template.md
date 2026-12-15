# Architectural Decision Ledger

**Ledger Policy:** Append only. Published `DEC` entries are never edited or deleted after release. If a choice changes in a later version, append a new `DEC` record and mark the superseded record status as `Superseded by DEC-MMM (vX.Y.Z)`.

## Decision Index

| ID | Release | Title | Status | Chosen (X) | Rejected (Y) | Revisit Trigger |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DEC-001` | `v0.1.0` | Append only local release ledger beside versioned assets | Accepted | Markdown ADR ledger in changelog root | Unstructured commit messages or external wiki | Team size exceeds 20 contributors requiring multi repo ADR federation |

## Decision Entries

### DEC-001: Append only local release ledger beside versioned assets

* **Status:** Accepted
* **Release:** `v0.1.0`
* **Date:** `YYYY-MM-DD`
* **Context:** Releases previously shipped code and screenshots without recording why one architecture, dependency, or UX path beat the rejected alternatives. Future maintainers repeatedly re litigated closed choices.
* **Chosen:** Store versioned ADR records inside `decisions.md` in the changelog root alongside per release `readme.md` deltas.
* **Rejected:** Relying on scattered pull request comments or external team wikis. PR threads drift away from the codebase and external wikis require separate permissions and sync steps.
* **Consequences:**
  * Good, because: Every shipped release carries durable architectural rationale directly next to its code and visual proof inside git.
  * Bad, because: Release interviews take two extra minutes before cutting a version tag.
* **Confirmation:** Run `node .skills/changelog-plus/scripts/validate-release-docs.cjs --decisions decisions.md` in release verification and confirm every shipped version links at least one `DEC` entry or an explicit no decision attestation.
* **Revisit Trigger:** Revisit if engineering splits into more than five independent repositories that need centralized cross repo ADR search.
