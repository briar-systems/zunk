# Guide

How to use zunk, from the command line to the settings. Extensions have [their own guide](extensions.md).

## Command line

```sh
zunk                      # start an interactive session
zunk -c                   # continue the most recent session
zunk run "fix the tests"  # run a single prompt and print the response
zunk undo                 # undo the last turn and its file changes
zunk log                  # show the session journal
zunk doctor               # check the configuration and extensions, also while zunk is open
zunk list                 # list extensions, their permissions and what is wrong with them
zunk install ~/my-ext     # review and install an extension, or update it
```

`zunk -c` continues the conversation you last used in this project. It skips blank sessions, even if you opened one more recently. To choose a different conversation, use `/sessions`.

## Interface

| Key | Action |
|---|---|
| `ctrl+p` | Open the command, session, setting and extension launcher |
| `f1` | Help, with all commands and shortcuts |
| `f2` | Settings |
| `tab` / `shift+tab` | Next or previous tab, including Chat |
| `alt+v` | Find a view, change tabs and pins |
| `alt+p` | Pin or unpin the current view. In Chat, choose a view |
| `alt+b` | Show or hide pins. With none pinned, choose a view |
| `alt+i` | Focus pins or return to your draft |
| `ctrl+↑` / `ctrl+↓` | Scroll the pinned views |
| `esc` | Go back, or stop the turn. Twice while idle opens `/rewind` |
| `ctrl+b` | Move the running command to the background |
| `ctrl+o` | Expand or collapse long output |

The top row is for navigation. Look below the input for live activity. Choose what appears there and in what order with **Terminal → Status**. Switching tabs keeps the draft and leaves the turn running. In a prompt, completion list or settings page, `tab` keeps its local meaning.

**Views** (`alt+v`) lists all installed views. Move with `↑` `↓` or `j` `k`. Press `space` to add or remove a tab, `p` to pin or unpin, and `enter` to open. Press `/` to search, then `esc` to leave search. Chat is always the first tab. Commands such as `/jobs` and `/changes` also open views without adding a tab.

In an open view:

| Key | Action |
|---|---|
| `↑` `↓` | Select an item |
| `enter` | Open its details in the conversation area. Again to scroll them |
| `→` | Show its actions, such as stopping a job or mentioning a commit in your message |
| `ctrl+←` `ctrl+→` | Resize the sidebar while a view has focus |
| Type | Search this view |
| `esc` | Clear the search, close the details, and return to the input box, in that order |

**Pins** stay beside Chat. Zunk remembers whether you left the sidebar open or closed (`sidebar`). Press `alt+i` to work with them without touching your draft. From **Views**, `tab` jumps to the selected pin. In a narrow window, pins take the place of the conversation until you go back, without changing that preference.

Pins show open issues and pull requests, running jobs and agents, and unfinished tasks. Empty lists stay out of the way until you press `alt+i`. Open a pin's heading to see the full view, including recent history.

| Key while focused | Action |
|---|---|
| `tab` / `shift+tab` | Jump to the next or previous pin |
| `↑` `↓` or `k` `j` | Move between headings and items |
| `←` `→` | Page through this pin only |
| `enter` / `a` | Open the view or item / show item actions |
| `alt+↑` `alt+↓` | Move this pin up or down |
| `ctrl+←` `ctrl+→` | Move the sidebar divider left or right |
| `m` | Open pin options to set the page size or sidebar width |
| `+` `-` | Show one more or one fewer item per page |
| `c` `d` `s` | One line per item, details and meters, or just the summary |
| `r` / `p` | Restore this pin's defaults / unpin it |
| `esc` | Return to the conversation or view |

Drag the divider to resize the sidebar or double-click it to reset the width. `ctrl+←` and `ctrl+→` also work in an empty input box. If you have a draft, these keys move by word instead. Press `alt+i` first to resize without moving the cursor.

For an exact width, right-click a pin heading or press `m` while focused on a pin. **Sidebar width** applies to all pins. Zunk saves it as a percentage of the window (`sidebar_width`, 10–80%, default 35%). When shown side by side, pins get at least 24 columns and the conversation gets at least 40. Resizing the window leaves your preference intact.

Zunk saves the order, page size and display style. `sidebar_items` defaults to five items per page. Set `items` from 1 to 200 on an individual pin to override it. For example, with GitHub enabled:

```toml
[setting.terminal]
sidebar = true
pins = ["issues", "agents", "usage"]
pin_layout = { issues = { items = 10 }, agents = { style = "detail" }, usage = { style = "summary" } }
```

If you configured `sidebar_order` or `sidebar_hidden`, replace those lists with `pins` for the views to keep alongside Chat and `tabs` for the ones to cycle through.

Scroll up to read what came before. The text stays where it is while a reply streams, and the status says how many new lines there are below. Scroll to the end, or send a message, to follow the conversation again.

The bar at the bottom shows the shortcuts available at any time, and all of them can be changed in the settings. The interface supports the mouse: click, right-click for actions, scroll, and select text to copy it. Hold shift to use the terminal's own selection.

Copying uses the terminal clipboard, which also works over SSH, and `wl-copy`, `xclip` or `xsel` if installed. On Linux, `ctrl+v` needs one of these to paste from other applications, and `wl-clipboard` or `xclip` to paste images.

Type `/` for commands or `@` for files of the project. `↑` and `↓` select a suggestion and `enter` takes it. The path of a file is inserted into the message, while images and documents the model can take are attached. `ctrl+z` and `ctrl+y` undo and redo, also after `ctrl+c` cleared the input box.

Empty sessions open with a welcome panel (`terminal.welcome`) showing the active model, working mode, quick actions, and recent sessions until the first message is sent.

### Status

The row below the input shows what is happening now. To choose what goes on it, edit `terminal.status` in settings or put this in `zunk.toml`:

```toml
[setting.terminal]
status = ["state", "work", "tasks", "git"]
```

That is the default. Earlier parts get room first. Remove a name to leave it out, move it up to give it priority, or use `[]` for no status text. Repeated names count once. Missing extensions and empty parts take no space.

| Name | What it shows |
| --- | --- |
| `state` | The current activity. |
| `work` | Active jobs and agents. Click a count to see them. |
| `tasks` | The first task ready to start, or one in progress if none is ready. Tasks assigned to agents are left out. Click to open Tasks. |
| `git` | The branch or short commit ID, with changed files (`*3`), commits ahead (`↑2`) and behind (`↓1`) when nonzero. Click to open Git. |

Git reads local state when asked and after changes in the session. The status does not open a view, poll a forge or fetch from a remote. A change made outside zunk may not appear until the next turn.

Extensions can add [status providers](extensions.md#status-providers).

### Themes

Press `f2` and choose **Theme** under **terminal**. The picker lists the built-in themes first, then themes from enabled extensions. Changes take effect immediately.

| Theme | Colors |
| --- | --- |
| `dark` (default) | Neutral grays on near-black with the wordmark's blue, green, yellow and red accents |
| `light` | Purple on pale gray |
| `classic` | The original dark theme with purple highlights |
| `tide` | Turquoise on deep blue |
| `ember` | Orange on warm charcoal |
| `paper` | Forest green on ivory |

Try one for a single run with `zunk -s terminal.theme=tide`. To keep it, use the picker or set it in [zunk.toml](#configuration). Each built-in theme also has its own color settings. For example, to change only the accent in `tide`:

```toml
[setting.terminal]
theme = "tide"
tide = { accent = "#ffbacc" }
```

If a saved theme is unavailable, zunk uses `dark` and says so in Settings. It keeps the saved name, so enabling the extension again restores the theme unless you choose another one.

See [Themes for extensions](extensions.md#themes) to contribute a palette.

## Attachments

A message can have images, PDFs, audio, video and text files attached. Paste a copied image with `ctrl+v`, drop a file on the window, paste its path, or use `/attach path`. A dropped or pasted text file is inserted as its path, use `/attach` to include its content. Attachments are listed above the message. Remove one with a click on its `×`, or the last one with backspace at the start of the message. On the command line, use `zunk run -a chart.png "what does this show?"`.

Which types work depends on the model. If the current model does not accept one, zunk says so next to the attachment, and the model is only told the file's name. The model can also open images and other files in the project by itself with the `read` tool. If a provider does not report what its models accept, set it under Accepted attachments in the settings.

Attachments are copied to `.zunk/blob` in the project, so a session still has them after the original is gone.

## Commands

| Command | Action |
|---|---|
| `/model` | Switch models |
| `/effort` | Change the reasoning effort |
| `/mode` | Choose Plan, Build or Autonomous working mode for this session |
| `/prompt <name>` | Load a [saved prompt](#saved-prompts) into the input box without sending it |
| `/prompts` | Browse, load, edit, rename and delete [saved prompts](#saved-prompts) |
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
| `/note <text>`, `/notes` | Save a note for later sessions of the project, and manage the saved ones, if [notes](#notes) are enabled |
| `/agents`, `/jobs` | Show subagents and background jobs |
| `/changes`, `/check` | Show the files changed in this session, and the result of the project check |
| `/web` | Configure and test web search providers, inspect the cache and reset cooldowns |
| `/doctor` | Run offline configuration checks, or probe a local model API with `/doctor model` |
| `/extensions` | Browse, install and manage extensions |

## Web search and diagnostics

`/web` opens the Web view to save Brave or Tavily API keys privately, set a SearXNG base URL, select an engine, toggle failover, clear the session cache, or reset local cooldowns. Keys are kept out of settings and command history. Run `/web use auto|brave|tavily|searxng|duckduckgo`, `/web test [provider]` (sends one live search for `example`, which may use API credit), `/web failover on|off`, or `/web clear`.

`/doctor` starts with the problems that keep tools blocked, such as an extension that failed to load or two that take over the same part of zunk, each with the way to solve it. It also names the extensions that take over a part of zunk. It then checks the active model, registered tools and disabled overrides, which tools are not offered because they have nothing to work with and why, approval mode, turn limits, MCP and LSP servers (including extension-provided `lsp.server.*` servers), and web search status offline. Run `/doctor model [provider]` to send one unauthenticated `/models` probe to a configured loopback OpenAI-compatible provider.

`zunk doctor` and `zunk web` print the same reports on the command line. They need no session, so they also work while zunk is open and are not added to a conversation. `zunk doctor` also runs while tools are blocked, when other commands refuse to start, and then exits with status 1. The footer says "tools blocked" instead of "ready" for as long.

## Messages during a turn

While zunk is working, the send key (`enter` by default) controls when it reads your message. The hint below the queue shows what the next press will do.

1. **Queued**. Send a draft to hold it until the turn ends.
2. **Next step**. Press `enter` with an empty draft to include the message in the next model request, after the current tools finish.
3. **Send now**. Press `enter` again to interrupt. If the current shell command can move to Jobs, it keeps running there while the model responds. Otherwise the current turn stops.

Press `↑` or click a queued message to edit it. Set `terminal.queue_mode` to `"steer"` to start at **Next step** instead of **Queued**.

## Saved prompts

In **Settings → Prompts → Saved**, add a name such as `review` and write the prompt. It can span several lines. Press `ctrl+s` to save. While a prompt is selected there, press `ctrl+r` to rename it or `del` to remove it.

Type `/prompt review` and press `enter` to put it in the input box. Edit it or press `enter` again to send. `/prompt` lists the saved names. Use `/prompts` (which can also be pinned beside Chat) to browse saved prompts, inspect their full text, load one into the input box, edit it, rename it, or delete it with confirmation.

## Undo, retry and rewind

`/undo` reverts the last turn, including its file changes. `/rewind` goes back to any earlier message, optionally restoring files, and puts that message back in the input box. `/changes` shows the files changed in the session with their diffs and lets you revert a whole file or an individual hunk without rewinding the conversation. All three commands include changes made by subagents in plain project subfolders, but not in separate Git worktrees. Reverts are refused while a turn or subagent is running, or when a file was modified outside of zunk. Changes made by shell commands cannot be reverted. After a failed turn, `/retry` restores your prompt and attachments to the input box so you can review or edit them before sending again.

## Working modes

`/mode` switches the session between **Plan** (read-only exploration and planning, blocking edits, shell commands, and subagent delegation), **Build** (the default policy configured under `/approve`), and **Autonomous** (skips approval prompts for the current session without altering your saved `/approve` settings, while other gates continue to apply). The mode is kept when zunk reloads its extensions, and resets to Build when the session closes or another one is opened.

## Background jobs

The model can run commands in the background, such as a dev server or a long build, and `ctrl+b` moves the current command there. The model is notified when a job finishes. Jobs are stopped when zunk exits. `zunk run` waits up to ten minutes for them, which can be changed with `loop.background_timeout`.

Job output stays in temporary files until zunk exits. The Jobs view shows the tail. When output is too large to send to the model, the artifacts extension keeps the full output in the session.

## Subagents

The model can delegate tasks to subagents. Each has its own context window and returns only its final message. Two types are built in: `general` can do everything the main agent can, and `explore` is read-only. More can be defined in the `agents.types` setting, each with its own instructions, model and tools. Subagents ask for approval like the main agent, and undo covers their changes. By default they cannot start subagents of their own, see `agents.max_depth`.

If you started zunk in a parent folder, the model can give a subagent a `folder` such as `api` to work in. For an isolated branch, pass the checkout root as `folder` and set `worktree` to `true`. Paths are relative to the session folder.

## Git

The `git` and `github` extensions are included but disabled by default. Enable them on the extensions page, or in `zunk.toml`:

```toml
[ext]
github = true  # also enables git
```

| Command | Action |
|---|---|
| `/repos` | Show the working repository and the other selected repositories |
| `/git` | Show the local branch, CI and watches |
| `/issues`, `/pulls` | Show issues, and pull requests with their CI checks and logs |
| `/log` | Show the commit graph |
| `/github` | Manage the GitHub account. zunk uses the account of the GitHub CLI if it is installed, or an access token |

Open these views with `alt+v` or pin the ones you want alongside Chat. Opening an item shows its description, comments, checks or diff. Nothing there changes the repository or GitHub.

You can follow several repositories even if you started zunk outside a checkout. For example, `/repos acme/api acme/web` shows both in the views and pins. The first is the working repository. The choice stays with the session. `/repos auto` goes back to your settings or, by default, the checkout's remote. Neither command changes the local branch, the commit log or existing watches.

To start with those repositories in every session, put this in `zunk.toml`:

```toml
[setting.git]
repositories = ["acme/api", "acme/web"]
```

The model can make the same choice with the `repositories` tool. It passes `repos` to replace the list, `[]` to reset it or no arguments to inspect it. Issue, pull request and CI lists cover all selected repositories. A single item or a new watch defaults to the first. The model can pass `repo` for one call without changing the selection.

The model can read issues, pull requests, CI results and logs, and watch them: it is notified about new comments, commits, CI results and merges, without waiting or polling. You can also start watching an item with its actions. Watch events can start any number of turns without waiting for a reply from you. Informational updates wait for the next model request.

Ongoing GitHub pull request and repository watches tell you when a pull request leaves the merge queue without merging and give the reason, even if its own checks still pass. A watch with `only_ci` still waits only for the next CI result.

Anyone can comment on a public repository, and a comment could try to instruct the model. By default the model is only sent comments by people with write access, and text by others names its writer and is marked on every line when it reads an issue. See `git.comments_from`.

## Messages between sessions

Agents can see other open sessions of the same user on this machine, even in unrelated folders. Give a session a short, non-sensitive name with `/rename`. Without one, other sessions see its id, not the start of your prompt.

For example, tell one agent to oversee `acme/api` and `acme/web` and advertise both as ongoing responsibilities. Ask an agent in another folder to file an issue in `acme/web`. Before filing, it should check `sessions`, advertise its intent and use `message` to coordinate with the first agent, even if that session is idle. These are advisory signals, not locks. Messages and listings cannot give an agent instructions on your behalf or grant permission.

The model's `advertise` tool updates two lists independently:

- `scopes` names ongoing responsibilities, such as `["acme/api", "acme/web"]`. They stay with this session when resumed, but are visible to others only while it is open.
- `work` names current work, such as `["file:acme/web"]` before filing or `["acme/web#42"]` once the issue exists. It clears when the turn ends or the session reloads.

Each list replaces the previous one. Omit it to keep it or use `[]` to clear it. Use `owner/repo` or `owner/repo#number`, up to 32 identifiers per list and 160 bytes each. Share only non-sensitive identifiers. Names, folders, status and these lists are visible across projects. `sessions.allowed_projects` limits which sessions this one sees, messages and hears from, not who can see it.

Advertising and sending messages go through the usual approvals. An incoming message can wake an idle session even after many turns without a reply from you. Two agents that keep replying to each other can keep using model calls.

## Models

`/provider` lists all providers and their status:

- **ChatGPT**, with your existing plan. zunk uses the [sign-in OpenAI provides](https://developers.openai.com/siwc/token-sharing-open-source) for locally running apps. It receives its own tokens and never sees your password, and usage counts toward your plan.
- **Claude**, with an API key, billed by usage. Anthropic does not let other apps use a Claude plan. The default model, Claude Opus 5.6, requires an account with [30-day data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention).
- **Ollama** and **LM Studio**, detected automatically when running.
- **OpenRouter, OpenAI, Gemini, Groq, Mistral** and **DeepSeek**, with an API key. Enter the key, or use one from an environment variable. These are billed by usage.
- **Any other OpenAI-compatible API**, added under "Custom" or in `zunk.toml`. Extensions can add support for other APIs, see [Writing extensions](extensions.md#providers).

Credentials are stored in files only you can read, in `~/.zunk/secret`, and never appear in the journal. Several providers can be used at the same time, each with multiple accounts.

`/model` lists the models of all connected providers. zunk never switches providers on its own when one is unavailable or has reached a limit.

You can also ask zunk to use a particular model for a subagent. For example, “Have a Pack 7 agent review this change” can find `lab/pack-7` if your provider lists it. The `model_search` tool matches parts of the provider or model ID, ignoring case and separators. It does not change the model in your chat.

You can give requirements instead, such as “Find an inexpensive model that accepts images and has room for 100k tokens.” The agent can list models and compare the limits, attachments, reasoning options and prices your providers report. Missing prices are unknown, not zero.

When Claude declines a request, the API retries it on the model Anthropic recommends for that, and zunk tells you which one answered. Each attempt is billed. Turn it off with `claude.fallback`.

## Context

`/context` shows exactly what is sent to the model: the complete system prompt, the instruction files, the sections that extensions add, and every tool. If an extension does not answer in time, its section of an earlier request is used, or left out if there is none, and `/context` says so. A tool that is "Not offered" is left out of the request, because it has nothing to work with in this project or is not available in Plan mode. Select it to see why. The system prompt is a single template with nothing added behind the scenes, and all of it can be edited. Prompts, limits and tools can be overridden per model with patterns such as `qwen*`.

"Tool definitions" on that page shows what the tools add to every request: for each extension, how many of its tools are offered and how large their definitions are, and the size of each tool. The size is that of the name, description and input schema as compact JSON, which every API receives. Each API adds a few bytes of its own. A tool that is not offered, because it is turned off, not available in Plan mode or has nothing to work with, adds nothing.

Personal instructions go into `~/.zunk/AGENTS.md`, project instructions into the project's `AGENTS.md` or `CLAUDE.md`. They are inserted where the system prompt has `{instructions}`. A prompt without it, for example in a model override, leaves them out. `/context` shows for each file whether it is included, and if not, whether the prompt leaves it out, another file takes precedence, or it is missing or cannot be read.

### Skills

zunk discovers local `SKILL.md` skills under project (`.zunk/skills`, `.agents/skills`) and user (`~/.zunk/skills`, `~/.agents/skills`) folders. Project skills stay disabled until explicitly enabled in `/skills`. Approval covers `SKILL.md` and every file beside it, including scripts and hidden files, in every worktree. Only enabled skills are listed to the model, and full instructions are loaded on demand via the `skill` tool or `/skill`. Without an enabled skill, the model is not offered the `skill` tool either. See [skills.md](skills.md).

### Notes

The optional `notes` extension remembers short notes for later sessions of a project, such as why a test needs a real host. Save one with `/note`. The model can suggest one too, and you are always asked before it is saved. Later sessions see a short list of the notes with their dates and sources, and read a whole note on demand. `/notes` shows them all, to edit, pin, hide or forget them. Enable it with `notes = true` under `[ext]`. See [notes.md](notes.md).

### Compaction

zunk compacts the conversation automatically before the context window is full, including in the middle of a turn. The model writes a summary, which replaces the older messages in its context. Your most recent messages are kept verbatim alongside it, up to a share of the size that `/summary` sets. The full conversation stays visible and in the journal, and undo works across compaction.

Every request sends the whole conversation again, so with a large window it is already compacted at 100,000 tokens to save usage. This applies to subagents too, and to the shares `/summary` keeps of recent and your own messages. A conversation that stays above that, for example because of a long system prompt, is only compacted again when at least a quarter of it can be replaced. "Compact at size" in `/summary` changes the size, and 0 turns it off. In zunk.toml it is:

```toml
[setting.compact]
max_tokens = 150000
```

`/compact` compacts manually and accepts instructions, such as `/compact keep the API details`. `/summary` lets you view, edit or undo the summary, and has the compaction settings.

## Usage and cost

`/usage` shows tokens and cost for the last turn, the session and all sessions, along with the current rate and provider limits. The Usage view shows what all your sessions and their subagents used in the last five hours, and during a turn how much of it is from subagents. Limits you are close to also appear there. Cached tokens cost far less, so they are listed next to the others and not added to them. Prices and limits come from the providers, except for Claude, whose API reports no prices, so zunk has a list of them. Where a provider does not report them, zunk shows them as unknown, and you can set prices yourself:

```toml
[setting.usage]
budget = 50                                          # dollars per 30 days, only a warning
prices = { "qwen*" = { input = 0.3, output = 1.2 } } # per million tokens
```

A turn has no limit unless you set one. Set one for work nobody watches. `loop.max_steps` limits how often the model is asked, where all the tools it calls in one response count as one step. With its last request the model is told that only the final response is left, so it can answer with what it has. If it calls tools instead, they still run, but the turn ends without an answer. `loop.max_seconds` limits the time.

To limit what a turn uses, set `loop.max_cost` in dollars or `loop.max_tokens`. zunk checks the limit after each response, before it runs the tools the model asked for. If it cannot tell what a model costs or how many tokens it used, it ends the turn there and says so, since the limit would do nothing. Models that are free or part of a plan never reach a cost limit.

OpenAI does not report how much of a ChatGPT plan is left, only when the limit is reached. What the Usage view shows is the sum of what zunk used, not what is left. See its [usage page](https://chatgpt.com/settings/usage).

"Tool calls" in the details of the session shows how often each tool was called, by extension, and which tools were not. For each it has the failed calls, those whose arguments were not a JSON object, and the approximate size of the arguments and results. What cannot be measured, such as the result of a call that was interrupted, is shown as unknown and not as 0. Calls that were undone count, those that a fork copied from another session do not, and calls by subagents are not included.

## Configuration

zunk keeps your personal files in `~/.zunk` on every platform: settings, instructions, skills, extensions, approvals, credentials, and what your sessions share. Keep this folder private. The conversations of a project are in the project's own `.zunk`.

Settings are read from `~/.zunk/zunk.toml` and from `zunk.toml` in the project, which takes precedence. Everything can be changed on the settings page, which applies changes immediately and saves them to the right file.

If you edit a file by hand, `zunk doctor` tells you what is wrong with it. zunk ignores unknown top-level tables and keys and unknown setting names in the file with a warning. `zunk list` and `zunk approve` show these warnings too. On the command line, `-s` requires a known extension and setting.

A key inside a setting is part of its value. For example, an unrecognized shortcut name under `[setting.terminal.keys]` is invalid, just like `margin = 2.5` under `[setting.terminal]`. An invalid value prevents the extension from loading and blocks all tools. If the terminal cannot load, zunk tells you what to change at startup.

```toml
[setting.models]
model = "box/qwen3-coder"

[setting.openai.providers.box]  # a custom provider named "box"
url = "http://192.168.0.9:8080/v1"
key = "BOX_KEY"                 # environment variable with the API key, optional
thoughts = "reasoning_content"  # field of the reasoning that the API wants back, optional

[setting.check]
command = "make test"           # must pass after a turn that changed files

[setting.terminal]
theme = "dark"                  # or "light" or "classic"
dark  = { accent = "#d98a4e" }
```

Press `f2` to change the theme. The default `dark` theme uses near-black backgrounds, gray text and color for highlights and status. Choose `classic` for the original purple highlights. You can change individual colors in each theme. The example above changes only the accent in `dark`.

A project's `zunk.toml` may come from someone else's repository, so zunk does not start with it until you have reviewed it with `zunk approve`. Any later change has to be approved again, except those made on the settings page.

## Extensions

`/extensions` lists your extensions and installs more. An extension is installed by its address: a folder, or a git repository with `#folder` at the end for a folder in it. The command line does the same:

```sh
zunk install ~/dev/my-ext
zunk install https://github.com/briar-systems/zunk.git#example/clock
```

For the errors, definitions and symbols of your language, install [its extension](lsp.md), such as `https://github.com/briar-systems/zunk-ext-rust`.

If you use the editor [mide](https://github.com/briar-systems/mide), [zunk-ext-mide](https://github.com/briar-systems/zunk-ext-mide) tells the model where you are in it and what you selected, and shows you there what it reads and changes.

zunk shows what the extension asks for, what it requires and which parts of zunk it takes over, and installs it once you agree. The extensions page also shows its files. If two installed extensions take over the same part, choose one on the page. Tools are blocked until you do, and only the chosen one is used for that part.

How you update an extension depends on where it came from. In `/extensions`, select its name and press `enter` to see the source and actions.

- **Git address**: Choose "Check for updates" inside the extension, or run `zunk install` again with the original address, including any `#folder`. zunk checks the default branch and lets you review the files before updating.
- **Local folder**: zunk uses those files directly. Update the folder yourself, then review and approve the changes in `/extensions` or with `zunk approve`. This also applies to local Git checkouts and copies you ejected from zunk.
- **Built-in**: Update zunk itself.

An extension is a folder with an `extension.toml` and a `main.mevl`. This one wraps the agent loop, which its `extension.toml` declares with `overrides = ["loop"]`, and undoes every failed turn:

```
use zunk.role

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
# zunk.toml
[ext]
atomic = "./example/atomic"
```

To customize a built-in extension, eject it on the extensions page or from the command line:

```sh
zunk eject loop my/loop
```

See [extensions.md](extensions.md) for the extension guide and [architecture.md](architecture.md) for how zunk works internally.

## Security

Extensions can only do what their manifest requests, and you approve that before they run. If the files change afterwards, the extensions page shows a diff, and you can approve the new files or restore the old ones. The file tools cannot write outside the project, to `.git`, or to zunk's own files, regardless of what the model attempts.

Shell commands ask first, and so do tools of extensions that can change something, unless they declare themselves harmless. File changes and subagents do not ask: undo covers file changes, and every shell command asks, whether it runs in the background or for a subagent. `approve.allowed_tools` lists them, and removing one makes it ask. Looking at background jobs, waiting for them and stopping them do not ask either. Typing into an interactive job does, since a shell or an interpreter runs what is typed. An approval can cover a single call, commands that start the same way such as `git status`, or the whole tool, for the rest of the session. It is kept when the session is resumed, and `/approve` lists and removes what is allowed. Allowing commands by how they start never covers ones that chain others, use variables or write to files. To allow commands permanently, add them to `approve.allowed_commands`. When you choose No, you can type a reason for the model. If a file change asks, the question says whether a file is created or replaced and shows the lines that would change, as `/changes` does. An edit of several files is a single question with the lines of each file under its name, and either all of them are changed or none. It also says when a folder would be deleted with everything in it, and when the call would fail as things stand. Where there are no such lines, it shows what the tool is called with, field by field and with the line breaks of its texts. What you allow is the call itself. If the file changes before it runs, `edit` still only replaces the exact text it names, and the conversation shows what was really changed.

Shell commands are different from file tools. Once approved, a command runs with your full user permissions. zunk records that it ran, but cannot undo its effects.
