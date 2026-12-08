# Docker Sandboxes: Kits v3, Kits v2 & Custom Templates

Kits package agent runtimes, CLI tools, network rules, credential declarations, persistent volumes, lifecycle hooks, and agent instructions into OCI artifacts. **Kits v3** (`# syntax=docker/sandbox-kit:3`, `schemaVersion: "3"`, `sbx` v0.45+) is recommended; v1 and v2 remain supported but cannot be mixed with v3 in the same sandbox.

## 1. Kits v3 Concepts & Usage

### Kit Kinds
* **`workload`:** Supplies the base OS, agent or shell, launch `ENTRYPOINT`/`CMD`, and runtime contract. Passed as the primary target to `sbx run <ref>` or `sbx create <ref>`.
* **`mixin`:** Layers executables, configuration, network rules, credentials, or hooks onto a workload via `--kit <ref>`.
* **`set`:** Source-only descriptor (`kind: set`) that composes one optional workload plus mixins into a single published `workload` or `mixin` OCI image with pinned component manifest digests.

### Published v3 Workloads
Built-in agent shortcuts resolve to `docker.io/sbx/<NAME>:latest`. Pin exact versions with full OCI references:

| Built-In Name | Versioned v3 Workload OCI Reference | Built-In Name | Versioned v3 Workload OCI Reference |
| :--- | :--- | :--- | :--- |
| `claude` | `docker.io/sbx/claude:2.1.267` | `docker-agent` | `docker.io/sbx/docker-agent:1.141.0` |
| `codex` | `docker.io/sbx/codex:0.155.1` | `droid` | `docker.io/sbx/droid:0.223.0` |
| `copilot` | `docker.io/sbx/copilot:1.0.86` | `kiro` | `docker.io/sbx/kiro:1.0.0` |
| `cursor` | `docker.io/sbx/cursor:2026.09.18-9a7762b` | `opencode` | `docker.io/sbx/opencode:1.18.31` |
| `devin` | `docker.io/sbx/devin:3000.10.31` | `shell` | `docker.io/sbx/shell:1.0.0` |

### Running, Composing & Passing Arguments
* **Sources:** Published OCI ref (`docker.io/my-org/kit:1.0.0`), local directory (`./my-kit`), or Git URL (`"git+https://github.com/org/repo.git#ref=<SHA>&dir=my-kit"`). Unused source builds are garbage-collected after 7 days.
* **Multiple Mixins & Composition Dependencies:**
  ```console
  sbx run claude --name dev-box \
    --kit docker.io/sbx/playwright:1.61.1 \
    --kit ./company-cli-mixin \
    --kit-arg company-cli-mixin.mode=fix \
    --kit-args-file ./kit.args \
    --mount ./history:/home/agent/history
  ```
* Kits declare `provides: ["tool@1.2.3"]` and `requires: ["tool"]` / `conflicts: [...]`. Dependency ordering is automatic regardless of `--kit` flag order. Two kits providing the same feature conflict.
* For v3 sandboxes, mixins are fixed at creation (`sbx kit add` cannot add mixins to an existing v3 sandbox).
* Persistent `volume@1` block storage survives `sbx rm` and reattaches when recreated with the same sandbox name, kit source, and volume path.

## 2. v3 Capability Support Matrix (`com.docker.sandbox/*`)

| Capability | Local (`sbx` min) | Cloud (`sbx` min) | Purpose & Restrictions |
| :--- | :--- | :--- | :--- |
| `sbx@1` | v0.45.0 | v0.45.0 | Required on workloads; host launches agent (not PID 1) |
| `network-policy@1` | v0.45.0 | Limited v0.45.0 | `install.allow` and `runtime.allow`/`deny`; cloud retains install access |
| `network-policy@2` | v0.45.0 | Limited v0.45.0 | Adds L7 HTTP method/path rules (local only; cloud enforces host only) |
| `credential@1` | v0.45.0 | Limited v0.45.0 | `apiKey` header injection or `oauth` sentinel masking (`phase: install \| runtime`) |
| `lifecycle@1` | v0.45.0 | v0.45.0 | `install` hooks (once at create), `files` (written before launch), `startup` hooks (every boot) |
| `agent-context@1` | v0.45.0 | v0.45.0 | Injects `AGENTS.md` / `CLAUDE.md` guidance via `content` or `contentFile` |
| `agent-context@2` | v0.51.0 | Limited v0.51.0 | Progressive discovery profiles or `delivery: inline` |
| `agent-skills@1` | v0.45.0 | Unsupported | Declares agent skill directory receiving bundled + shared skills |
| `agent-skill@1` | v0.48.0 | Unsupported | Bundles a skill inside the kit image |
| `port@1` | v0.45.0 | Limited v0.45.0 | Exposes container ports (`family: ipv4 \| ipv6 \| dual`; cloud IPv4 TCP only) |
| `volume@1` | v0.45.0 | Limited v0.45.0 | Persistent block storage (`tmpfs: false`, default 512m) or `tmpfs: true` |
| `host-mount@1` | v0.50.0 | Unsupported | Kit-declared host directory mount (overridable via `--mount`) |
| `resources@1` | Limited v0.45.0 | Limited v0.45.0 | Default CPUs and memory on workload (GPU field ignored) |
| `long-running@1` | v0.47.0 | Unsupported | Keeps local sandbox running after last client disconnects |
| `git-identity@1` | v0.48.0 | Unsupported | Forwards host `user.name` and `user.email` into sandbox |
| `ssh-agent@1` | v0.48.0 | Unsupported | Forwards host SSH agent socket to v3 sandbox |
| `privileged@1` | v0.48.0 | Unsupported | Runs DinD containers in privileged mode inside local microVM |
| `kit-registry@1` | v0.45.0 | Unsupported | Access to runtime kit registry (approved OCI builder kits only) |
| `api@1` | v0.45.0+ | Unsupported | Grants sandbox process permission to call host `_sbx/api/ports` (`ports.publish`) |
| `agent-sessions@1` | Declaration only | Declaration only | Parsed without executing session commands |

* **Capability Groups (`sbx` v0.48.0+):** Group dependent capabilities so optional groups are skipped atomically if any capability is unavailable on the host/cloud.
* **Create-Time vs. `sbx kit add`:** `credential@1`, `kit-registry@1`, `long-running@1`, `port@1`, `resources@1`, `volume@1`, `lifecycle@1` (`files`), and `network-policy` deny rules require sandbox creation and are rejected by `sbx kit add`.

## 3. Authoring v3 Kits & Reusable Patterns

### Base Image Contract (Custom Linux Workloads)
* Provide `curl`, `git`, trusted CA certificates (copied to `/etc/ssl/certs/ca-certificates.crt` with `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `REQUESTS_CA_BUNDLE`, `NODE_EXTRA_CA_CERTS` set if non-Debian), executable `/bin/sh` and `/bin/bash`.
* Create non-root `agent` user (UID 1000, GID 1000, home `/home/agent`) in `/etc/passwd` and set `USER agent`.
* Provide `/etc/sandbox-persistent.sh` and set `BASH_ENV=/etc/sandbox-persistent.sh` so non-interactive agent shells load persistent exports.
* Or extend `docker.io/sbx/shell-image:latest` / `docker.io/sbx/shell-docker-image:latest` (includes private Docker Engine).

### Example 1: Custom Agent Workload (`claude-team/claude-team.yaml`)
```yaml
# syntax=docker/sandbox-kit:3
schemaVersion: "3"
kind: workload
displayName: Team Claude Code
args:
  version:
    default: "2.1.278"
    pattern: '^[0-9]+\.[0-9]+\.[0-9]+$'
    buildArg: CLAUDE_VERSION
  model:
    default: sonnet
    enum: [sonnet, opus, haiku]
provides: ["claude@${{ kit.args.version }}"]
capabilities:
  - type: com.docker.sandbox/sbx@1
  - type: com.docker.sandbox/network-policy@1
    config:
      runtime:
        allow: [api.anthropic.com:443]
  - type: com.docker.sandbox/credential@1
    config:
      service: anthropic
      phase: runtime
      apiKey:
        name: ANTHROPIC_API_KEY
        proxyManaged: true
        inject:
          - domain: api.anthropic.com
            header: x-api-key
            format: "%s"
  - type: com.docker.sandbox/lifecycle@1
    config:
      files:
        - path: /home/agent/.config/claude-team/settings.json
          content: |
            {"model": "${{ kit.args.model }}"}
          mode: "0644"
  - type: com.docker.sandbox/agent-context@1
    config:
      filename: CLAUDE.md
      contentFile: ./context.md
```

### Example 2: Multi-Stage `FROM scratch` Tool Mixin (Single-File Inline)
```yaml
# syntax=docker/sandbox-kit:3
schemaVersion: "3"
kind: mixin
provides: ["gojq@0.12.17"]
build: |
  FROM golang:1.25 AS build
  RUN CGO_ENABLED=0 go install github.com/itchyny/gojq/cmd/gojq@v0.12.17
  FROM scratch
  COPY --from=build /go/bin/gojq /usr/local/bin/gojq
```

### Example 3: Kit Set (`kind: set`) with Exposed & Fixed Component Args
```yaml
# syntax=docker/sandbox-kit:3
schemaVersion: "3"
kind: set
displayName: Codex with team tools
version: "1.0.0"
args:
  lint_mode:
    default: check
    enum: [check, fix]
kits:
  - ref: docker.io/sbx/codex:0.155.1
  - ref: docker.io/my-org/linter-kit:1.0.0
    args:
      mode: ${{ kit.args.lint_mode }}
  - ref: docker.io/my-org/formatter-kit:1.0.0
    args:
      strict: "true"
```

### Example 4: Internal CA, Persistent Volume Seeding & Dynamic Ephemeral Port API
* **Internal CA Mixin:** Copy `internal-ca.crt` into `/usr/local/share/ca-certificates/team-ca.crt` and run `update-ca-certificates` (`user: "0"`) in `lifecycle@1` `install`.
* **Seed `volume@1` Safely:** Store defaults under `/usr/share/<tool>/defaults.json` and copy only if missing in an `install` hook with `chown 1000:1000`.
* **Hook Environment Rules:** `lifecycle@1` `install` hooks run in a filtered env; list extra variables explicitly (e.g. `env: [WORKSPACE_DIR, SBX_AGENT]`). In `lifecycle.files` content, use `${{ kit.env.WORKSPACE_DIR }}` (not `$VAR`). Startup hooks run alongside the agent; use `ENTRYPOINT` for work that must block agent launch.
* **Dynamic In-Sandbox Port Publishing (`api@1`):**
  ```yaml
  capabilities:
    - type: com.docker.sandbox/api@1
      config:
        operation: ports.publish
        approval: none
  ```
  Inside sandbox: `curl --noproxy '*' -H 'Content-Type: application/json' --data '[{"sandbox_port":8080}]' "${HTTP_PROXY%/}/_sbx/api/ports"`.

## 4. Build, Publish, Sign & Debug v3 Kits

```console
# Build and push multi-arch v3 kit or set using Buildx
docker buildx build ./my-kit -f ./my-kit/my-kit.yaml \
  --platform linux/amd64,linux/arm64 -t docker.io/<NAMESPACE>/my-kit:1.0.0 --push

# Sign and verify published OCI kits (Sigstore/Cosign keyless or ECDSA P-256 key)
sbx kit sign docker.io/<NAMESPACE>/my-kit:1.0.0
sbx kit verify docker.io/<NAMESPACE>/my-kit:1.0.0 \
  --certificate-identity <EMAIL> --certificate-oidc-issuer https://accounts.google.com
```
* **Source & Signature Policies:** `kit.allowedSources` defaults to `["docker.io/"]`; add Git/other registries explicitly (e.g. `'["docker.io/","github.com/docker/"]'`). Enforce signatures via `kit.trustedSigners` + `kit.requireSignature true`.
* **Debugging Failed Hooks:**
  * Stream full output with `sbx -D create --name test shell --kit ./my-kit` (secrets matching known token shapes are redacted in terminal output, raw logs stay inside VM).
  * Inspect logs inside sandbox: `/var/log/sbx-kits/<kit>/install-<n>.log` and `/var/log/sbx-kit-startup.log`.
  * Guard concurrent `apt-get` calls across kits with `-o DPkg::Lock::Timeout=120`.

## 5. Kits v2 & Saved Templates

* **Kits v2 (`spec.yaml`, `schemaVersion: "2"`):** Supports `kind: sandbox` (with `extends:`) and `kind: mixin`, `files/home/` (`/home/agent/`) and `files/workspace/`, `setup.install` (`user: "0"`), `setup.startup` (`background: true|false`, idempotent), `setup.files` (`${WORKDIR}` placeholder), `permissions.network`, `credentials`, `volumes`.
  * CLI: `sbx kit validate [--offline]`, `sbx kit inspect [--json]`, `sbx kit pack`, `sbx kit push [--sign]`, `sbx kit pull`, `sbx kit provenance`.
  * **Reserved Agent Config Paths (Do Not Overwrite):** `~/.claude.json`, `~/.claude/settings.json`, `~/.claude/.config.json`, `~/.codex/config.toml`, `~/.copilot/config.json`, `~/.cursor/cli-config.json`, `~/.config/devin/config.json`, `~/.config/devin/mcp_config.json`, `~/.kiro/settings/mcp.json`, `~/.config/opencode/opencode.json`.
* **Saved Templates (`sbx template`):**
  ```console
  sbx template save my-sandbox my-template:v1 [--output my-template.tar]
  sbx template load my-template.tar
  sbx run -t my-template:v1 claude
  sbx template ls [--all --digests]
  sbx template rm <ref-or-id>
  sbx template prune [--dry-run] [--all]
  ```
  * Templates exclude host workspaces and `/var/lib/docker`, and recreate agent config files at launch. Never save manual plaintext credentials inside a container before `sbx template save`.
  * Built-in `docker/sandbox-templates:<agent>` variants omit `-docker` when in-sandbox Docker Engine is not needed (`claude-code-minimal`, etc.).
