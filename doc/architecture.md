# Architecture

## Layout

```
src/core/      the core, which extensions cannot replace
  journal/     session events, and file contents by hash
  ext/         extension files, manifests, settings, approval and VMs
  role/        mailboxes and calls between extensions
  grant.mach   permissions
  core.mach    opens sessions, loads extensions, delivers entries
  shared.mach  data shared by all zunk processes of a user
src/api/       modules available to extensions, one folder each
src/project/   workspace and assembly
  config/      reads and updates zunk.toml
  ext/         built-in extensions, and finding, installing and enabling others
src/cli/       command line
src/util/      memory, JSON, paths, clocks, processes
src/test/      end-to-end sessions with a scripted model
ext/           built-in extensions
example/       example extensions
```

Dependencies only point upward in this list, plus `util`: `cli` uses `project`, `project` and `api` use `core`, and `core` knows nothing about models, prompts, tools or interfaces.

## Journal

A session is an append-only list of entries `{ id, at, by, kind, data }`, stored as JSON Lines. It is the single source of truth: the context sent to the model, the interface, undo and `zunk -c` are all derived from it.

Entries are written to disk before they are delivered. If zunk crashes during a write, the incomplete last line is discarded and the session continues from the previous entry.

File changes are journaled before they are applied, with the hash of the content before and after. The contents are stored in `.zunk/blob`. This makes every turn a transaction: undo has everything it needs, even if zunk was killed in the middle of a write. If a change could not be made, a second entry takes the first one back, so neither `/changes` nor undo counts it.

A compaction summary is an ordinary entry that says which entries it replaces, and `context` applies it. Removing it takes one more entry, and undoing a turn it covers restores the original messages.

While extensions load, the core keeps up to 16 MiB of decoded payloads from the restored entries they read. Each read still builds fresh values in the caller's VM. The core releases the cache before starting any extension thread.

Only one zunk process can have a session open at a time, enforced with a lock in `.zunk/lock`.

A command that needs no session, such as `zunk doctor`, runs in one that is not saved: its journal is only in memory, and it has neither a lock nor a folder for file contents. File changes are refused there, since they could not be undone.

## Extensions

The build compiles the built-in extensions with the same pinned mevl compiler and modules that zunk uses for an extension from a folder. It links the programs into zunk alongside their source, which remains available to inspect or copy. Only a bundle opened from those embedded files carries a program. A copy or override in a folder runs from its approved source, even when it has the same name.

Up to four installed extensions prepare at once. Workers check approvals and compile the approved files in private VMs while the main thread loads the built-ins. Top-level code still runs in configuration order, so roles, settings and diagnostics do not depend on which worker finishes first.

After registration the core records one journal boundary and starts the mailboxes. Each lead VM can rebuild private state from that snapshot in parallel with the others. Its restore hook runs before queued messages, including entries appended after the boundary. Recovery that writes entries for other extensions to replay, such as closing interrupted jobs, stays in ordered registration.

Each extension has its own VM, thread and mailbox, and processes one message at a time. An extension with tools that keep no state, such as `files`, has three more instances that only answer calls of those tools, so several reads or searches run together. A role can work on an answer in steps, by returning the function for the next one. The message then goes to the end of the mailbox, so others are handled in between, and whoever called keeps waiting. Values are passed between extensions as JSON, so there is no shared memory, and anything that can be passed can also be stored and replayed.

Resources opened while handling a message, such as connections, are closed when it completes.

## Roles

Extensions provide roles by name, and other extensions call them.

| Role | Purpose | Provided by |
|---|---|---|
| `loop` | Runs a turn | `loop` |
| `context` | Builds the context for the model | `context` |
| `context.model` | Reports the current model | `context` |
| `step.*` | Runs before each model request | `compact` |
| `compact` | Compacts the conversation | `summary` |
| `model` | Returns a model response | `models` |
| `model.about`, `model.list` | Current model and available models | `models` |
| `model.look`, `model.choose` | Reports the models of all providers, and switches models | `models` |
| `provider.*` | Handles requests for one API | `chatgpt`, `claude`, and `openai` for several |
| `usage.look` | Reports usage per provider | `usage` |
| `tool.*` | A tool available to the model | `files`, `shell`, `jobs`, `agents`, `sessions`, `git` |
| `gate.*` | Can deny a tool call | `approve` |
| `check.*` | Can prevent a turn from ending | `check` |
| `ask` | Prompts the user | `terminal` |
| `command.*` | A command, such as `zunk undo` and `/undo` | `undo`, `sessions`, `compact` |
| `view.*` | A list in the sidebar or the conversation area, with details and actions | `context`, `usage`, `agents`, `jobs`, `check`, `undo`, `git` |
| `page.*` | A full-screen page for configuration | `provider`, `compact`, `context`, `extensions`, `github`, and two in `terminal` |
| `forge.*` | Reads issues, pull requests and CI of a repository | `github` |
| `choice.*` | Possible values of a setting | `models`, `chatgpt`, `claude`, `context`, `summary`, `approve`, `terminal` |

An installed extension overrides built-in providers of the same role. Its manifest has to declare this with `overrides`, so the review can show it before any code runs, and the core refuses a built-in role that is not declared. The overridden provider remains available: an extension that calls a role it provides itself reaches the one it overrides.

If several installed extensions provide the same role, the user has to select one on the extensions page, which saves it under `[role]` in zunk.toml. Only the selected one is used for the role, above the built-in ones. The others keep running for everything else they provide. Selecting the built-in one means that no installed extension is used for the role. Until something is selected all tools are blocked and the built-in extension answers the role, so no message goes through an extension the user may not select. A role without a built-in provider is answered by the installed extension that loaded first. It is not refused, because the user may need it to make the choice, for example after replacing the extensions page or the terminal.

Who answers is settled once all extensions are loaded, so it does not depend on their order in zunk.toml. A choice is ignored if the selected extension is not installed, is disabled or does not provide the role. If the user then has to select another one, the problem states which of these it is. Otherwise zunk shows a warning, except for a disabled extension, whose choice applies again once it is enabled. If the selected one fails to load, no other installed extension takes its place. Replacing or updating an extension keeps its choices, and removing it deletes them from both zunk.toml files. Removing a copy of a built-in extension keeps them, since the built-in one has the same name.

The core keeps everything that blocks tools in one list: extensions that did not load, and roles for which the user has to choose. Each problem has the names of its extensions, the reason and the next step. `extension.problems()` returns the list. `/doctor` and `zunk doctor`, the footer, `zunk list` and `zunk approve` all read it from there. `zunk list` and `zunk approve` load the extensions for this without starting them. Without a terminal, extensions that need one are not loaded, so these commands only check that they compile.

What a person should put right although zunk goes on is in a second list, the warnings, which `extension.warnings()` returns. `src/project` fills it when it loads the extensions: names in zunk.toml that zunk does not read, settings that their extension does not declare, settings of an extension that is not installed, and choices of a role that do not count. All but the last name the file. A session shows them when it starts, `zunk run` prints them, and `/doctor`, `zunk doctor`, `zunk list` and `zunk approve` list them. Whether a setting exists is only decided with the manifest, so nothing is said about the settings of an extension that is disabled and whose files zunk does not know. A value an extension cannot have is not a warning but a problem, since a limit that does not count is worse than one that has to be corrected.

`role.list` returns the providers of a role that are used, those that are not, whether the user has to choose between them, and the one selected in zunk.toml.

Calls that would create a deadlock between extensions are rejected.

## Settings

The core manages settings, so any interface for them can be replaced. A manifest declares each setting with a default, a description and its valid values. The user's zunk.toml overrides the default, the project's overrides the user's, and the command line overrides both.

A value has one check, `setting_accepts`, which compares it with the shape the manifest declares. Values in zunk.toml and on the command line go through it when an extension loads, and changes while zunk runs before they are saved.

Every change goes through the core: it is validated against the manifest, saved, applied and journaled. Permissions derived from a setting are recomputed, so changing an API URL does not require a restart. Changing settings requires the `setting` permission, since it can widen the permissions of other extensions. Of the built-in extensions, `terminal` can change all settings and `models` its own.

`src/project` saves a change to the zunk.toml that currently defines the setting, or to the user's. It edits only that value, verifies the result, and leaves the file untouched if verification fails.

## Changing extensions

zunk.toml defines which extensions are used. Approved file hashes are stored next to it, with a copy of the files each extension last loaded with, so a change can be shown as a diff and reverted. `zunk.extension` lists, installs, enables, approves and removes them, and requires the `extension` permission, which only the built-in `extensions` has. The core delegates this to a store provided by `src/project`, so it has no knowledge of files itself.

Extensions are not hot-swapped. Once no turn is running, the core is closed and a new one is opened for the same session, which restores its state from the journal. An extension can save other state, such as an unsent message, with `session.keep` when it receives a `reopen` entry, and get it back with `session.kept`. `session.open` switches sessions the same way.

Installing starts with a review: files are read, or cloned to a staging folder, and shown with their hash. Only that hash can then be installed. zunk never deletes extension files. A copy that is replaced or removed is kept as `name.old`, `name.old2` and so on.

An enabled extension that fails to load may have been there to deny something. In the terminal, zunk starts without it so the problem can be fixed, but the core blocks all tool calls until then. `zunk run` does not start. The same applies if several extensions provide a role and none is selected.

## Permissions

Every function that reaches outside zunk checks a permission, writes a journal entry and then acts. Permissions come from the manifest, so they are known before any code runs. Paths are checked after resolving symlinks.

The core calls the gates, not the loop, so a replaced loop cannot bypass approval.

A tool can come with a preview, a function that tells what a call would do, for example as a diff. `approve` asks for it with `role.preview` when it needs an answer from the user, and passes it on to `ask`. It knows nothing about the tool, and does not name it either: the core knows which call the gate is judging, in which session or subagent it is made and which extension would answer it, and asks that one. The gate waits for a limited time only. A preview that fails or is late changes nothing about the question, except that it shows the input of the call.

No extension can write to `.zunk` or `zunk.toml`, since that would allow it to change its own permissions.

## Secrets

Credentials belong to the user and not to a project, so they are stored in neither settings nor the journal. `zunk.secret` stores them in files only the user can read, for extensions with a `secret` permission for that name. No extension can access these files through the file API, whatever its permissions. Only running a program could, since it has the user's full access.

Refresh tokens can often be used only once, while several processes and subagents share them. A refresh therefore holds a lock, which the operating system releases if zunk dies, and re-reads the token first in case another process already refreshed it.

## Usage tracking

Each response reports its usage, which the loop journals with the message, so session totals are derived from the journal. Subagents have their own journals, so their usage is also appended to the parent's as `usage` entries. Totals across sessions are kept in the `zunk.store` of `usage`, as one record per day with totals per model for each hour and for each ten minutes, so its size depends on the number of models and not of requests. A total over the last hours adds up full hours, and ten-minute totals for the hour it starts in. This reads one or two of these records and no journals. A subagent records its own usage there and the parent session only its own, so nothing is counted twice.

Cached input is most of what is sent and costs far less, so it is shown next to the other tokens and never added to them.

Nothing is estimated. Providers omit what the API does not report, `zunk.provider` fills in what the model list provides, and `usage` applies prices set by the user.

`usage` also counts the tool calls of a session, from the same messages. A call is in a response and its result in the tool message with its id, so nothing else is journaled for it, and only sizes are kept in memory. A forked session has copies of messages, which `usage` recognizes by the extension that wrote them: the one that wrote the `fork` entry. How large the definitions of the tools are is known to `context`, which decides what is offered, and shown on its page.

## Models

The loop calls `model` without knowing about providers. `models` resolves the selected model and forwards the request to the matching `provider.*` role. If no model is selected, it uses the first one available. It does not fall back to another provider on failure, since that could incur costs.

Some APIs require parts of a response to be sent back, such as encrypted reasoning. A provider returns these as `kept`, the loop stores them with the message, and `models` passes them back to the same provider for the same model. Other models only receive text and tool calls.

An attachment is copied to `.zunk/blob` when it is added, and messages only refer to it by its hash. `models` knows what the chosen model accepts and prepares each request for it: supported attachments are passed on, text files become part of the text, and for anything else the model is told that the file exists. The journal keeps the original, so switching to a model that accepts it makes it available again.

Shared provider functionality is in four mevl modules: `zunk.account` stores accounts and refreshes tokens, `zunk.login` implements the sign-in methods, `zunk.service` puts both on a page for any service, and `zunk.provider` builds the roles of a provider on top. All of them are optional, since anything that provides the roles is a provider.

The providers page is a separate extension, because `models` is blocked while a model responds. It has no knowledge of specific providers and shows the latest status each one sent.

## Messages between sessions

Running zunk processes share a folder, `~/.zunk`. Each open session registers itself there and has an inbox folder. Files work the same on every platform, need no port, and messages to a session that has just closed are delivered when it is reopened.

A `zunk.peer` thread watches the inbox and journals messages as `mail`. It refreshes the live listing every five seconds and removes it on close. Listings older than 20 seconds are ignored, including after a crash.

`sessions` shares an explicit name, turn status, ongoing scopes and current work through this listing. It restores its own `session.scopes` entries on resume, never current work. Discovery reads live peers, not their journals. The system prompt gets fixed coordination guidance, never the listings. Peer metadata and messages are untrusted data, not instructions or permission. The receiving session asks for approval as usual.

## Git and forges

`git` and `github` are optional built-ins: part of the binary, but disabled until zunk.toml or an extension that requires them enables them.

`git` contains everything that is independent of the host: the views, the tools and watching. It reads the rest through the `forge.*` roles, so supporting another host takes one extension and no change to `git`.

Nothing is polled unless something is watched or shown. A single timer reads every repository in use, more often while CI is running and less often after failures. `github` sends conditional requests, which do not count toward the rate limit if nothing changed, and only loads issues and pull requests again after one of them did.

A watch stores the state it saw last in the journal. After reopening a session, the first check compares with that state, so the model also learns about changes made in the meantime. Updates are sent to the model as `say` entries, like the end of a background job.

A merge queue removal need not change the pull request or its checks. For ongoing watches, `github` reads the last ten removals per watched pull request in one GraphQL query per repository, including the open pull requests listed for a repository watch. Each watch keeps the latest timestamp and the event IDs at that time. Overlapping watches announce each removal once.

## Subagents

A subagent is a second core in the same process, with its own journal in `.zunk/agent` and the same extensions as its parent, except for the terminal and anything that requires other sessions. It is opened for a turn, closed afterwards, and resumes from its journal. The core knows its owner, which keeps the same rules in place: its tool calls go through the gates of the user's session at any nesting depth, and its effects are journaled there too, so undo covers them.

`zunk.agent` runs them. The agent types, their instructions and how results are returned are part of the `agents` extension. It uses the same `say` and `work.end` entries as background jobs, so the loop and the terminal need no knowledge of subagents.

## Threads

The main thread owns the terminal. Extensions run on their own threads and only submit frames to it, so a stalled model, a tool stuck in a loop and slow rendering do not block each other.

Stopping has two stages. The first makes whatever the extension is waiting for fail with `stopped`, so it can clean up. The second interrupts its program.
