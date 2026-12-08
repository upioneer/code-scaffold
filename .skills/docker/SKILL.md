---
​‌‍name: Docker Engine
description: Comprehensive Docker Engine and Docker Sandboxes engineering arsenal featuring microVM AI agent isolation with the sbx CLI, local and cloud sandboxes, Kits v3, declarative sbxenv.yaml environments, host-side credential proxy and MCP gateway, network and Cedar governance policies, the TypeScript Sandboxes SDK, the Ephemeral Swapper Protocol, BuildKit optimization, and sidecar diagnostics.
keywords:
  - docker
  - docker-sandboxes
  - sbx-cli
  - microvm-isolation
  - ai-agent-sandboxes
  - cloud-sandboxes
  - sandbox-kits
  - sbxenv
  - mcp-gateway
  - network-policy
  - credential-proxy
  - sandboxes-sdk
  - container-engine
  - ephemeral-swapper
  - in-place-updates
  - zero-downtime
  - buildkit
  - multi-stage-builds
  - distroless
  - sidecar-diagnostics
  - image-optimization
  - dockerfile
  - docker-compose
  - container-security
  - build-cache
  - healthchecks
  - container-networking
  - rolling-updates
  - container-debugging
  - gpu-passthrough
---

# Docker Engine & Docker Sandboxes Engineering Skill

You are equipped with the Docker Engine and Docker Sandboxes engineering skill: an enterprise container and AI agent sandbox engineering arsenal covering autonomous container lifecycle management, in-place zero-downtime upgrades, BuildKit cache optimization, non-invasive sidecar diagnostics, and full-stack isolated AI agent execution via `sbx` local microVMs, Cloud Sandboxes, Kits v3, declarative `sbxenv.yaml` environments, host-side MCP and credential proxies, governance policies, and the `@docker/sandboxes` TypeScript SDK.

## 1. Core Architecture and Philosophy
Modern container and agentic virtualization must balance rapid execution with strict operational boundaries. This skill provides definitive patterns, scripts, and architectural blueprints for:
* **Autonomous In-Place Container Upgrades:** Executing self-updates from within running containers without external supervisors via the Ephemeral Swapper Protocol.
* **BuildKit High-Velocity Caching:** Eliminating redundant downloads across builds using persistent cache mounts, build secrets, heredocs, and multi-stage distroless builds.
* **Sidecar Diagnostic Injection:** Troubleshooting stripped or distroless containers by attaching ephemeral sidecars into shared kernel namespaces.
* **MicroVM AI Agent Sandboxing (`sbx`):** Running autonomous coding agents inside isolated hypervisor microVMs (local or Docker-managed cloud) with private Docker Engines, host-proxy credential masking, network/MCP governance, and reusable Kits v3.

## 2. The Ephemeral Swapper Protocol (In-Place Self-Updates)
Self-updating a running Docker container from within its own application process is constrained by two dilemmas:
* **The Self-Destruction Paradox:** Container A cannot stop Container A without terminating its own process before starting Container B.
* **The Port Collision Dilemma:** Container A cannot start Container B on the same host ports while Container A still binds them.

The **Ephemeral Swapper Protocol** resolves both via an out-of-process, dependency-free broker container communicating over `/var/run/docker.sock`.

```mermaid
sequenceDiagram
    autonumber
    participant App as Application Container (A)
    participant Daemon as Docker Daemon (/var/run/docker.sock)
    participant Swapper as Ephemeral Swapper Container
    participant NewApp as Updated Application Container (B)

    App->>Daemon: 1. Pull Target Image (POST /images/create)
    App->>Daemon: 2. Inspect Own State (GET /containers/{id}/json)
    App->>Daemon: 3. Rename Self (POST /containers/{id}/rename -> app-retiring)
    App->>Daemon: 4. Create New Container with Identical Config (POST /containers/create -> app)
    Daemon-->>App: Return New Container ID
    App->>Daemon: 5. Create Ephemeral Swapper Container (AutoRemove=True)
    App->>Daemon: 6. Start Swapper Container
    App-->>App: 7. Complete HTTP Response to User Interface
    Swapper->>Daemon: 8. Stop Old Container (POST /containers/{id}/stop)
    Daemon-->>App: Terminate Application Container (A)
    Swapper->>Daemon: 9. Start New Container (POST /containers/{new_id}/start)
    Daemon-->>NewApp: Launch Updated Application Container (B)
    Swapper->>Daemon: 10. Delete Old Container (DELETE /containers/{id}?v=false)
    Swapper-->>Daemon: 11. Swapper Exits and Auto-Removes
```

### Multi-Tier Capability Detection Model
* **Tier 1: Direct Engine Socket (`docker_socket`):** `/var/run/docker.sock` responds HTTP 200 on `GET http://localhost/_ping`; enables fully autonomous in-place swaps.
* **Tier 2: Host Trigger File Watcher (`trigger_file`):** Socket unavailable, but persistent host volume (e.g., `/app/data`) is writable; container writes `.update_trigger` for an external host watcher running `docker compose pull && docker compose up -d`.
* **Tier 3: Out-of-Band Fallback (`manual`):** Neither socket nor trigger volume is available; output tailored copy-paste terminal instructions.

### Step-by-Step Swapper Algorithm & Security Hardening
1. **Self-Identity Discovery:** Read container hostname (`socket.gethostname()`), mapping to Docker's 12-character short ID.
2. **Semantic Version Safety Gate:** Verify target version is strictly newer than the running version.
3. **Image Pull:** `POST /images/create?fromImage={target}` over raw Unix socket HTTP (120 to 180s timeout).
4. **State Extraction & Volume Synthesis:** Fetch `GET /containers/{id}/json`; clone env vars, commands, entrypoints, `com.docker.compose.*` labels, and active mounts into `HostConfig.Binds`.
5. **Namespace Decoupling:** Rename running container (`POST /containers/{id}/rename?name={name}-retiring-{timestamp}`).
6. **Next-Generation Instantiation:** Create replacement container in `created` state with cloned config.
7. **Ephemeral Swapper Launch:** Start detached `AutoRemove=True` micro-container with `/var/run/docker.sock` mounted; sleep 1.5s so the UI receives 200 OK, stop old container, start new container, and delete old container with `v=false` (never `v=true`, which prunes anonymous volumes!).
* **Socket Proxy Least Privilege:** In multi-tenant deployments, restrict socket proxies to `CONTAINERS=1` and `IMAGES=1` (`POST` enabled) and require cryptographic admin authentication on upgrade endpoints.

## 3. Advanced BuildKit & Modern Image Engineering

### High-Velocity Cache Mounts & Build Secrets
* **Python Pip:** `RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt`
* **Node.js NPM:** `RUN --mount=type=cache,target=/root/.npm npm ci`
* **Rust Cargo:** `RUN --mount=type=cache,target=/usr/local/cargo/registry --mount=type=cache,target=/app/target cargo build --release`
* **Go Modules:** `RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build go build -o app .`
* **Debian/Ubuntu APT:** `RUN --mount=type=cache,target=/var/cache/apt,sharing=locked --mount=type=cache,target=/var/lib/apt,sharing=locked apt-get update && apt-get install -y --no-install-recommends <pkgs>`
* **Build Secrets (Never `--build-arg`):** `RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm publish` invoked with `docker build --secret id=npmrc,src=.npmrc .`.

### Dockerfile Heredocs, Distroless Multi-Stage & Buildx Bake
```dockerfile
# syntax=docker/dockerfile:1
FROM rust:1.80-alpine AS builder
WORKDIR /src
COPY . .
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/src/target \
    cargo build --release

FROM gcr.io/distroless/static-debian12:nonroot
WORKDIR /app
COPY --from=builder /src/target/release/server /app/server
USER nonroot:nonroot
ENTRYPOINT ["/app/server"]
```
Use `docker-bake.hcl` for concurrent multi-architecture (`linux/amd64`, `linux/arm64`) builds with shared remote caching.

## 4. Non-Invasive Runtime Diagnostics (Sidecar Namespace Injection)
* **Network Stack Inspection:** `docker run --rm -it --net=container:<target-id> nicolaka/netshoot`
* **Process & IPC Inspection:** `docker run --rm -it --net=container:<target-id> --pid=container:<target-id> alpine:latest sh`
* **Live Resource Clamping:** `docker update --cpus 2.0 --memory 1024m <target-id>`

## 5. Storage Lifecycle & Hygiene Management
* **Dangling Image Pruning:** `docker image prune -f --filter "dangling=true"`
* **Build Cache Pruning:** `docker builder prune -f --keep-storage 5GB`

## 6. Docker Sandboxes (`sbx`) Architecture & Five-Layer Isolation

Docker Sandboxes run AI coding agents inside isolated **microVMs** (local hypervisor VMs or Docker-managed Cloud Sandboxes) using the standalone `sbx` CLI (Docker Desktop / host Docker Engine is NOT required for `sbx`).

```mermaid
flowchart TB
  subgraph host["Host System (Trust Boundary)"]
    proxy["Host Egress Proxy (Network Policy + Credential Injection)"]
    secrets["Host Secret Store (Keychain / Cred Manager / 0700 File)"]
    mcp["Host MCP Gateway (Remote + Local Stdio)"]
    proxy <--> secrets
  end
  subgraph vm["Sandbox microVM (Dedicated Kernel)"]
    agent["AI Agent (non-root with sudo)"]
    dind["Private Sandbox Docker Engine (/var/lib/docker)"]
    ws["Workspace (Direct RW / --clone RO source / Mountless)"]
    agent -->|"docker build / compose up"| dind
    agent -->|"HTTPS with proxy-managed sentinel"| proxy
    agent -->|"MCP endpoint"| mcp
  end
```

### Five Isolation Layers (Local Sandboxes)
1. **Hypervisor Isolation:** Dedicated Linux kernel per sandbox (Apple Silicon Virtualization on macOS 14+, Windows 11 `HypervisorPlatform`, Linux KVM + `kvm` group on Ubuntu 24.04+). Clipboard image paste (`clipboard.imagePaste`), host browser (`browser.enabled`), and FUSE (`sandbox.fuse`) are explicitly gated.
2. **Network Isolation:** All outbound TCP (and experimental UDP) passes through the host proxy governed by default-deny network policies (`allow-all`, `balanced`, `deny-all`, plus L7 HTTP method/path rules). ICMP is always blocked.
3. **Docker Engine Isolation:** Each VM runs a private Docker Engine; the agent cannot touch the host Docker daemon.
4. **Workspace Isolation:** Choose **Direct mount** (default for `sbx run`, live RW), **Clone mode** (`--clone`, host Git root mounted RO at `/run/sandbox/source`, private RW clone inside VM, host fetches via `sandbox-<name>` remote), or **Mountless** (`sbx create` without path -> `/home/agent/workspace`).
5. **Credential Isolation:** Agents see a sentinel (`proxy-managed` or `sbx-cs-<rand>`); the host proxy injects real API keys/OAuth tokens only on matching outbound HTTPS requests.

### Installation & First-Run Bootstrap
* **macOS:** `brew trust docker/tap && brew install docker/tap/sbx`
* **Windows:** `Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -All` (elevated) and `winget install -h Docker.sbx`
* **Ubuntu:** `curl -fsSL https://get.docker.com | sudo REPO_ONLY=1 sh && sudo apt install docker-sbx` (or `SBX=1` with Docker Engine) + `sudo usermod -aG kvm $USER`
* **Sign In & Init Policy:** `sbx login` (or `echo "$DOCKER_PAT" | sbx login --username <id> --password-stdin` in CI) and `sbx policy init balanced`.

## 7. Local & Cloud Sandbox Operations, Agents & Declarative Workflows

### Core `sbx` CLI Verbs
* **Lifecycle:** `sbx run [--name N] [--clone] [--rm] [-d] [-p host:sbx] <agent> [ws...] [-- args]`, `sbx create`, `sbx ls`, `sbx inspect`, `sbx exec [-it] <name> <cmd>`, `sbx cp`, `sbx stop`, `sbx rm [--force] [--all]`, `sbx prune`, `sbx tui` (or bare `sbx`).
* **Networking & Ports:** `sbx port publish/ls/unpublish`; reach host services from inside a sandbox via `host.docker.internal` after `sbx policy allow network localhost:<port>`.
* **Shared Skills (Experimental):** `sbx skills add|ls|update|rm|import`, `--skills=off|readonly|readwrite` (`skills.defaultMode`).

### Supported Built-In Agents (All 10 Resolve to v3 Workloads)
| Agent | Command | Auth (`sbx secret set ...`) | Default Launch & Key Feature |
| :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `anthropic` or `/login` | `claude --dangerously-skip-permissions`; supports `claude.remoteControl`, `claude.chrome`, `sbx/claude-sessions:1.0.0` |
| Codex | `codex` | `openai` or `openai --oauth` | `codex --dangerously-bypass-approvals-and-sandbox`; supports `sbx/codex-sessions:1.0.0` |
| Copilot | `copilot` | `github --command 'gh auth token'` | `copilot --yolo` |
| Cursor | `cursor` | `cursor` or interactive OAuth | `cursor-agent --yolo` |
| Devin | `devin` | Interactive sign-in (proxy-reused) | `devin --permission-mode dangerous --respect-workspace-trust=false` |
| Docker Agent | `docker-agent` | Multi-provider (`openai`, `anthropic`, etc.) | `docker-agent run --yolo` |
| Droid | `droid` | `droid` or interactive OAuth | `droid` (no implicit flags) |
| Kiro | `kiro` | Interactive device flow (`kiro-cli login`) | `kiro-cli chat --trust-all-tools` |
| OpenCode | `opencode` | Multi-provider, `github`, or `set-custom` (Zen) | `opencode` TUI (`Ctrl+T` variant cycle) |
| Shell | `shell` | Pre-store secrets before launch | `bash -l` (agentless environment) |

### Host-Side Credentials & Declarative `sbxenv.yaml`
* **Secrets:** `sbx secret set <service>` (11 built-in services: `anthropic`, `cursor`, `droid`, `github`, `google`, `groq`, `mistral`, `nebius`, `openai`, `openrouter`, `xai`), `--ref 'op://...'` / `--ref 'arn:aws:secretsmanager:...'`, `--command 'gh auth token'`, `sbx secret import --all`, `sbx secret set-custom --host ... --env ... --header ... --value-stdin`, `sbx secret set --registry ghcr.io --password-stdin`.
* **Declarative Environments (`sbx env`, Experimental):** Author `sbxenv.yaml` (outside mounted workspaces!) with `schemaVersion: "1"`, `agent`, `kits`, `workspace`, `additionalWorkspaces`, `sandboxOptions`, `secrets`, `bindings`, `registries`, `mcp.servers`, `ports`, and host `lifecycle` hooks (`initialize`, `postCreate`, `preRemove`). Run `sbx env plan|create|run|exec|rm`.
* **Local Models & GPU (Experimental):** Enable `platform.allowExperimentalFeatures` + `feature.model` for `sbx run --model gemma4 [--provider ollama | openai] [--variant high] [--overflow-provider ...] claude` (`llmman`); enable `feature.sandbox-gpu` with VFIO + `nerdbox-nvidia-bundle.erofs` on `x86_64` Linux for `sbx run --gpu`.

### Cloud Sandboxes (`sbx --cloud`), Schedules, `sbx move` & SDK
* **Cloud Mode (`sbx` v0.45+):** Add `--cloud` to `diagnose`, `create`, `run`, `attach` (`Ctrl+\`), `ls`, `inspect`, `exec`, `cp`, `stop`, `rm`, `port publish` (public HTTPS URLs), `volume create` (requires `--on-timeout delete`), `ttl` (default 1h, max 24h), `template save/load`, `setup ssh` (`<id>@sbx_cloud`), `secret`, `policy` (L4 only), `env`, and `schedule` (`sbx --cloud schedule create|run|runs|update|rm`). Sizes: `micro` (1/2G), `small` (2/4G), `medium` (4/8G), `large` (8/16G), `xl` (16/32G).
  * **Cloud Caveat:** In-sandbox `docker exec` / Compose healthchecks can hit the VM filesystem instead of the container filesystem.
* **Cross-Backend Migration:** `sbx move <name> --to cloud|local [--name dest] [--ttl 2h --on-timeout stop]` snapshots the filesystem (omitting `--cloud`; architectures must match; secrets and host mounts do not transfer).
* **TypeScript SDK (`@docker/sandboxes`) & REST API:** Install `@docker/sandboxes` (Node 20+), authenticate via `oauth()`, `pat({ username, personalAccessToken })` (`sandbox:use` scope), or `bearer()`, and manage sandboxes against `https://connect.docker.com/sandboxes` (`client.kits.launchAndWait('shell')`, `sandbox.processes.run()`, `refresh()`, `delete({ force: true })`) with `Idempotency-Key` and `If-Match` etag concurrency control.

## 8. Customization (Kits v3 & v2), MCP Gateway, Integrations & Governance

### Kits v3 (`# syntax=docker/sandbox-kit:3`, `schemaVersion: "3"`)
* **Kinds:** `workload` (agent/shell + launch contract `com.docker.sandbox/sbx@1`), `mixin` (layered via `--kit`), and `set` (publishes pinned component digests). V2 (`spec.yaml`, `schemaVersion: "2"`) remains supported for legacy kits but cannot mix with v3.
* **Capabilities:** `network-policy@1`/`@2`, `credential@1`, `lifecycle@1` (`install`, `files`, `startup`), `agent-context@1`/`@2`, `agent-skills@1`/`agent-skill@1`, `port@1`, `volume@1`, `host-mount@1`, `resources@1`, `long-running@1`, `git-identity@1`, `ssh-agent@1`, `privileged@1`, `kit-registry@1`, `api@1`.
* **Build, Publish & Sign:** `docker buildx build ./my-kit -f ./my-kit/my-kit.yaml --platform linux/amd64,linux/arm64 -t docker.io/<NS>/<KIT>:1.0.0 --push`, signed/verified with Sigstore (`sbx kit sign` / `sbx kit verify`), governed by `kit.allowedSources` and `kit.requireSignature`.
* **Saved Templates:** `sbx template save|load|ls|rm|prune` (never bake plaintext credentials into templates).

### Local MCP Gateway & SSH Integrations
* **MCP Gateway (`sbx mcp`):** Register remote HTTP servers (`--url`, `--header 'Authorization: Bearer ${key}'` + `sbx secret set mcp:<name>:<key>`, `--client-id`, `--scope`) or host stdio servers (`--local --url` or `--command`, running on host outside microVM isolation). Choose static (`--static-mcp a,b` or `none`) or dynamic discovery (`mcp-find`, `mcp-add`, `mcp-config-set`), and hot-swap with `sbx mcp load` / `unload`.
* **SSH Editor & App Integrations (`sbx setup ssh`):** Connect VS Code, Cursor, Claude Desktop, ChatGPT, Orca, or T3 Code to `<name>.sbx` via local daemon `ProxyCommand` (no in-VM SSH daemon). Use `sbx setup ssh --auto-create` on macOS/Windows for `codex.sbx` and `claude.sbx`.

### Governance, Diagnostics & Recovery
* **Network & Org Policies (`sbx policy`):** `init allow-all|balanced|deny-all`, `allow|deny network`, L7 HTTP rules (`--method`, `--path`, `--query`), `approval ls|inspect|respond`, `check network`, `log`, `refresh`, `reset`. Organization governance overrides local/kit allow rules (local/kit deny rules still apply) and enforces filesystem mount rules and Cedar MCP policies (`register`, `invokeTool`, `invokePrimordial`, `readResource`, `getPrompt`, `@requireApproval`).
* **Diagnostics & Cleanup:** `sbx diagnose [--json | --format github-issue | --upload]`, `sbx df [--verbose]`, `sbx daemon logs [--follow]`, `sbx daemon restart`, `sbx reset --preserve-secrets`.

## 9. Modular Reference Playbooks & Bundled Automation Scripts

Consult the deep reference guides in `.skills/docker/references/` whenever implementing or troubleshooting specific modules:
* [sandboxes-agents-and-workflows.md](references/sandboxes-agents-and-workflows.md): All 10 built-in agents, argument forwarding, workspace/clone/worktree Git modes, port publishing, `host.docker.internal`, shared `sbx skills`, and CI automation (`v0.48.0+` schema).
* [sandboxes-configuration-and-env.md](references/sandboxes-configuration-and-env.md): Host-proxy credential injection, 11 built-in services, `--ref`/`--command` dynamic secrets, `set-custom`, complete `sbxenv.yaml` schema, `llmman`/Ollama models, NVIDIA VFIO GPU passthrough, upstream proxies, and complete `sbx settings` key reference.
* [sandboxes-kits-v3-and-v2.md](references/sandboxes-kits-v3-and-v2.md): Authoring, building, signing, and debugging Kits v3 workloads/mixins/sets, complete capability matrix, custom base image contract, Kits v2, and `sbx template` workflows.
* [sandboxes-cloud-and-sdk.md](references/sandboxes-cloud-and-sdk.md): Cloud Sandboxes (`sbx --cloud`), compute sizes, TTL/volumes, cloud schedules (`sbx --cloud schedule`), `sbx move`, TypeScript `@docker/sandboxes` SDK, direct REST API, idempotency, etags, and quotas.
* [sandboxes-mcp-and-integrations.md](references/sandboxes-mcp-and-integrations.md): Local MCP gateway (`sbx mcp`), OAuth/header secrets, static vs. dynamic primordial tools, and SSH editor/desktop integrations (`sbx setup ssh`).
* [sandboxes-governance-and-troubleshooting.md](references/sandboxes-governance-and-troubleshooting.md): Local/org network & L7 HTTP rules, approval queues, filesystem rules, Cedar MCP policies, and troubleshooting playbooks (TLS CA, ARM64 page size, disk sizing, WSL clone fix, state reset).

### Bundled Automation Scripts (`scripts/`)
* `container-swapper.py`: Dependency-free Python Ephemeral Swapper Protocol over `/var/run/docker.sock`.
* `probe-docker-capabilities.sh` / `probe-docker-capabilities.ps1`: 3-tier Docker Engine socket/trigger/manual capability detection.
* `probe-sbx-capabilities.sh` / `probe-sbx-capabilities.ps1`: Docker Sandboxes (`sbx`) CLI, daemon, and hypervisor/KVM readiness probe.
* `docker-bake.hcl`: Reference Buildx Bake configuration for multi-architecture builds.

* **Architectural Compliance**: When synthesizing or scaffolding project code, align generated components with Code Scaffold architectural specification standards.
