# Docker Sandboxes: Configuration, Credentials, `sbxenv.yaml`, Models & GPU

This reference covers host-side credential isolation, dynamic and custom secrets, declarative `sbxenv.yaml` environment files, local/hosted model routing (`llmman` & Ollama), NVIDIA VFIO GPU passthrough, registry mirrors, upstream proxies, and the complete `sbx settings` key reference.

## 1. Credentials & Host-Side Proxy Injection

When a sandbox makes an outbound HTTPS request, the host-side forward proxy matches the service, overwrites the authorization header with the real credential stored on the host, and forwards the request. Inside the microVM, the agent sees only a sentinel such as `proxy-managed`. Plaintext HTTP requests do not receive credential injection, and plaintext OAuth token exchanges are rejected with HTTP `403`.

### Secret Storage Backends
* **macOS:** System Keychain.
* **Windows:** Windows Credential Manager.
* **Linux:** Desktop Secret Service (GNOME Keyring / KDE Wallet); headless Linux and WSL without a running Secret Service automatically fall back to a `0700` file under `$XDG_CONFIG_HOME/com.docker.sandboxes` (`~/.config/com.docker.sandboxes`).

### Built-In Services (`sbx secret set` / `sbx secret import`)

| Service | Env Vars (`sbx secret import`) | Injected API Domains |
| :--- | :--- | :--- |
| `anthropic` | `ANTHROPIC_API_KEY` | `api.anthropic.com`, `console.anthropic.com`, `claude.ai`, `mcp-proxy.anthropic.com` |
| `cursor` | `CURSOR_API_KEY` | `api2.cursor.sh`, `api3.cursor.sh`, `repo42.cursor.sh`, `cursor.com` |
| `droid` | `FACTORY_API_KEY` | `api.factory.ai`, `app.factory.ai`, `relay.factory.ai` |
| `github` | `GH_TOKEN`, `GITHUB_TOKEN` | `api.github.com`, `github.com`, `raw.githubusercontent.com`, `gist.github.com`, `copilot.github.com`, `api.githubcopilot.com` |
| `google` | `GOOGLE_API_KEY` | `generativelanguage.googleapis.com`, `oauth2.googleapis.com`, `aiplatform.googleapis.com`, `vertexai.googleapis.com` |
| `groq` | `GROQ_API_KEY` | `api.groq.com` |
| `mistral` | `MISTRAL_API_KEY` | `api.mistral.ai` |
| `nebius` | `NEBIUS_API_KEY` | `api.studio.nebius.com`, `api.tokenfactory.nebius.com` |
| `openai` | `OPENAI_API_KEY` | `api.openai.com`, `openai.com`, `chatgpt.com`, `www.chatgpt.com` |
| `openrouter` | `OPENROUTER_API_KEY` | `openrouter.ai` |
| `xai` | `XAI_API_KEY` | `api.x.ai` |

### Dynamic Secret Sources (`--ref` and `--command`)
Keep static secrets out of the keychain by resolving them on demand on the host (default cache: `55m`; override with `--refresh 30m` or `--refresh on-demand`):
```console
sbx secret set anthropic --ref 'op://Work/Anthropic/credential' --refresh 30m
sbx secret set openai --ref 'arn:aws:secretsmanager:us-west-2:123456789012:secret:openai-api-key'
sbx secret set github --command 'gh auth token' --refresh on-demand
```
* `op` / `aws` / helper binaries must sit in absolute `PATH` directories outside writable sandbox mounts; resolution runs inside a fresh host temporary directory. Respects `OP_ACCOUNT` and `AWS_PROFILE` set during `sbx secret set`.
* Use `--no-verify` to skip initial resolution check or `--show-error` to debug failures.
* Service secrets take effect immediately in existing sandboxes without restart. Scope to one sandbox with `--sandbox <name>`.

### Custom Secrets (`sbx secret set-custom`, Experimental)
For custom APIs or agents that validate env var formats at startup (minimum 8 chars; placeholder format `sbx-cs-<rand>`):
```console
printf '%s' "$API_KEY" | sbx secret set-custom \
  --host api.example.com --host '*.cdn.example.com' \
  --env API_KEY --header X-Api-Key --value-stdin
```
* Without `--header`, local custom secrets substitute into `secret.custom.defaultHeaders` (`Authorization`, `X-Api-Key`, `Api-Key`, `X-Auth-Token`, `Private-Token`, `X-Goog-Api-Key`, `DD-API-KEY`).
* **Response Masking:** When a custom secret is injected into a request, the proxy masks matching values (raw, JSON-escaped, percent-encoded, base64) in response headers and body, returning `502 Bad Gateway` on HTTP `206` or unsupported encodings.
* **Private npm (GitHub Packages):**
  ```console
  sbx secret set-custom --sandbox my-sandbox --host npm.pkg.github.com \
    --env NODE_AUTH_TOKEN --command 'gh auth token'
  # Inside sandbox .npmrc: //npm.pkg.github.com/:_authToken=${NODE_AUTH_TOKEN}
  ```

### Credential Bindings & Registry Credentials
* **Credential Bindings (`~/.config/sbx/credentials.yaml` or `%APPDATA%\sbx\credentials.yaml`):** Built-in kits are pre-approved; third-party/custom kits require user approval mapping `service` -> `apiKey.domains` / `oauth.domains`. For unattended CI or `--detach`, pre-create `credentials.yaml` or run interactively once.
* **Registry Credentials:** Docker Hub reuses `sbx login`. For GHCR, ACR, ECR, or self-hosted registries:
  ```console
  gh auth token | sbx secret set --registry ghcr.io --password-stdin               # host-only (templates/kits)
  gh auth token | sbx secret set --all-sandboxes --registry ghcr.io --password-stdin
  echo "$GITLAB_PAT" | sbx secret set --sandbox my-app --registry registry.example.com \
    --username "$GITLAB_USER" --registry-auth-endpoint https://gitlab.example.com/jwt/auth --password-stdin
  ```
* **SSH Agent Forwarding:** Enabled by default (`ssh.agentForwardingEnabled`). Pin a fixed socket (such as 1Password) via `sbx settings set ssh.agentSocketPath "$SSH_AUTH_SOCK"` and `sbx daemon restart`. Windows defaults to `\\.\pipe\openssh-ssh-agent` when `SSH_AUTH_SOCK` is unset. V3 kits must request `ssh-agent@1`.

## 2. Declarative Environment Files (`sbxenv.yaml`, Experimental)

Keep `sbxenv.yaml` outside mounted workspaces (or in the workspace root where it is mounted read-only; `sandboxOptions.writableEnvFiles: true` opts out).

### CLI Lifecycle
```console
sbx env plan [PATH...]
sbx env create [PATH...] [--name NAME] [--env-arg K=V] [--env-args-file FILE] [--force]
sbx env run [PATH...] [-- ARG...]
sbx env exec [PATH...] -- COMMAND [ARG...]
sbx env rm [PATH...] [--force] [--prune-bindings]
```

### Complete `sbxenv.yaml` Schema (`schemaVersion: "1"`)
```yaml
schemaVersion: "1"
name: web-app
agent: claude
entrypoint: [/usr/bin/env]   # optional override for sbx env run
cmd: []

args:
  channel:
    default: stable
    enum: [stable, beta]
  endpoint:
    required: true
    pattern: '^https://.*'

kits:
  - docker.io/sbx/playwright:1.61.1
  - source: ./kits/internal-tool
    args:
      channel: ${{ env.args.channel }}

workspace:
  path: ./web-app
  clone: true
additionalWorkspaces:
  - path: ../shared-libs
    target: /workspace/libs
    readOnly: true
mounts:
  /home/agent/history: ./history

env:
  NODE_ENV: test
  API_ENDPOINT: ${{ env.args.endpoint }}

sandboxOptions:
  template: ""
  cpus: 4
  memory: 8g
  pullPolicy: always       # always | missing | never
  profile: ""
  skills: readonly         # off | readonly | readwrite
  display: false
  fuse: true
  gpu: false
  usb: []
  writableEnvFiles: false

secrets:
  anthropic:
    ref: op://Private/Anthropic/api-key
    refresh: 55m
  github:
    command: gh auth token
    snapshot: false        # set true for cloud snapshots

bindings:
  github:
    apiKey:
      domains: [api.github.com]

registries:
  ghcr.io:
    secret:
      command: gh auth token

mcp:
  servers:
    - name: notion
      url: https://mcp.notion.com/mcp
    - name: local-tools
      command: npx
      args: ["@my-org/mcp-server"]

ports:
  - sandbox: 3000
    host: 3000
    protocol: tcp4         # tcp | tcp4 | tcp6 | udp | udp4 | udp6

lifecycle:
  initialize:
    - name: Clone or prep
      command: test -d web-app || git clone https://github.com/example/web-app
      workdir: ${{ env.fileDir }}
      timeout: 5m
  postCreate:
    - command: ./scripts/seed.sh
  preRemove:
    - command: ./scripts/archive.sh
```
* **Variables & Defaults:** `${{ env.projectDir }}`, `${{ env.fileDir }}`, `${{ env.args.NAME }}`. Store personal defaults in `~/.sbxenv.yaml` (cannot set `name`; `workspace` limited to `${{ env.projectDir }}` or subdir).
* **Lifecycle Env Vars (Host):** `SBX_LIFECYCLE_PHASE`, `SBX_ENV_FILE`, `SBX_ENV_FILES`, `SBX_ENV_DIR`, `SBX_SANDBOX_NAME`, `SBX_AGENT`, `SBX_WORKSPACE`.
* **Plan Symbols & Approvals:** `+` add, `~` change, `-` destroy, `>` re-run host command, `!` untrack without deleting. Remember host command approvals via `sbx settings set env.rememberHostCommands true`, or skip with `--skip-host-commands`.
* **Conflicting MCP Recovery:** `sbx daemon stop && sbx mcp rm --registration-only -- [--sandbox NAME] <SERVER_NAME>`.

## 3. Local & Hosted Models (`llmman` & Ollama, Experimental)

Supports `claude`, `codex`, and `opencode` in local sandboxes (not supported in `--cloud`):
```console
sbx settings set platform.allowExperimentalFeatures true
sbx settings set feature.model true

# Local GGUF model via bundled llmman (llama.cpp runtime)
sbx run --model gemma4 claude

# Local Ollama on host (localhost:11434)
sbx run --model gemma4 --provider ollama claude

# Hosted provider via llmman + reasoning level + cloud overflow fallback
sbx secret set openai
sbx run --provider openai --model gpt-5-nano --variant high codex
sbx run --model gemma4 --overflow-provider openai --overflow-model gpt-5-nano claude

# Custom OpenAI/Anthropic-compatible inference endpoint
sbx settings set model.providers '{"company":{"url":"https://inference.example.com/v1","wire":"openai"}}'
sbx secret set company
sbx run --provider company --model llama-3.3-70b claude
```
* Disable the bundled `llmman` download/daemon via `sbx settings set model.server.enabled false && sbx daemon restart`.
* Changing model on an existing sandbox (`sbx run --name <name> --model <m>`) recreates the sandbox container while preserving workspace and kit volumes.
* Security note: model provider keys are supplied to the host `llmman` service rather than domain-restricted by the proxy directly.

## 4. NVIDIA GPU Passthrough (Experimental, Linux `x86_64`)

Uses Linux VFIO PCI passthrough on headless or multi-GPU `x86_64` Linux hosts with BIOS IOMMU enabled:
1. Load kernel modules: `sudo modprobe -a iommufd vfio_pci`.
2. Enable flags:
   ```console
   sbx settings set platform.allowExperimentalFeatures true
   sbx settings set feature.sandbox-gpu true
   ```
3. Build the EROFS driver bundle (`/usr/libexec/nerdbox-nvidia-bundle.erofs`, must be rebuilt whenever `sbx` updates its guest kernel):
   ```console
   curl -fSLO https://github.com/docker/sbx-releases/releases/latest/download/nerdbox-nvidia-modules-x86_64.zip
   unzip nerdbox-nvidia-modules-x86_64.zip -d nvidia-modules && cd nvidia-modules
   sudo ACCEPT_NVIDIA_LICENSE=1 ./prepare-nvidia-bundle.sh
   ```
4. Launch with `--gpu` at create time: `sbx create --gpu claude .` or `sbx run --gpu claude`.

## 5. Registry Mirrors, Upstream Proxies & `sbx settings`

### Registry Mirror & Docker Hardened Images (DHI)
* `sbx settings set platform.images.registryMirror registry.example.com` (bare non-loopback host without path prefix mirrors BOTH template/kit pulls AND in-sandbox Docker pulls; adding a path prefix or `localhost`/`127.0.0.1` mirrors template/kit pulls only).
* `sbx settings set platform.images.useDHI true` switches default templates to `dhi/sbx-templates:*`.

### Upstream Corporate Proxy (Experimental)
Precedence order: `proxy.sandbox` (`DOCKER_SANDBOXES_PROXY`) / `proxy.daemon` -> `proxy` -> `HTTP_PROXY`/`HTTPS_PROXY` -> OS system proxy (default, live PAC tracking on macOS/Windows) -> `direct`.
* Supported formats: `http://host:port`, `https://host:port`, `socks5://host:port`, `socks5h://host:port`, `pac+http://...`, `file:///path.pac`, `system`, `direct`.
* Cloud SSH bypass: `sbx settings set proxy.sshDirect true`.
* Windows SSPI (NTLM/Kerberos): `sbx settings set proxy.integratedAuth true`.
* TLS workarounds: `tls.allowNegativeSerial true`, `tls.postQuantumKeyExchange false`, `egress.stalledConnectionTimeoutSeconds 90` (default `30`, `0` disables).

### Complete `sbx settings` Key Reference

| Category | Setting Key | Default | Notes |
| :--- | :--- | :--- | :--- |
| Agents & Host | `browser.enabled` | `true` | Allow sandbox processes to open host browser URLs |
| Agents & Host | `clipboard.imagePaste` | `false` | Allow `Ctrl+V` host clipboard PNG image paste (max 64 MiB) |
| Agents & Host | `claude.chrome` | `false` | Allow Claude Code host browser extension control |
| Agents & Host | `claude.remoteControl` | `false` | Enable Claude Code `/remote-control` proxy support |
| Agents & Host | `env.rememberHostCommands` | `false` | Cache `sbxenv.yaml` host command approvals until text changes |
| Agents & Host | `mounts.allowSensitiveState` | `false` | Allow mounts overlapping `sbx` state/credential dirs |
| Agents & Host | `sandbox.fuse` | `true` | Expose `/dev/fuse` + `SYS_ADMIN` (create-time) |
| Agents & Host | `ssh.agentForwardingEnabled` | `true` | Forward host SSH agent into sandboxes (restart daemon) |
| Agents & Host | `ssh.agentSocketPath` | `""` | Fixed SSH agent socket path (restart daemon) |
| Git Clone | `clone.originFromSource` | `false` | Point clone `origin` at `/run/sandbox/source` |
| Git Clone | `clone.legacyTcpRemote` | `false` | Legacy unauthenticated localhost:9418 TCP Git remote |
| Images & Disk | `platform.images.registryMirror` | `""` | Docker Hub mirror host (no scheme) |
| Images & Disk | `platform.images.useDHI` | `false` | Use Docker Hardened Image default variants |
| Images & Disk | `sandbox.disk.dockerVolume` | `10g` | Default `/var/lib/docker` size (min 512 MiB; override `DOCKER_SANDBOXES_DOCKER_SIZE`) |
| Kits | `kit.allowedSources` | `["docker.io/"]` | Allowed remote kit source prefixes (`["*"]` allows all) |
| Kits | `kit.allowLocalKits` | `true` | Allow local directories and ZIPs |
| Kits | `kit.requireSignature` | `false` | Enforce Cosign/Sigstore kit signatures |
| Kits | `kit.trustedSigners` | Docker employees | JSON array of `{identity, issuer}` or `{key}` objects |
| Kits | `kit.ignoreTransparencyLog` | `false` | Allow private `--tlog-upload=false` signatures with TSA |
| Secrets | `secret.custom.defaultHeaders` | 7 auth headers | Default headers for `set-custom` without `--header` |
| Models & MCP | `model.server.enabled` | `true` | Enable bundled `llmman` host service |
| Models & MCP | `mcp.forceLocalGateway` | `false` | Force local MCP gateway over SaaS gateway |
| Skills | `skills.defaultMode` | `readonly` | Default `--skills` mode (`off`, `readonly`, `readwrite`) |
| Daemon & Logs | `daemon.log.maxSizeMB` / `maxBackups` / `maxAgeDays` | `50` / `3` / `0` | Rotation settings for `daemon.log` (restart daemon) |
| Telemetry | `telemetry.disabled` | `false` | Disable CLI/daemon telemetry (or `SBX_NO_TELEMETRY=1`) |
| Diagnostics | `diagnostics.autoUpload` / `autoUploadErrorCooldownInDays` | `""` / `1` | Auto-upload redacted daemon error bundles (`yes`/`no`) |

**v0.55 Migration Note:** Legacy `DOCKER_SANDBOXES_*` overrides for clipboard, kit sources/signatures, model providers, and SSH auto-create are ignored in v0.55+; migrate them via `sbx settings set <key> <value>`.
