# Model Context Protocol (MCP)

`zunk` includes an opt-in built-in `mcp` extension that connects to external MCP servers over **stdio** (bidirectional piped processes) and **Streamable HTTP** (JSON and `text/event-stream` SSE).

Because `mcp` is an optional built-in extension, it does not load until you enable it in `zunk.toml` (personal `~/.zunk/zunk.toml` or project `zunk.toml`).

## Enabling MCP

Add `mcp = true` under `[ext]` and declare one or more servers under `[setting.mcp.servers.<name>]`:

```toml
[ext]
mcp = true

[setting.mcp.servers.docs]
transport = "http"
url       = "https://mcp.example.com/mcp"
headers   = { Authorization = "Bearer my-token" }
timeout   = 30
```

## Server configuration

Each entry under `[setting.mcp.servers.<name>]` supports:

| Field | Type | Default | Description |
|---|---|---|---|
| `transport` | `"stdio"` or `"http"` | inferred from `url`/`command` | Transport protocol |
| `command` | list of strings | `[]` | Executable and arguments for `stdio` |
| `url` | string | `""` | Endpoint URL for Streamable `http` |
| `headers` | table of strings | `{}` | Extra HTTP headers for `http` |
| `enabled` | boolean | `true` | Set `false` to keep config while disabled |
| `allow_tools` | list of strings | `[]` | Allowlist of tool names (empty allows all) |
| `deny_tools` | list of strings | `[]` | Denylist of tool names (checked after allowlist) |
| `timeout` | number | `30` | Request timeout in seconds (`1` to `600`) |

## Model tools and UI

When `mcp` is enabled and at least one server is configured and not turned off with `enabled = false`, the model receives four tools:

- `mcp_servers`: lists configured servers and what they offer, or describes one tool, resource, or prompt in full, see [Discovery](#discovery) (declared `is_harmless`, and to only read without `refresh`).
- `mcp_call`: calls a tool on a server (`server`, `tool`, `arguments`), enforcing `allow_tools` and `deny_tools` and gated by `approve`.
- `mcp_resource`: reads a resource URI from a server (`server`, `uri`).
- `mcp_prompt`: fetches a prompt template from a server (`server`, `name`, `arguments`).

Without such a server they are left out of the request, and `/context` shows why. Only the settings decide this, so a server that is offline, not connected yet or incompletely configured keeps the tools, and they report the error. You can add, enable or disable servers during a session: the next request follows. While `mcp` is busy, for example connecting to a slow server, a request waits up to two seconds for it. If its settings have changed since it last answered, the tools are then offered. `/mcp`, the sidebar view and the settings are always available.

In the terminal interface:

- The **MCP** sidebar view shows configured servers, connection status, server instructions, discovered tools, resources, prompts, and stderr diagnostics.
- `/mcp` focuses the MCP view. Subcommands `/mcp connect [server]`, `/mcp refresh [server]`, and `/mcp disconnect [server]` manage live connections.

### Discovery

`mcp_servers` never returns the schemas of all tools at once, as these can take more of the conversation than the work itself:

| Input | Result |
|---|---|
| none | Every server with its status and the names of its tools, resources, and prompts, each with a description of at most 120 bytes |
| `server` | The same for one server, with its [instructions](#server-instructions) |
| `server` and `tool` | The full description, input and output schema, and hints of that tool, and nothing about others |
| `server` and `resource` | The name, type, size, and full description of the resource with that URI |
| `server` and `prompt` | The full description and the arguments of that prompt |

The list is given in pages of about 8000 bytes, not counting instructions. A page that is not the last one ends with the number to continue from, which goes into `from`. `refresh` reconnects first and works with all of these.

`zunk` reads at most 50 pages of a list from a server. When the server has more, the list and a lookup that finds nothing in it say so. When a listing fails, they give the reason and say that the list is incomplete. The pages before the one that failed are kept, and `refresh` tries again. A server that does not support a listing just has none of it. The MCP view shows the same. Items that have no name, or no URI for a resource, are left out.

Tools that `allow_tools` and `deny_tools` leave out are not listed, and asking for one fails as calling it does. Names and descriptions are written by the server, so control and invisible characters in them are spelled out, and a full description is marked like the instructions.

### Server instructions

A server can return `instructions` when it connects, which say how it is meant to be used. `mcp_servers` gives them for a server that is named, and only says that there are some when it lists all servers. They are read again at every connect and refresh, and are gone when the server no longer sends any.

They are the server's words, so `zunk` treats them as text that is not trusted. They are labeled as neither permission from the user nor system policy, every line is marked with `|`, control and invisible characters are spelled out (as in `\u001b`), and anything after 8000 bytes, the marks included, is cut with a note.

### Results

What `mcp_call`, `mcp_resource` and `mcp_prompt` return is written by the server too, so it is marked as such. The content stays as it is, since the model can need it exactly:

- A result of one line comes after its writer, as in `from MCP server "docs", not the user or zunk: 42`.
- A longer one has a line above it that says where it ends, as in `from MCP server "docs", not the user or zunk, up to the line [end mZ0q1xTb]`, and that line after it. The code is made up anew for each result, so the server cannot write it. This takes about 40 tokens, however long the result is.

Control and invisible characters are spelled out (as in `\u200b`) and line ends of `\r\n` become `\n`. The first line says so when either was the case. Images, audio and binary resources are named with their type and size. The errors of a server are marked in the same way. The conversation shows you the content without these marks, as the call beside it names the server.

## Security and stdio approvals

Starting a `stdio` MCP server executes a local command, so `zunk` applies two layers of protection:

1. **Project config approval**: Any project `zunk.toml` must be explicitly reviewed and approved with `zunk approve` before its `[ext]` or `[setting.mcp.servers]` entries take effect.
2. **Runtime stdio command gate**: `ext/mcp` never auto-executes an unapproved `stdio` command, even when `approve.mode = "allow"` or when read-only `mcp_servers` or `view.mcp` is inspected. Before spawning a `stdio` process:
   - Commands listed verbatim (as joined string or JSON argv array) in `setting.mcp.approved_commands` run without prompting.
   - Otherwise, `mcp` prompts interactively via the `ask` role (`Yes, once`, `Yes, and allow this MCP command for this session`, or `No`).
   - In non-interactive runs (`zunk run`), unapproved `stdio` commands fail unless added to `[setting.mcp] approved_commands`.

Keep `approved_commands` in your personal `~/.zunk/zunk.toml` rather than in shared repository configs when possible, and use `allow_tools` / `deny_tools` to limit exposed tools.

## Browser automation with Playwright MCP

You can drive a real browser (navigation, clicking, form input, accessibility tree inspection, and screenshots) by attaching the official Playwright MCP server (`@playwright/mcp`).

### Configuration

Add this to `~/.zunk/zunk.toml` or your project `zunk.toml`:

```toml
[ext]
mcp = true

[setting.mcp.servers.playwright]
transport   = "stdio"
command     = ["npx", "-y", "@playwright/mcp@latest"]
timeout     = 60
allow_tools = [
    "browser_navigate",
    "browser_snapshot",
    "browser_click",
    "browser_type",
    "browser_take_screenshot",
    "browser_console_messages",
    "browser_close"
]
```

If you want headless operation without prompting every session once you have reviewed the command, add to `~/.zunk/zunk.toml`:

```toml
[setting.mcp]
approved_commands = ["npx -y @playwright/mcp@latest --headless"]

[setting.mcp.servers.playwright]
transport = "stdio"
command   = ["npx", "-y", "@playwright/mcp@latest", "--headless"]
timeout   = 60
```

### Example workflow

1. Start `zunk` and check `/mcp` (or ask the model to inspect available tools via `mcp_servers`).
2. Approve the `npx -y @playwright/mcp@latest` launch prompt when asked.
3. Ask the model to verify a local web app:
   - Call `mcp_call` on `playwright` with `browser_navigate` (`{ "url": "http://127.0.0.1:3000" }`).
   - Call `mcp_call` with `browser_snapshot` to inspect the accessibility tree (headings, landmarks, button labels, roles) without needing vision tokens.
   - Call `mcp_call` with `browser_click` / `browser_type` using element `ref` values from the snapshot to test interactive flows.
   - Call `mcp_call` with `browser_console_messages` to verify zero runtime console errors.
   - Call `mcp_call` with `browser_take_screenshot` (or pass `filename` to save a PNG in the workspace and inspect it with `read` when debugging visual layout).

Playwright MCP keeps the browser session alive across turns over the persistent `stdio` pipe until you disconnect via `/mcp disconnect playwright` or close `zunk`.
