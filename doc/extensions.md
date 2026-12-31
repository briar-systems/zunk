# Writing extensions

An extension is a folder with a manifest, `extension.toml`, and a program, `main.mevl`, written in [mevl](https://github.com/briar-systems/mevl/blob/main/doc/language.md).

## Quick start

A tool that returns the current time:

```toml
# clock/extension.toml
name    = "clock"
version = "0.1.0"
about   = "Tells the time"
```

```
# clock/main.mevl
use std.time
use zunk.role

fun time_read(input: any) any do
    ret "{time.now()} seconds since 1970"
end

role.provide("tool.time", time_read, {
    about: "Get the current time.",
    input: { type: "object", properties: {} }
})
```

```toml
# zunk.toml
[ext]
clock = "./clock"
```

`zunk approve` shows the requested permissions and enables the extension, then lists what still keeps tools blocked. Approval applies to the exact files, so every change during development has to be approved again.

## Manifest

```toml
name    = "weather"
version = "0.1.0"
about   = "Looks up the weather"

[setting.url]
about   = "Forecast API URL."
default = "https://example.com/api"

[setting.key]
about   = "Environment variable with the API key."
default = "WEATHER_KEY"

[setting.unit]
about   = "Temperature unit."
default = "celsius"
choices = ["celsius", "fahrenheit"]

[grant]
net = ["$url"]
env = ["$key"]
```

`requires = ["weather-data"]` lists extensions this one cannot work without. Enabling it also enables the built-in ones among them, unless the user disabled them. If one is missing, the extension does not load.

`overrides = ["loop"]` lists the roles of built-in extensions this one takes over. Users see them before they approve it, and `role.provide` fails for a built-in role that is not listed. Roles that no built-in extension provides do not have to be declared.

### Settings

Every setting requires a default, which determines its type, and an `about` text for the settings page. Users override it under `[setting.weather]` in zunk.toml or with `zunk -s weather.unit=fahrenheit`. An unknown setting in zunk.toml is ignored with a warning, so renaming one does not break existing setups. On the command line it is refused.

Settings can change while zunk is running. Read them with `session.setting` when you need them instead of once at startup. To react to a change, listen for the `setting` entry.

The more a setting declares about its values, the better its editor and validation. zunk rejects values that do not match, on the settings page as well as in zunk.toml, where the extension does not load until the value is changed.

| Key | Applies to | Description |
|---|---|---|
| `kind` | any | Type of the value, if the default does not determine it |
| `label` | settings, `fields` | Name shown to users, if the one from the key, such as "Max tokens" for `max_tokens`, does not say enough. Refer to a setting by it in texts |
| `choices` | any | Allowed values |
| `min`, `max`, `step` | `number` | Bounds and increment, each a finite number |
| `unit` | `number` | What the number counts, such as `"seconds"` |
| `whole` | `number` | `true` if the number cannot have a fraction, such as a number of lines or tokens. Without it, `0.5` is accepted. `1e5` and `2.0` are whole |
| `empty` | strings, lists, numbers | Text shown for an empty value or 0, such as "None" or "Unlimited". If `min` is 0, decreasing the number stops above 0, which has to be entered |
| `item` | `list`, `table` | Definition of each list item, or of each table value with an arbitrary key |
| `fields` | `table` | Definitions of known keys |
| `key` | `table` | What arbitrary keys stand for, such as `"city"` |

| Kind | Value | Editor |
|---|---|---|
| `switch` | true or false | Toggle |
| `choice` | one of `choices` | Selection, or a searchable list |
| `number` | number | Stepper and input field |
| `text` | single line of text | Input field, with suggestions from its `choice` role |
| `prose` | multi-line text | Text area |
| `path` | file or folder | Input field |
| `color` | `#rrggbb`, or a name such as `red` | Color picker |
| `key` | keyboard shortcut, such as `ctrl+o` | Shortcut recorder |
| `list` | list | List editor, or checkboxes if the values are known |
| `table` | table | An editor for each key |
| `any` | any JSON value | JSON editor |

`item` and `fields` accept the same keys and can be nested:

```toml
[setting.cities]
about   = "Display options for each city."
default = {}
key     = "city"

[setting.cities.item.fields]
name  = { kind = "text", about = "Display name." }
color = { kind = "color", default = "#ff00ff", about = "Map color." }
```

`session.setting("cities")` fills in the defaults of omitted fields. The default of the table itself is replaced as a whole once the user changes any part of it, so put defaults on the fields.

If the possible values are only known at runtime, such as the models of an API, provide the role `choice.weather.city` for the setting `city` and respond with a `choice` entry. Users can pick one of the values or enter their own. For lists these are the possible items, and for tables the possible keys.

### Permissions

`[grant]` lists everything the extension may do outside zunk:

| Grant | Scope |
|---|---|
| `read`, `write` | Paths relative to the project folder. A folder includes its contents |
| `run` | Program names, or `shell` for any command |
| `net` | `host:port` |
| `env` | Environment variable names |
| `terminal` | `the screen` |
| `setting` | Extensions whose settings it can read and change, which includes permissions derived from them |
| `extension` | Extensions it can list, enable, approve and remove. Installing requires `*` |
| `session` | Project folders whose sessions it can exchange messages with |
| `history` | `this project`, to list, read, create, rename and delete its sessions |
| `secret` | Names of secrets it can store, read and change |
| `browser` | `host:port` of pages it can open in the user's browser. Any scope also allows receiving callbacks |
| `agent` | Extensions whose settings it can override for agents it starts, or `*` |

In scopes, `*` matches anything, and in names it can stand for any part, such as `logs*.example.com:443`. `$name` expands to the value of a setting, or to each item of a list. `$name.field` expands to that field (or each string item if that field is a list) of every value in a table. `~` is the home folder. A scope starting with `!` is excluded: `write = [".", "!.git"]`.

## Modules

| Module | Description |
|---|---|
| `zunk.role` | Provide and call roles, optionally with a time limit, run parallel-safe tool prefixes with `call_tools`, and check `stopped` |
| `zunk.journal` | Read, append and listen to journal entries |
| `zunk.session` | Settings, project folder, the path a project is known by over sessions and worktrees, making a path a person wrote absolute, sleep, quit, switching sessions, and keeping state across reloads |
| `zunk.peer` | List and message other open sessions on this machine |
| `zunk.history` | List, read (`zunk.history.read`), create (`zunk.history.create`), change and delete the sessions of this project |
| `zunk.agent` | Start, message, read and stop subagents, optionally in a subfolder or linked Git worktree inside the workspace |
| `zunk.setting` | Read and change the settings of all extensions |
| `zunk.extension` | List, install and manage extensions, and tell what is wrong with them and what zunk.toml says in vain |
| `zunk.file` | Read, write, move, remove, create, find and search files and folders. `replace` changes several files, all of them or none. All changes are journaled |
| `zunk.attachment` | Store files that go to the model with a message or a tool result, and encode them for an API. `size_write` writes a number of bytes the way it is shown everywhere |
| `zunk.process` | Run programs and shell commands, in the foreground, background, bidirectional piped sessions (`start_pipe`, `close_input`), or an interactive PTY with VT screen snapshots |
| `zunk.timer` | Call a function after a delay, without blocking the extension |
| `zunk.turn` | Count turns started by an extension, to limit how many follow each other |
| `zunk.http` | HTTP requests, redirects, decompression, response headers, streaming, server-sent events, forms, and `public_only` SSRF blocking |
| `zunk.html` | Decode HTML entities and extract readable `article`, `full`, or `text` content and links. No permission required |
| `zunk.browser` | Open a page in the user's browser and receive the callback |
| `zunk.secret` | Store credentials in files only the user can read |
| `zunk.store` | Persistent storage across sessions and projects. Private to each extension, no permission required |
| `zunk.crypto` | Random values, hashes and signed tokens |
| `zunk.view` | A view with details and actions, available as a tab or pin |
| `zunk.page` | A page with settings, accounts or actions |
| `zunk.reads` | Tell from the metadata of a tool which calls only read or are harmless, and what to offer the model when nothing may change |
| `zunk.diff` | Compare two texts line by line, and tell what changes in a file or in several |
| `zunk.date` | Read the ISO 8601 times that APIs return, and write a time as a date |
| `zunk.outside` | Mark a text by somebody who must not be taken for the user or for zunk, such as a server or a stranger, before the model reads it. No permission required |
| `zunk.provider` | Implement a model provider, including its page, API keys and sign-in |
| `zunk.language` | Add a programming language: its files, its projects and its language server |
| `zunk.service` | A page with accounts for any service, used by `zunk.provider` |
| `zunk.login` | Sign-in with a browser, device code or API key |
| `zunk.account` | Accounts and token refresh |
| `zunk.terminal` | Screen, keyboard, mouse, clipboard and colors |
| `zunk.json` | JSON parsing and serialization |
| `zunk.utf8` | Find where characters begin and end, cut a text between them, and spell out characters a terminal would hide. No permission required |

Each module is documented in its `.mevl` file under `src/api`. The mevl modules `std.text`, `std.list`, `std.math`, `std.time`, `std.parse` and `std.bits` are available too. `std.file` is not, because it would bypass permissions and the journal. Output of `std.console.print` becomes a `print` entry, since only one extension can own the terminal.

## Roles

| Role | Input | Result |
|---|---|---|
| `loop` | `{ text, attachments, hold }`. `text` is empty if all input is in `say` entries. With `hold`, the turn waits for background work | `{ turn, ended, text, why, failed }`, where `ended` is `done`, `stopped` or `failed`. If the model gave no answer, `failed` is what the `model` role returned for it, see [Failures](#failures), and `why` its message. Any other failure only has `why` |
| `context` | none | `{ system, messages, tools, withheld, size, limit, tokens, window, is_cut }`. Each message has the `id` of its entry. One with `is_ephemeral` has none, since it is only for this request, such as the note that a turn has only its final response left. It comes last, so that what is before it can be cached. `size` is the approximate size in characters and `limit` the maximum, `tokens` the approximate token count and `window` the context window. `is_cut` is set when older turns were dropped. `withheld` has the tools that exist but are not offered, for example in Plan mode or because they [do not apply](#tools-that-do-not-always-apply), each by its name with the text that `loop` answers a call of it with. It should tell the model what to do instead. Unknown values are omitted |
| `context.section.*` | `{ folder, model, tools }`. `tools` has the names of the tools that are offered | Optional string, `{ heading, text }`, list of those, or nil to append to `{instructions}` in alphabetical role order. An answer may take two seconds, see [Sections of the system prompt](#sections-of-the-system-prompt) |
| `lsp.server.*` | `{ op: "describe" \| "start" \| "write" \| "look" \| "wait_output" \| "close_input" \| "stop", ... }` | Allows an extension to register and host a scoped stdio language server under `lsp` (overridable via `setting.lsp.servers.<name>`). `zunk.language` handles this |
| `language.*` | none | What there is to know of a language: `{ name, title, files, projects }`, `files` being the ends of their names and each project `{ file, check }`. `zunk.language` handles this |
| `step.*` | `{ turn, size, limit, tokens, window, is_cut }`, before each model request | Whether the context changed and has to be rebuilt, for example after compaction. `{ failed }` ends the turn without a request, if a [failure](#failures) of the `model` role shows that it could only fail too |
| `compact` | `{ instructions, is_all, room, least }`. `instructions` are the user's instructions for the summary. `is_all` compacts even a short conversation. `room` is the approximate number of tokens the conversation has room for, which the size of what is kept follows, and without it only the newest message is kept. `least` is how many tokens have to be freed for it to be worth a request. If fewer would be, do nothing | Whether anything was compacted. The result is a `compact` entry. `{ failed }` as returned by the `model` role if the model gave no summary |
| `model` | The result of `context`, and optionally `model` to use a specific model | `{ text, calls, usage, model, provider, kept, omitted }`. `omitted` lists the hashes of attachments the model does not accept. Each call is `{ id, name, input }`. `usage` is `{ input, output, cached, thought, window, cost }`: input and output tokens, cached input tokens, reasoning tokens, context window and cost in dollars. Omit unknown values. If the provider got no answer, the result is only `{ failed: { kind, message, provider, model } }`, see [Failures](#failures). Check for it before reading the rest |
| `model.about` | none | `{ name, note, provider }` of the current model. `note` is a short text shown next to it |
| `model.inputs` | none | none. Responds with a `model.inputs` entry |
| `model.look` | none | none. Responds with a `models` entry per provider |
| `model.choose` | `{ provider, name }` | none. Switches the model |
| `provider.*` | `{ model, system, messages, tools }` | Same as `model`, with `{ failed: { kind, message } }` if there is no answer. `kept` is opaque data returned to the provider with the same message on later requests to the same model. Its metadata can have `title`, `about`, `note` (shown next to its models), `more` (the setting used to add similar providers), `billing` (`use`, `plan` or `free`), `usage` (URL of the service's usage page) and `hours` (how many hours back the limit of its plan counts). Invalid responses are rejected with an explanation |
| `provider.*.models` | `{ fresh }`, whether to bypass the cache | `{ models, why }`. Each model has a `name` and can include `window` (context tokens), `max_tokens` (output tokens), `efforts` (reasoning levels), `can_think` (boolean), `price` and `inputs`. Give `price` as `{ input, output, cached }` in dollars per million tokens, and `inputs` as the attachments it accepts: `image`, `audio`, `video` and `pdf`. Omit unknown values. `why` explains an empty list. Fails if the list cannot be loaded |
| `provider.*.page` | Same as `page.*`, except that it is never told that the page was closed | none. Responds with a `provider` entry |
| `usage.prices` | List of model names without provider prefixes | Configured fallback prices by model name, in dollars per million tokens. Only names with a matching price are included |
| `usage.look` | none | none. Responds with a `usage.total` entry |
| `context.model` | none | none. Responds with a `model` entry |
| `context.tools` | `{ model }`, the name of a model, if it is known | Every tool as `{ name, by, is_on, is_allowed, is_fit, why, trouble }`. `is_on` is whether the model is offered it, `is_allowed` whether the settings let it be, `is_fit` whether it [applies](#tools-that-do-not-always-apply), `why` what the model is told if it calls one it is not offered, and `trouble` why it could not be checked whether it applies, or empty. `/doctor` uses it |
| `model.list` | none | Names of all available models |
| `tool.model_search` | `{ query, limit, offset }`, all optional | JSON text with `total`, `models`, `next_offset` if there are more and `errors` naming providers that failed. Omit `query` to list all. Each result has a provider-qualified `id` for `agent.model` and known specs from `provider.*.models`, with `billing` and `usd_per_million` for pricing. The default page size is 20, the maximum 50 |
| `tool.*` | Tool input from the model | Text returned to the model, or `{ text, attachments, diff }`. `diff` is what the call changed in a file, as `diff.change_tell` of `zunk.diff` returns it, or in several files, as `diff.change_join` does. The terminal shows it, and the model does not receive it. A tool can also tell what a call would do before it is allowed, see [Previews](#previews). Its metadata has `about`, the description, `input`, a JSON schema, and `is_read_only` if the tool changes nothing, in which case it runs without approval by default. The terminal shows an input in the order of the `properties` of the schema, and cuts it at the end when there is little room, so list what matters most first. For a tool that only sometimes changes something, see [Tools that sometimes only read](#tools-that-sometimes-only-read). `applies` names the group whose `applies.*` role says whether the tool can work here, see [Tools that do not always apply](#tools-that-do-not-always-apply). Setting `is_parallel` as well lets it run beside other tools, see [Tools that run together](#tools-that-run-together). If everything a tool returns from outside is marked with `zunk.outside`, set `is_marked`, and the terminal leaves the first mark of a result out, as the row already says what was asked. A tool that runs shell commands has `runs` as `{ field, shell }`: the input with the command, and `sh` or `cmd`. The user can then allow commands by how they start |
| `applies.*` | none | nil if the tools of this group can work here, or a text for the model on why not. The group is named after the extension. See [Tools that do not always apply](#tools-that-do-not-always-apply) |
| `gate.*` | `{ role, by, agent, value }`. `agent` is the name of the calling subagent, if any. Subagents use the gates of the session that started them. A gate that judges a call by its files has to look at all of them: `edit` has the path of its input, and one in each of its `edits` that is for another file. While it answers, `role.preview` returns what the call would do, see [Previews](#previews) | nil to allow the call, or the reason it was denied |
| `check.*` | `{ turn }` | nil if it passes, or a description of the problem |
| `ask` | `{ id, tool, agent, value, preview, choices }`. `preview` is what the tool tells of the call, `{ text, diff, fails }`, or `{ why }` if it could not. It is missing if the tool has none | none. Show the input in `value` unless `preview.diff` has a `text`, or `files` that all have one, which has the same in it. Each of `files` is the change of the file in its `path`. Each choice is `{ id, text }`. With `kind: "text"` the user can add a text, which `hint` asks for. The response is an `answer` entry `{ ask, choice, text }`. An `ask.end` entry withdraws the question |
| `terminal.draft` | `{ text, focus }` | none. Put text before the current draft without sending or queuing it, optionally focusing the input box when `focus` is `true`. Keeps attachments. Available in the terminal only |
| `command.*` | `{ text }` | none. Its metadata has `about`, the description, `is_draft` if it only prepares input and can run during a turn, `is_leaving` if it leaves the session, which prompts the user when something is still running, `is_sessionless` if it needs no session, and `is_diagnostic` if it runs while tools are blocked. See [Commands](#commands) |
| `view.*` | `{}` when it comes into sight and when opened by its command, `{ id, open }` when details are opened or closed, `{ id, actions }` to request a menu, `{ id, act, value }` for an action, or `{ shown: false }` once nobody can see the view or any of its details. It should tell nothing from then on until it is sent one of the others. An interface may never send the last one | none. Responds with `view`, `view.actions` and `details` entries. `zunk.view` handles this |
| `page.*` | `{}` when it opens, `{ id, value }` for a user action, or `{ shown: false }` once it was closed. It should tell nothing from then on until it is sent one of the others. An interface may never send the last one | none. Responds with a `page` entry. `zunk.page` handles this |
| `choice.*` | none | none. Responds with a `choice` entry |
| `forge.*` | `{ remote }`, the URL of a git remote | ID of the repository, such as `owner/name`, or nil if it is hosted elsewhere. See [Forges](#forges) |
| `search`, `search.*` | `{ query, limit, domain }` | List of search results `[{ title, url, snippet }]` for `web_search`. In `auto` mode custom providers run first, then `web.search_order`; failover across providers requires `web.failover = true` |
| `artifacts.put` | `{ text, kind, title, source }` | `{ id, hash, chars, lines }` after storing `text` via `journal.store` and recording an `artifact.add` entry (also called by `web_fetch` with `kind: "web"`) |
| `artifacts.register` | `{ hash, chars, lines, kind, title, source }` from a blob already stored with `process.store` | `{ id, hash, chars, lines }`. Registers the stored output without sending the full text through the VM |
| `artifacts.get` | `{ id }` | `{ id, hash, kind, title, source, chars, lines, text }` for a stored artifact |

When a tool fails, its error message is returned to the model. A message is `{ role, text, attachments, diff, calls, call, name, kept, omitted }`, where `role` is `user`, `assistant` or `tool`. A `user` message has `by` if it was written by an extension, such as `check`, and `from` if it came from another session.

`attachments` is a list of what `zunk.attachment.add` returns for a file: `{ hash, name, path, type, size, width, height }`. The content is stored under `hash`, and the journal only contains this record. A provider only receives attachments the model accepts, and gets their content with `attachment.url` or `attachment.encode`. The others, and text files, are part of the text by then.

You can define your own roles as well. The core has no knowledge of the roles above, only the extensions that call them.

`zunk.role.call_many(names, value, seconds)` asks several roles the same question with one positive time limit. It returns one `{ ok, value }` or `{ ok, why }` per name, in order. Calls to different extensions can run together. Each extension still handles one message at a time. Like `call` with a time limit, this cannot call a tool or a gate.

### Tools that run together

`zunk.role.call_tools`, which the loop uses, runs up to four tool calls together and returns their results in order. The metadata of a tool tells what it can run beside:

| Metadata | Runs beside |
|---|---|
| neither of these, or no `is_read_only` | Nothing |
| `is_read_only` and `is_parallel` | Tools of other extensions |
| `is_read_only`, `is_parallel` and `is_stateless` | Tools of its own extension too, and other calls of itself |

`is_stateless` promises that the tool uses no variable that changes after the program has loaded, such as a cache, a counter or a list of open connections. zunk then loads the extension's program four times. The first instance handles everything as usual. The other three share its settings and permissions, receive no journal entries, and only answer calls of stateless tools. The top level of the program runs in each of them, so it should only set variables, provide roles and listen to the journal, and has to do so in the same order each time. If any of the instances fails to load, the extension does not load.

The other tools of such an extension can keep state, since they always run in the first instance. To have a stateless tool contribute to that state, send it there with `journal.tell`.

`zunk.role.stopped` lets a tool check between blocking steps whether it was stopped.

### Answers in steps

An extension handles one message at a time, so while a role works on an answer, every other call of the extension waits, and so do its view and its commands. If an answer can take long, work on it in steps. Return a function without parameters that returns `any` in place of the answer. zunk handles the messages that arrived in the meantime and then calls the function for the next step. It can return another function, and anything else is the answer:

```
fun count_from(next: str, count: int) any do
    var got: rec = file.find(".", { git: true, seconds: 0.1, from: next })
    count = count + got.files.len
    if got.more do
        ret fun() any do
            ret count_from(got.next, count)
        end
    end
    ret "{count} files"
end

role.provide("tool.count_files", fun(_: any) any do
    ret count_from(nil, 0)
end, { is_read_only: true, about: "Count the files of the project.", input: { type: "object", properties: {} } })
```

The caller waits for the answer and does not notice the steps. A time limit counts for all of them together. If the call is stopped, there is no next step. Keep in mind that other messages can change the variables of your extension between two steps, and that a connection or anything else opened in a step is closed after it. The `act` function of a `zunk.view` can work in steps too.

### Previews

A tool can tell the user what a call would do before they allow it. Pass a function for that to `role.provide` after the metadata:

```
use zunk.diff
use zunk.file
use zunk.role

fun title_after(input: any) str do
    ret "# {input.title}\n" + file.read("NOTES.md")
end

role.provide("tool.title", fun(input: any) any do
    file.write("NOTES.md", title_after(input))
    ret "added the title"
end, {
    about: "Put a title above the notes.",
    input: { type: "object", properties: { title: { type: "string" } }, required: ["title"] }
}, fun(input: any) any do
    ret { text: "Adds a title to NOTES.md", diff: diff.change_tell(file.read("NOTES.md"), title_after(input), diff.AROUND, true) }
end)
```

It gets the same input as the tool and returns a record, or nil if there is nothing to tell about this input:

| Field | Meaning |
|---|---|
| `text` | One sentence for the user on what the call would do. It should say if something is replaced or lost. It stays in sight while the rest of the question scrolls, so keep it short |
| `diff` | Optional, as in the result of a tool. The question shows the changed lines in place of the input, so it has to cover everything the call would do. Pass `true` as the last argument of `diff.change_tell`, so the lines have the numbers of the file as it is now and not of the one after the call. Without `diff`, the input is shown |
| `fails` | Optional. Why the call would fail as things stand, for example because a text to replace is not there. The question shows it as a warning below `text`. The user can still allow the call |

A tool that changes several files sets `path` in what `diff.change_tell` returns for each and passes them all to `diff.change_join`. The question and the conversation then show the lines of each file under its name. To make such a change, call `file.replace` with the path, the text that was read and the new text of each file. It checks the grants for every file and that none has changed since before it writes the first one. If one cannot be written after that, it puts the others back and fails, and the message names those it could not put back. `edit` works this way. The files are still written one after the other, so another program can see some of them changed before the rest, and if zunk is killed in between, `/undo` takes back what was written.

Return `fails` only for what the tool has found out about the call. If the preview itself fails, that says nothing about the call, and the question shows it as a missing preview.

A preview must only read. It runs before anybody allowed the call, and the call may never be made. It runs with the permissions of the tool's extension, in its first instance, and for a subagent in the folder of the subagent.

Without a preview, or with one that fails, returns something else or takes longer than two seconds, the question is asked all the same and shows the input. A late preview is stopped. What the user allows is always the call with its input and not the preview. The files can change until the call runs, so the tool has to check again whatever it relies on, as `edit` does, and its result tells what it really changed.

An extension that provides a `gate.*` role calls `role.preview(seconds)` while it is asked about a call. It takes no tool or input, as it is always about that call. If another extension overrides a tool, the preview of the overridden one is not used.

### Tools that do not always apply

Every offered tool costs tokens in each request. If your tools have nothing to work with in some projects, for example without a server configured or a file of some kind, have them left out until they do. Roles can only be provided while the extension loads, so provide the tools as usual, name a group in their metadata with `applies`, and answer the role `applies.` with that name:

```
var found: str = ""

fun recipes_apply(_: any) any do
    var path: str = session.setting("file")
    if path == "" do
        ret "The recipe tools are turned off. Do without them."
    end
    if found != path and file.look(path).kind == "file" do
        found = path
    end
    if found != path do
        ret "There is no {path} yet. Create it to use the recipe tools."
    end
    ret nil
end

role.provide("applies.recipes", recipes_apply)
role.provide("tool.recipe_list", recipe_list, {
    applies: "recipes",
    is_read_only: true,
    about: "List the recipes of the project.",
    input: { type: "object", properties: {} }
})
```

This is from [example/recipes](../example/recipes/main.mevl). Any number of tools can share a group. Name it after your extension, because all extensions share these names: if two installed ones answer for the same group, all tools are blocked until the user selects one, and its answer then counts for the tools of both. The role returns nil if they apply, or a text on why they do not. The model receives that text if it calls one of them anyway, and `/context` and `/doctor` show it, so say what would help. A tool without `applies` is always offered.

`context` asks each group when it builds a request, which can be more than once per step, and offers all of its tools or none. The tools in the request, `{tools}` in the system prompt and the `tools` passed to `context.section.*` always match. If a section belongs to your tools, leave it out when `tools` does not have them.

**When it changes.** You do not have to tell anyone. The next request follows your answer, also during a turn. `session.setting` returns a changed setting right away, and a file is found whoever wrote it. Whatever you remember between two answers has to be checked or updated by you, for example with `journal.on`. Loading the session again starts over.

**What to base it on.** Use local facts that rarely change: settings, files, what the user approved. Do not start a process, connect to a server or use the network. A server that is configured but offline still applies, and its tool reports the error. The role gets no input, since the answer should not depend on the prompt or the model.

**Keep it stable.** Each change of the tool list makes the provider process the whole conversation again instead of reading it from its cache. If a fact can come and go without the user meaning anything by it, keep the first yes, as `found` does above. If the user turned something off, follow at once.

**Keep it fast.** All groups are asked together and have two seconds in total, including the time your extension is busy with something else. A late answer is stopped, and the next request asks from the beginning. A look that always takes longer would therefore hold up every request and never have a result to remember. Split it into short steps, such as one folder each, or a tenth of a second each with `seconds` of `file.find`, and note in a top-level variable after each step how far it got, such as `next` of its result for the next `from`, so the next answer continues there. To answer others between the steps, return a function for the next one, see [Answers in steps](#answers-in-steps). For a look that can take longer than two seconds, take the steps with `zunk.timer`, one per call, and return a text until something was found. Remember what a finished look found until the next one has finished.

If the answer is late, fails, or is neither nil nor a text, the previous one stands, unless a setting of your extension has changed since. Then, as before the first answer, the tools are offered. `/context` and `/doctor` show what went wrong.

The answer can only leave tools out. A tool that applies is still not offered if the user turned it off, `context.enabled_tools` or the type of a subagent does not include it, or Plan mode excludes it, and its calls still need approval. A group whose tools are all turned off is not asked. In a subagent, its own instance of your extension answers, for the folder the subagent works in.

It does not protect anything either. Other extensions can call the tool, and things can change between a request and the call, so the tool still has to check what it needs.

If an extension overrides a tool, its own metadata counts. It can name the same group to follow the answer of the original.

### Sections of the system prompt

A role that starts with `context.section.` adds text to the system prompt. Once it knows which tools to offer, `context` asks all sections together on every request. They share a separate two seconds, including the time your extension is busy with something else. A late answer is stopped.

The system prompt comes before the conversation, so each change of it makes the provider process all of the conversation again instead of reading it from its cache. Keep the text the same as long as nothing changed that matters to the model, and leave out times, counters and the like.

For the same reason a section stays when its answer is late, fails or is not of a kind described above. The model then gets the text of the last answer. That one only counts for the same `folder`, `model` and `tools`, and until a setting of your extension changes. Without such an answer the section is missing from the request. `/context` lists all sections and shows for each whether its last answer failed, and why.

### Tools that sometimes only read

Plan mode offers and runs only what changes nothing, and by default a call that changes nothing needs no approval in Build either. The metadata of a tool tells which calls those are:

| Metadata | Plan | Build, with `approve.allow_read_only` |
|---|---|---|
| none of these | Not offered | Asks for approval |
| `is_read_only: true` | Every call | Every call runs without approval |
| `reads` | Calls that fit it | Calls that fit it run without approval |
| `is_harmless: true` | Not offered, unless it also has `reads` | Every call runs without approval |
| `harmless` | Not offered, unless it also has `reads` | Calls that fit it run without approval |

`is_harmless` is for a tool that does change something, but nothing the user would want to be asked about, such as a checklist of the session. `reads` describes the calls that change nothing:

```
role.provide("tool.bells", bells_take, {
    about: "List, ring or remove bells.",
    input: {
        type: "object",
        properties: {
            action: { type: "string", enum: ["list", "ring", "remove"] },
            tower: { type: "string" },
            force: { type: "boolean" }
        }
    },
    reads: { about: "List bells.", input: { action: [nil, "list"], tower: true } }
})
```

`reads.input` names every input a call may have when it only reads. Its value is a list of accepted values, or `true` for any value or none. In a list, `nil` means that the input can be left out, so leave it out of the list if the tool changes something by default. Any other input, here `force`, has to be left out. An input that is `null` counts as left out.

In Plan mode the model sees the tool with `reads.about`, if there is one, and with its own schema narrowed to these inputs and values. If an input can be left out, `""` and `false` are accepted but not offered. `approve` checks every call against the declaration, whatever the model was offered.

If `reads` is there, it decides instead of `is_read_only` what runs in Plan. A declaration that is malformed, names an input the schema does not have, or has a key other than `about` and `input` allows nothing. A tool with `runs` never runs in Plan.

`harmless` names the calls that are harmless if not all of them are. It has only `input`, in the same form as that of `reads`, and is as strict: if it is there, it decides instead of `is_harmless`, and a malformed one allows nothing. `job` uses it to let the model look at jobs, wait for them and stop them, but not type into them:

```
harmless: { input: { id: true, stop: true, wait_ms: true } }
```

`zunk.reads` implements this. An extension that replaces `approve` or `context` can use `reads.allows`, `reads.harms_nothing` and `reads.offer`.

### Commands

A command `command.name` runs as `/name` in the interface and as `zunk name` on the command line, where it continues the most recent session of the project, like `zunk undo`. It fails if another zunk process has that session open.

Set `is_sessionless: true` in the metadata if the command does not depend on a conversation, such as a check or a change of settings. `zunk name` then works while zunk is open and in a folder without sessions, and leaves nothing behind:

- It runs in a session that is not saved. The journal starts empty and is discarded at the end, and `session.id` is `""`.
- Its `note` entries are printed to stdout in full. For other commands they are part of the progress on stderr.
- Without a place for backups, it cannot change files with `zunk.file`, start subagents or be messaged by other sessions.

`/name` runs in the open session either way.

While something is wrong with the extensions, so that all tools are blocked, `zunk name` refuses to run and names the first problem. Set `is_diagnostic: true` if the command helps to find or solve such problems, like `doctor`. It then runs with the extensions that did load, gets the problems from `extension.problems()` in `zunk.extension`, and exits with status 1 as long as there are any.

Extensions restore their state from the session while they load, but the metadata is only known once they have. `zunk name` therefore loads them without a session first, and again with one if the command needs it. As with any reload, the top level of a program should not do anything that must happen only once.

### Failures

A role that fails only passes on a message for the user, and nothing should depend on its wording. When a model request fails, others have to act on the reason, so it is returned as a value: `{ failed: { kind, message } }`. The provider sets both, and `models` adds the names of the `provider` and the `model`. The `model` role returns it to its caller, and `loop` puts it into its result and the `turn.end` entry. Messages of any other failure, such as a missing sign-in, still arrive as a failed call.

| `kind` | Meaning | What to do |
|---|---|---|
| `quota` | The plan, the credit or the spending limit of the account is used up | Do not send anything to this provider until the user acts or the limit resets |
| `rate` | Too many requests at the moment | Trying again later works. `zunk.provider` already did so a few times |
| `busy` | The API is overloaded or has an error of its own | Same as `rate` |
| omitted | Anything else, such as an invalid request | Do not retry |

## Journal entries

Register listeners and roles at load time. To restore private state, also register `journal.restore(f)` once. Your extension runs `f` on its own thread before handling its first message. `journal.last()` and `journal.read` see the journal through the end of registration, including entries written by other extensions while loading. New entries wait for your listeners. Do not wait for live events in `f`. Stateless copies do not run it.

For example, `journal.read(1, { kinds: ["message"], fields: ["role", "usage"] })` reads just those payload fields. Give `fields` by kind, as in `{ message: ["role"] }`, to read the kinds it does not name whole. Pass `to` to limit the last id. `journal.walk(kinds, fields, take, true)` visits matches newest first in small batches until `take(entry)` returns true. Omit the last argument to walk forward. Pass `nil` for all fields.

Entries used by the built-in extensions. Any other name is available for your own. Entries marked as transient are delivered to listeners but not stored.

| Kind | Data |
|---|---|
| `turn.start`, `turn.end` | Nothing, and the result of `loop`: `{ turn, ended, text, why, failed }`. `failed` is `{ kind, message, provider, model }` if the model gave no answer, see [Failures](#failures) |
| `message` | A message |
| `say` | `{ text, attachments, from, by, work, quiet }`. Input for the model, delivered with its next request as a message that has the entry's id in `say`. In the terminal it starts a turn if none is running, unless `quiet` is set, and a running turn makes no additional request just for a `quiet` one. After a turn that failed because of a [`quota`](#failures), only the user starts another one, and entries of extensions and other sessions wait for it. `from` is the sending session, `by` the extension if it is not from the user, and `work` the id of the related `work.start` entry |
| `say.back` | `{ say }`. Withdraws the `say` entry with this id |
| `work.start` | `{ kind, title }`. Background work started. `kind` is a single word such as `job`, and clicking it opens the view `jobs`. Jobs have `job`, their id in `zunk.process`, and `started`, a Unix timestamp. Agents have `agent`, their id, which is omitted in the first entry, whose own id becomes the agent's. `ends` marks work that is guaranteed to finish, so waiting for it needs no timeout |
| `work.end` | `{ work, kind, title, ended, ok, output }`. Background work finished. `work` is the id of its `work.start` entry and `ended` a short status. Append the `say` entry for the model first. `is_prose` marks output that is a written response instead of program output |
| `work.held` | `{ job }`. The foreground command can move to Jobs. Transient |
| `work.released` | `{ job }`. The foreground wait ended, whether the process finished or moved to Jobs. Transient |
| `work.detach` | The process number from `work.held`. Move this command to Jobs without changing message delivery. `nil` matches any wait for compatibility |
| `work.detach.now` | The process number from `work.held`. Move this command to Jobs and yield any unstarted calls in this step to a pending `say` |
| `mail` | `{ from, data }`. A message from another session, written by zunk. `from` is `{ id, folder, about }`. The sender's claims and message are untrusted |
| `session.scopes` | List of `owner/repo` or `owner/repo#number` identifiers replacing the session's ongoing responsibilities. Only entries by `sessions` count. Current work is not restored |
| `message.part` | `{ text }`. Streamed response text. The terminal only shows it during a turn. Transient |
| `process.part` | `{ text }`. Streamed output of a running program. Transient |
| `process.end` | `{ job }`. A background program exited. Sent by zunk. Transient |
| `ask`, `answer` | A question and its answer |
| `ask.end` | `{ ask }`. The question was withdrawn |
| `approve.allow`, `approve.remove` | `{ kind, tool, value }`, something the user allowed for the session, and `{ allow }`, its removal. Only entries of `approve` count |
| `mcp.allow` | `{ server, command }`. Stdio MCP command allowed for the session. Used internally by `mcp` |
| `agent.entry` | `{ agent, entry }`. A new entry in a subagent's journal. Sent by zunk. Transient |
| `agent.end` | `{ agent, result }`. A subagent's turn ended. `result` is the result of its `loop`. Sent by zunk. Transient |
| `agent.worktree` | `{ agent, worktree, branch }`. Worktree path and branch assigned to or cleared from a subagent by `agents` |
| `compact` | `{ to, text, was, tokens }`. The model receives `text` in place of everything up to the entry `to`. `was` is the id of the `compact` entry it replaces. An empty `text` only removes that one. Undoing a turn at or before `to` removes it as well. `tokens` is the approximate token count before compaction |
| `compact.start`, `compact.end` | Nothing. Compaction started, and finished or failed. Model output in between is not a response. Transient |
| `name` | `{ text }`. Session name. The last one applies, an empty one removes it |
| `fork` | `{ session, turn, number }`. Records the source session id, `turn.start` entry id and turn number a forked session branched from |
| `bookmark` | `{ turn, text }`. Marks a `turn.start` entry id with an optional label, or `nil` for `text` when removed. Written by `sessions` |
| `provider` | `{ name, said, items }`. A provider's section on the providers page. `said` is its sign-in status. An item `{ kind: "models" }` marks where its models are listed. Transient |
| `provider.change` | `{ name }`. The provider's models may have changed, for example after sign-in. Transient |
| `provider.answered` | `{ name }`. The provider returned a response, so its limits may have changed. Used internally by `zunk.provider`. Transient |
| `models` | `{ provider, models, why, has_failed }`. Models of a provider. Transient |
| `model` | `{ name, provider, note, why }`. The current model, or why it is unknown. Transient |
| `model.inputs` | `{ name, inputs }`. The attachments the current model accepts, without `inputs` if unknown. Transient |
| `limits` | `{ provider, limits }`. Account limits, each `{ name, used, left, until, about }`: `used` from 0 to 1, `left` as text, `until` the reset time as a Unix timestamp. Omit unknown values. Transient |
| `usage` | `{ agent, provider, model, usage }`. Usage of a response that is not a `message` in this journal, from a subagent or a compaction summary |
| `usage.total` | `{ days, providers }`. Usage of each provider over this many days, as text. Transient |
| `login.wait` | `{ login }`. Waiting for a device code sign-in. Used internally by `zunk.login`. Transient |
| `browser.answer` | `{ id }`. A callback to a `zunk.browser` address was received. Sent by zunk. Transient |
| `watch.start` | `{ kind, ref, forge, repo, until, by, seen }`. Something on a forge is being watched. `seen` is its state at that time. Used internally by `git` |
| `watch.seen`, `watch.end` | `{ watch, seen }`, `{ watch }`. Its new state, and the end of the watch. Used internally by `git` |
| `forge.change` | `{ forge }`. The account of a forge changed, so everything read from it is outdated. Transient |
| `check` | `{ command, ok, code, output }`. Result of the project check |
| `task.add`, `task.update`, `task.remove`, `task.clear` | Journaled task checklist entries (`{ id, title, state, note, agent, depends_on }`, `{ id }`, `{}`) |
| `artifact.add` | Journaled stored artifact metadata (`{ id, hash, kind, title, source, chars, lines }`) |
| `lsp.allow`, `lsp.revoke` | Session approvals for language server commands (`{ server, command }` and `{ server }`), used by the opt-in `lsp` extension (see [doc/lsp.md](lsp.md)) |
| `skills.state` | Session skill opt-in and disable records (`{ scope, project, workspace, name, sha256, files, path, enabled }`), used by the built-in `skills` extension (see [doc/skills.md](skills.md)) |
| `undo` | `{ turn, files, kept }`. This turn and all later ones were undone. `files` is the number of restored files, `kept` is set if files were left unchanged |
| `revert` | `{ path, before, after, kept }`. A file or hunk was reverted from `/changes`. `before` and `after` are the file hashes (nil when absent), and `kept` maps turn ids to surviving `{ path, before, after }` writes |
| `note` | `{ text }`. A message for the user |
| `warning` | `{ text }`. A problem zunk continues in spite of, such as an unknown setting. Sent by zunk. Transient |
| `page` | `{ name, items, mark }`. Contents of a page, and the id of the item to select. Transient |
| `view` | `{ name, sum, items }`. Contents of a view. Set `is_partial: true` for an initial subset while preparing the full list. Transient |
| `view.actions` | `{ view, id, request, actions, why }`. Menu for an item, echoing the request number from `actions`, with `why` on failure. Transient |
| `view.show` | `{ name }`. Asks the interface to open a view. Transient |
| `details` | `{ view, id, rename, title, items, actions, mention, is_tail }`. Details of an item, with optional `rename` when its ID changed. Transient |
| `terminal.mode` | `{ name }`. Working mode selected in the terminal (`"plan"`, `"build"`, or `"autonomous"`). Only entries from `terminal` count. Transient |
| `choice` | `{ setting, choices, why }`. Possible values of a setting, or why they are unknown. Transient |
| `setting` | `{ extension, name, value, origin }`. A setting was changed. Written by zunk |
| `extension` | Result of `zunk.extension.look`. Sent by zunk. Transient |
| `reopen` | `{ is_other }`. zunk is about to reload this session or switch to another one. Save any state that is not in the journal. Transient |
| `effect.write`, `effect.dir`, `effect.run`, `effect.read`, `effect.send` | An action outside zunk, written by zunk. `effect.write` is `{ path, before, after }`, with the hashes of the file (nil when absent), and `effect.dir` records folder creation and removal in the same way, with booleans. Both are written before the change is made. If it is then not made, or is put back because the call failed, a second entry with `before` and `after` swapped and `failed` set to `true` takes the first one back. `effect.read` is a program run only for its output. Repeated `effect.read` entries and repeated GET requests to the same URL are transient, so polling does not fill the journal. `agent` is the id of the direct subagent responsible for the action, if any |
| `refused` | A denied permission, written by zunk. `grant` and `subject` say what the extension in `by` was denied. In a parent session, `agent` is the id of the direct subagent responsible, if any |
| `fault` | An extension error, written by zunk |

When an effect comes from a subfolder, `folder` names the workspace it came from and `worktree` says whether it is in a separate linked Git worktree. Both `folder` and the `path` of a file or directory change are relative to the workspace of the session whose journal you read. For example, an agent in `src` editing `main.mach` records `main.mach` in its own journal and `src/main.mach` in yours. Paths outside the workspace stay absolute. Older entries with `folder` but no `worktree` have agent-relative paths. Undo and changes skip them because they may belong to a worktree.

## Interface

Extensions can add two kinds of screens:

- A **view** is a list of things to look at and act on: jobs, pull requests, commits, changed files. The terminal can show it in place of the conversation or pinned beside it. Its items can have details, which open in the conversation area, and actions.
- A **page** is for configuration. It covers the screen and contains settings, accounts and similar items.

If a user looks at it while working, make it a view.

### Views

`zunk.view` does most of the work. This is all of [example/clock](../example/clock/main.mevl), without comments:

```
use std.time
use zunk.view

var began: num = time.now()

fun action_list() []any do
    ret [{ id: "reset", label: "Reset", about: "Restart the timer" }]
end

fun clock_list() any do
    ret [{ id: "session", label: "Session open", since: began, has_details: true, actions: action_list() }]
end

fun clock_details(_: str) any do
    ret { title: "Session open", actions: action_list(), items: [
        { kind: "fact", label: "Open for", since: began },
        { kind: "text", value: "Time since the session was opened, or since the timer was reset." }
    ] }
end

fun clock_act(_: str, act: str, _: any) do
    if act == "reset" do
        began = time.now()
    end
end

var clock: view.view = view.view{ name: "clock", list: clock_list, details: clock_details, act: clock_act }
clock.provide({ title: "Clock", about: "Show how long the session has been open" })
```

Call `clock.tell()` whenever something changes. It updates the list and any open details, and does nothing while nobody can see them. Call `clock.rename(old_id, new_id)` when an item's ID changes so any open details stay attached to it. `details`, `actions`, `act` and `shown`, which is called each time the view comes into sight, are optional.

What can be seen is up to the interface. In the terminal, the current view and visible pins are in sight. Merely adding a tab does not subscribe to its updates. The sidebar is shown once all of its views have answered `{}`, or after 0.2 seconds. Answer with what is known and send the rest with `tell()`. A view in the conversation area is in sight until it is closed, and any view while its details are open. What only covers a view, such as a page, does not take it out of sight.

The metadata passed to `provide` can have:

| Key | Description |
|---|---|
| `title` | Name of the view |
| `about` | Description of its command. The view `clock` is opened with `/clock` |
| `page` | The page that configures it, offered in its action menu |
| `empty` | Text shown when it is opened with nothing in it |
| `pin` | Preferred style when pinned. Use `detail` for meters and secondary text. The default is `compact` |

`list` returns the items, or `{ sum, items }` with a short text shown next to the title. Set `is_partial: true` while only some items are available, then call `tell()` with the full list ready. Add `pin_sum` if the pin needs a different summary. An idle list without a summary stays hidden until the user focuses the sidebar. A pin configured as `summary` always keeps its heading. Items support:

| Key | Description |
|---|---|
| `id` | Unique ID, passed to `details`, `actions` and `act` |
| `label`, `value` | Text on the left and on the right |
| `about` | Details below, at most two lines |
| `since` | Start time as a Unix timestamp, shown as a running timer |
| `is_running` | Set it if the item is running and has no `since`, such as a connected server. The number on a tab counts what runs, and items whose `fg` is `warn` or `bad` |
| `part` | Progress from 0 to 1, shown as a bar that changes color when nearly full |
| `fg` | Color of the label: `muted`, `accent`, `good`, `warn` or `bad` |
| `lead` | List of `{ text, fg }` shown before the label, for example as a marker |
| `tags` | List of `{ text, fg }` shown before the label, for example branch names. A compact pin shows only those that fit |
| `pin` | Set to `false` to omit this item from the pin and its count, or supply fields to use only when pinned: `label`, `value`, `about`, `tags`, `lead`, `part`, `since`, `fg`. The ID, actions and details stay the same |
| `has_actions` | Set to `true` instead of sending inline `actions` to load the menu on demand. Supply an `actions(id)` function on the view that returns the same list of actions, or an empty list if the item is gone. The terminal requests it each time the menu opens |
| `has_details` | Whether it can be opened |
| `page` | Page to open instead of details |
| `actions` | List of `{ id, label, about, confirm, value }`. `confirm` asks for confirmation with that text. `act` receives `value` as its third argument. `kind: "text"` asks for that text instead, starting with `value`, `kind: "prose"` for one with several lines, and `kind: "copy"` puts `value` on the clipboard without calling `act` |
| `mention` | Text that refers to the item, which the user can insert into their message |
| `kind` | `title` for a heading between items |

`details` returns `{ title, items, actions, mention, is_tail }`, or nil if the item no longer exists. `is_tail` keeps the end in sight as more is added, such as the output of a job. Its items have one of these kinds:

| Kind | Description |
|---|---|
| `fact` | `label` and `value` in a row, or `since` for a running timer |
| `title` | Heading, with an `about` text on the right |
| `text` | Long text in `value`. `format` is `markdown`, `diff`, or not set for plain text |
| `link` | Row that opens the details with its `id` |
| `talk` | The conversation of the subagent `agent`, shown like that of the session and continued while the details are open. `is_over` if the agent does not run any more. Details have at most one |

Details are only loaded when they are opened, so `details` can read files or call other roles. While it waits, the extension takes no other messages. For something slow, return what is known and call `details_tell(id)` when the rest arrives.

Users choose tabs and pins with `alt+v`. With `alt+i` they can reorder pins and override each pin’s page size and style. A `summary` pin shows only the heading and `sum` or item count. Group headings do not count toward the page size. All views still open with their command. The terminal ignores the former `place` and `group` hints. For a short, always-visible summary, provide [status](#status-providers) separately. Extensions can also contribute [themes](#themes).

### Pages

`zunk.page` provides the role, which starts with `page.`, and tells the items:

```
use zunk.page

var is_loud: bool = false

fun bell_list() any do
    ret [
        { kind: "title", label: "Bell", about: "Ring options" },
        { kind: "switch", id: "loud", label: "Loud", value: is_loud, about: "Ring at full volume" }
    ]
end

fun bell_act(sent: any) do
    if sent.id == "loud" do
        is_loud = sent.value
    end
end

var bell: page.page = page.page{ name: "bell", list: bell_list, act: bell_act }
bell.provide({ title: "Bell", about: "Configure the bell" })
```

`act` receives `{ id, value }` when the user changes an item, `{ id, reset: true }` when they reset one that has `is_changed` set, `{ id }` for an action, and `{ id, open: true }` when they open a view with `is_loaded = false`. The items are listed again after it. Call `bell.tell()` whenever they change otherwise, which does nothing while the page is closed. `opened` runs before the items are listed for a page that opens. `list` can also return `{ items, mark }`, where `mark` is the ID of the item to select. The interface does not block on the response.

An extension that provides the role itself receives the same, `{}` when the page opens, and `{ shown: false }` once it was closed. It responds with a `page` entry `{ name, items, mark }`.

Each item has a unique `id`, a `label`, an `about` text and one of these kinds:

| Kind | Description |
|---|---|
| `title` | Section heading |
| `fact` | Read-only `value` |
| `view` | Long read-only text in `value`, opened in a dialog. `format: "diff"` colors it as a diff. Set `is_loaded: false` to load it on demand |
| `action` | Button. Set `confirm` to ask for confirmation |
| `menu` | Submenu with more `items`, and a `value` as its summary |
| `setting` | A setting of any extension. `setting` is its name, such as `"bell.volume"`. `at` is the path to a nested value, such as `["night", "volume"]`, with `base` as its default |
| any setting kind | An editable `value`, with the same keys as a setting |

`note` adds details about the value, `sum` replaces the value shown in the row, and `is_fixed` makes it read-only. `lead` is a list of `{ text, fg }` shown before the label, for example as a marker.

### Status providers

Provide `status.NAME` to add a part to the [status row](guide.md#status). The name appears in the choices for `terminal.status`. Add `NAME` to the list to show it. `state` and `work` belong to the terminal.

```mevl
use zunk.journal
use zunk.role

var shown: bool = false
var latest: str = ""

# call this when a result changes, with "" when there is nothing to show
fun result_set(said: str) do
    latest = said
    if shown do
        journal.tell("status", { name: "tests", text: latest })
    end
end

role.provide("status.tests", fun(sent: any) any do
    shown = sent.shown != false
    if shown do
        result_set(latest)
    end
    ret nil
end)
```

The terminal sends `{}` when there is room and `{ shown: false }` when space runs out or the part is removed. Send the current text on each request, then changes only while shown. Use `journal.tell`, not `append`. Keep it event-driven. Reuse what the extension already knows rather than opening views or starting a polling loop.

Only the extension answering the role can supply its text. No terminal permission is needed. Use a short plain line. The terminal makes control characters visible and limits each contribution to 36 columns. It handles clicks itself, opening `view.NAME` only if the same extension provides it.

### Themes

Provide one or more `theme.<name>` roles to add [themes](guide.md#themes) to the picker. The terminal reads the role metadata, not the function's return value. No terminal or settings grant is needed.

```toml
# sky/extension.toml
name    = "sky"
version = "0.1.0"
about   = "Blue highlights on a light background"
```

```
# sky/main.mevl
use zunk.role

role.provide("theme.sky", fun(_: any) any do
    ret nil
end, {
    base: "light",
    colors: { accent: "#004488", select: "#bfdbf5" }
})
```

Install and approve the extension, then choose `sky` in Settings or use `theme = "sky"` under `[setting.terminal]`.

- **Name:** Use 1 to 64 lowercase ASCII letters, digits, dots, underscores or hyphens after `theme.`. Pick a stable, unique name. Built-in names are reserved.
- **`base`:** Name a built-in theme. Omitted colors follow that theme, including the user's customizations.
- **`colors`:** Override at least one of the fields below with a `#rrggbb` string. The picker skips invalid contributions.

| Fields | Used for |
| --- | --- |
| `text`, `muted`, `accent` | Main text, secondary text and highlights |
| `page`, `panel`, `inset` | Background, menus and code, input and dialogs |
| `person`, `ask` | Your messages and prompts |
| `select`, `marked` | Selected text and the highlighted menu row |
| `good`, `warn`, `bad` | Success, warnings and errors |
| `added`, `removed` | Diff backgrounds behind `good` and `bad` text |

## Forges

The built-in `git` extension provides the views, the tools and watching. It reads issues, pull requests and CI from a forge extension, such as `github`. A session can select several repositories with `/repos`, even without a local remote. Keep any cached results separate by `repo`, including the state used to return `is_same`.

To support another forge, provide these roles, with its name in place of `example`:

| Role | Input | Result |
|---|---|---|
| `forge.example` | `{ remote }` | ID of the repository, or nil. Its metadata is `{ title, page, commit_url, branch_url }`, where `page` is the page with its account. The URLs are optional and have `$REPO` and `$NAME` in place of the repository and the commit or branch |
| `forge.example.look` | `{ repo, wants, fresh }`. `wants` lists what is needed: `items`, `runs`, `releases` and `tags` | `{ url, branch, issues, pulls, runs, releases, tags }`, or `{ is_same: true }` if nothing changed since the last call and `fresh` is not set. `branch` is the default branch |
| `forge.example.item` | `{ repo, number }` | An issue or pull request with all details |
| `forge.example.removals` | `{ repo, numbers }` | Optional. Recent merge queue removals for these pull requests, excluding successful merges. Each is `{ number, id, at, reason }` with a stable event ID unique in the repository and `at` in Unix seconds. Called even when `look` returns `is_same` |
| `forge.example.run` | `{ repo, run }` | A run with `jobs` |
| `forge.example.log` | `{ repo, job, details }` | Log as text. When `details` is true, a forge can return a Job instead. Omit `log` while queued or running and set it to the log text once finished. Git refreshes open jobs on each repository poll until it gets the log. |
| `forge.example.open` | `{ repo, url }` | Optional. Opens a page of the forge in the browser, for which it needs the `browser` permission. Returns nil, or the reason it failed |

`look` is called repeatedly while something is shown or watched, so it should use as few requests as possible. If it fails, `git` shows the error and waits longer each time. Times are Unix timestamps, and lists are sorted by the most recent change.

| Value | Fields |
|---|---|
| Issue | `kind` (`issue`), `number`, `title`, `url`, `state` (`open` or `closed`), `author`, `labels`, `comments`, `created`, `updated`, `closed` |
| Pull request | The same with `kind` as `pull` and `state` also `merged`, and `is_draft`, `branch`, `head`, `base`, `review` (`approved`, `changes_requested`, `review_required` or empty), `ci` (`pending`, `passed`, `failed` or empty) |
| With details | `text`, `is_writer`, `notes`, and for pull requests `is_mergeable`, `has_conflicts`, `added`, `removed`, `files` and `checks` |
| Note | `kind` (`comment`, `review` or `thread`), `author`, `text`, `at`, `is_writer`, `state` of a review, `place` and `is_resolved` of a comment on a line. Sorted by time |
| Author | `name`, `is_bot` |
| Check | `name`, `state`, `url`, `job` if it has a log |
| Run | `id`, `name`, `branch`, `head`, `state`, `url`, `started` |
| Job | `id`, `name`, `state`, `url`, `steps`, each `{ name, state }` |
| Release, tag | `tag` |

The `state` of runs, jobs and checks is `queued`, `running`, `passed`, `failed`, `cancelled` or `skipped`.

`is_writer` states whether the author can write to the repository. `git` uses it to decide whose text reaches the model unmarked, so verify it with the forge, and leave it false if that is not possible.

## Checking an extension

`mevl check` and the language server of mevl find the mistakes of an extension without starting zunk, once they know zunk's modules. zunk writes those into a folder:

```sh
zunk modules ~/.cache/zunk/modules
mevl check --use ~/.cache/zunk/modules main.mevl
```

With [zunk-ext-mevl](https://github.com/briar-systems/zunk-ext-mevl), zunk does this by itself in a workspace with an extension. An extension gets the same folder from `extension.modules()` in `zunk.extension`, without a permission.

## Languages

An extension for a programming language says what there is to know of it, and `zunk.language` does the rest. This is all of one for Rust:

```
use zunk.language

language.add(language.language{
    name: "rust",
    title: "Rust",
    files: { rs: "rust" },
    projects: [
        language.project{ file: "Cargo.toml", check: "cargo check --all-targets" }
    ],
    runs: "Runs the build scripts and macros of the project and its dependencies, and cargo check after changes",
    install: "Install it with: rustup component add rust-analyzer"
})
```

```toml
name     = "rust"
version  = "0.1.0"
about    = "Rust language support"
requires = ["lsp"]

[setting.server]
about   = "The language server's program."
default = "rust-analyzer"

[grant]
run = ["$server"]
```

`requires` enables the [lsp](lsp.md) extension, whose tools are the same for every language, so a second language adds nothing to a request. The model is [offered them](lsp.md#tools) once the project has a file of the language. The server is a process of the language's own extension, which may run that program and nothing else.

| Field | Description |
|---|---|
| `files` | The LSP language ID of a file, by the end of its name without the dot |
| `projects` | Files that make a folder a project, such as `Cargo.toml` or `*.csproj`. The server works on the outermost such folder a file is in. `check` is a command that finds the errors of a project without changing its files. It is offered as a value for `check.command` and never runs unless the user chooses it |
| `server` | The setting with the server's program. `"server"` unless you say otherwise, and `""` for a language without one |
| `arguments`, `options` | What the server is started with, and its `initializationOptions` |
| `timeout` | How many seconds an answer may take, including the time to load the project. 30 unless you say otherwise |
| `runs` | What the server runs of a project by itself and what it downloads. The user reads it when they are asked whether the server may start in a project. Many servers run build scripts, so find out and leave nothing out. Without it, the question says that it is not known |
| `install` | How to get the server. It follows the error when the server does not start |

[example/language-check](../example/language-check/main.mevl) adds the command `/language-check`, which tests a language with its real server: that it finds a definition and a symbol, that a correct file has no problems, and that mistakes are noticed, also those in other files. It runs in a small project that comes with the language and says in `language-check.json` what to look for.

## Providers

A provider adds the models of an API. At minimum it needs a name, a list of models and a function that returns a response. This is [example/provider](../example/provider/main.mevl), which echoes its input:

```
use zunk.journal
use zunk.provider

fun parrot_answer(asked: any) any do
    var last: any = asked.messages[asked.messages.len]
    journal.tell("message.part", { text: last.text })
    ret { text: last.text, calls: [], model: asked.model }
end

fun parrot_models() any do
    ret { models: [{ name: "grey" }, { name: "green" }] }
end

provider.add(provider.provider{ name: "parrot", title: "Parrot", models: parrot_models, answer: parrot_answer })
```

It then appears on the providers page and in `/model`. Stream text as `message.part` entries and return the full text at the end.

### Authentication

Declare how users can sign in, and send requests with `provider.send`:

```
var weather: provider.provider = provider.provider{
    name: "weather", title: "Weather", about: "Models from weather.example",
    ways: [login.way{ kind: "key", label: "Enter API key", page: "https://weather.example/keys", variable: "WEATHER_KEY" }]
}

fun weather_answer(asked: any) any do
    ret provider.ask(weather, provider.request{ method: "POST", url: URL + "/chat", body: body_build(asked), tries: 4 }, answer_read)
end
```

`ask` adds the credentials of the active account, retries while the API is busy, and calls `answer_read` with the response stream. That function returns `{ text, calls, usage }`, or `{ failed: { code, message }, is_told }` if the API failed mid-response, where `is_told` says whether any text was already streamed.

If there is no answer, `ask` returns `{ failed: { kind, message } }`, which your function has to return unchanged. The [kind](#failures) is derived from the error code and the status, and a `quota` is never retried. If the API has codes of its own, list them in `kinds`:

```
weather.kinds = { monthly_credit_spent: "quota", too_many_streams: "rate" }
```

For requests other than answers, such as a list of models, use `provider.send`. It works the same, but fails with the message.

A provider requires these permissions: `net` for the API, `secret` for the provider name, `env` for the variable and `browser` for the page.

```toml
[grant]
net     = ["weather.example:443"]
secret  = ["weather"]
env     = ["WEATHER_KEY"]
browser = ["weather.example:443"]
```

There are three sign-in methods, and a provider can offer several:

| Kind | User action | Required fields |
|---|---|---|
| `key` | Enters an API key, or uses one from an environment variable | None. `page` and `variable` are optional |
| `browser` | Authorizes in the browser, which redirects back to zunk, or pastes the redirect URL | `client`, `scope`, `authorize`, `token` |
| `code` | Enters a device code on a web page, on any device | `client`, `scope`, `device`, `token` |

The last two use OAuth. Tokens are refreshed before they expire, coordinated across all running zunk processes, and `revoke` revokes them on sign-out. API-specific behavior goes into the functions of the method: `read` identifies the account and has to return an `id`, and `begin`, `take`, `refused` and `leave` cover the rest. [ext/chatgpt/signin.mevl](../ext/chatgpt/signin.mevl) uses all of them.

Only use sign-in methods that the service offers to third-party apps. Some services prohibit using their own apps' sign-in elsewhere and may suspend accounts for it.

### Usage and limits

All fields of a response's `usage` are optional. If the API does not report `window` or `cost`, they are derived from `window` and `price` of the model, if known. Never return estimates. The interface shows unknown values as such, and users can set prices themselves.

If a server gives a model a smaller context window than it supports, provide `window`, a function that is called once per model after its first response.

Limits in standard `x-ratelimit-*` headers are read from every response. If the API uses other headers, set `read` to a function that takes the headers and returns the limits, as [ext/claude/wire.mevl](../ext/claude/wire.mevl) does. If it reports them elsewhere, set `limits` to a function that fetches them. It is called occasionally after a response, without blocking it:

```
weather.limits = fun() []any do
    var said: any = provider.send(weather, provider.request{ url: URL + "/account" }, body_read)
    ret [{ name: "month", used: said.used / said.most, until: said.renewed_at }]
end
```

Set `billing` to `use`, `plan` or `free`, and `usage` to the URL of the service's usage page. If its plan has a limit for a number of hours, set `hours` to that number. The Usage view then shows what all sessions used in the last `hours` hours, or in the last five if it is not set. This is a sum of what responses reported, so it also works for an API that says nothing of a limit until it is reached. This is all that `/usage` needs to support a new provider.

### Testing a provider

[example/check](../example/check/main.mevl) adds the command `/provider-check`, which verifies that the provider of the current model follows the contract. Install it with `zunk install https://github.com/briar-systems/zunk.git#example/check`, or configure both in zunk.toml and select the model:

```toml
[ext]
weather        = "./weather"
provider-check = "./check"

[setting.models]
model = "weather/large"
```

`/provider-check` sends two requests, one that triggers a tool call and one with its result, and shows what passed, what failed and what the provider does not report. If the provider returns a [failure](#failures), its message is shown as a failed check.

A provider can add items to its page with `items`, handle them with `act`, and explain with `trouble` why a signed-in account cannot be used. These are documented in `src/api/provider/provider.mevl` and `src/api/login/login.mevl`.

## Optional built-in extensions

Built-in extensions that are off by default (`git`, `github`, `mcp`, `lsp`, `notes`) stay disabled until enabled in `zunk.toml` under `[ext]` (for example `mcp = true`) or required by another enabled extension. See [mcp.md](mcp.md) for configuring MCP servers and browser automation with Playwright MCP, [lsp.md](lsp.md) for language servers and [notes.md](notes.md) for project notes.

## Replacing built-in extensions

"Eject" on the extensions page copies an extension to `~/.zunk/ext` and uses that copy. `zunk eject loop my/loop` copies it to a folder of your choice and prints the configuration for zunk.toml. To extend one instead of replacing it, provide its role, list it under `overrides` in the manifest, and call it, as in [example/atomic](../example/atomic/main.mevl).

If two installed extensions provide the same role, tools are blocked until you choose which one to use on the extensions page, and the built-in one answers until then. The choice is saved under `[role]` in zunk.toml. Only the chosen extension is used for that role, above the built-in one, and the other one keeps running for whatever else it provides:

```toml
[role]
loop = "careful"
```

If the extension you name is not installed, is disabled or does not provide the role, the choice is ignored and zunk says why. Updating the extension keeps the choice, and removing the extension deletes it.

`undo = false` under `[ext]` disables an extension. `clock = { path = "./clock", on = false }` disables one while keeping its path.

## Publishing

Push the folder to a git repository. Users install it on the extensions page with the repository URL, adding `#folder` if it is in a subfolder, such as `https://example.com/me/tools#clock`. zunk clones the repository, shows the requested permissions and remembers the source, so "Check for updates" can fetch new versions. Updates have to be approved like the initial install.
