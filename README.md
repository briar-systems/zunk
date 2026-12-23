# slab

A small agent harness made of replaceable extensions.

slab carries nine extensions: the agent loop, the context builder, a model client, file and shell tools, approval, a project check, undo and the terminal. Every one of them can be left out or replaced with your own, the loop and the screen included. What cannot be replaced is a small core that does four things: it keeps the journal, enforces grants, routes calls between extensions and loads them.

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
slab undo                 # take back the files the last turn changed
slab log                  # the session's journal
slab list                 # the extensions here and what each may do
```

slab asks an OpenAI style api on `localhost:11434` until told otherwise, which is where ollama listens. Any other is a setting:

```toml
# slab.toml
[setting.openai]
url   = "https://openrouter.ai/api/v1"
key   = "OPENROUTER_API_KEY"   # the environment variable that holds the key
model = "qwen/qwen3-coder"

[setting.check]
command = "make test"          # a turn that changed something has to pass this

[setting.terminal]
theme = "light"                # or dark
color = { accent = "#d98a4e" } # any of the theme's colors
```

There is one `slab.toml` in your config folder and one in the project, which overrides it. A project's file may have arrived with a repository, so slab does not start with it until you have read it and said yes with `slab approve`. Any change to the file asks again.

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

To change one slab carries, take it out and edit it:

```sh
slab eject loop my/loop
```

[doc/extensions.md](doc/extensions.md) is the guide to writing them, and [doc/architecture.md](doc/architecture.md) explains how slab is put together.

## What it guards and what it does not

An extension can only do what its manifest asks for, and `slab approve` shows that before it runs. The files tool cannot write outside the project, into `.git`, or into slab's own files, whatever the model says.

A shell command is different. Once you allow one, it runs as you and can do anything you can. slab records that it ran, and undo cannot take back what it did.

## License

MIT
