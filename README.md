# <img src="doc/image/zunk.svg" width="192" alt="zunk">

A coding agent for the terminal that you can take apart.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="doc/image/zunk-light.png">
  <img src="doc/image/zunk-dark.png" alt="zunk in a terminal: a finished turn with an edit and a test run, Git status above the tabs, and Changes and Check pinned beside Chat">
</picture>

Everything in zunk is an extension: the agent loop, the context builder, model providers, tools, approval, undo, and the terminal interface itself. Any of them can be disabled or replaced. The core is deliberately small and does five things: it keeps the session journal, enforces permissions, routes calls between extensions, loads extensions, and manages their settings.

- **It shows what it sends.** `/context` has the complete system prompt, the instruction files and every tool, and all of it can be edited.
- **It asks, and it can undo.** Shell commands ask first, and file edits can be made to. `/undo`, `/rewind` and `/changes` revert a turn, a file or a single hunk.
- **It works with the model you choose.** A ChatGPT plan, an API key, or a model on your own machine, with the tokens of every turn, and the cost where the price is known.

The core is written in [Mach](https://github.com/briar-systems/mach) and extensions are written in [mevl](https://github.com/briar-systems/mevl). zunk is a single binary of under 5 MB for Linux, macOS and Windows.

## Install

```sh
curl -fsSL https://zunk.dev/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://zunk.dev/install.ps1 | iex
```

Or download an archive from the [releases](https://github.com/briar-systems/zunk/releases). To update, run the command again.

## Start

```sh
zunk                      # start an interactive session in a project
zunk -c                   # continue the most recent session
zunk run "fix the tests"  # run a single prompt and print the response
```

Type `/provider` to connect a model. `f1` shows all commands and shortcuts, and `ctrl+p` opens the launcher.

## Documentation

Also on [zunk.dev](https://zunk.dev/docs/).

- [Guide](doc/guide.md): the interface, commands, models, context, usage, settings and security
- [Writing extensions](doc/extensions.md)
- [Language servers](doc/lsp.md), with extensions for C, C++, C#, Go, Java, Mach, mevl, Python, Rust, TypeScript, JavaScript and Zig
- [Skills](doc/skills.md)
- [Project notes](doc/notes.md)
- [MCP servers](doc/mcp.md)
- [Architecture](doc/architecture.md)

## Build

Requires Mach 8.

```sh
mach dep pull .
mach build . --profile release
mach test .
```

The binary is written to `out/<target>/release/bin/`.

## License

MIT
