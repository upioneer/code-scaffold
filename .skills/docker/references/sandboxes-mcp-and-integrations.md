# Docker Sandboxes: MCP Gateway & Editor / Desktop App Integrations

This reference covers the host-managed Model Context Protocol (MCP) gateway (`sbx mcp`) and managed SSH integrations (`sbx setup ssh`) for connecting IDEs and desktop apps to isolated sandboxes.

## 1. Local MCP Gateway (`sbx mcp`)

The Docker Sandboxes MCP gateway exposes a single MCP endpoint inside the sandbox while managing server definitions, OAuth credentials, stdio processes, and governance policies on the host. It is separate from the Docker Desktop MCP Toolkit.
* **Supported Auto-Configured Agents:** Claude Code, Codex, Devin, Kiro, and OpenCode.

### Registering MCP Servers (`sbx mcp add`)
* **Remote HTTP Endpoint:**
  ```console
  sbx mcp add notion --url https://mcp.notion.com/mcp
  sbx mcp add acme --url https://mcp.acme.com/mcp --disable-http2   # use HTTP/1.1 if streams stall
  ```
* **Remote Endpoint with Secret Header Placeholders:**
  ```console
  sbx mcp add acme --url https://mcp.acme.com/mcp \
    --header 'Authorization: Bearer ${api-key}' \
    --header 'Accept: application/json, text/event-stream'
  sbx secret set mcp:acme:api-key
  ```
  * `${api-key}` resolves to host secret `mcp:acme:api-key` (global scope, literal value only; no `--ref`/`--command`). `sbx` also stores a `:endpoint` binding record. Stop/restart sandbox or `sandboxd` after rotating a header secret.
* **Local Stdio Server (Runs on Host, Outside Sandbox VM!):**
  ```console
  # From MCP registry or OCI server.json / server.yaml (requires host Docker)
  sbx mcp add fetch --local --url https://registry.modelcontextprotocol.io/v0/servers/fetch-mcp/versions/latest

  # Explicit host command
  sbx mcp add playwright --command npx --args @playwright/mcp@latest
  sbx mcp add local-fs --command node --args server.js --dir /srv/data
  ```
  * **Security Warning:** Local stdio servers and containers they spawn execute with **host permissions and host isolation**, not sandbox microVM isolation.
* **Docker Hardened Image Server:** `sbx mcp add fetch --url dhi.io/fetch-mcp:latest`.
* **SSRF Protection:** Pass `--skip-ssrf-check` only for trusted internal endpoints resolving to loopback, private, link-local, or cloud metadata IPs.

### OAuth Configuration & Token Management
* **DCR vs. Pre-Registered Client:**
  ```console
  sbx secret set mcp:slack:client_secret   # if confidential client (set before add)
  sbx mcp add slack --url https://slack.example.com/mcp \
    --client-id <CLIENT_ID> \
    --oauth-authorization-server ./auth-server-metadata.json \
    --resource https://api.slack.example.com/mcp \
    --scope read --scope write
  ```
* **Scope Resolution Order:** (1) `sbx mcp auth --scope`, (2) `sbx mcp add --scope`, (3) protected-resource required scopes, (4) advertised `openid`/`email`/`profile`/`offline_access` (automatically requests `offline_access` for refresh tokens unless `--no-scope` or `auth --scope` is used).
* **Lifecycle Commands:**
  ```console
  sbx mcp auth status [server | --all] [--json]
  sbx mcp auth [server | --all] [--scope ...] [--no-scope]
  sbx mcp auth rm [server | --all]
  ```
  When changing an OAuth client ID/issuer/endpoint for an existing server name, clear the old identity binding: `sbx secret rm mcp:<server>:client_secret:identity`.

### Static vs. Dynamic Modes & Live Updates
* **Static Mode (`--static-mcp`):** Pre-loads only named servers (`--static-mcp notion,linear`), or starts empty with `--static-mcp none` (no dynamic discovery tools exposed).
* **Dynamic Mode (Default when `--static-mcp` omitted):** Pre-loads no servers and exposes `mcp-find`, `mcp-add`, and `mcp-config-set` so agents can search and attach registered servers during a session.
* **Live Load & Unload (`sbx` v0.48.0+):**
  ```console
  sbx mcp load linear --sandbox my-session
  sbx mcp unload linear --sandbox my-session   # local only; persists removal across restarts
  sbx inspect my-session                       # shows MCP mode and connected servers
  sbx mcp ls
  sbx mcp inspect <server> [--sandbox my-session]
  sbx mcp rm <server>
  ```

### Built-In Primordial Gateway Tools
| Tool | Role & Governance Entity (`MCP::Primordial`, action `invokePrimordial`) |
| :--- | :--- |
| `mcp-exec` | Executes a server tool by name through the gateway |
| `code-mode` | Creates an ephemeral JavaScript tool calling multiple MCP tools (disables MCP elicitation approvals inside its body) |
| `mcp-find` | Searches registered server catalog (dynamic mode only) |
| `mcp-add` | Attaches a registered server across restarts (dynamic mode only) |
| `mcp-config-set` | Sets per-session config overrides for an attached server (dynamic mode only) |
| `<server>-authorize` | Starts/restarts OAuth authorization for an OAuth-backed remote server |

## 2. Editor & Desktop App Integrations (`sbx setup ssh`)

Connect editors and desktop apps over SSH to `<sandbox-name>.sbx` while keeping builds, terminals, and agent execution inside the microVM.

### Setup & Connection Architecture
```console
sbx setup ssh                 # writes managed Match *.sbx SSH config
sbx setup ssh --auto-create   # macOS/Windows: registers ChatGPT (codex.sbx) & Claude Desktop (claude.sbx)
sbx setup ssh remove          # removes managed SSH block & desktop connections
```
* **No In-Sandbox SSH Daemon:** `ProxyCommand "sbx" ssh proxy '%n'` relays SSH traffic over the local daemon Unix socket or Windows named pipe, authenticated by your active `sbx login` session.
* **Reserved Username:** `_default_user_` selects the image default user (`agent`).
* **Auto-Create Desktop Connections:** ChatGPT -> `Docker Sandbox (Codex)` (`codex.sbx`, sandbox `ssh-codex`); Claude Desktop -> `Docker Sandbox (Claude)` (`claude.sbx`, sandbox `ssh-claude`). Both are mountless; clone repositories inside the sandbox.
* **Workspace Folder Selection:** Interactive SSH starts in the workspace, but remote editor folder pickers often open at `/home/agent`; explicitly open your mounted host path (or `/home/agent/workspace` for mountless).
* **Behavior Notes:** SSH connections do not forward client env vars. Local SSH port forwarding (`-L`) only targets sandbox loopback (`127.0.0.1`, `::1`).

### Per-Tool Notes & Troubleshooting
* **VS Code (`Remote - SSH`):** On macOS reconnect loops, set `"remote.SSH.useLocalServer": false`. On `KnownHostsCommand` / host-key errors, delete any duplicate `# >>> docker sandboxes (managed) >>>` blocks in `~/.ssh/config` and re-run `sbx setup ssh`.
* **Cursor:** Connects via Remote-SSH to `<name>.sbx` (distinct from running the `cursor` CLI agent inside a sandbox).
* **Claude Desktop:** Requires pre-configured credentials in `sbx`. Warning: OAuth token refresh inside Claude Desktop SSH sessions can write credentials into the sandbox filesystem (and drop the SSH connection on expiry; reconnect via `sbx run --name <sandbox>`). On Windows, if `ProxyCommand error: spawn sh ENOENT` occurs, install Git for Windows and ensure `sh.exe` (`C:\Program Files\Git\bin`) is on user `PATH`.
* **ChatGPT Desktop:** Enable **Full access** inside the remote chat permissions menu (global Settings only adds the menu option).
* **Orca:** Set SSH username to `_default_user_`. Custom images without a C++ compiler (`build-essential`) cannot compile `node-pty` for remote terminals.
* **T3 Code:** Requires `libatomic1` inside the sandbox (included in Docker templates, or pair `--kit docker.io/sbx/t3code-kit:latest`). Check `df -h /` for `ENOSPC` if `t3` install fails. Sandboxed T3 Code is exempt from host Claude Code `managed-settings.json` `bypassPermissions` blocks.
