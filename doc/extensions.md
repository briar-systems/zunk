# Writing an extension

An extension is a folder with a manifest, `extension.toml`, and a program, `main.mevl`. The language is [mevl](https://github.com/briar-systems/mevl/blob/main/doc/language.md).

## A first one

A tool that tells the model the time:

```toml
# clock/extension.toml
name    = "clock"
version = "0.1.0"
about   = "a tool that tells the time"
```

```
# clock/main.mevl
use slab.role
use std.time

fun time_read(input: any) any do
    ret "{time.now()} seconds since 1970"
end

role.provide("tool.time", time_read, {
    about: "Tell the time.",
    input: { type: "object", properties: {} }
})
```

```toml
# slab.toml
[ext]
clock = "./clock"
```

`slab approve` shows what it asks for and lets it run. While you work on an extension each change has to be approved again, since an approval is for the exact files.

## The manifest

```toml
name    = "weather"
version = "0.1.0"
about   = "a tool that looks up the weather"

[setting]
url = "https://example.com/api"
key = "WEATHER_KEY"

[grant]
net = ["$url"]
env = ["$key"]
```

Every setting has a default here. `[setting.weather]` in slab.toml overrides it, and so does `slab -s weather.url=...`.

Grants are everything the extension may do outside slab:

| Grant | Scopes |
|---|---|
| `read`, `write` | paths, from the project folder. a folder includes what is in it |
| `run` | names of programs, or `shell` for any command |
| `net` | `host:port` |
| `env` | names of environment variables |
| `terminal` | `the screen` |

`*` is anything, `$name` is the value of a setting, and a scope that starts with `!` is taken out again: `write = [".", "!.git"]`.

## Modules

| Module | For |
|---|---|
| `slab.role` | providing and calling roles |
| `slab.journal` | reading, appending and listening to entries |
| `slab.session` | settings, the project folder, sleeping, leaving |
| `slab.file` | files, with every change journaled |
| `slab.process` | programs and shell commands |
| `slab.http` | requests, streams and server sent events |
| `slab.terminal` | the screen, the keyboard, and any color or background |
| `slab.json` | json text |

Each is documented in its `.mevl` file under `src/api`. mevl's own `std.text`, `std.list`, `std.math`, `std.time`, `std.parse` and `std.bits` are there too. `std.file` is refused, since it would go around the grants and the journal. What `std.console.print` prints becomes a `print` entry, because the terminal belongs to one extension.

## What each role takes and returns

| Role | Takes | Returns |
|---|---|---|
| `loop` | `{ text }` | `{ turn, ended, text, why }`, ended being `done`, `stopped` or `failed` |
| `context` | nothing | `{ system, messages, tools }` |
| `model` | what `context` returns | `{ text, calls, usage, model }`, each call `{ id, name, input }` |
| `tool.*` | the model's input | text for the model |
| `gate.*` | `{ role, by, value }` | nil to allow it, or the reason not to |
| `check.*` | `{ turn }` | nil when it passes, or what to fix |
| `ask` | `{ id, tool, value, choices }` | nothing. the answer is an `answer` entry `{ ask, choice }` |
| `command.*` | `{ text }` | nothing |

A tool that fails, fails with the text the model should see. A message is `{ role, text, calls, call, name }`, role being `user`, `assistant` or `tool`.

Roles you make up yourself work the same way. Nothing in slab knows the list above except the extensions that call them.

## Entries

These are the kinds the carried extensions append or tell. Append your own with any other name.

| Kind | Payload |
|---|---|
| `turn.start`, `turn.end` | nothing, and what `loop` returns |
| `message` | a message |
| `message.part` | `{ text }`, told and not stored |
| `process.part` | `{ text }`, the newest output of a running program, told and not stored |
| `ask`, `answer` | a question and its answer |
| `check` | `{ command, ok, code, output }` |
| `undo` | `{ turn, files }` |
| `note` | `{ text }`, for the person |
| `effect.write`, `effect.run`, `effect.send` | what was done outside, written by slab |
| `refused`, `fault` | a grant that was missing, and an extension that failed, written by slab |

## Replacing a carried one

`slab eject loop my/loop` copies the loop out and prints what to put in slab.toml. To add to one and not replace it, provide its role and call it, as [example/atomic](../example/atomic/main.mevl) does.

`undo = false` under `[ext]` leaves one out.
