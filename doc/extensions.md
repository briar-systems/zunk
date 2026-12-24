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

[setting.url]
about   = "where the forecast is from"
default = "https://example.com/api"

[setting.key]
about   = "the name of the environment variable that holds the key"
default = "WEATHER_KEY"

[setting.unit]
about   = "how a temperature is written"
default = "celsius"
choices = ["celsius", "fahrenheit"]

[grant]
net = ["$url"]
env = ["$key"]
```

Every setting has a default, which also says what kind of value it takes, and an `about`, which the settings page shows. `[setting.weather]` in slab.toml overrides the default, and so does `slab -s weather.unit=fahrenheit`.

A person can change a setting while slab runs. Call `session.setting` when you need the value, and not once at the start, and the change counts at once. When you have to act on it, listen for the `setting` entry.

Which values make sense is sometimes only known while slab runs, as with the models an api has. Provide the role `choice.weather.city` for the setting `city`, and answer by telling a `choice` entry with the values. A person can pick one of them or write another. For a list the values are what can be in it, and for a table what its names can be.

### What a setting can be

The more a setting says about its values, the better the editor a person gets for it, and the less has to be checked by hand, since slab refuses every value that does not fit.

| Says | For | Means |
|---|---|---|
| `kind` | any | what the values are, when the default does not tell |
| `choices` | any | the only values there are |
| `min`, `max`, `step`, `unit` | `number` | how far it goes, how it is stepped through, and what it counts |
| `empty` | any with a text or a list | what it means when there is nothing in it, in a few words. it is shown instead of "none" |
| `item` | `list`, `table` | what each item of a list is, or each value of a table whose names are not known ahead |
| `fields` | `table` | what the value of each known name is |
| `key` | `table` | what the other names are, as `"a model"` |

| Kind | A value is | A person gets |
|---|---|---|
| `switch` | true or false | on and off |
| `choice` | one of `choices` | the choices beside each other, or a list to search |
| `number` | a number | arrows to step through it, and a field |
| `text` | a line of text | a field, with the values of its `choice` role to pick from |
| `prose` | a text of any length | a box for many lines |
| `path` | a file or folder | a field |
| `color` | `#rrggbb`, or a name as `red` | a color picker |
| `key` | a key, as `ctrl+o` | the key they press |
| `list` | a list | its items, to add, change, move and remove, or all the values it can have, on or off |
| `table` | a table | its names, each with an editor of its own |
| `any` | whatever json can say | a box for json |

`item` and every one of the `fields` say the same things again, as deep as you like:

```toml
[setting.cities]
about   = "what to call each city, and in what color"
default = {}
key     = "a city"

[setting.cities.item.fields]
name  = { kind = "text", about = "what to call it" }
color = { kind = "color", default = "#ff00ff", about = "its color on the map" }
```

`session.setting("cities")` has the default of a field wherever the person left it out. A default of the whole table is replaced as soon as they change any of it, so put what each name starts with into its field.

Grants are everything the extension may do outside slab:

| Grant | Scopes |
|---|---|
| `read`, `write` | paths, from the project folder. a folder includes what is in it |
| `run` | names of programs, or `shell` for any command |
| `net` | `host:port` |
| `env` | names of environment variables |
| `terminal` | `the screen` |
| `setting` | names of extensions whose settings it may see and change, and with them their grants |
| `extension` | names of extensions it may see, switch, approve and remove, `*` being needed to add one |
| `session` | folders of projects whose sessions it may see, write to and hear |
| `secret` | names of secrets it may keep, read and change |
| `browser` | `host:port` of pages it may open in the person's browser. any lets it take what a page sends back |
| `agent` | names of extensions whose settings can be different for the agents it starts, `*` for any |

`*` is anything, `$name` is the value of a setting, or each item when that is a list, `$name.field` is this field of each value of a table, a name can end in `*` for any end, `~` is the home folder, and a scope that starts with `!` is taken out again: `write = [".", "!.git"]`.

## Modules

| Module | For |
|---|---|
| `slab.role` | providing and calling roles |
| `slab.journal` | reading, appending and listening to entries |
| `slab.session` | its own settings, the project folder, sleeping, leaving, opening another one, and keeping something over a reopen |
| `slab.peer` | the other sessions that are open on this machine, to list them and send them something |
| `slab.agent` | agents: sessions that work for this one, to start, write to, read and stop them |
| `slab.setting` | the settings of every extension, to show and change |
| `slab.extension` | the extensions there are, to show, add and change |
| `slab.file` | files, with every change journaled, finding them by name and searching in them |
| `slab.process` | programs and shell commands, waited for or in the background |
| `slab.http` | requests and what is in the headers of an answer, streams, server sent events and forms |
| `slab.browser` | opening a page in the person's browser, and taking the answer it sends back |
| `slab.secret` | what a person trusts slab with, as the tokens of a sign-in, in files only they can read |
| `slab.store` | what an extension remembers for the person, over their sessions and projects. each has its own, without a grant |
| `slab.crypto` | random values, digests and signed tokens |
| `slab.provider` | bringing the models of an api, with its page, its keys and its sign-ins |
| `slab.login` | letting a person sign in with a browser, a code or a key |
| `slab.account` | the accounts that signed in, with tokens that are renewed |
| `slab.terminal` | the screen, the keyboard, the mouse, the clipboard, and any color or background |
| `slab.json` | json text |

Each is documented in its `.mevl` file under `src/api`. mevl's own `std.text`, `std.list`, `std.math`, `std.time`, `std.parse` and `std.bits` are there too. `std.file` is refused, since it would go around the grants and the journal. What `std.console.print` prints becomes a `print` entry, because the terminal belongs to one extension.

## What each role takes and returns

| Role | Takes | Returns |
|---|---|---|
| `loop` | `{ text, hold }`, the text empty when all there is to say is in `say` entries. with `hold` the turn waits for what runs in the background | `{ turn, ended, text, why }`, ended being `done`, `stopped` or `failed` |
| `context` | nothing | `{ system, messages, tools, size, limit, tokens, window, is_cut }`. each message has the `id` of its entry. `size` is about how many characters all of it has and `limit` how many the person allows, `tokens` about what that is for the model and `window` how many it can take, and `is_cut` says that earlier turns did not fit. what is not known is left out |
| `step.*` | `{ turn, size, limit, tokens, window, is_cut }`, before the model is asked in a turn | whether what `context` returns is another now, as after a `compact` entry |
| `compact` | `{ words, is_all }`: sum up the conversation, `words` being what a person wants of it, and `is_all` whether to do so though it is short | whether there was something to sum up. what the model is told from then on is a `compact` entry |
| `model` | what `context` returns, and `model` for another one than the person chose | `{ text, calls, usage, model, provider, kept }`, each call `{ id, name, input }`. `usage` is `{ input, output, cached, thought, window, cost }`: the tokens it was told and answered, how many of the first were still known and how many of the second were spent on thinking, how many the model can take, and the dollars it cost. leave out what is not known |
| `model.about` | nothing | `{ name, note, provider }` of the model that would be asked now, `note` being a few words to show beside it |
| `model.look` | nothing | nothing. the models of each provider are a `models` entry |
| `model.choose` | `{ provider, name }`, the model to ask from now on | nothing |
| `provider.*` | `{ model, system, messages, tools }` | what `model` does. `kept` is anything it wants back later: it is in the `kept` of the same message when the same model is asked again. its about can have `title`, `about`, `note`, a few words to show beside its models, `more`, the setting others like it are added with, `billing`, who pays (`use`, `plan` or `free`), and `usage`, a page of the service with what was used. an answer that is not as it has to be is refused, with what is wrong with it |
| `provider.*.models` | `{ fresh }`, whether to look again | `{ models, why }`, each model `{ name, window, price }`, or why it has none. `price` is `{ input, output, cached }` in dollars for a million tokens. it fails when it cannot tell |
| `provider.*.page` | what `page.*` does | nothing. what it has on the page of the providers is a `provider` entry |
| `usage.look` | nothing | nothing. what each provider took is a `usage.total` entry |
| `context.model` | nothing | nothing. which model is asked is a `model` entry |
| `model.list` | nothing | the names of all there are |
| `tool.*` | the model's input | text for the model |
| `gate.*` | `{ role, by, agent, value }`, `agent` being the name of the agent the call is for, if any. the gates of an agent are those of the session it works for | nil to allow it, or the reason not to |
| `check.*` | `{ turn }` | nil when it passes, or what to fix |
| `ask` | `{ id, tool, agent, value, choices }` | nothing. the answer is an `answer` entry `{ ask, choice }`, and an `ask.end` entry takes the question back |
| `command.*` | `{ text }` | nothing. `about` in its about is what it does, and `is_leaving` says that it leaves the session, so the person is asked when something still runs |
| `page.*` | `{}`, or `{ id, value }` for what a person did | nothing. the page is a `page` entry |
| `side.*` | `{}`, once | nothing. what is in this part of the side view is a `side` entry, told again whenever it changes |
| `choice.*` | nothing | nothing. the values are a `choice` entry |

A tool that fails, fails with the text the model should see. A message is `{ role, text, calls, call, name, kept }`, role being `user`, `assistant` or `tool`.

A `user` message has `by` when an extension wrote it, as `check` does, and `from` when it is from another session.

Roles you make up yourself work the same way. Nothing in slab knows the list above except the extensions that call them.

## Entries

These are the kinds the carried extensions append or tell. Append your own with any other name.

| Kind | Payload |
|---|---|
| `turn.start`, `turn.end` | nothing, and what `loop` returns |
| `message` | a message |
| `say` | `{ text, from, by, work, quiet }`: something to tell the model. the loop takes it with the next thing the model is asked, as a message that has the entry's id in `say`. on the terminal a turn begins for it when none runs, unless it is quiet. `from` is the session it is from, when that is another one. `by` is the extension when it is not the words of a person, and `work` the id of the `work.start` entry it is about |
| `say.back` | `{ say }`: the `say` entry of this id is not to be told after all |
| `work.start` | `{ kind, title }`: something goes on in the background. the kind is one word, as `job`, and `page.jobs` is the page a click on it opens. a job has `job`, its number in `slab.process`, and `started`, in unix seconds. an agent has `agent`, its number, or none in the first entry, whose id that number is. `ends` says that it is sure to end by itself, so whoever waits for it needs no limit |
| `work.end` | `{ work, kind, title, ended, ok, output }`: it ended, `work` being the id of its `work.start` entry and `ended` a few words on how. tell the model first, with a `say` entry. with `is_prose` the output is an answer to read and not what a program wrote |
| `work.held` | nothing. a tool that runs can go on in the background, told and not stored |
| `work.detach` | nothing. the person wants it to |
| `mail` | `{ from, data }`: what another session sent, written by slab. `from` is `{ id, folder, about }` |
| `message.part` | `{ text }`, told and not stored |
| `process.end` | `{ job }`, a program that ended in the background, told by slab and not stored |
| `process.part` | `{ text }`, the newest output of a running program, told and not stored |
| `ask`, `answer` | a question and its answer |
| `ask.end` | `{ ask }`: nobody waits for the answer to this question any more |
| `agent.entry` | `{ agent, entry }`: what came into the journal of an agent, told by slab and not stored |
| `agent.end` | `{ agent, result }`: the turn of an agent ended, `result` being what its `loop` returned, told by slab and not stored |
| `compact` | `{ to, text, was, tokens }`: the model is told `text` in the place of everything up to the entry `to`. `was` is the `compact` entry it takes the place of, and with no `text` that one is only taken back. an undo that reaches back to `to` takes it back too. `tokens` is about how many there were before |
| `compact.start`, `compact.end` | nothing: the conversation is being summed up, and that is over, whether it worked or not. what the model says in between is no answer. told and not stored |
| `name` | `{ text }`, what a person calls the session. the last one counts, and an empty one takes the name back |
| `provider` | `{ name, said, items }`, what a provider has on the page of the providers, `said` being a few words on who is signed in, told and not stored. an item `{ kind: "models" }` is where its models go |
| `provider.change` | `{ name }`, the models of this provider may be others now, as when somebody signed in, told and not stored |
| `models` | `{ provider, models, why, has_failed }`, the models of a provider, told and not stored |
| `limits` | `{ provider, limits }`, what an account is held to, each `{ name, used, left, until, about }`: `used` from 0 to 1, `left` in a few words, and `until` when it begins anew, in unix seconds. leave out what is not known. told and not stored |
| `provider.answered` | `{ name }`, this provider gave an answer, so its limits may be others now, told by `slab.provider` for itself and not stored |
| `usage` | `{ agent, provider, model, usage }`, what an answer took that is no `message` here: one to an agent, or a summary. `usage` is that of `model` |
| `usage.total` | `{ days, providers }`, what each provider took in so many days, in a few words, told and not stored |
| `login.wait` | `{ login }`, a sign-in with a code is waited for, told by `slab.login` for itself and not stored |
| `browser.answer` | `{ id }`, a page sent an answer to an address of `slab.browser`, told by slab and not stored |
| `model` | `{ name, provider, note, why }`, the model that is asked, or why that is not known, told and not stored |
| `check` | `{ command, ok, code, output }` |
| `undo` | `{ turn, files, kept }`: this turn and every one after it were taken back, with so many files put back, or with the files kept |
| `note` | `{ text }`, for the person |
| `page` | `{ name, items, mark }`, what a page shows, and the id of the item to go to, if any, told and not stored |
| `side` | `{ name, sum, items }`, what a part of the side view shows, told and not stored |
| `choice` | `{ setting, choices, why }`, the values a setting can have, or why they are not known, told and not stored |
| `setting` | `{ extension, name, value, origin }`, a setting that was changed, written by slab |
| `extension` | what `slab.extension.look` found, told by slab and not stored |
| `reopen` | `{ is_other }`: slab is about to open this session again, or another one, so keep what is not in the journal. told and not stored |
| `effect.write`, `effect.run`, `effect.send` | what was done outside, written by slab. `agent` is the number of the agent that did it, if one did |
| `refused`, `fault` | a grant that was missing, and an extension that failed, written by slab |

## A page, or a part of the side view

There are two places for an extension on the screen, and it can use both:

- A **page** takes the whole screen, for as long as a person looks something up or changes it. It has items to act on, and it opens with a key, as a command by its name, or from a part of the side view.
- A **part of the side view** is beside the conversation while a person works, for what is good to know at a glance and changes by itself. There is nothing to operate in it. A click leads to a page. Keep it to a few rows, and tell no items when there is nothing to know, since the part is gone then.

[example/clock](../example/clock/main.mevl) has one of each.

## A page

An extension puts a page beside the settings by providing a role that starts with `page.`:

```
use slab.journal
use slab.role

var is_loud: bool = false

fun page_tell(sent: any) any do
    if sent.id == "loud" do
        is_loud = sent.value
    end
    journal.tell("page", { name: "bell", items: [
        { kind: "title", label: "bell", about: "how it rings" },
        { kind: "switch", id: "loud", label: "loud", value: is_loud, about: "wake the neighbours" }
    ] })
    ret nil
end

role.provide("page.bell", page_tell, { title: "bell" })
```

It is sent `{}` when the page opens, `{ id, value }` when a person changes an item, `{ id, reset: true }` when they put one back that said `is_changed`, `{ id }` for an action, and `{ id, open: true }` when they open a view that said `is_loaded = false`. It tells its items after that, and at any other time they change. The screen does not wait for it.

An item has an `id` nothing else on the page has, a `label` and an `about`, and one of these kinds:

| Item | Is |
|---|---|
| `title` | a heading over what follows |
| `fact` | something to know, its `value` |
| `view` | a long text to read, its `value`, opened on its own. with `is_loaded: false` the value can follow once it is opened |
| `action` | something to do. `confirm` is asked before it is done |
| `menu` | more `items`, opened on their own, with a `value` to sum them up |
| `setting` | a setting of any extension, in the place you want it. `setting` names it, as `"bell.volume"`, and `at` leads to a value inside of a table, as `["night", "volume"]`, with `base` for what counts until it is set |
| any kind a setting can have | a `value` to change, with all a setting says about its values |

`note` says more about the value, `sum` is what the row says in the place of it, and `is_fixed` keeps it from being changed.

## A part of the side view

A role that starts with `side.` is a part. Its about is `{ title, page }`, `page` being the page a click opens, if there is one:

```
role.provide("side.bell", side_ask, { title: "bell", page: "bell" })
```

It is sent `{}` once, when the side view is wanted for the first time. From then on the extension tells what is in the part, each time that changes:

```
journal.tell("side", { name: "bell", sum: "2 today", items: [
    { label: "front door", since: rang_at, about: "nobody has answered yet" },
    { label: "back door", value: "answered", fg: "muted" }
] })
```

`sum` is a few words beside the title. An item can have any of these:

| Member | Is |
|---|---|
| `label` | what it is, at the left |
| `value` | how it is, at the right |
| `about` | more about it, in at most two rows below |
| `since` | when it began, in unix seconds. the screen counts from there by itself, so it need not be told every second |
| `part` | how much of something is used, from 0 to 1, drawn as a bar that changes its color when little is left |
| `fg` | the color of the label, by its name in the settings: `muted`, `accent`, `good`, `warn` or `bad` |
| `page`, `id` | the page a click on it opens, where that is another than the part's, and the item to go to there |

The person says in the settings of `terminal` whether the side view is shown, on which side, how wide it is, which parts come first and which are left out. It gives way where the window is too narrow, so do not have anything there that cannot be found elsewhere too.

## A provider

A provider brings the models of an api. The least it needs is a name, its models and a way to ask one. This is all of [example/provider](../example/provider/main.mevl), which says again whatever it is told:

```
use slab.journal
use slab.provider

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

It is on the page of the providers and in `/model` from then on. Tell the text as `message.part` entries while it arrives, and return all of it at the end.

One that wants a key says so with a way to sign in, and sends its requests with `provider.send`:

```
var weather: provider.provider = provider.provider{
    name: "weather", title: "Weather", about: "the models of weather.example",
    ways: [login.way{ kind: "key", label: "paste a key", page: "https://weather.example/keys", variable: "WEATHER_KEY" }]
}
```

```
fun weather_answer(asked: any) any do
    ret provider.send(weather, provider.request{ method: "POST", url: URL + "/chat", body: body_build(asked), tries: 4 }, answer_read)
end
```

`send` puts in the key of the account that is used, tries again while the api is busy, and calls `answer_read` with the stream of an answer. That returns `{ text, calls, usage }`, or `{ failed: { code, message }, is_told }` when the api gave up on the way, `is_told` being whether some of its text was told already. It needs `net` for the api, `secret` for the name of the provider, `env` for the variable and `browser` for the page:

```toml
[grant]
net     = ["weather.example:443"]
secret  = ["weather"]
env     = ["WEATHER_KEY"]
browser = ["weather.example:443"]
```

There are three kinds of ways, and a provider can have several:

| Kind | A person | It needs |
|---|---|---|
| `key` | pastes a key, or uses the one in an environment variable | nothing. `page` and `variable` help |
| `browser` | says yes in their browser, which leads back to slab, or pastes the address it ended on | `client`, `scope`, `authorize`, `token` |
| `code` | enters a code on a page, on any computer | `client`, `scope`, `device`, `token` |

The last two are OAuth. Tokens are renewed before they end, by one slab for all of them, and `revoke` takes them back when the person signs out. What an api does in its own way goes into the functions of a way: `read` says who signed in, which has to have an `id` so that several accounts are told apart, and `begin`, `take`, `refused` and `leave` are there for the rest. [ext/chatgpt/signin.mevl](../ext/chatgpt/signin.mevl) uses all of them.

What an answer took is in its `usage`, and all of it is optional. A `window` or a `cost` the api does not tell is filled in from `window` and `price` of the model, when `models` has them. Never put a guess there: the pages say that something is unknown, and a person can set a price in the settings of `usage`.

A server that gives a model less room than it could take says so with `window`, a function that is asked once for a model that has answered.

Limits in the usual `x-ratelimit-*` headers are read from every answer. When the api has them elsewhere, set `limits` to a function that asks for them. It is called now and then once an answer is there, so nobody waits for it:

```
weather.limits = fun() []any do
    var said: any = provider.send(weather, provider.request{ url: URL + "/account" }, body_read)
    ret [{ name: "month", used: said.used / said.most, until: said.renewed_at }]
end
```

Say with `billing` who pays for an answer, `use`, `plan` or `free`, and with `usage` where a person sees what they used. With that everything `usage` counts works for a new provider, without a word about it there.

[example/check](../example/check/main.mevl) checks a provider while you write it. Name both in the slab.toml of an empty folder, and set the model:

```toml
[ext]
weather        = "./weather"
provider-check = "./check"

[setting.models]
model = "weather/large"
```

`slab run check` then asks the model twice, once for a call of a tool and once with its result, and prints what holds, what does not, and what the provider does not tell.

A provider can have more on its page with `items`, act on them with `act`, and say why an account that is signed in cannot be used with `trouble`. Each is documented in `src/api/provider/provider.mevl` and `src/api/login/login.mevl`.

Only sign in the way a service offers to other apps. Some forbid the sign-in of their own apps to anybody else, and may close an account over it.

## Replacing a carried one

"copy out" on the extensions page puts a copy into slab's `ext` folder in your config folder and runs that from then on. `slab eject loop my/loop` copies the loop to a folder you choose and prints what to put in slab.toml. To add to one and not replace it, provide its role and call it, as [example/atomic](../example/atomic/main.mevl) does.

`undo = false` under `[ext]` leaves one out, and `clock = { path = "./clock", on = false }` keeps the folder of one that is off.

## Sharing one

Put the folder into a git repository. Anyone can add it on the extensions page by the repository's address, with `#folder` at its end when it is not at the top, as `https://example.com/me/tools#clock`. slab clones it with `git`, shows what it asks for, and remembers where it is from, so "look for changes" gets it again later. A new version has to be approved like the first.
