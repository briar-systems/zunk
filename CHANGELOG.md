# Changelog

## [Unreleased]

## [0.11.0] - 2026-12-31

### Added

- A tool can name the calls that are harmless with `harmless`, in the form of `reads`, where `is_harmless` covers all of them or none (#446).

### Changed

- Typing into an interactive job asks for approval, as every shell command does. Looking at jobs, waiting for them and stopping them still does not. `job` is no longer in the default of `approve.allowed_tools`, and adding it there brings back the old behavior (#446).

## [0.10.0] - 2026-12-31

### Added

- Browse, load, edit, rename and delete saved prompts in `/prompts`, and rename arbitrary keys in Settings tables such as **Settings → Prompts → Saved** with `ctrl+r` (#428).
- `zunk.view` adds `rename` (and `details` entries accept `rename`) to keep open details attached when an item's ID changes. `terminal.draft` accepts `focus: true` to return focus to the input box (#428).

### Changed

- The `sessions` extension no longer wakes up for every streamed word of an answer, which takes about a fifth of the CPU off, and `git` no longer for thoughts, tool output and views (#439).

### Fixed

- A text written between `"""` in `zunk.toml`, such as a saved prompt, keeps its lines when it is edited from zunk. It became one line with `\n` in it (#443).
- A setting written as tables of its own in `zunk.toml`, such as `[setting.openai.providers.box]`, can be changed from zunk. Comments and everything else in the file stay as they are, and when a change is not possible zunk says why (#437).
- The Jobs view and its Stop button work while the model waits for an interactive job. They stood still for up to 30 seconds. The model hears once, not twice, of such a job that ends during the wait (#432).
- `+ Add` in a table of Settings refuses a name that is there already. It replaced its value with an empty one (#429).

## [0.9.0] - 2026-12-31

### Added

- `terminal.wrap_part` counts the lines of a wrapped text and gives the first or last of them (#420).
- Models on OpenRouter, DeepSeek, Groq and Mistral get their own reasoning back in later requests, as their APIs document. For a custom provider, `thoughts` names the field that goes back (#417).

### Changed

- A terminal that takes its output slowly no longer holds up the rest of the interface (#422).
- The view of changes no longer keeps every earlier comparison in memory. After 100 edits of a 330 kB file zunk holds 48 MB instead of 330 MB (#422).
- Typing `@` no longer holds up the terminal while the files of a large project are read. In one of 20000 files the key shows after 1 ms instead of 70 ms, and narrowing the suggestions down is faster (#421).
- A long result or change is laid out only as far as it is shown. A result of 200 kB takes 3 ms instead of 13 ms, and a change of 5000 lines 19 ms instead of 116 ms (#420).
- Removing or moving a large folder is about five times faster, as its files are backed up at the same time. Stopping it meanwhile ends it at once with nothing changed (#416).
- An extension that fell far behind catches up quickly, as taking a message no longer takes longer the more are waiting. 200000 of them take 9 ms instead of over 30 s (#425).
- Extensions search, split and replace in long texts faster, with mevl 0.12.4.

### Fixed

- A turn with tools no longer stops after its first step on DeepSeek, which by its documentation refuses requests without the earlier reasoning (#417).
- The reasoning of Mistral models is shown as reasoning, where raw data stood in the answer (#417).
- A failure whose first line is very long is cut as other results are, where it filled the screen (#420).
- The model can wait for any background job with `wait_ms`, for up to 30 seconds. That failed for every job without a pty (#424).
- The stored output of a command is on disk before it gets its name, so a crash cannot leave a part of it there (#416).

## [0.8.0] - 2026-12-31

### Added

- `journal.read` and `journal.walk` take `fields` by kind, as in `{ fields: { message: ["role"] } }`, which leaves the kinds it does not name whole (#397).
- `file.lines` reads some lines of a file of any size (#402).
- `terminal.row_starts` finds the rows of a text that is being written (#405).
- `file.find` tells the state of each file with `marks`, which changes once the file is written (#412).

### Changed

- A long session opens and begins its first turn in less than half the time, and holds less memory. A 30 MB session shows its first frame in 0.2 s instead of 0.46 s, its first request leaves in 0.09 s instead of 0.38 s, and after three turns it holds 185 MB instead of 306 MB (#397).
- The steps of a turn share a connection to the provider where the server keeps it, instead of opening one for each request (#399).
- `read` takes the lines it was asked for without loading the rest of the file. A page of a 40 MB log takes 11 ms instead of 198 ms (#402).
- `read` returns at most `max_read_size` of text, 200 kB by default, and says where it stopped (#402).
- The end of a command is noticed at once, and one that runs for long is looked at less often (#402).
- Showing the session list no longer reads the file of the open session again (#402).
- A key typed into a draft of 50 kB shows after 2 ms instead of 85 ms, and a long block of code no longer costs more with every line that is written (#405).
- The terminal draws at most about 30 frames a second for what others do. A fast answer takes less than a third of the CPU it did (#408).
- A call to a language server no longer reads every source file to find what changed. In a project of 3000 files that takes 18 ms instead of 121 ms (#412).
- OpenRouter is asked to cache the prompt of Claude models, which it does not do by itself (#415).
- A long text that is open in a menu is laid out once (#415).

### Fixed

- A lost connection no longer ends a turn when none of the answer was shown yet. The request is sent again within `retries` (#400).
- An answer from an OpenAI-compatible API that hit the output limit or a content filter fails with that reason, instead of passing for a whole one (#400).
- A tool call whose arguments are blank runs with an empty input (#400).
- Reading a pipe with `read` is refused, where it waited forever and kept zunk from exiting (#402).
- MCP and language servers are no longer killed once they wrote 64 MB in total. Only output that was not read yet counts (#403).
- A server that does not read its input no longer blocks its extension or the exit of zunk (#403).
- Stopping a pty job no longer waits for processes that left its group and still hold the terminal (#403).
- When the agent loop fails, the answer it was writing ends there, and the next one no longer goes on in it (#405).
- A wide character at the end of a row of the draft is no longer cut in half (#405).
- What is allowed by how a command begins no longer covers options that run another program or write a file, as `rg --pre`, `fd -x`, `sort -o` and `git grep -O` do. `git config`, `git bisect run`, `go run` and others are no longer offered (#407).
- Watches no longer lose what changed on GitHub when a look fails halfway, tell of reviews by when they were submitted, look at issues and pull requests that are not among the latest, say how much they left out, and do not end with one that fails (#410).
- An MCP server over HTTP that forgot the session gets a new one, and the call is made again (#411).
- The list of Claude models is asked for again when the API is busy, where the turn failed (#415).

## [0.7.1] - 2026-12-31

### Fixed

- Watching a repository alongside an issue, pull request or branch no longer repeats the same event in an update. Separate comments with identical text still appear (#395).

## [0.7.0] - 2026-12-30

### Added

- Save multiline prompts in Settings → Prompts → Saved. Use `/prompt` to list them and `/prompt <name>` to put one in the input without sending or queuing it (#389).
- Extension commands can fill the draft with `terminal.draft`. Views can show partial results and load action menus on demand (#389, #386).

### Fixed

- Rewind shows the latest messages first while it loads older turns for search. It checks for file conflicts again before restoring changes (#386).
- Pull request and repository watches report GitHub merge queue removals even when checks stay green or the session restarts (#388).

## [0.6.5] - 2026-12-30

### Fixed

- `/undo` no longer decodes the entire session to take back one turn. Rewind and Changes skip unrelated journal data (#385).

## [0.6.4] - 2026-12-30

### Fixed

- Scrolling up after resume, resizing the terminal and changing the tool feed with Ctrl+O no longer lay out the entire chat history (#382).

## [0.6.3] - 2026-12-30

### Fixed

- Typing during a burst of streamed output no longer waits for a separate redraw of every fragment. A deferred update now appears even if no more input arrives (#381).

## [0.6.2] - 2026-12-30

### Fixed

- Opening a queued or running GitHub Actions job now shows its state and steps instead of an access error. The Git view switches to the log once that job finishes, even if other jobs are still running. The `ci` tool also reports progress until the log is ready (#379).

## [0.6.1] - 2026-12-30

### Fixed

- Queued extension callbacks now respect cancellation on exit, so they no longer hold up the shell with new waits or leave cancellation errors in resumed chat (#377).
- Interactive exit leaves the last reply in chat instead of printing it again in the shell. The resume hint, unsent messages and `zunk run` output are unchanged (#377).

## [0.6.0] - 2026-12-30

### Added

- Follow one or more repositories in Git, Issues, Pull requests and pins, even outside a checkout. Use `/repos acme/api acme/web` or ask the model to select them. Lists cover both, individual requests default to the first and `/repos auto` returns to settings or the checkout (#375).
- Give a subagent a project-relative `folder` to work in. With `worktree` it can create an isolated branch in a specific checkout under the session folder (#375).

### Changed

- Git watches and messages from other sessions can keep starting turns without waiting for a human reply. A merge or handoff no longer goes quiet after ten turns. Informational watch updates still wait for the next model request (#373).

### Removed

- Remove `git.max_auto_turns` and `sessions.max_auto_turns` from your settings. Neither setting applies anymore, even if you set it to zero. Agents that keep replying to each other can continue using model calls.

## [0.5.0] - 2026-12-30

### Added

- While Zunk is working, press `enter` to queue a message. Press it again with an empty draft to send at the next step, then once more to send now. A running shell command can continue in Jobs while the model answers. Use `ctrl+b` to move just the command to Jobs (#366).
- Agents can use `advertise` to share ongoing responsibilities and current work with other local sessions. They check `sessions` for overlap and can coordinate by message. These notices are advisory, not locks (#367).

### Changed

- The header is for navigation. Live status and shortcuts now sit by the input, with a hint under queued messages showing what the next press of `enter` will do (#370).
- Pins show active items only. Open the full view for history or press `alt+i` to manage pins, including empty ones (#365).
- Zunk ships built-in extensions precompiled and prepares installed extensions in parallel. Extensions can use `journal.restore` to rebuild private state from the same snapshot before handling live messages. Resuming a session reads fewer fields and waits to lay out older exchanges until you scroll to them (#362, #364, #368, #369).

### Fixed

- Jobs keep output in temporary files instead of holding entire logs in memory. Previews have a byte limit and large results stream into searchable artifacts. Finished jobs release their live process resources (#361).

## [0.4.3] - 2026-12-30

### Fixed

- Repeated compaction in long conversations uses less memory. Zunk now reads new history in pages and looks up only the user messages it needs to quote. Mevl 0.12.3 also reclaims temporary data sooner after large reads (#360).

## [0.4.2] - 2026-12-30

### Fixed

- Gemini no longer rejects the next request after a tool runs. Zunk now returns each thought signature with the original call, including when only one call in a parallel batch is signed (#358).

## [0.4.1] - 2026-12-30

### Fixed

- Zunk remembers whether you left the pins sidebar open or closed. Resizing the window or opening pins over Chat in a narrow terminal leaves that preference intact (#356).

## [0.4.0] - 2026-12-30

### Added

- Agents can use `model_search` to find a model by part of its name or compare context limits, attachment support, reasoning options and prices. A subagent can use the exact provider and model it finds without switching your chat (#352).

### Changed

- Long sessions resume faster by reusing journal entries while loading extensions (#347).

### Fixed

- `/extensions` and `zunk install` now agree on what counts as an update. Reinstalling from the same folder no longer says it will replace the extension. Disabled extensions can be reviewed and enabled again even when the files have not changed (#353).

## [0.3.0] - 2026-12-29

### Added

- A live status row shows activity, running jobs and agents, the next task and local Git changes. Set `terminal.status` to choose what appears and in what order. Extensions can supply their own status (#335).
- Press `alt+v` to find a view, `space` to add it to the tab row or `p` to pin it beside Chat. `tab` and `shift+tab` switch views without losing your draft (#331, #333).
- `alt+b` shows or hides pins. `alt+i` focuses them. Reorder pins with `alt+↑` and `alt+↓`, page through one list at a time with `←` and `→`, or press `m` to change its page size and display style. Resize with `ctrl+←` and `ctrl+→` or drag the divider (#334).
- Three more built-in themes, `tide`, `ember` and `paper`, plus themes from extensions. Choose a theme in Settings with `f2` (#329).

### Changed

- The sidebar is off by default. If you set `sidebar_order` or `sidebar_hidden`, replace them with `tabs` and `pins` under `[setting.terminal]`. Set `sidebar = true` to start with pins visible (#334).
- The default dark theme uses the blue, green, yellow and red of the new wordmark and Quad icon for highlights, success, warnings and errors (#332).
- Startup skips unchanged extension module files. Resuming a long session reads only the journal entries each extension needs and lays out the visible end of the conversation first (#339, #340, #341).

### Fixed

- Permission denials now identify the agent that made the request (#342).

## [0.2.3] - 2026-12-29

### Changed

- The dark theme uses neutral grays on a near-black page, with color kept for highlights and status (#327).

### Fixed

- A provider whose host has more than eight addresses could not be reached and said `host not found`, as Gemini did (briar-systems/mach-fetch#62).
- Signing in through the browser on macOS could fail at once, because zunk sometimes closed the browser's connection before reading what it sent (#330).

### Dependencies

- mach-std `^11.15.1`, which gives an accepted connection the blocking mode it was asked for on macOS (briar-systems/mach-std#1433).
- mach-fetch `^0.9.5`, which reaches a host with any number of addresses.

## [0.2.2] - 2026-12-28

### Changed

- The dark theme has new colors, and the original stays as `classic` (#324).

### Dependencies

- mach-tls `^0.21.5` (briar-systems/mach-tls#216). The check of a server's Finished message now keeps the expected value secret until it is compared. No leak was observed.

## [0.2.1] - 2026-12-28

### Fixed

- Long sessions on Linux no longer run out of file descriptors and stop answering. Each HTTP request used to leave two descriptors open (#321).
- `zunk -c` resumes the most recently used conversation, ignoring blank sessions with only startup activity. Long tool-heavy sessions can reopen without the terminal repeatedly scanning the whole transcript (#322).
- `find` and `search` open files relative to the folders they listed. Replacing a folder or file with a link during the search can no longer send it outside the project (#295).
- A project skill needs another review when a script or any other file beside `SKILL.md` changes, even in the worktree where you approved it. Older approvals that did not cover the whole folder also need review (#290).
- The model can tell that web pages, search results, CI logs, job and branch names and review paths come from outside zunk. Excerpts of saved web pages keep that distinction (#289).
- When several extensions do not answer, the groups that decide which tools to offer have two seconds together, then the sections of the prompt have another two. Extensions can ask several roles at once with `role.call_many` (#294).
- `/undo`, `/rewind` and `/changes` include what an agent changed in a subfolder of the project. They still leave linked worktrees alone (#293).
- If the terminal cannot start because of a setting, zunk names the file to change. A mistake in `-s` points back to the command line. The `min`, `max` and `step` of a setting must be finite numbers (#292).
- Tool rows keep file names, options and reasons for failure in sight. A partial `read` no longer counts its note as a line. Truncation notices count characters instead of bytes, and `/undo` no longer says it restored zero files (#291).
- Approval questions use the available rows and scroll a long heading in full. Page menus leave more room for long names. Warnings stand out in `/doctor` and no longer replace the welcome panel. `/mcp` shows why a server disconnected (#291).

## [0.2.0] - 2026-12-28

### Added

- With `loop.max_steps` set, the model is told when only the final response of the turn is left, so it can answer with what it has before the limit ends the turn (#246).
- Extensions can leave tools out of requests while they have nothing to work with. A tool names a group with `applies` in its metadata, and the role `applies.*` says whether that group can work here (#255).
- `role.call` takes an optional time limit in seconds (#255).
- `zunk.file.find` can stop after some `seconds` and continue later: pass `next` of its result as `from`. An extension can go through a large project in steps this way (#238).
- `mcp_servers` describes one tool, resource or prompt of an MCP server in full with `tool`, `resource` or `prompt`, without the schemas of the others (#244).
- `diff.change_tell` and `diff.diff_write` take `is_ahead`, which numbers the lines as they are before the change, for previews of tools (#241).
- `diff.around_drop` drops the unchanged lines from a written diff (#241).
- `/context` shows how many tools each extension offers and how many bytes their definitions add to every request, with the size of each tool (#257).
- The session details in `/usage` show the tool calls by extension: how many were made, failed or had invalid arguments, and the approximate size of their input and output (#257).
- `edit` can change several files in one call, all of them or none. The approval prompt and the conversation show the lines of each file under its name, and `/undo` takes them back together (#259).
- `file.replace` changes several files after checking all of them, and puts them back if one cannot be written. `diff.change_join` tells the changes of several files as one (#259).
- The optional built-in extension `notes` remembers short notes across the sessions of a project. Save one with `/note`, or let the model suggest one, which is only saved after you approved its exact text. `/notes` shows, edits, pins, hides and forgets them. Enable it with `notes = true` under `[ext]` (#245).
- `session.project` gives extensions the path a project is known by, which all worktrees of a repository share, and `session.path` makes a path that a person wrote absolute (#245).
- An action of a view can ask for a text with several lines with `kind: "prose"`, and `date.show` writes a time as a date (#245).
- A manifest can declare that a setting has to be a whole number with `whole = true` (#262).
- `extension.warnings()` in `zunk.extension` returns what a person should put right although zunk goes on (#262).
- `zunk.outside`, a module for extensions that marks text by somebody who must not be taken for the user or for zunk. The terminal leaves the mark out for tools that set `is_marked` in their metadata (#263).
- A role of an extension can return a function as its next step, so the extension answers others in between (#266).
- `/context` lists the sections that extensions add to the system prompt (#265).
- `/doctor` lists tools that are not offered because they do not apply, with the reason (#265).
- `file.list` lists links that lead nowhere too when it is called with `broken` (#270).

### Changed

- A turn may ask the model as often as it needs. `loop.max_steps` is 0 by default, which leaves it unlimited, where it used to end a turn after 100 requests. Set it to a positive number to keep a limit, for example for unattended work (#249).
- `/context` shows tools that are left out because of Plan mode or because they do not apply as "Not offered", with the reason. "Off" now only means turned off in the settings (#255).
- The MCP tools are only offered to the model when at least one MCP server is configured and enabled. `/mcp`, the MCP view and the settings stay available, and `/context` shows why the tools are left out (#247).
- The model is offered the `skill` tool only while at least one enabled skill can be loaded, and the Skills section of the prompt is left out when the tool is not offered (#256).
- `mcp_servers` lists MCP tools, resources and prompts with short descriptions and without schemas, in pages that continue with `from` (#244).
- The row of a `move` shows its direction, as in `NOTES.md -> AGENTS.md`, and the options of any call are dimmer than what it is called on (#241).
- A long diff in the conversation is cut by dropping the lines around the changes first, and neither these nor the changed lines are cut to hide fewer than four rows (#241).
- In the normal tool feed, the line of a file change keeps its line counts when the path is too long for it, and the path is cut instead (#259).
- Settings in `zunk.toml` for an extension that is not installed are ignored with a warning. They used to block all tools (#262).
- Searching a project for files is several times faster, as the folder of secrets is looked up once per search (#266).
- Sizes are written the same way everywhere, such as `3.8 kB`, on `/context`, `/usage`, the extensions page and in diffs (#268).
- A `move` with long paths shortens each of them and always says `overwrite`, so the row names both ends (#276).
- The conversation and approval prompts show the input of a tool in the order its schema declares the properties (#276).
- The normal and verbose tool feeds count the edits when one file has several (#276).
- A project skill is approved once for all worktrees of a repository, as long as the skill's folder is the same there. Existing approvals stay valid in the worktree they were given in. Disabling a project skill disables it in all worktrees (#270).

### Fixed

- Compacting in the middle of a turn no longer puts the status note of `context.inject_status` into the summary request, and keeps the newest messages as it does without the note (#246).
- The context page says when the system prompt has no `{instructions}` and leaves the instruction files out, also for a model override. It reported them as included (#242).
- The context page shows why an instruction file could not be read. It said that the file was not found (#242).
- `mcp_servers` says what is missing when a server is configured without a transport, command or url, instead of listing it as disconnected (#247).
- The `lsp` tools are only sent to the model once the project has a file for a language server that is set up. `/context` shows why they are left out (#238).
- `mcp_servers` shows the instructions an MCP server gives for its use when that server is named, and so do its details in the MCP view. They are labeled as the server's own words, bounded, and read again on refresh (#243).
- `mcp_servers` says when an MCP server has more tools, resources or prompts than were read, and one malformed resource or prompt no longer makes it fail for all servers (#244).
- The diff in an approval prompt has the line numbers of the file as it is, and not of the file after the change (#241).
- Rows of tools with six letters, such as `delete` and `search`, line up with the others, and so do those with longer names among each other (#241).
- Text you scrolled back to read stays in place while a reply streams, when the draft or the window changes size, and when something above it changes (#250).
- A selection in the conversation stays on its text when something above it changes (#250).
- The number of new lines below no longer counts rows that only come from resizing the window or expanding output (#250).
- The message about a file that zunk manages or keeps secrets in names the file (#259).
- The conversation and the model get the sentence that a `move` or the `delete` of a folder returns, and not the record around it (#261).
- Tables, keys and settings in `zunk.toml` that do not exist are reported with their name and file when zunk starts, and by `zunk doctor`, `zunk list` and `zunk approve` (#262).
- A fraction is refused where only a whole number makes sense. `loop.max_tokens = 0.5` was cut to 0, which means unlimited (#262).
- `on` in an `[ext]` entry has to be true or false. Any other value was ignored and the extension ran (#262).
- Results and errors of MCP servers are marked as the server's words for the model, and hidden characters in them are spelled out (#263).
- A listing of an MCP server that fails gives its reason and keeps the pages before it, instead of looking empty (#263).
- A comment or description by someone without write access can no longer contain something that looks like the end of its mark (#264).
- `lsp_symbols` with a query no longer misses a language whose files come late, and `lsp` answers others while it looks at a large project (#266).
- An extension that is busy or hangs no longer holds up a turn with its section of the prompt (#265).
- `/context` called the size of a text characters but counted bytes (#268).
- The sidebar shows the tags of items, such as where a skill is from. The selected item shows all of them (#268).
- `lsp_rename_preview` numbers lines as they are before the rename (#268).
- Approval prompts show nested input, such as the edits of a call that would fail, as text with line breaks instead of JSON (#276).
- In the normal feed, a `read` with a long path keeps its number of lines (#276).
- The number of new lines below stays visible in narrow windows, and one is no longer `1 new lines` (#276).
- A file or folder change that failed no longer counts as changed in `/changes`, `/undo`, `/rewind` and the project check. If a delete or move fails half way, only what was really changed is listed and undone (#269).
- The details of a skill list hidden files beside `SKILL.md` too, and an approval is refused when any file changed since they were shown (#270).
- The approval question shows all fields of a call that has a `command`, not only the command. What fits on one row stands above a long command, and the command is set in below its name (#286).
- `/undo` and `/changes` no longer take the files of an agent in its own worktree for those of the project (#287).
- A call with a time limit that is late always says `it took too long`. It could say `stopped` instead (#309).

## [0.1.1] - 2026-12-28

### Added

- Tools can tell what a call would do before it is allowed, with a function passed to `role.provide`. Gates read it with `role.preview`.
- `file.look` tells what is at a path, how large it is and whether it is a symbolic link.

### Changed

- Until you choose between two extensions that provide the same role, the built-in one answers, not the one that loaded first.
- Removing an extension also removes the roles it was chosen for from zunk.toml. Updating or replacing it keeps them.

### Fixed

- `loop.max_cost` and `loop.max_tokens` end a turn when the model has no known price or does not report its tokens. The limit did nothing then, and nothing said so (#226).
- A choice under `[role]` that cannot be used says whether the extension is not installed, is disabled or does not provide the role.
- A zunk.toml or extension.toml that is not valid TOML is reported with the line and column.
- The conversation shows the lines that went when `write` or `move` replaces a file and when `delete` removes one, and says when they cannot be shown.
- The approval prompt for `write`, `edit`, `move` and `delete` shows the change as a diff. It says when an existing file is replaced, when a folder is deleted with everything in it, and when the call would fail.
- Diffs say when only the newline at the end of a file changes.

## [0.1.0] - 2026-12-28

The first release. zunk was called slab before.

### Added

- Core with a journal, permissions, roles, settings and extensions running in isolated VMs.
- 29 built-in extensions: loop, context, compact, summary, models, chatgpt, openai, claude, provider, usage, tasks, artifacts, files, web, shell, jobs, agents, approve, check, undo, sessions, skills, doctor, extensions and terminal, plus git, github, mcp and lsp, which are disabled by default.
- Install scripts for Linux, macOS and Windows, which check what they download.
- Command line: `zunk`, `zunk run`, `zunk log`, `zunk list`, `zunk install`, `zunk approve`, `zunk eject`, `zunk modules`, `zunk --version`, and commands provided by extensions. `--help` after any of them shows its usage.
- Terminal interface with an interactive sidebar, details in the conversation area, settings pages, a shortcut bar, mouse support, text selection and clipboard. Colors, shortcuts and layout are configurable, and extensions can add views and pages.
- Sidebar with a width that follows the window and can be changed by dragging its edge or with ctrl+left and ctrl+right.
- Attachments: images, PDFs, audio, video and text files with a message, by pasting an image, dropping a file, `/attach` or `zunk run -a`. zunk shows which types the current model accepts.
- The read tool opens images, PDFs, audio and video, and tools of extensions can return attachments.
- tab types a tab in the input box.
- Markdown in messages: headings by level, bold, italic, strikethrough, links with their address, lists, quotes, tables, rules, and code blocks with their language.
- shift+enter inserts a new line in terminals that report it (the kitty keyboard protocol).
- Emoji made of several code points, flags and letters with marks are one character to the cursor, to a cut and to a line break.
- Approval prompts spell out characters a terminal would hide and warn about them.
- The choices of an approval prompt are dim until a keypress counts.
- Approval of commands by how they start, such as `git status`, for a session or permanently in the settings, a page that lists and removes what is allowed, and a reason for the model when a call is denied. What was allowed for a session is kept when it is resumed.
- Suggestions below the input box are selected with up and down. `@` suggests files of the project: a selected image or document is attached, and of any other file the path is inserted. `terminal.suggestion_lines` and `terminal.suggest_exclude` configure them.
- Undo and redo with ctrl+z and ctrl+y in every text field, which also bring back what ctrl+c cleared, and alt+a and alt+e for the start and the end of a line.
- `/sessions` lists the sessions of the project by name or first message, the last used first, to open, rename, delete and search them. `/open` without an ID leads there.
- Claude models with an API key, through the Messages API: reasoning that carries over between requests, prompt caching, images and PDFs, effort, cost and limits.
- When the files of an approved extension change, the extensions page shows a diff of each and can put the approved ones back.
- `ctrl+b` right as a command starts is no longer missed.
- Settings page with validation and an editor for each type of value, including a color picker. Changes apply immediately and are saved to zunk.toml.
- Extensions page to install from the address of a folder or git repository, review permissions, approve, enable, update, eject and remove extensions, and to select role providers. `zunk install` installs and updates them from the command line.
- An extension that takes over a built-in role, such as the agent loop, has to declare it with `overrides`. This is shown before you approve it, on the extensions page and in `zunk approve` and `zunk list`. If several take over the same one, you choose which one is used.
- What an extension says about itself is shown with hidden characters spelled out, so it cannot hide permissions in `zunk approve`, `zunk list` or on the extensions page.
- Unknown settings in zunk.toml are ignored with a warning. If an extension fails to load, or you have to choose between several, tools are blocked until that is solved. The footer, `/doctor`, `zunk doctor` and `zunk list` say so, and what to do.
- Providers page with ChatGPT, Ollama, LM Studio, OpenRouter, OpenAI, Gemini, Groq, Mistral, DeepSeek and custom OpenAI-compatible APIs. Supports sign-in with a browser, device code or API key, and multiple accounts.
- Context page with the complete system prompt, instruction files and tools. Prompts, limits and tools can be overridden per model.
- Automatic and manual compaction with `/compact`, including in the middle of a turn. User messages are kept verbatim, and `/summary` allows viewing, editing and undoing it. A conversation is also compacted at 100,000 tokens in a larger context window, since every request sends all of it again. `compact.max_tokens` changes that.
- The context window is read from Ollama and LM Studio, which often use a smaller one than the model supports.
- Usage view with tokens, cost, rate, provider limits and an optional budget, per session and across all sessions. The sidebar shows what all sessions and their subagents used in the last five hours, and during a turn how much of it is from subagents. Cached tokens are listed next to the others and not added to them.
- When a plan or an API has reached its limit, the turn ends at once, no more subagents are started on that provider, and messages from background work wait until you write again.
- Limits per turn on requests, tokens, cost and time: `loop.max_steps`, `loop.max_tokens`, `loop.max_cost` and `loop.max_seconds`.
- Undo and `/rewind` with file restoration. `/changes` can revert a whole file or a single hunk without rewinding the conversation.
- `/retry` puts the message of a failed turn and its attachments back in the input box.
- `/fork` to branch a conversation, `/bookmark` and `/bookmarks` to mark turns and find them again, and `/history` to search the turns of a project.
- Working modes with `/mode`: Plan only reads, Build follows your approval settings, and Autonomous skips approval prompts for the session.
- Launcher with `ctrl+p` for commands, sessions, settings and extensions, and a welcome panel in an empty session with the model, the mode, quick actions and recent sessions.
- `/clear` and `/open` to start and resume sessions, `/rename` to name them, `/model` to switch models, and `/effort` to change how much they reason. A session can only be open in one process at a time.
- Queued messages during a turn, which can be edited, sent with the next step, or sent immediately.
- Background jobs, started by the model or with ctrl+b.
- The reasoning of a model is shown in the conversation as it arrives, for providers that report it. `terminal.show_thinking` hides it.
- Subagents with configurable types, instructions, models and tools, plus optional git worktree isolation (`worktree` on `agent` / agent types, `cleanup` on `agents`, and `folder` on `zunk.agent.run`).
- Task checklist (`tasks` tool, `/tasks` command, and Tasks sidebar view) backed by the session journal, surviving compaction, session reopen, `/undo`, and subagent delegation via `task_id`, with `depends_on` task dependencies, cycle validation, and `ready` work filtering.
- Stored artifacts (`journal.store`, `artifacts.put` / `artifacts.get` roles, `artifacts` / `artifact_read` / `artifact_search` tools, and `/artifacts` sidebar view) with `/undo` rollback and automatic spilling of oversized `shell` and `job` outputs.
- Messages between agents in different sessions.
- Git extension with views for the branch, issues, pull requests with CI status, and the commit graph, and tools for the model to read and watch them. It is notified about comments, commits, CI results and merges. Issues, pull requests, CI runs and commits can be opened in the browser, and their URLs and hashes copied. GitHub is supported with the account of the GitHub CLI or an access token, and extensions can add other forges.
- Tools that declare themselves as read-only run without approval, which can be changed in the settings. A tool can also declare which of its calls only read, so that Plan mode offers just those.
- Up to four calls of tools that only read run at the same time, and those of the same extension too if it keeps nothing between calls (`is_stateless`).
- Extensions can require other extensions.
- File tools for reading, writing, editing (including multi-edit), moving, deleting and creating folders, with full undo and `.gitignore` support.
- Personal instructions for all projects in `~/.zunk/AGENTS.md`.
- Skills from local `SKILL.md` files of the project and the user, which the model loads when it needs them. Those of a project are off until you enable them in `/skills`, and again after every change. `/skill` loads one yourself. See [doc/skills.md](doc/skills.md).
- `/doctor` checks the configuration without sending anything, and `/doctor model` asks a local model server for its models. `zunk doctor` and `zunk web` print the same on the command line, also while zunk is open.
- Read-only `status` and `history` tools in `context` (with `usage.status`) to inspect the current model, context window usage, token usage, cost, limits, compaction summary, and turn history on demand.
- Web search (`web_search`) and readable URL fetching (`web_fetch`) tools via the built-in `web` extension, with pluggable `search`/`search.*` providers, `search_order`, opt-in `failover`, per-provider `Retry-After`/backoff cooldowns, session search cache (`cache_seconds`), `/web` to enter API keys, choose and test a search provider and reset cooldowns, strict `max_chars` budgeting, `article`/`full`/`text`/`raw` extraction modes (`zunk.html`), optional `artifacts.put` document caching, and pre-connect/redirect DNS/IP SSRF blocking (`zunk.http` `public_only`).
- Opt-in interactive pseudo-terminal sessions in `shell` (`pty: true`, `rows`, `cols`, `wait_ms`) and `job` (`input`, `keys`, `rows`, `cols`, `interrupt`, `screen`, `wait_ms`) backed by `std.process.pty` and `mach-vt`, supporting incremental output reading and rendered terminal screen snapshots.
- Bidirectional piped process sessions in `zunk.process` (`start_pipe`, `close_input`, extended `write`, `wait_output`, and `look` returning `stderr` and `is_pipe`) with separate OS pipes for stdin, stdout, and stderr.
- Opt-in embedded MCP client extension (`ext/mcp`) supporting persistent stdio and Streamable HTTP (JSON and SSE) servers, `allow_tools` / `deny_tools` filtering, `mcp.approved_commands` and interactive `ask` stdio launch gate, `mcp_servers` / `mcp_call` / `mcp_resource` / `mcp_prompt` tools, `/mcp` command, `MCP` sidebar view, and Playwright MCP documentation (`doc/mcp.md`).
- `zunk.http.send` support for redirect following with per-hop grant checks, `max_bytes` response limits, `gzip`/`deflate`/`zstd` decompression, and final `url` reporting via `mach-fetch` 0.7.0.
- Three-mode tool use feed (`terminal.tool_feed`: `compact`, `normal`, `verbose`, defaulting to `compact`) with `ctrl+o` cycling, single-line tool summaries in `compact`, multi-edit hunks in `normal`/`verbose`, and per-block click toggle.
- Opt-in embedded LSP client (`ext/lsp`, disabled by default; see [doc/lsp.md](doc/lsp.md)) with `Content-Length` JSON-RPC 2.0 stdio transport, lazy confirmation-gated server launch, file changes told to the server whoever makes them, answers that wait until a project is loaded, `lsp_diagnostics`, `lsp_definition`, `lsp_references`, `lsp_hover`, `lsp_symbols`, read-only `lsp_rename_preview`, `/lsp` command, and `LSP` sidebar view. The question whether a server may start is asked for each project and says what the server runs of it.
- Languages as extensions: the module `zunk.language` needs the files, projects and language server of a language, and `/language-check` in `example/language-check` tests one with its real server. `check.command` offers the check commands of installed languages.
- Extension modules: `zunk.account`, `zunk.agent`, `zunk.attachment`, `zunk.browser`, `zunk.crypto`, `zunk.date`, `zunk.diff`, `zunk.extension`, `zunk.file`, `zunk.history`, `zunk.html`, `zunk.http`, `zunk.journal`, `zunk.json`, `zunk.login`, `zunk.page`, `zunk.peer`, `zunk.process`, `zunk.provider`, `zunk.reads`, `zunk.role`, `zunk.secret`, `zunk.service`, `zunk.session`, `zunk.setting`, `zunk.store`, `zunk.terminal`, `zunk.timer`, `zunk.turn`, `zunk.utf8` and `zunk.view`.
- Examples: `atomic`, `check`, `clock` and `provider`.

### Fixed

- `read` reports `[past end of file: ...]` cleanly instead of a reversed line range when `from` exceeds the file length, and rejects non-positive `count`.
- Canonicalize JSON record key order (`value_write` and `json.write`) and sort `context` tools alphabetically so prompt prefixes stay byte-for-byte stable across reloads and extension registration orders.
- Derive `chatgpt` `prompt_cache_key` deterministically from `session.id()` (falling back to random when empty) and add the `prompt_cache_retention` setting (`""`, `"in_memory"`, `"24h"`).
- `ext/web` no longer runs HTML anti-bot challenge detection on structured JSON API search responses (fixing false positives when queries or results mention "captcha"), and distinguishes 401/403 authentication errors from 429/5xx rate limits and valid empty result sets.
- An edit in the conversation shows the lines it changed and nothing else, and counts them like `/changes`. A line that stays the same was shown as removed and added.
- A removed line that starts with `--` has the color of a removed line, not that of a file name.
- Calls of `tasks` and other tools without a path or a command are described in words, not as JSON.
- The details of a subagent show its conversation like that of the session, with Markdown and a line for each call, which a click opens. They continue while it runs.
- The permissions and actions of an extension line up, however long the name of a permission is.
- Everything behind a dialog recedes, in dark and light themes, so that its edge shows everywhere and a marked row behind it does not stay bright.
- `/changes` says how many hunks a file has, and offers those there is no room for behind "2 more". `→` on a file in the sidebar offers its hunks too.
