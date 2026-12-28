# Language Server Protocol (`lsp`)

`lsp` is an opt-in built-in extension that connects slab to stdio language servers for diagnostics, go-to-definition, find-references, hover documentation, document/workspace symbols, and read-only rename previews.

## Enabling

Install an extension for your language, which enables `lsp` and brings the configuration of the language server:

```sh
slab install https://github.com/briar-systems/slab-ext-rust
```

There are extensions for [C and C++](https://github.com/briar-systems/slab-ext-c), [C#](https://github.com/briar-systems/slab-ext-csharp), [Go](https://github.com/briar-systems/slab-ext-go), [Java](https://github.com/briar-systems/slab-ext-java), [Mach](https://github.com/briar-systems/slab-ext-mach), [mevl](https://github.com/briar-systems/slab-ext-mevl), [Python](https://github.com/briar-systems/slab-ext-python), [Rust](https://github.com/briar-systems/slab-ext-rust), [TypeScript and JavaScript](https://github.com/briar-systems/slab-ext-typescript) and [Zig](https://github.com/briar-systems/slab-ext-zig). Each says how to get its language server.

For a language without one, enable `lsp` in `slab.toml` (user or project) and configure the server under `[setting.lsp.servers.<name>]`:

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
2. **Confirmation for each project**: Before a server starts in a project for the first time, `lsp` asks. The question shows the command, the project and what the server runs of it: many servers execute build scripts, macros or build files of a project and download its dependencies, so answer no in a project you do not trust. You can allow it until the session ends or always for this project. The approval mode does not matter, so `allow` does not skip the question. Without anyone to ask, as in `slab run`, the server does not start.

Approvals are bound to the exact `(workspace, server, command)` tuple. Changing a server's `command` invalidates any prior approval and prompts again. You can also revoke approvals at any time from `/lsp`.

## Server Configuration Examples

All fields under `[setting.lsp.servers.<name>]`:

| Field | Type | Default | Description |
|---|---|---|---|
| `command` | `[]str` | `[]` | Program and arguments launched via `process.start_pipe` (no shell). |
| `extensions` | `[]str` | `[]` | File extensions handled by this server (for example `[".mach"]`). |
| `language_ids` | `table` | `{}` | Optional extension-to-`languageId` overrides (for example `{ ".h" = "cpp" }`). |
| `projects` | `[]str` | none | Files that mark the folder of a project, such as `["Cargo.toml"]`. The server works on the outermost such folder a file is in, and on several when there are more. |
| `root_uri` | `str` | none | Root URI or path for `initialize`, in place of the project of a file. Without either it is the workspace folder. |
| `initialization_options` | `table` | `{}` | Optional JSON object sent as `initializationOptions`. |
| `enabled` | `bool` | `true` | Set `false` to disable a server without deleting its configuration. |
| `timeout` | `number` | `15` | How many seconds an answer may take (`1` to `300`), including the time the server takes to load the project. |
| `runs` | `str` | none | What the server runs of a project by itself. It is shown when you are asked whether it may start. |

### Mach (`mach lsp`)

```toml
[ext]
lsp = true

[setting.lsp.servers.mach]
command    = ["mach", "lsp"]
extensions = [".mach"]
```

## Languages as Extensions

An extension can bring a server without `lsp` getting any more permissions. [Languages](extensions.md#languages) describes how. What you set under `[setting.lsp.servers.<name>]` counts over what the extension says, field by field, so this only gives Rust more time:

```toml
[setting.lsp.servers.rust]
timeout = 300
```

With a `command` of your own, `lsp` runs the server itself. The question whether it may start then says that it is not known what the server runs, unless you set `runs` as well.

## Coordinates

All `lsp` tools use **1-based** line and character coordinates matching human editors, `read`, and `search`:

- Inputs (`line`, `character`) must be positive integers starting at `1`. `lsp` converts them to 0-based LSP positions before sending requests.
- Outputs (`lsp_diagnostics`, `lsp_definition`, `lsp_references`, `lsp_hover`, `lsp_symbols`, `lsp_rename_preview`) convert 0-based LSP positions back to 1-based `line:character`.

## Tools

| Tool | Description |
|---|---|
| `lsp_diagnostics` | Return diagnostics grouped by file with line, column, severity, code, and message. Pass `path` to check a file, or omit it to check again all files that were asked about so far. A server that said nothing about a file is reported as such, and not as "No diagnostics". |
| `lsp_definition` | Go to definition for a symbol at `(path, line, character)`. |
| `lsp_references` | Find references to a symbol at `(path, line, character)` (`include_declaration` defaults to `true`). |
| `lsp_hover` | Get type signature and documentation hover text at `(path, line, character)`. |
| `lsp_symbols` | List symbols in a file (`path`) or search workspace symbols (`query`) with the servers of the languages in the project. |
| `lsp_rename_preview` | Request `textDocument/rename` and format a multi-file diff preview without modifying any files on disk. |

Before each answer, `lsp` compares the files of the project with what the server last saw, and tells it what changed, whether slab, a command or an editor changed it. Most servers do not look by themselves. It then waits until the server has loaded the project, up to `timeout`. If the server is still busy by then, the answer says that it may be incomplete.

## Interface

- `/lsp` opens the **LSP** sidebar view (`view.lsp`), showing configured servers, status, diagnostic counts (`E`/`W`), open documents, stderr tail, and Start / Stop / Restart / Revoke approval actions.
- `/lsp status`, `/lsp start <server>`, `/lsp stop [server]`, `/lsp restart <server>`, and `/lsp revoke <server>` control servers directly from the input box.
