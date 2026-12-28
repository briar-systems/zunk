# Language Server Protocol (`lsp`)

`lsp` is an opt-in built-in extension that connects zunk to stdio language servers for diagnostics, go-to-definition, find-references, hover documentation, document/workspace symbols, and read-only rename previews.

## Enabling

Install an extension for your language, which enables `lsp` and brings the configuration of the language server:

```sh
zunk install https://github.com/briar-systems/zunk-ext-rust
```

There are extensions for [C and C++](https://github.com/briar-systems/zunk-ext-c), [C#](https://github.com/briar-systems/zunk-ext-csharp), [Go](https://github.com/briar-systems/zunk-ext-go), [Java](https://github.com/briar-systems/zunk-ext-java), [Mach](https://github.com/briar-systems/zunk-ext-mach), [mevl](https://github.com/briar-systems/zunk-ext-mevl), [Python](https://github.com/briar-systems/zunk-ext-python), [Rust](https://github.com/briar-systems/zunk-ext-rust), [TypeScript and JavaScript](https://github.com/briar-systems/zunk-ext-typescript) and [Zig](https://github.com/briar-systems/zunk-ext-zig). Each says how to get its language server.

For a language without one, enable `lsp` in `zunk.toml` (user or project) and configure the server under `[setting.lsp.servers.<name>]`:

```toml
[ext]
lsp = true

[setting.lsp.servers.lua]
command    = ["lua-language-server"]
extensions = [".lua"]
```

Any project `zunk.toml` change requires `zunk approve` before zunk applies it.

## Safety and Approvals

Language servers are external processes running with your user permissions, so `lsp` enforces two safeguards:

1. **Lazy startup only**: `lsp` never spawns configured language servers on session startup. A server starts only when a tool needs it or when you start it explicitly with `/lsp`.
2. **Confirmation for each project**: Before a server starts in a project for the first time, `lsp` asks. The question shows the command, the project and what the server runs of it: many servers execute build scripts, macros or build files of a project and download its dependencies, so answer no in a project you do not trust. You can allow it until the session ends or always for this project. The approval mode does not matter, so `allow` does not skip the question. Without anyone to ask, as in `zunk run`, the server does not start.

Approvals are bound to the exact `(workspace, server, command)` tuple. Changing a server's `command` invalidates any prior approval and prompts again. You can also revoke approvals at any time from `/lsp`.

## Server Configuration

All fields under `[setting.lsp.servers.<name>]`:

| Field | Type | Default | Description |
|---|---|---|---|
| `command` | `[]str` | `[]` | Program and arguments launched via `process.start_pipe` (no shell). |
| `extensions` | `[]str` | `[]` | File extensions handled by this server (for example `[".mach"]`). |
| `language_ids` | `table` | `{}` | Optional extension-to-`languageId` overrides (for example `{ ".h" = "cpp" }`). |
| `projects` | `[]str` | none | Files that mark the folder of a project, such as `["Cargo.toml"]`. The server works on the outermost such folder a file is in, and on several when there are more. |
| `root_uri` | `str` | none | Root URI or path for `initialize`, in place of the project of a file. Without either it is the workspace folder. |
| `initialization_options` | `table` | `{}` | Sent as `initializationOptions`, and the answer when the server asks for its settings, by section, such as `{ python = { pythonPath = ".venv/bin/python" } }`. |
| `enabled` | `bool` | `true` | Set `false` to disable a server without deleting its configuration. |
| `timeout` | `number` | `15` | How many seconds an answer may take (`1` to `300`), including the time the server takes to load the project. |
| `runs` | `str` | none | What the server runs of a project by itself. It is shown when you are asked whether it may start. |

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

The model is offered these tools once the project has a file for a server that is set up, by a language's extension or in `lsp.servers`. Until then they would only cost tokens, so they are left out, and `/context` shows why. A server that is disabled or has no `command` does not count, nor does a language without a server. A server without `extensions` counts for every project, since it is only used by its name.

- Files that `.gitignore` names do not count, unless zunk writes them, and neither does what is in `node_modules`, `__pycache__` and `.venv`.
- A file that zunk writes counts from the next request. One that comes from elsewhere, such as an editor or a command, is found when the project is searched again. That happens after 50 times as long as the last search took. Depending on the machine, this is less than a second in a project with 1,000 files, about a minute in one with 100,000 and correspondingly more in a larger one. Files that `.gitignore` names take time too.
- A large project is searched in the background after the first second. If the first file of a language is only found then, the tools are missing from the first requests.
- Once offered, the tools stay until the session is closed, even if the last file of a language is deleted. Disabling the server removes them.

Before each answer, `lsp` compares the files of the project with what the server last saw, and tells it what changed, whether zunk, a command or an editor changed it. Most servers do not look by themselves. In a project with more than 20,000 files it only compares the first 20,000, in the order of their paths, and leaves out `.git`, `node_modules`, `__pycache__` and `.venv`. A search for symbols with `query` still finds every language of the project, however late its files come. While `lsp` looks at the files it keeps answering others, such as the sidebar.

`lsp` then waits until the server has loaded the project, up to `timeout`. If the server is still busy by then, the answer says that it may be incomplete.

## Interface

- `/lsp` opens the **LSP** sidebar view (`view.lsp`), showing configured servers, status, diagnostic counts (`E`/`W`), open documents, stderr tail, and Start / Stop / Restart / Revoke approval actions.
- `/lsp status`, `/lsp start <server>`, `/lsp stop [server]`, `/lsp restart <server>`, and `/lsp revoke <server>` control servers directly from the input box.
