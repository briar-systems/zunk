# Language Server Protocol (`lsp`)

`lsp` is an opt-in built-in extension that connects slab to stdio language servers for diagnostics, go-to-definition, find-references, hover documentation, document/workspace symbols, and read-only rename previews.

## Enabling

Like `git` and `github`, `lsp` is built into slab and disabled by default. Enable it in `slab.toml` (user or project) and configure your language servers under `[setting.lsp.servers.<name>]`:

```toml
[ext]
lsp = true

[setting.lsp.servers.mach]
command    = ["mach", "lsp"]
extensions = [".mach"]
```

Any project `slab.toml` change requires `slab approve` before slab applies it.

## Safety and Approvals

Language servers are external processes running with your user permissions, so `lsp` enforces two safeguards:

1. **Lazy startup only**: `lsp` never spawns configured language servers on session startup. A server starts only when a tool needs it or when you start it explicitly with `/lsp`.
2. **Explicit user confirmation**: Before spawning an unapproved server command for the first time, `lsp` asks for confirmation via the `ask` prompt, displaying the server name, exact command, and root URI. You can allow it for the current session, persist approval for the workspace, or deny it. Non-interactive runs refuse unapproved server launches rather than running them silently.

Approvals are bound to the exact `(workspace, server, command)` tuple. Changing a server's `command` invalidates any prior approval and prompts again. You can also revoke approvals at any time from `/lsp`.

## Server Configuration Examples

All fields under `[setting.lsp.servers.<name>]`:

| Field | Type | Default | Description |
|---|---|---|---|
| `command` | `[]str` | `[]` | Program and arguments launched via `process.start_pipe` (no shell). |
| `extensions` | `[]str` | `[]` | File extensions handled by this server (for example `[".mach"]`). |
| `language_ids` | `table` | `{}` | Optional extension-to-`languageId` overrides (for example `{ ".h" = "cpp" }`). |
| `root_uri` | `str` | `""` | Optional root URI or path for `initialize`. Defaults to the workspace folder. |
| `initialization_options` | `table` | `{}` | Optional JSON object sent as `initializationOptions`. |
| `enabled` | `bool` | `true` | Set `false` to disable a server without deleting its configuration. |
| `timeout` | `number` | `15` | Per-request timeout in seconds (`1` to `300`). |

### Mach (`mach lsp`)

```toml
[ext]
lsp = true

[setting.lsp.servers.mach]
command    = ["mach", "lsp"]
extensions = [".mach"]
```

### Rust (`rust-analyzer`)

```toml
[setting.lsp.servers.rust]
command    = ["rust-analyzer"]
extensions = [".rs"]
timeout    = 30

[setting.lsp.servers.rust.initialization_options]
checkOnSave = true
```

### TypeScript (`typescript-language-server`)

```toml
[setting.lsp.servers.typescript]
command    = ["typescript-language-server", "--stdio"]
extensions = [".ts", ".tsx", ".js", ".jsx"]
```

### Python (`pyright`)

```toml
[setting.lsp.servers.python]
command    = ["pyright-langserver", "--stdio"]
extensions = [".py", ".pyi"]
```

## Extension-Provided Servers

Language extensions can also register servers without requiring users to edit `[setting.lsp.servers]` or widen `lsp` process grants by providing a `lsp.server.<name>` role supporting `describe`, `start`, `write`, `look`, `wait_output`, `close_input`, and `stop`. Any matching `[setting.lsp.servers.<name>]` table overlays that configuration, and setting a non-empty `command` switches execution to `lsp`'s direct runner.

## Coordinates

All `lsp` tools use **1-based** line and character coordinates matching human editors, `read`, and `search`:

- Inputs (`line`, `character`) must be positive integers starting at `1`. `lsp` converts them to 0-based LSP positions before sending requests.
- Outputs (`lsp_diagnostics`, `lsp_definition`, `lsp_references`, `lsp_hover`, `lsp_symbols`, `lsp_rename_preview`) convert 0-based LSP positions back to 1-based `line:character`.

## Tools

| Tool | Description |
|---|---|
| `lsp_diagnostics` | Return diagnostics grouped by file with line, column, severity, code, and message. Pass `path` to open/sync a file and collect fresh diagnostics, or omit `path` to inspect cached diagnostics from running servers. |
| `lsp_definition` | Go to definition for a symbol at `(path, line, character)`. |
| `lsp_references` | Find references to a symbol at `(path, line, character)` (`include_declaration` defaults to `true`). |
| `lsp_hover` | Get type signature and documentation hover text at `(path, line, character)`. |
| `lsp_symbols` | List symbols in a file (`path`) or search workspace symbols (`query`). |
| `lsp_rename_preview` | Request `textDocument/rename` and format a multi-file diff preview without modifying any files on disk. |

Open documents stay synchronized automatically via `textDocument/didChange` whenever slab writes or edits a file (`effect.write`), and close via `textDocument/didClose` when deleted.

## Interface

- `/lsp` opens the **LSP** sidebar view (`view.lsp`), showing configured servers, status, diagnostic counts (`E`/`W`), open documents, stderr tail, and Start / Stop / Restart / Revoke approval actions.
- `/lsp status`, `/lsp start <server>`, `/lsp stop [server]`, `/lsp restart <server>`, and `/lsp revoke <server>` control servers directly from the input box.
