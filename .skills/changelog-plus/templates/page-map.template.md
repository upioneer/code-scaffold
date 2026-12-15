# Living Operational Page Map and Blast Radius Runbook

**Last Updated Release:** `v0.1.0`
**Disclosure Tier:** `public-safe`
**Note on Public Repositories:** Under `public-safe`, omit internal IPs, private hostnames, customer identifiers, org slugs, internal dashboards, and credential values. Place restricted internal topology notes in a gitignored `page-map.local.md` overlay.

## 1. Application Overview

Describe what the application does in plain language, primary user personas, core business flows, and primary entry points.

```mermaid
flowchart LR
    U["User Browser or Client"] -->|"HTTPS"| APP["Web Application Shell"]
    APP -->|"SQL over TLS"| DB["Primary Database"]
    APP -->|"HTTPS API"| AUTH["Identity Provider"]
    APP -.->|"Cached Read"| CACHE["Edge Cache"]
```

## 2. Page and Surface Inventory

| Surface or Route | Purpose and User Job | Access Tier | Upstream Dependencies | Capture Slot |
| :--- | :--- | :--- | :--- | :--- |
| `/` | Landing entry and health banner | Public | `Web Shell` | `splash` |
| `/app` | Primary workspace and live workflow | Authenticated | `Primary Database`, `Identity Provider`, `Edge Cache` | `main` |
| `/app/export` | Final confirmation and generated report output | Authenticated | `Primary Database` | `final` |

## 3. Connections and Integration Registry

List every downstream service, database, queue, webhook, or external API. Reference environment keys by name from `.env.example` only; never record live secrets or internal IP addresses.

| Component | Direction and Protocol | Data Exchanged | Config Key | Criticality |
| :--- | :--- | :--- | :--- | :--- |
| `Primary Database` | Outbound TLS SQL | Application entities and audit records | `DATABASE_URL` | `P0 Hard` |
| `Identity Provider` | Bidirectional OIDC HTTPS | Session tokens and user claims | `AUTH_ISSUER_URL` | `P0 Hard` |
| `Edge Cache` | Outbound TLS RESP | Precomputed view projections | `REDIS_URL` | `P1 Degraded` |

## 4. Blast Radius and Failure Matrix

Every `P0 Hard` and `P1 Degraded` connection above MUST appear in this matrix detailing exactly what breaks, what stays operational, and what data risk exists.

| Component | Affected Pages and Flows | User Visible Symptom | Data and Integrity Risk | Graceful Degradation |
| :--- | :--- | :--- | :--- | :--- |
| `Primary Database` | `/app`, `/app/export` writes and reads fail; `/` landing remains online | HTTP 503 maintenance banner on workspace actions | Zero writes committed; client retries are idempotent | Serve static `/` landing plus read only status notice |
| `Identity Provider` | New logins and token refresh on `/app`; existing sessions remain valid until expiry | Sign in button shows provider unavailable notice | No orphan sessions; refresh fails closed | Allow in flight JWT sessions until natural TTL expiry and show manual retry countdown |
| `Edge Cache` | Slower initial page loads on `/app` | P95 latency rises from 120 ms to 450 ms; all actions still succeed | None; database remains canonical store | Bypass cache reads directly to `Primary Database` with request coalescing |

## 5. Validation and Health Probes

Positive verification rules: silence is not health. Every critical component requires an explicit probe command or check and a documented healthy response plus fault isolation signal.

* **`Primary Database`:** Run `node scripts/health-check.cjs --target db` against local or staging endpoint; expect JSON `{ "status": "ok", "latency_ms": < 50 }`. On failure, error log contains `ECONNREFUSED` or connection pool timeout while `/` static shell still returns `200 OK`.
* **`Identity Provider`:** Request `$AUTH_ISSUER_URL/.well-known/openid-configuration` via curl; expect `200 OK` with valid JWKS endpoint URI. On failure, callback handler logs `OIDC_DISCOVERY_FAILED` without throwing unhandled promise rejections.
* **`Edge Cache`:** Check `/healthz/cache` endpoint or run cache probe script; expect `CACHE_HIT` or clean `CACHE_BYPASS` metric increment. On timeout, breaker opens after 3 consecutive misses.

## 6. Degraded Mode Navigation and Recovery

Document immediate operator workarounds, safe bypasses, recovery replay steps, and rollback criteria to restore service quickly during partial or full outages.

* **Immediate Workarounds and Bypasses:**
  * If `Edge Cache` fails or stalls, set `CACHE_BYPASS=true` in runtime environment to route workspace queries directly to `Primary Database`.
  * If `Identity Provider` login endpoint degrades, surface read only public status page at `/` and queue user retry prompts until JWKS discovery stabilizes.
* **Recovery Replay Sequence:**
  1. Confirm underlying dependency health using the Section 5 positive probes (`200 OK` with latency inside threshold for 2 consecutive checks).
  2. Disable temporary `CACHE_BYPASS=true` override and warm hot keys via scheduled warmup job.
  3. Re run smoke verification across `splash`, `main`, and `final` routes before closing incident.
* **Rollback Criteria:** If a new release triggers sustained `P0 Hard` connection errors exceeding 2% for 5 minutes or breaks authentication flow, roll back binary or deployment to the previous immutable release folder (`v<PREV>`).
