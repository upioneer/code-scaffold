# Docker Sandboxes: Cloud Sandboxes, Schedules, `sbx move` & TypeScript SDK

This reference covers Docker Cloud Sandboxes (`sbx --cloud`, requiring `sbx` v0.45+ and a Docker Agentic Platform subscription), scheduled cloud runs (`sbx --cloud schedule`), migrating sandboxes between local and cloud (`sbx move`), and programmatic automation with the TypeScript SDK (`@docker/sandboxes`) and REST API.

## 1. Local vs. Cloud Comparison

| Dimension | Local Sandbox (`sbx`) | Cloud Sandbox (`sbx --cloud`) |
| :--- | :--- | :--- |
| **Compute** | Host hypervisor (macOS/WHP/KVM) | Docker-managed cloud microVMs (`linux/amd64`, `linux/arm64`) |
| **Workspaces** | Direct RW mount, `--clone`, or mountless | No host mounts; clone Git repos or transfer via `sbx --cloud cp` |
| **Hardware** | Supports GPU, USB, display, FUSE, nested virt | No host hardware passthrough or FUSE |
| **Ports** | Host loopback bindings (`host:sandbox`) | Public HTTPS URLs assigned per sandbox TCP port |
| **Secrets & Policy** | Local store + local/org governance (L4 & L7) | Separate `sbx --cloud secret` & `sbx --cloud policy` (L4 only, no L7 HTTP rules) |
| **MCP Servers** | Local MCP gateway (`sbx mcp add`) | Docker Agentic Platform account servers (`sbx --cloud mcp load`) |
| **Lifetime** | Persists until `sbx rm` | Default 1h TTL (`--ttl`, max 24h); `--on-timeout stop \| restart \| delete` |

## 2. Cloud CLI Operations (`sbx --cloud`)

### Compute Sizes & Naming
Cloud names must be 2 to 63 ASCII alphanumeric/hyphen characters (`default` is reserved). Supported CPU/memory pairs:

| Size Name | CPUs | Memory | Memory (MiB) |
| :--- | :--- | :--- | :--- |
| `micro` | 1 | 2 GiB | `2048` |
| `small` (default) | 2 | 4 GiB | `4096` |
| `medium` | 4 | 8 GiB | `8192` |
| `large` | 8 | 16 GiB | `16384` |
| `xl` | 16 | 32 GiB | `32768` |

### Daily Cloud Lifecycle Commands
```console
sbx --cloud diagnose
sbx --cloud secret set anthropic
sbx --cloud create --name cloud-app --cpus 4 --memory 8g \
  --platform linux/amd64 --ttl 2h --on-timeout stop \
  --allow-network github.com:443 claude
sbx --cloud exec cloud-app git clone https://github.com/org/repo.git /home/agent/workspace/repo
sbx --cloud attach cloud-app                 # Ctrl+\ detaches (customizable via --detach-keys)
sbx --cloud run --detach claude --name task  # headless background start
sbx --cloud run --rm claude                  # delete on exit
sbx --cloud ls
sbx --cloud inspect cloud-app --format json
sbx --cloud ttl +30m cloud-app               # extend TTL (max 24h from creation; pauses when stopped)
sbx --cloud stop cloud-app                   # preserves disk & memory, stops compute billing
sbx --cloud rm --force cloud-app
```

### Files, Ports, Volumes, Templates & Cloud SSH
* **File Transfer:** `sbx --cloud cp [-L] <src> <dst>` (does not preserve permissions, timestamps, empty directories, or symlinks without `-L` upload semantics).
* **Expose Ports:** `sbx --cloud port publish cloud-app 8080` returns a public HTTPS URL (apply app-level auth!). Inspect with `sbx --cloud port ls cloud-app`; revoke with `unpublish`.
* **Persistent Volumes (Experimental):** One volume per sandbox; requires `--on-timeout delete` and cannot be stopped (saved as snapshot on sandbox removal). Ownership starts as `root`; run `sudo chown agent:agent /workspace/cache`:
  ```console
  sbx --cloud volume create dep-cache
  sbx --cloud create --name cloud-app --on-timeout delete --volume dep-cache:/workspace/cache claude
  ```
* **Cloud Templates:** `sbx --cloud template save cloud-app my-tmpl [--capture-mode all]` (default captures disk; `all` captures memory + VM checkpoint). Upload local tar: `sbx --cloud template load my.tar my-tmpl --cpus 2 --memory-mib 4096`. Launch raw OCI image: `--image-ref <ref>` with `--cpus`/`--memory`.
* **Cloud SSH:** `sbx --cloud setup ssh`, then `ssh <sbx_id>@sbx_cloud` (refresh after CLI upgrades).
* **Cloud Custom Secrets:** `sbx --cloud secret set-custom --name api --host api.example.com --env API_TOKEN --header Authorization --format 'Bearer %s' --value-stdin`. Injects based on exact DNS host (no wildcards/IPs, no dynamic `--ref`/`--command` unless snapshotted in `sbxenv.yaml` with `snapshot: true`).
* **Cloud Network Policy:** `sbx --cloud policy init deny-all|balanced|allow-all`, `sbx --cloud policy allow|deny network <host:port>`, `sbx --cloud policy ls [sandbox]`, `sbx --cloud policy log <sandbox>`, `sbx --cloud policy rm network --resource <pattern>`, `sbx --cloud policy reset --force`. Sandbox rules must be passed at create time (`--allow-network` / `--deny-network`).
* **CRITICAL Cloud Limitation (`docker exec` & Healthchecks):** Inside a cloud sandbox, `docker exec`, `docker compose exec`, and Compose healthchecks can execute against the sandbox VM filesystem instead of the target container filesystem (`condition: service_healthy` may hang). Run readiness/setup as the container main `docker run` command where possible.

## 3. Cloud Schedules (`sbx --cloud schedule`)

Run unattended recurring cloud tasks (each run creates a fresh sandbox and deletes it when done or on `--max-run-duration`, so persist outputs externally):
* **Login Requirement:** Interactive `sbx login` enrolls a 90-day schedule credential (PAT login with `--password-stdin` does not).
* **Kit Constraints:** Use published kits or `oci://` refs only (no local/Git kits, and no v3 kits reading `kit.env`).
```console
sbx --cloud schedule create claude \
  --name weekly-summary --cron '0 9 * * 1' --timezone Etc/UTC \
  --enabled=false --max-run-duration 1h --workdir /home/agent \
  --env REPOSITORY=org/repo --allow-network api.github.com:443 \
  --prompt 'Summarize open issues and comment on tracking issue.'

sbx --cloud schedule run <SCHEDULE_ID>
sbx --cloud schedule runs <SCHEDULE_ID>
sbx --cloud schedule runs inspect <SCHEDULE_ID> <RUN_ID>
sbx --cloud schedule update <SCHEDULE_ID> --enabled=true
sbx --cloud schedule rm <SCHEDULE_ID>
```
**Update Pitfall:** Updating metadata only (`--name`, `--description`, `--cron`, `--timezone`, `--enabled`) preserves run settings. Changing ANY run setting (prompt, command, duration, env, workdir, network) **replaces the entire run configuration and resets omitted flags**; always repeat every run flag on updates.

## 4. Moving Sandboxes (`sbx move`)

Transfers a filesystem snapshot (not running processes, memory, host mounts, cloud volumes, managed secrets, or L7 HTTP rules) between local and cloud:
```console
sbx move local-project --to cloud --name cloud-copy --ttl 2h --on-timeout stop
sbx move cloud-copy --to local --name local-copy --force
```
* **Do NOT pass global `--cloud` to `sbx move`**.
* **Platform Compatibility:** Source and destination architectures (`linux/amd64` vs `linux/arm64`) must match. Cloud-to-local transfers can require up to 32 GiB of temporary host disk space.
* **Security Hygiene:** In-sandbox files created by interactive agent logins are included in the snapshot; clean them before moving.

## 5. TypeScript SDK (`@docker/sandboxes`) & Direct REST API

Requires Node.js 20+: `npm install @docker/sandboxes`.
* **Management API Base:** `https://connect.docker.com/sandboxes` (`/v1/...`).
* **Sandbox API Base:** `core.endpoint.uri` returned on the sandbox resource (uses sandbox-scoped tokens).

### Authentication (`oauth`, `pat`, `bearer`)
* **Interactive OAuth:** `oauth({ onVerification({ verificationUriComplete, userCode }) { ... } })`.
* **CI / Automation PAT:** Requires a Docker PAT with **Allow Cloud Sandboxes access** (`sandbox:use` scope):
  ```typescript
  import { pat, Sandboxes } from '@docker/sandboxes';
  const client = new Sandboxes({
    auth: pat({ username: process.env.DOCKER_ID!, personalAccessToken: process.env.DOCKER_PAT! }),
  });
  ```
* **Direct REST Token Exchange:** `POST https://hub.docker.com/v2/auth/token` with `{"identifier":"<DOCKER_ID>","secret":"<PAT>"}` -> send `Authorization: Bearer <access_token>`.

### End-to-End SDK Workflow
```typescript
import { pat, Sandboxes } from '@docker/sandboxes';

const client = new Sandboxes({
  auth: pat({ username: process.env.DOCKER_ID!, personalAccessToken: process.env.DOCKER_PAT! }),
});

try {
  const secret = await client.secrets.create({
    displayName: 'anthropic-key',
    serviceType: 'anthropic',
    token: { value: process.env.ANTHROPIC_API_KEY! },
  });

  // Bundled kits: shell, claude, codex, cursor, devin, docker-agent, gemini, opencode
  const sandbox = await client.kits.launchAndWait('claude', {
    resources: 'medium',
    storage: { secrets: [secret.name] },
  });

  // Or launch a registry image / prepared image resource:
  // const sb = await client.create({ imageRef: 'ubuntu:24.04', resources: { cpus: 2, memoryMib: 4096 } });
  // await sb.waitUntilRunning();

  const res = await sandbox.processes.run(
    { args: ['claude', '-p', 'Summarize this workspace'] },
    { timeoutMs: 300_000 },
  );
  console.log('exit:', res.exitCode, res.stdout);

  const latest = await sandbox.refresh();
  const deleting = await latest.delete({ force: true });
  await deleting?.waitUntilDeleted();
} finally {
  await client.close();
}
```

### API Reliability, Concurrency & Account Quotas
* **Idempotency Keys:** SDK auto-generates `Idempotency-Key` (24h retention). Pass explicit `idempotencyKey` when retrying creates/starts/stops/deletes across app loops to avoid duplicate sandboxes. Required on sandbox updates.
* **Optimistic Concurrency (`etag` / `If-Match`):** Mutations require exact `etag` (`428` if missing, `412` if stale). Call `sandbox.refresh()` before retrying with a new idempotency key.
* **Async Transitions:** HTTP `202` means in progress (`waitUntilRunning()` / `waitUntilDeleted()`). Note: `launchAndWait()` waits for `running` state, not background kit setup scripts; poll for a readiness marker if needed.
* **Pagination & Quotas:** List endpoints return `nextPageToken` (default 25, max 100 per page). Default account quotas: **10** concurrent sandboxes, **50** stored sandboxes, **100** volumes, **100** secrets, **3** concurrent image prepares.
* **Error Codes:** `invalidArgument`, `unauthenticated`, `permissionDenied`, `notFound`, `failedPrecondition`, `resourceExhausted` (quota vs rate limit), `unimplemented`, `unavailable` (inspect `google.rpc.ErrorInfo` `reason` and `domain`).
