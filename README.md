# <img src="doc/image/zunk.svg" width="192" alt="zunk">

**Build your own harness.**

zunk is a coding agent for the terminal. Its [30 built-in extensions](https://zunk.dev/#parts) run the agent loop, build the system prompt, provide tools and draw the terminal UI. Use them as they are, edit the ones you want to change, or replace them with your own.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="doc/image/zunk-light.png">
  <img src="doc/image/zunk-dark.png" alt="zunk in a terminal: a finished turn with an edit and a test run, Git status above the tabs, and Changes and Check pinned beside Chat">
</picture>

The [Mach](https://github.com/briar-systems/mach) core has five jobs: keep the session journal, enforce permissions, route calls between extensions, load extensions and manage their settings. The built-ins use the same public API as your own [mevl](https://github.com/briar-systems/mevl) extensions.

## Install

zunk ships as a single binary for Linux, macOS and Windows.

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

Type `/provider` to connect a ChatGPT plan, an API key or a local model. Press `f1` for shortcuts or `ctrl+p` to open the launcher.

- Open `/context` to see and edit the prompt, instructions and tools the model receives.
- Review shell commands before they run. Use `/undo` to revert the last turn or `/changes` to revert a file or a single hunk.
- Press `tab` to switch views. Open the view picker with `alt+v` and press `p` to pin a view beside the conversation.

## Change the agent loop

```sh
zunk eject loop my/loop
```

This copies the built-in loop into `my/loop` and prints the configuration for `zunk.toml`. Edit `my/loop/main.mevl`, add the configuration and run `zunk approve` to review your changes. You don't need to rebuild zunk.

You can also wrap the loop instead of replacing it. The [atomic example](example/atomic/main.mevl) calls the built-in loop and undoes file edits if the turn fails.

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
