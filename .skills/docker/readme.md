# Docker Engine

**Version:** 4

**Target:** `.skills/docker`

**Category:** DevOps & Infrastructure

**Keywords:** `docker`, `docker-sandboxes`, `sbx-cli`, `microvm-isolation`, `ai-agent-sandboxes`, `cloud-sandboxes`, `sandbox-kits`, `sbxenv`, `mcp-gateway`, `network-policy`, `credential-proxy`, `sandboxes-sdk`, `container-engine`, `ephemeral-swapper`, `in-place-updates`, `zero-downtime`, `buildkit`, `multi-stage-builds`, `distroless`, `sidecar-diagnostics`, `image-optimization`, `dockerfile`, `docker-compose`, `container-security`, `build-cache`, `healthchecks`, `container-networking`, `rolling-updates`, `container-debugging`, `gpu-passthrough`

## Description
Comprehensive Docker Engine and Docker Sandboxes engineering arsenal featuring microVM AI agent isolation with the sbx CLI, local and cloud sandboxes, Kits v3, declarative sbxenv.yaml environments, host-side credential proxy and MCP gateway, network and Cedar governance policies, the TypeScript Sandboxes SDK, the Ephemeral Swapper Protocol, BuildKit optimization, and sidecar diagnostics.

## Capabilities & Use Cases
* Orchestrates isolated AI coding agent microVMs locally and in Docker-managed cloud infrastructure via the standalone `sbx` CLI with five-layer hypervisor, network, private Docker Engine, workspace, and credential isolation.
* Supports all ten built-in Docker Sandboxes agent workloads (`claude`, `codex`, `copilot`, `cursor`, `devin`, `docker-agent`, `droid`, `kiro`, `opencode`, `shell`) across direct-mount, `--clone` private Git clone, host worktree, multi-workspace, and mountless workflows.
* Secures model provider keys, GitHub tokens, and private OCI registry logins on the host using OS keychains, `--ref` 1Password/AWS Secrets Manager resolvers, `--command` helpers, and `sbx secret set-custom` proxy header injection.
* Declares reproducible local and cloud sandbox environments in `sbxenv.yaml` (`sbx env plan/create/run/exec/rm`) with parameterized `args`, host `lifecycle` hooks, port mappings, and `sbx skills` shared skill stores.
* Builds, composes, signs, and debugs reusable **Kits v3** (`workload`, `mixin`, and `set` images with `# syntax=docker/sandbox-kit:3` and Sigstore verification) alongside Kits v2 and `sbx template` snapshots.
* Routes local and hosted models (`llmman`, Ollama, custom OpenAI/Anthropic endpoints) and Linux `x86_64` NVIDIA VFIO GPU passthrough (`--gpu`) into local sandboxes, and connects IDEs and desktop apps (VS Code, Cursor, Claude Desktop, ChatGPT, Orca, T3 Code) over managed `<name>.sbx` SSH tunnels.
* Integrates the host-side MCP gateway (`sbx mcp`) with OAuth/header secret management, static vs. dynamic primordial tools, and enforces local/organization network L4/L7 HTTP rules, filesystem mount policies, and Cedar MCP access policies (`sbx policy`).
* Automates Cloud Sandboxes (`sbx --cloud`), recurring cloud schedules (`sbx --cloud schedule`), cross-backend filesystem migrations (`sbx move`), and programmatic cloud orchestration using the `@docker/sandboxes` TypeScript SDK and REST API.
* Implements the Ephemeral Swapper Protocol to resolve the container self-destruction paradox and port collision dilemmas for seamless, dependency-free in-place container self-updates with automatic 3-tier capability detection.
* Accelerates multi-stage build pipelines with BuildKit cache mounts (`--mount=type=cache`), secret mounts, distroless/scratch images, Buildx Bake, non-invasive sidecar namespace diagnostics, and host/sandbox probe scripts.

## Usage
Activate this skill whenever designing, building, optimizing, or automating containerized applications with Docker Engine or provisioning, customizing, governing, and automating isolated AI agent environments with Docker Sandboxes (`sbx` CLI, `sbxenv.yaml`, Kits v3, Cloud Sandboxes, MCP gateway, and `@docker/sandboxes` SDK).

## Changelog
* **v4** : Integrated comprehensive Docker Sandboxes coverage across six modular references and `sbx` capability probe scripts covering all 10 built-in agents, local microVM and cloud sandboxes, `sbxenv.yaml`, Kits v3/v2, host-proxy credentials, `llmman`/Ollama models, NVIDIA VFIO GPU passthrough, MCP gateway, SSH editor integrations, local/org governance policies, `sbx --cloud schedule`, `sbx move`, and the `@docker/sandboxes` TypeScript SDK.
* **v3** : Applied the SkillForge Keyword Contract: discovery keywords standardized to the 15 to 30 term lexicon with the skill slug first, mirrored identically across the manifest, readme badge, SKILL frontmatter, and registry index
* **v2** : Standardized ASCII art logo to uniform 6-line ANSI Shadow format.
* **v1** : Initial release featuring the Ephemeral Swapper Protocol, multi-tier capability detection, BuildKit cache mounts, distroless patterns, and sidecar diagnostic injection
