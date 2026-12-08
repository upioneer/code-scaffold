# Docker Sandboxes: Agents, Workspaces, Git & Local Workflows

This reference covers all ten built-in AI coding agents, workspace isolation modes, Git workflows, local port publishing, host service access, shared agent skills, and CI/headless automation for local Docker Sandboxes (`sbx`).

## 1. Built-In Agents Matrix

Every built-in agent resolves to a v3 OCI workload kit under `docker.io/sbx/<NAME>:latest` (`sbx` v0.45+) and runs inside an isolated microVM with a private Docker Engine and host-side credential proxy.

| Agent | CLI Name | Default Startup Command | Authentication Methods | Base Image / Template |
| :--- | :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `claude --dangerously-skip-permissions` | `sbx secret set anthropic` or `/login` OAuth | `docker/sandbox-templates:claude-code` |
| Codex | `codex` | `codex --dangerously-bypass-approvals-and-sandbox` | `sbx secret set openai --oauth` or `sbx secret set openai` | `docker/sandbox-templates:codex` |
| Copilot | `copilot` | `copilot --yolo` | `sbx secret set github --command 'gh auth token'` | `docker/sandbox-templates:copilot` |
| Cursor | `cursor` | `cursor-agent --yolo` | `sbx secret set cursor` or interactive OAuth (`api2.cursor.sh/auth/poll`) | `docker/sandbox-templates:cursor-agent-docker` |
| Devin | `devin` | `devin --permission-mode dangerous --respect-workspace-trust=false` | Interactive sign-in (reused via host proxy) | `docker/sandbox-templates:devin-docker` |
| Docker Agent | `docker-agent` | `docker-agent run --yolo` | Multi-provider (`openai`, `anthropic`, `google`, `xai`, `nebius`, `mistral`, `openrouter`) | `docker/sandbox-templates:docker-agent` |
| Droid | `droid` | `droid` (no implicit flags) | `sbx secret set droid` or interactive OAuth | `docker/sandbox-templates:droid-docker` |
| Kiro | `kiro` | `kiro-cli chat --trust-all-tools` | Device flow (`kiro-cli login --use-device-flow`) | `docker.io/sbx/kiro:latest` |
| OpenCode | `opencode` | `opencode` (TUI mode) | Multi-provider secrets, Copilot `github` token, or custom secret for OpenCode Zen | `docker/sandbox-templates:opencode` |
| Shell | `shell` | `bash -l` | Pre-store provider secrets with `sbx secret set` before launch | `shell` base image |

### Argument Forwarding Rules
Options before `--` configure the sandbox; arguments after `--` pass to the agent:
* **Flag first (`-` prefix):** Appends to the agent default startup flags (preserving bypass flags such as `--dangerously-skip-permissions`). Example: `sbx run --name my-box -- -c`.
* **Bare word or prompt first:** Replaces default `CMD` arguments while keeping `ENTRYPOINT` arguments. To preserve a permission flag when passing a prompt, lead with the flag:
  ```console
  sbx run codex -- --dangerously-bypass-approvals-and-sandbox "fix the build"
  ```
* **Kiro `ENTRYPOINT` note:** Kiro stores `chat --trust-all-tools` in `ENTRYPOINT`, so pass a prompt directly (`sbx run kiro -- "explain this project"`) without repeating `chat`.
* **Alternate subcommands:** Use `sbx exec -it <sandbox-name> <agent> <subcommand>` to bypass startup defaults.

### Agent-Specific Capabilities & Caveats
* **Claude Code:**
  * **Remote Control:** Enable `/remote-control` with `sbx settings set claude.remoteControl true` (session credentials stay on host; remote env/MCP config is not passed in).
  * **Claude in Chrome:** Enable host browser tab access with `sbx settings set claude.chrome true`, then launch with `sbx run --name <sandbox-name> -- --chrome` (requires Claude subscription OAuth login matching the browser extension).
  * **Agents View:** Run `sbx run --clone claude . -- --dangerously-skip-permissions agents` and instruct Claude Code to use separate worktrees per parallel task.
  * **Session Persistence:** Add `--kit sbx/claude-sessions:1.0.0` (mount path `/home/agent/claude-history`) to retain `/resume` history across `sbx rm` and `--rm` sessions.
* **Codex:**
  * **Session Persistence:** Add `--kit sbx/codex-sessions:1.0.0` (mount path `/home/agent/codex-history`) to retain conversations across sandbox removal.
* **Kiro:**
  * Stores device-flow authentication state inside the sandbox at `~/.local/share/kiro-cli/data.sqlite3`. State persists across restarts until `sbx rm`.
* **OpenCode:**
  * Supports GitHub Copilot via `sbx secret set github`.
  * **OpenCode Zen:** Configure a custom secret and network allow rule:
    ```console
    printf '%s' "$OPENCODE_API_KEY" | sbx secret set-custom --host opencode.ai --env OPENCODE_API_KEY --value-stdin
    sbx policy allow network opencode.ai:443
    ```
  * Press `Ctrl+T` in TUI mode to cycle reasoning variants when using `--model`.
* **User-Level Host Config Isolation:** Sandboxes do NOT import host user directories (`~/.claude`, `~/.codex`, `~/.cursor`). Place project-specific configuration inside the workspace (avoid symlinks to host paths) or share skills with `sbx skills`.

## 2. Workspace Modes & Git Workflows

Choose how code enters and leaves the sandbox when creating it:

| Mode | Creation Syntax | Changes Visible on Host | Agent Git Access | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Direct mount** | `sbx run claude [path]` | Immediately (live RW) | Full (`git` works normally) | Turn-by-turn single-branch collaboration |
| **Host worktree** | `sbx run claude ../wt` | Immediately in worktree | None (`.git` pointer cannot resolve parent repo) | Branch isolation with host-only Git commits |
| **Clone mode** | `sbx run --clone claude .` | After `git fetch sandbox-<name>` | Full (private RW clone inside VM) | Untrusted agents, parallel tasks, clean working tree |
| **Mountless** | `sbx create --name app claude` | After remote `git push` or `sbx cp` | Full (if repo cloned inside VM) | Long-lived isolated per-project sandboxes |

### Clone Mode Mechanics & Constraints
* **Storage Layout:** Host Git root is bind-mounted read-only at `/run/sandbox/source` (note: untracked and `.gitignore` files such as `.env` remain readable inside the sandbox!). The agent edits a private RW clone inside the VM.
* **Create-Time Only:** `--clone` cannot be toggled on an existing sandbox; remove and recreate to switch modes. Rejected if invoked inside a non-main Git worktree (run from the main checkout instead).
* **Host Git Remote (`sandbox-<name>`):** Fetch commits over the user-restricted daemon socket (unavailable while stopped; deleted on `sbx rm`):
  ```console
  git fetch sandbox-<name>
  git log sandbox-<name>/feat/my-feature
  git diff main..sandbox-<name>/feat/my-feature
  git checkout -b feat/my-feature sandbox-<name>/feat/my-feature
  ```
* **Origin Override & Legacy TCP:** Set `sbx settings set clone.originFromSource true` to point `origin` inside the sandbox at `/run/sandbox/source`. Set `sbx settings set clone.legacyTcpRemote true` only for Git clients that ignore `uploadpack` (exposes unauthenticated localhost port 9418; port 9418 cannot be published with `-p` under default transport).
* **WSL Clone Fix:** If `--clone` fails on `\\wsl.localhost\...` with dubious ownership, run:
  ```console
  git config --global --add safe.directory '%(prefix)///wsl.localhost/Ubuntu/home/you/repo'
  ```

### Multiple Workspaces & Path Targets
* Primary workspace mounts at its identical host absolute path (for `sbx run` / `sbx create <agent> <path>`).
* Mount extra directories read-write or read-only (`:ro`), optionally remapping the container target (`PATH:TARGET[:ro]`):
  ```console
  sbx run claude ~/project-a ~/shared-libs:/workspace/libs:ro ~/docs:ro
  ```
* Targets must be absolute POSIX paths other than `/`, without colons or NUL bytes, distinct from the primary workspace, reserved skills paths, and `/run/sandbox/source`.
* **Git Ignore Snapshot:** When the primary workspace is at a Git repo root, `sbx` passes a snapshot of host-ignored paths at create time.

### SSH Commit Signing
SSH agent forwarding is enabled by default when `SSH_AUTH_SOCK` is set (private keys stay on host):
```console
# Host: ensure key is loaded
ssh-add ~/.ssh/id_ed25519

# Inside sandbox: use inline public key instead of host key file path
git config --global gpg.format ssh
git config --global user.signingkey "key::$(ssh-add -L | head -n 1)"
git commit -S -m "feat: signed inside sandbox"
```
If GPG or S/MIME signing is required, commit from the host after edits or re-sign sandbox commits on the host via `git rebase --exec 'git commit --amend --no-edit -S' origin/main`.

## 3. Local Services, Port Publishing & In-Sandbox Docker

* **Publish Ports to Host:**
  ```console
  sbx run --publish 8080:3000 --name web claude
  sbx port publish web 8080:3000        # explicit host port
  sbx port publish web 3000             # OS-assigned ephemeral host port
  sbx port ls web
  sbx port unpublish web 8080:3000
  ```
  * Services inside the sandbox must bind to `0.0.0.0` (IPv4) or `[::]` (dual-stack `/tcp` or `/tcp6`), not `127.0.0.1`.
  * Keep a sandbox running in the background after sessions exit with `sbx run -d --name web claude .`.
  * Note: `sbx run` ignores `--publish` when re-attaching to an existing sandbox; use `sbx port publish`.
* **Access Host Services from Inside Sandbox:**
  Use `host.docker.internal` instead of `127.0.0.1`, and allow `localhost:<port>` in network policy:
  ```console
  sbx policy allow network localhost:11434
  # Inside sandbox:
  curl http://host.docker.internal:11434
  ```
* **In-Sandbox Docker Builds Behind Proxy CA:**
  Containers built inside the sandbox VM do not inherit the sandbox trust store automatically. Export `$PROXY_CA_CERT_B64` if HTTPS downloads fail during `docker build`:
  ```console
  printf '%s' "$PROXY_CA_CERT_B64" | base64 -d > sbx-proxy-ca.crt
  docker build --build-arg HTTP_PROXY --build-arg HTTPS_PROXY --build-arg NO_PROXY -t my-app .
  ```
* **Transfer Files & Persistent Env:**
  * Copy files with absolute sandbox paths: `sbx cp ./src/ my-sandbox:/home/agent/workspace/src`.
  * Persist shell exports for future sessions in `/etc/sandbox-persistent.sh` (sourced by Bash; direct `sbx exec` commands without `bash -c` do not source it).

## 4. Shared Agent Skills (`sbx skills`, Experimental)

Manage a persistent host-side skill store shared with supported agent sandboxes:
* **Install & Manage:** `sbx skills add <owner/repo | git-url> [--skill <name>] [--force]`, `sbx skills ls`, `sbx skills update [name...]`, `sbx skills rm <name...> [--force]`.
* **Import from Host (`sbx skills import [--dry-run] [--force]`):** Scans host agent directories in precedence order:
  1. Codex & Devin: `~/.agents/skills` -> `/home/agent/.agents/skills`
  2. Claude Code: `~/.claude/skills` -> `/home/agent/.claude/skills`
  3. OpenCode: `~/.config/opencode/skills` -> `/home/agent/.config/opencode/skills`
  4. Copilot: `~/.copilot/skills` -> `/home/agent/.copilot/skills`
  5. Cursor: `~/.cursor/skills` -> `/home/agent/.cursor/skills`
  6. Droid: `~/.factory/skills` -> `/home/agent/.factory/skills`
* **Store Paths:** macOS `~/Library/Application Support/com.docker.sandboxes/sandboxes/agent-skills`, Linux `~/.local/state/sandboxes/sandboxes/agent-skills`, Windows `%LOCALAPPDATA%\DockerSandboxes\sandboxes\state\agent-skills`. Cleared by `sbx reset`.
* **Access Modes:** Default is `readonly`. Override at create time with `--skills=off|readonly|readwrite` or globally via `sbx settings set skills.defaultMode readonly`. Sandboxes with `readwrite` can modify skills read by other sandboxes; use `--skills=off` for untrusted isolation.

## 5. CI, Headless Automation & v0.48.0+ CLI Output

* **Headless Auth & Execution:**
  ```console
  echo "$DOCKER_PAT" | sbx login --username <docker-id> --password-stdin
  sbx policy init balanced
  sbx secret import --all
  sbx create --name ci-task --clone claude .
  sbx exec ci-task -- claude --dangerously-skip-permissions -p "Review and commit"
  git fetch sandbox-ci-task
  sbx rm --force ci-task
  ```
* **Scripting Conventions:**
  * Use `--no-input` globally, `--force` to skip confirmations (`--yes` for `sbx logout` and `sbx kit builder history rm`), and `--no-progress` on `sbx create` / `sbx run`.
  * `sbx exec` returns the inner command exit code, `125` if the sandbox launch itself fails, or `127` if the executable is missing.
  * Use `--json` (`--format json`), `--format yaml`, or `-q` (`--quiet`, mutually exclusive with `--format`/`--json`). `sbx diagnose --json` keys checks by stable `id`.
* **v0.48.0+ Flag & JSON Schema Updates:**
  * `--detached` -> `--detach` (`-d`); `--auto-approve`/`-y` (on `sbx env`) -> `--force` (`-f`); `sbx create -q` -> `--no-progress`; `sbx template save -d` -> `--description`; `sbx diagnose -o` -> `--format`.
  * JSON fields use `snake_case`, and `sbx ls --json` / `sbx template ls --json` / `sbx mcp ls --json` return top-level arrays (``.[].name`` instead of `.sandboxes[].name`).
