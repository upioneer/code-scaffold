# Docker Sandboxes: Governance, Policies & Troubleshooting Playbook

This reference covers local network policy (`sbx policy`), interactive approval queues, L7 HTTP filtering, organization governance (network, filesystem mounts, and Cedar MCP policies), and diagnostics/recovery workflows.

## 1. Local & Organization Network Policy

Every outbound TCP packet (and experimental UDP packet) traverses the host-side proxy. ICMP is always blocked.

### Presets & Precedence
* **Presets (`sbx policy init <preset>`):**
  * `allow-all` (**Open**): Allows all outbound TCP (`**`).
  * `balanced` (**Balanced**): Default deny with baseline allowlist (AI APIs, npm/PyPI/OS repos, GitHub/GitLab, container registries, cloud services, CRL/OCSP).
  * `deny-all` (**Locked Down**): No baseline allows; destinations require explicit user or kit allow rules.
* **Precedence Rules:**
  1. **Deny always overrides allow** across local, kit, and org policies.
  2. When **Organization Governance** is active (`Governance: Managed by <org>`), **only org allow rules grant access** (local and kit allow rules become inactive, visible via `sbx policy ls --wide --include-inactive`), while local and kit **deny** rules remain active on top.

### Managing Local Rules & L7 HTTP Filtering
```console
sbx policy init balanced
sbx policy allow network "api.anthropic.com,*.npmjs.org,myhost:22"
sbx policy deny network --sandbox my-box ads.example.com
sbx create --deny-network ads.example.com claude .

# L7 HTTP method, canonical path (* single segment, ** multi-depth), and query matching
sbx policy allow network api.github.com --method GET,HEAD --path '/repos/org/**'
sbx policy allow network api.example.com --method GET --path '/search' \
  --query 'team=platform' --query 'label=release*'
sbx policy deny network api.example.com --method POST --path '/admin/**'

# Inspect, test, monitor, and remove
sbx policy ls [sandbox] [--wide] [--type network|http|filesystem] [--source local|kit|org] [--created-via default|added|provisioned|approval]
sbx policy check network [--sandbox my-box] api.example.com:443   # exit 1 if denied
sbx policy log [my-box] [--limit 20] [--json | --format yaml]
sbx policy rm network --id <RULE_ID>
sbx policy rm network --resource api.example.com --method GET --path '/search' --query 'team=platform'
sbx policy refresh        # pull latest org policies
sbx policy reset --force  # wipe local rules & re-prompt preset
```
* **Host vs. HTTP Rule Interaction:** A host deny blocks everything (HTTP allow cannot reopen it). A host allow permits all paths unless carved by an HTTP deny. HTTP rules alone allow only matched method/path/query combinations.
* **Hostname Patterns:** `example.com` (exact, does not match subdomains), `*.example.com` (one subdomain level), `**.example.com` (multi-level), `10.0.0.0/8` / `2001:db8::/32` (CIDR, host rules only).
* **Hostname Blocking Caveat:** In local sandboxes, a denied host sharing an IP with an allowed host can still be reachable over non-decrypted TLS or reused HTTP `CONNECT` connections.
* **Experimental Outbound UDP:** Enable `platform.allowExperimentalFeatures true` and `feature.udp-egress true`, then use `--protocol udp` or `--protocol tcp,udp`. Multicast, link-local, broadcast, and local-network UDP (mDNS/SSDP) are always blocked prior to policy evaluation (`<udp local network boundary>`), except `host.docker.internal`.

### Approval Queue (`sbx policy approval`)
Under **Balanced** or **Locked Down** (or org approval-required rules), unmatched requests block and create an approval item:
```console
sbx policy approval ls
sbx policy approval inspect <APPROVAL_ID>
sbx policy approval respond <APPROVAL_ID> --option allow   # or dismiss
```
Approvals create a sandbox-scoped rule for the exact `host:port` (and exact HTTP method+path if matched by an HTTP rule). Failed requests must be retried after approval.

## 2. Organization Filesystem & Cedar MCP Governance

### Filesystem Mount Rules
* Applied to resolved paths (relative paths, `.`, `..`, and **symlink targets** are resolved before checking). Writable workspaces require both `read` and `write` permissions; `:ro` requires `read`.
* Patterns: `~/**` expands cross-platform to user home (`%USERPROFILE%` on Windows; always use `/` after `~`). Windows drive wildcard `*:\data\**`; WSL UNC `\\wsl.localhost\<distro>\**`.
* `mounts.allowSensitiveState` cannot bypass organization filesystem policies.

### Cedar MCP Policies (`MCP` Namespace)
Default deny when governed; `forbid` overrides `permit` and `@requireApproval`.
* **Actions:** `register`, `invokeTool`, `invokePrimordial`, `readResource`, `getPrompt` (`listTools`/`listResources`/`subscribeResource` are not Cedar-gated).
* **Entities & Attributes:**
  * `MCP::Server` (`resource.identityURL`, `resource.type` in `local-stdio | container-stdio | remote-dcr | remote-no-dcr`, `resource.requiresOAuth`, `resource.requiresNetwork`, `resource.command`, `resource.args`).
  * `MCP::Tool` (`resource.name`, `resource.readOnly`, `resource.destructive`, `resource.idempotent`, `resource.openWorld`).
  * `MCP::Resource` (`resource.uri`), `MCP::Prompt` (`resource.name`), `MCP::Primordial` (`"mcp-exec"`, `"code-mode"`, `"mcp-find"`, `"mcp-add"`, `"mcp-config-set"`).
* **Context Guards & Elicitation:**
  ```cedar
  @requireApproval("high-value transfer")
  permit (principal, action == MCP::Action::"invokeTool", resource)
  when {
    resource.name == "approve_expense" &&
    context has args &&
    context.args has amount &&
    context.args.amount <= 500
  };
  ```
* **Limitations:** Principal attribute clauses (`principal.role`) do not match; use org/team scope. `code-mode` and `sbx mcp add` cannot present MCP elicitation prompts, so `@requireApproval` denies inside them.

## 3. Diagnostics, Storage Hygiene & Troubleshooting Playbook

### Essential Diagnostic & Cleanup Commands
```console
sbx diagnose [--json | --format yaml | --format github-issue | --upload]
sbx df [--verbose]
sbx prune [--dry-run] [--filter until=168h]
sbx template prune [--dry-run] [--all]
sbx daemon logs [--tail 200] [--follow]
sbx daemon restart
sbx reset [--preserve-secrets]
```

### Full State Directory Cleanup (Last Resort after `sbx reset`)
* **macOS:** `rm -rf ~/Library/Application\ Support/com.docker.sandboxes/`
* **Windows:** `Remove-Item -Recurse -Force "$env:LOCALAPPDATA\DockerSandboxes"`
* **Linux (XDG):** `rm -rf ~/.local/state/sandboxes/ ~/.cache/sandboxes/ ~/.config/sandboxes/`
* Note: Running `sbx` as `root` on Unix ignores `HOME`, `XDG_*`, `SANDBOXES_STORAGE_ROOT`, and `DOCKER_SANDBOXES_API`, using root's OS-registered home directory.

### Common Issues & Verified Fixes
* **Out of Disk Space:** Default root `/` is 20 GB, Docker `/var/lib/docker` is 10 GB. Override at create time:
  ```console
  DOCKER_SANDBOXES_ROOT_SIZE=40g DOCKER_SANDBOXES_DOCKER_SIZE=20g sbx run claude
  DOCKER_SANDBOXES_CLONED_WORKSPACE_SIZE=100g sbx run --clone claude .
  ```
* **ARM64 Build Fails (Memory Page Size):** Create with 4 KB pages: `sbx create --name box --page-size 4k claude .` (verify via `sbx exec box getconf PAGESIZE`).
* **Slow Git / Filesystem Ops in Direct Mode:** Virtiofs caching is on by default; disable if index corruption occurs: `DOCKER_SANDBOXES_ENABLE_VIRTIOFS_CACHE=0 sbx run <agent>`.
* **Linux `eCryptfs` I/O Error:** Move sandbox state off eCryptfs.
* **Corporate TLS Inspection Certificate Error:** Install PEM `.crt` via `update-ca-certificates` (via mixin or `sbx cp` + `sbx exec`). **NEVER** override `SSL_CERT_FILE` alone, as it breaks trust for the `forward` credential proxy CA! Check `sbx policy log` `PROXY` column (`forward` vs `forward-bypass` vs `transparent`).
* **Unqualified Short Hostnames Fail:** Add full domain via `sbx policy allow network myhost.example.com` and append `LOCALDOMAIN="$(awk '$1 == "search" { $1 = ""; print }' /etc/resolv.conf) example.com"` to `/etc/sandbox-persistent.sh` (glibc processes started from Bash only).
* **Missing `SSH_AUTH_SOCK` Socket:** Custom Ubuntu templates must install `socat` in addition to `openssh-client`.
* **Daemon DB Mismatch After Downgrade:** Run `sbx reset --preserve-secrets`.
* **Sandbox Not Responding (`running (not responding)`):** Run `sbx stop <name> && sbx start <name>`.
* **Firewall Allowlist Domains for `sbx`:** `login.docker.com`, `hub.docker.com`, `api.docker.com`, `marlin-2.docker.com`, `marlin-api.docker.com`, `registry-1.docker.io`, `auth.docker.io`, `dhi.io`, `sbx-diagnostics.s3.us-east-1.amazonaws.com`, plus `api.sandboxes-cloud.docker.com` (cloud CLI) and `connect.docker.com` (Sandboxes API/SDK).
* **Disable Telemetry:** `sbx settings set telemetry.disabled true && sbx daemon restart` (or `export SBX_NO_TELEMETRY=1`).
