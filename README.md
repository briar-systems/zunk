# slab

A small agent harness made of replaceable extensions.

slab carries fifteen extensions: the agent loop, the context builder, the choice of a model, two ways to reach one, file and shell tools, commands in the background, agents for parts of the work, approval, a project check, undo, messages between sessions, the terminal and the page where extensions are managed. Every one of them can be left out or replaced with your own, the loop and the screen included. What cannot be replaced is a small core that does five things: it keeps the journal, enforces grants, routes calls between extensions, loads them, and has their settings.

The core is written in [Mach](https://github.com/briar-systems/mach). Extensions are written in [mevl](https://github.com/briar-systems/mevl). It is one binary of about 2 MB for Linux, macOS and Windows.

## Build

slab needs mach 8.

```sh
mach dep pull .
mach build . --profile release
mach test .
```

The `slab` command is left in `out/<target>/release/bin/`.

## Use

```sh
slab                      # talk, on the terminal
slab -c                   # go on with the newest session
slab run "fix the tests"  # one turn, the answer on stdout
slab undo                 # take back the last turn and the files it changed
slab log                  # the session's journal
slab list                 # the extensions here and what each may do
```

On the terminal, f2 opens the settings over the whole screen, with every one and what it is for. Tab goes on to the other pages, f1 has the keys and commands, and esc leads back. The bar at the bottom names the keys that work where you are. Left and right change a value in place, and enter opens it with an editor for what it is: a list to pick from, a color picker, a box for a long text. A change is checked, applies at once and is kept in your `slab.toml`, or in the project's when that is the one that sets it. Everything can be clicked and scrolled too, where the terminal reports the mouse.

Beside the conversation is a view of what goes on: the model and how much of what it can take is used, what every agent does, the commands in the background, the last check, and the files changed in the session. F3 hides it, and a click on something leads to its page. The settings of `terminal` say on which side it is, how wide, and what is in it in which order, and any extension can add to it. A narrow window goes without.

The message box shows the session's name at its top right and the model at its bottom right. A click on one changes it, and so do `/rename` and `/model`, with the new name after them if you like. Until a session has a name the start of its first message is there.

`/clear` begins a new conversation in the same window. The one before is kept, and the new one says how to get back to it with `/open`.

To go back further than `/undo` does, press esc twice or write `/rewind`. It lists your messages. Going back to one takes it and all that came after out of the conversation, puts back the files changed since or leaves them, and hands you the message to change. A message sent while a turn runs waits for it to end. Enter once more sends it into the turn, where the model reads it with the next thing it is asked, and enter after that stops the turn to send it right away. Up or a click takes it back. The setting `queue` has every message go into the turn.

Agents in different sessions can write to each other, in any project on this machine. Name the sessions with `/rename` and tell one to ask the other. The message is read at the next step of a turn that runs, and begins one when none does. Sending asks for approval like any tool. After ten turns in a row that other sessions began, what they send waits until you say something. The settings of `sessions` change that number, and which projects can be reached.

Text is selected with the mouse, in the conversation as well as where you write. Two clicks take a word and three a line. In a box, shift with the arrows selects too, and ctrl+a takes all of it. Ctrl+c, ctrl+x and ctrl+v copy, cut and paste. A copy is the text as it was said, without the margins and line breaks of the screen. It goes to the terminal's clipboard, over ssh too, and to `wl-copy`, `xclip` or `xsel` where one is installed. Ctrl+v needs one of those on Linux to paste what another program copied, and the terminal's own paste key works without. Hold shift to have the terminal select by itself.

The context page shows what the model is told: the system prompt and the tools as they are sent, which instruction files were looked for and which are used, and every tool. The prompt is one template, nothing is added to it unseen, and each part can be changed or put back. A model can have a prompt, a limit and tools of its own, by its name or a part of it as `qwen*`. Instructions of your own go into `~/.config/slab/AGENTS.md`, and those of a project into its `AGENTS.md` or `CLAUDE.md`.

The extensions page lists everything slab is made of, and what each part may do, answers to, can be set to and has in its files. Add one there from a folder or the address of a git repository, with `#folder` at its end for one that is not at the top. You see what it asks for and what the compiler says against it, and can read its files, before it runs. Files that are replaced or removed are kept beside it. One can be turned off, removed, copied out to be changed, or chosen over another for a role. The conversation goes on after each change. An extension that cannot run does not keep slab from starting on the terminal, but no tool runs until it is put right or turned off.

The model can run a command in the background, such as a server or a long build, and ctrl+b sends the one that runs now there. The turn goes on or ends without it, and the model is told once the command has ended. The status says how many run, and a click on that, or `/jobs`, shows what each wrote and stops it. They end when slab does, which asks before it leaves. `slab run` waits up to ten minutes for them, which is the setting `hold` of `loop`.

The model can also give tasks to agents of its own, several at once. Each has its own conversation, so what it reads does not fill the first one, and only its last message comes back. `/agents` shows what each does, lets you read along, write to it and stop it. An agent asks for the same approvals, and the question says which one asks. What it changes is taken back with the turn that began it. The setting `kinds` of `agents` says which kinds there are, each with its instructions, its model and its tools. "work" can do everything, and "look" only reads. An agent has no agents of its own unless `depth` allows it. `slab run` waits until all of them are done.

The model finds files by name and searches them with tools of slab's own, which work the same on every system and need no shell. They pass over what the project's `.gitignore` files name, and a list of your own. That and how much they give back are settings of `files`.

## Models

`/provider` opens the page with every place models can come from, what is ready, and what each of the others needs:

- **ChatGPT**, with a plan you have. Choose "Continue with ChatGPT", your browser opens, you allow slab to use the plan, and its models are there. This is the sign-in [OpenAI offers](https://developers.openai.com/siwc/token-sharing-open-source) to apps that run on your own computer: slab gets tokens of its own, never sees your password, and what you use counts toward your plan. When the browser is on another computer, paste the address it ended on there.
- **Ollama** and **LM Studio**, on your own computer. They are ready as soon as they run.
- **OpenRouter, OpenAI, Gemini, Groq, Mistral** and **DeepSeek**, with a key. Paste it, or use the one in an environment variable. These bill you for what you use.
- **Any other api in the OpenAI style**, under "add your own", or by hand as below. An extension can add any other kind, see [doc/extensions.md](doc/extensions.md#a-provider).

Keys and tokens are in files only you can read, in `~/.local/state/slab/secret` on Linux, and never in the journal. Any number of providers can be used at once, each with several accounts.

```toml
# slab.toml
[setting.openai.apis.box]      # a provider of your own, named box
url = "http://192.168.0.9:8080/v1"
key = "BOX_KEY"                # the environment variable that holds the key, if it wants one

[setting.models]
model = "box/qwen3-coder"

[setting.check]
command = "make test"          # a turn that changed something has to pass this

[setting.terminal]
theme = "dark"                 # or light
dark  = { accent = "#d98a4e" } # any of the theme's colors
```

`/model` lists the models of every provider that is ready, as `chatgpt/` or `ollama/` and the name. Until you choose one it is the first of the first provider that has any, ChatGPT before the others. slab never goes on to another provider by itself because one is down, a sign-in has ended or a limit is reached.

## Long conversations

A model can only take so much. Before that is reached, slab has the model sum up the earlier part and tells it the summary in its place, also in the middle of a turn. What you wrote yourself is kept word by word beside it. You still see everything, nothing leaves the journal, and undo works across it. `/compact` does it when you want, with words on what matters if you like, and `/summary` shows what the model is told, where you can change it or take it back. When it happens, how much stays as it is, the model and the prompt are settings there.

## Usage

`/usage` shows what was used: tokens, how many of them came from a cache, and what it cost, for the last turn, the conversation with its agents, and every session and project on your computer. The side view has the sum, the rate while a turn runs, and each limit you come close to. Limits and prices are what the providers tell. Where one does not, slab says that it is unknown, and a price can be set by the name of a model:

```toml
[setting.usage]
budget = 50                                        # dollars in 30 days. shown and warned about, it stops nothing
prices = { "qwen*" = { input = 0.3, output = 1.2 } } # for a million tokens
```

OpenAI does not tell apps how much of a ChatGPT plan is left, only when nothing is. The rest is on [its usage page](https://chatgpt.com/settings/usage).

There is one `slab.toml` in your config folder and one in the project, which overrides it. A project's file may have arrived with a repository, so slab does not start with it until you have read it and said yes with `slab approve`. Any change to the file asks again, other than one you make in the panel.

## Change it

An extension is a folder with an `extension.toml` and a `main.mevl`. This one takes over the loop, and undoes every turn that fails:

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

To change one slab carries, copy it out on the extensions page, or to a folder of your choice, and edit it:

```sh
slab eject loop my/loop
```

[doc/extensions.md](doc/extensions.md) is the guide to writing them, and [doc/architecture.md](doc/architecture.md) explains how slab is put together.

## What it guards and what it does not

An extension can only do what its manifest asks for, and `slab approve` shows that before it runs. The files tool cannot write outside the project, into `.git`, or into slab's own files, whatever the model says.

A shell command is different. Once you allow one, it runs as you and can do anything you can. slab records that it ran, and undo cannot take back what it did.

## License

MIT
