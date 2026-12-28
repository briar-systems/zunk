# slab

A small, fully extensible agent harness.

Everything in slab is an extension: the agent loop, the context builder, model providers, tools, approval, undo, and the terminal interface itself. Any of them can be disabled or replaced. The core is deliberately small and does five things: it keeps the session journal, enforces permissions, routes calls between extensions, loads extensions, and manages their settings.

The core is written in [Mach](https://github.com/briar-systems/mach) and extensions are written in [mevl](https://github.com/briar-systems/mevl). slab is a single binary of under 3 MB for Linux, macOS and Windows.

## Build

Requires Mach 8.

```sh
mach dep pull .
mach build . --profile release
mach test .
```

The binary is written to `out/<target>/release/bin/`.

## Usage

```sh
slab                      # start an interactive session
slab -c                   # continue the most recent session
slab run "fix the tests"  # run a single prompt and print the response
slab undo                 # undo the last turn and its file changes
slab log                  # show the session journal
slab doctor               # check the configuration and extensions, also while slab is open
slab list                 # list extensions, their permissions and what is wrong with them
```

### Interface

| Key | Action |
|---|---|
| `ctrl+p` | Open the command, session, setting and extension launcher |
| `f1` | Help, with all commands and shortcuts |
| `f2` | Settings |
| `f3` | Go to the sidebar. Again to hide it |
| `esc` | Go back, or stop the turn. Twice while idle opens `/rewind` |
| `ctrl+b` | Move the running command to the background |
| `ctrl+o` | Expand or collapse long output |

The sidebar shows what is going on: context, usage, subagents, background jobs, changed files and, if enabled, git. In the sidebar:

| Key | Action |
|---|---|
| `↑` `↓` | Select an item |
| `enter` | Open its details in the conversation area. Again to scroll them |
| `→` | Show its actions, such as stopping a job or mentioning a commit in your message |
| `←` | Collapse the section |
| `tab` | Go to the next tab |
| `ctrl+←` `ctrl+→` | Move the edge of the sidebar |
| Type | Search all sections |
| `esc` | Clear the search, close the details, and return to the input box, in that order |

The width of the sidebar follows the window. Drag its edge to change it, or double-click the edge to reset it.

Every section is also a command, such as `/jobs` or `/changes`. Sections can be reordered or removed from the sidebar in the settings, and their commands keep working. Sending a message returns to the conversation.

The bar at the bottom shows the shortcuts available at any time, and all of them can be changed in the settings. The interface supports the mouse: click, right-click for actions, scroll, and select text to copy it. Hold shift to use the terminal's own selection.

Copying uses the terminal clipboard, which also works over SSH, and `wl-copy`, `xclip` or `xsel` if installed. On Linux, `ctrl+v` needs one of these to paste from other applications, and `wl-clipboard` or `xclip` to paste images.

Type `/` for commands or `@` for files of the project. `↑` and `↓` select a suggestion and `enter` takes it. The path of a file is inserted into the message, while images and documents the model can take are attached. `ctrl+z` and `ctrl+y` undo and redo, also after `ctrl+c` cleared the input box.

Empty sessions open with a welcome panel (`terminal.welcome`) showing the active model, working mode, quick actions, and recent sessions until the first message is sent.

### Attachments

A message can have images, PDFs, audio, video and text files attached. Paste a copied image with `ctrl+v`, drop a file on the window, paste its path, or use `/attach path`. A dropped or pasted text file is inserted as its path, use `/attach` to include its content. Attachments are listed above the message. Remove one with a click on its `×`, or the last one with backspace at the start of the message. On the command line, use `slab run -a chart.png "what does this show?"`.

Which types work depends on the model. If the current model does not accept one, slab says so next to the attachment, and the model is only told the file's name. The model can also open images and other files in the project by itself with the `read` tool. If a provider does not report what its models accept, set it under Accepted attachments in the settings.

Attachments are copied to `.slab/blob` in the project, so a session still has them after the original is gone.

### Commands

| Command | Action |
|---|---|
| `/model` | Switch models |
| `/effort` | Change the reasoning effort |
| `/mode` | Choose Plan, Build or Autonomous working mode for this session |
| `/retry` | Restore a failed turn's prompt to the input box for review |
| `/attach` | Attach a file to your message |
| `/provider` | Manage providers, sign-in and API keys |
| `/context` | Show and edit what is sent to the model |
| `/compact` | Compact the conversation |
| `/summary` | View and edit the compaction summary |
| `/usage` | Show token usage, cost and limits |
| `/undo`, `/rewind` | Undo the last turn, or go back to any earlier message |
| `/clear` | Start a new session |
| `/sessions` | Show the sessions of this project, to open, rename, delete or search them |
| `/history` | Browse turns in this session, or search turns across this project |
| `/bookmark` | Bookmark the latest finished turn with an optional label |
| `/bookmarks` | Show bookmarked turns in this project |
| `/fork` | Branch the conversation through the latest finished turn or a turn number |
| `/rename` | Rename the session |
| `/tasks` | Show and manage the session task checklist |
| `/skills [query]` | Browse discovered local `SKILL.md` skills and manage opt-in |
| `/skill <name> [note]` | Load an enabled skill into the conversation |
| `/agents`, `/jobs` | Show subagents and background jobs |
| `/changes`, `/check` | Show the files changed in this session, and the result of the project check |
| `/web` | Configure and test web search providers, inspect the cache and reset cooldowns |
| `/doctor` | Run offline configuration checks, or probe a local model API with `/doctor model` |
| `/extensions` | Browse, install and manage extensions |

### Web search and diagnostics

`/web` opens the Web sidebar view to save Brave or Tavily API keys privately, set a SearXNG base URL, select an engine, toggle failover, clear the session cache, or reset local cooldowns. Keys are kept out of settings and command history. Run `/web use auto|brave|tavily|searxng|duckduckgo`, `/web test [provider]` (sends one live search for `example`, which may use API credit), `/web failover on|off`, or `/web clear`.

`/doctor` starts with the problems that keep tools blocked, such as an extension that failed to load or two that take over the same part of slab, each with the way to solve it. It also names the extensions that take over a part of slab. It then checks the active model, registered tools and disabled overrides, approval mode, turn limits, MCP and LSP servers (including extension-provided `lsp.server.*` servers), and web search status offline. Run `/doctor model [provider]` to send one unauthenticated `/models` probe to a configured loopback OpenAI-compatible provider.

`slab doctor` and `slab web` print the same reports on the command line. They need no session, so they also work while slab is open and are not added to a conversation. `slab doctor` also runs while tools are blocked, when other commands refuse to start, and then exits with status 1. The footer says "tools blocked" instead of "ready" for as long.

### Messages during a turn

Messages sent while a turn is running are queued until it ends. Press enter again to send the queued message with the model's next step, and once more to stop the turn and send it immediately. Press up or click a queued message to edit it. The `queue_mode` setting sends every message with the next step by default.

### Undo, retry and rewind

`/undo` reverts the last turn, including its file changes. `/rewind` goes back to any earlier message, optionally restoring files, and puts that message back in the input box. `/changes` shows the files changed in the session with their diffs and lets you revert a whole file or an individual hunk without rewinding the conversation. Reverts are refused while a turn or subagent is running, or when a file was modified outside of slab. Changes made by shell commands cannot be reverted. After a failed turn, `/retry` restores your prompt and attachments to the input box so you can review or edit them before sending again.

### Working modes

`/mode` switches the session between **Plan** (read-only exploration and planning, blocking edits, shell commands, and subagent delegation), **Build** (the default policy configured under `/approve`), and **Autonomous** (skips approval prompts for the current session without altering your saved `/approve` settings, while other gates continue to apply). The mode is kept when slab reloads its extensions, and resets to Build when the session closes or another one is opened.

### Background jobs

The model can run commands in the background, such as a dev server or a long build, and `ctrl+b` moves the current command there. The model is notified when a job finishes. Jobs are stopped when slab exits. `slab run` waits up to ten minutes for them, which can be changed with `loop.background_timeout`.

### Subagents

The model can delegate tasks to subagents. Each has its own context window and returns only its final message. Two types are built in: `general` can do everything the main agent can, and `explore` is read-only. More can be defined in the `agents.types` setting, each with its own instructions, model and tools. Subagents ask for approval like the main agent, and undo covers their changes. By default they cannot start subagents of their own, see `agents.max_depth`.

### Git

The `git` and `github` extensions are included but disabled by default. Enable them on the extensions page, or in `slab.toml`:

```toml
[ext]
github = true  # also enables git
```

| Command | Action |
|---|---|
| `/issues`, `/pulls` | Show issues, and pull requests with their CI checks and logs |
| `/log` | Show the commit graph |
| `/github` | Manage the GitHub account. slab uses the account of the GitHub CLI if it is installed, or an access token |

All of them are in the sidebar, together with the current branch, its pull request and CI status. Opening an item shows its description, comments, checks or diff. Nothing there changes the repository or GitHub.

The model can read issues, pull requests, CI results and logs, and watch them: it is notified about new comments, commits, CI results and merges, without waiting or polling. You can also start watching an item with its actions. After ten turns in a row started by events, further ones wait for you.

Anyone can comment on a public repository, and a comment could try to instruct the model. By default the model is only sent comments by people with write access, and text by others is marked as such when it reads an issue. See `git.comments_from`.

### Messages between sessions

Agents in different sessions can message each other, across projects on the same machine. Name your sessions with `/rename` and ask one agent to contact the other. Sending requires approval, and after ten turns in a row started by other sessions, further messages wait for you. See the settings of `sessions`.

## Models

`/provider` lists all providers and their status:

- **ChatGPT**, with your existing plan. slab uses the [sign-in OpenAI provides](https://developers.openai.com/siwc/token-sharing-open-source) for locally running apps. It receives its own tokens and never sees your password, and usage counts toward your plan.
- **Claude**, with an API key, billed by usage. Anthropic does not let other apps use a Claude plan. The default model, Claude Opus 5.6, requires an account with [30-day data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention).
- **Ollama** and **LM Studio**, detected automatically when running.
- **OpenRouter, OpenAI, Gemini, Groq, Mistral** and **DeepSeek**, with an API key. Enter the key, or use one from an environment variable. These are billed by usage.
- **Any other OpenAI-compatible API**, added under "Custom" or in `slab.toml`. Extensions can add support for other APIs, see [doc/extensions.md](doc/extensions.md#providers).

Credentials are stored in files only you can read, in `~/.slab/secret`, and never appear in the journal. Several providers can be used at the same time, each with multiple accounts.

`/model` lists the models of all connected providers. slab never switches providers on its own when one is unavailable or has reached a limit.

When Claude declines a request, the API retries it on the model Anthropic recommends for that, and slab tells you which one answered. Each attempt is billed. Turn it off with `claude.fallback`.

## Context

`/context` shows exactly what is sent to the model: the complete system prompt, the instruction files, and every tool. The system prompt is a single template with nothing added behind the scenes, and all of it can be edited. Prompts, limits and tools can be overridden per model with patterns such as `qwen*`.

Personal instructions go into `~/.slab/AGENTS.md`, project instructions into the project's `AGENTS.md` or `CLAUDE.md`.

### Skills

slab discovers local `SKILL.md` skills under project (`.slab/skills`, `.agents/skills`) and user (`~/.slab/skills`, `~/.agents/skills`) folders. Project skills stay disabled until explicitly enabled in `/skills` and are pinned by their SHA-256 hash so any edit on disk requires re-approval. Only enabled skills are listed to the model, and full instructions are loaded on demand via the `skill` tool or `/skill`. See [doc/skills.md](doc/skills.md).

### Compaction

slab compacts the conversation automatically before the context window is full, including in the middle of a turn. The model writes a summary, which replaces the older messages in its context. Your own messages are kept verbatim alongside it. The full conversation stays visible and in the journal, and undo works across compaction.

Every request sends the whole conversation again, so with a large window it is already compacted at 100,000 tokens to save usage. This applies to subagents too, and to the shares `/summary` keeps of recent and your own messages. A conversation that stays above that, for example because of a long system prompt, is only compacted again when at least a quarter of it can be replaced. "Compact at size" in `/summary` changes the size, and 0 turns it off. In slab.toml it is:

```toml
[setting.compact]
max_tokens = 150000
```

`/compact` compacts manually and accepts instructions, such as `/compact keep the API details`. `/summary` lets you view, edit or undo the summary, and has the compaction settings.

## Usage and cost

`/usage` shows tokens and cost for the last turn, the session and all sessions, along with the current rate and provider limits. The sidebar shows what all your sessions and their subagents used in the last five hours, and during a turn how much of it is from subagents. Limits you are close to also appear there. Cached tokens cost far less, so they are listed next to the others and not added to them. Prices and limits come from the providers, except for Claude, whose API reports no prices, so slab has a list of them. Where a provider does not report them, slab shows them as unknown, and you can set prices yourself:

```toml
[setting.usage]
budget = 50                                          # dollars per 30 days, only a warning
prices = { "qwen*" = { input = 0.3, output = 1.2 } } # per million tokens
```

OpenAI does not report how much of a ChatGPT plan is left, only when the limit is reached. What the sidebar shows is the sum of what slab used, not what is left. See its [usage page](https://chatgpt.com/settings/usage).

## Configuration

Slab keeps personal files in `~/.slab` on every platform. This includes settings, extensions, approvals, credentials and shared session state. Keep this folder private. Each project's `.slab` still holds its own session history.

If upgrading from the old layout, close Slab and move the contents of its config and state folders (on Linux, `~/.config/slab` and `~/.local/state/slab` by default) into `~/.slab`. Preserve permissions and any existing history. Check for conflicts before replacing files. Slab does not import the old folders automatically.

Settings are read from `~/.slab/slab.toml` and from `slab.toml` in the project, which takes precedence. Everything can be changed on the settings page, which applies changes immediately and saves them to the right file.

```toml
[setting.models]
model = "box/qwen3-coder"

[setting.openai.providers.box]  # a custom provider named "box"
url = "http://192.168.0.9:8080/v1"
key = "BOX_KEY"                 # environment variable with the API key, optional

[setting.check]
command = "make test"           # must pass after a turn that changed files

[setting.terminal]
theme = "dark"                  # or "light"
dark  = { accent = "#d98a4e" }
```

A project's `slab.toml` may come from someone else's repository, so slab does not start with it until you have reviewed it with `slab approve`. Any later change has to be approved again, except those made on the settings page.

## Extensions

`/extensions` opens the extension catalog alongside your installed, project, optional, and built-in extensions. The catalog lists curated extensions (`mach` at `https://github.com/briar-systems/slab-ext-mach`), the example extensions (`atomic`, `clock`, `parrot`, and `provider-check`, which adds `/provider-check` to test a model provider), and any saved entries from `extensions.sources`. Everything in the catalog is displayed as metadata only and is never fetched automatically.

To install an extension, pick an entry from the catalog or enter a folder path or Git URL, adding `#folder` for an extension in a subfolder. slab fetches it into a review view where you can inspect its permissions, requirements, the parts of slab it takes over, and individual files before confirming installation. If two installed extensions take over the same part, choose one on the same page. Tools are blocked until you do, and only the chosen one is used for that part. Built-in extensions can also be ejected to edit them.

Save frequently used folders or Git URLs under `extensions.sources` using `Edit saved sources` on the extensions page or in `slab.toml`:

```toml
[setting.extensions]
sources = { custom = "~/dev/my-ext", team = "https://github.com/org/extensions.git#review" }
```

An extension is a folder with an `extension.toml` and a `main.mevl`. This one wraps the agent loop, which its `extension.toml` declares with `overrides = ["loop"]`, and undoes every failed turn:

```
use slab.role

fun turn_take(request: any) any do
    var result: any = role.call("loop", request)
    if result.ended == "failed" do
        role.call("command.undo")
    end
    ret result
end

role.provide("loop", turn_take)
```

```toml
# slab.toml
[ext]
atomic = "./example/atomic"
```

To customize a built-in extension, eject it on the extensions page or from the command line:

```sh
slab eject loop my/loop
```

See [doc/extensions.md](doc/extensions.md) for the extension guide and [doc/architecture.md](doc/architecture.md) for how slab works internally.

## Security

Extensions can only do what their manifest requests, and you approve that before they run. If the files change afterwards, the extensions page shows a diff, and you can approve the new files or restore the old ones. The file tools cannot write outside the project, to `.git`, or to slab's own files, regardless of what the model attempts.

Tools that can change something ask first. An approval can cover a single call, commands that start the same way such as `git status`, or the whole tool, for the rest of the session. It is kept when the session is resumed, and `/approve` lists and removes what is allowed. Commands that chain others, use variables or write to files always ask. To allow commands permanently, add them to `approve.allowed_commands`. When you choose No, you can type a reason for the model.

Shell commands are different from file tools. Once approved, a command runs with your full user permissions. slab records that it ran, but cannot undo its effects.

## License

MIT
