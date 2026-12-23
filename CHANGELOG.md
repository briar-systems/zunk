# Changelog

## [Unreleased]

### Added

- The core: a journal, grants, roles and extensions in their own vms.
- Nine carried extensions: loop, context, openai, files, shell, approve, check, undo and terminal.
- `slab`, `slab run`, `slab log`, `slab list`, `slab approve` and `slab eject`, and every command an extension provides.
- Settings that say what they are for, are checked, and can be changed while slab runs, with `slab.setting` for whoever shows them.
- Settings that say what their values are, down to each name of a table and each item of a list, with their ranges, steps and units.
- A panel at the side of the terminal with settings and help, which extensions can add pages to. Values change in place, and open in a box with an editor for their kind, a color picker among them.
- A page with what the model is told: the system prompt as sent, the instruction files that were looked for, and the tools. The prompt is a template, can differ per model, and each tool can be turned off or described differently.
- Instructions of your own for every project, in `~/.config/slab/AGENTS.md`.
- A grant can take its scopes from a setting that is a list, and `~` is the home folder.
- A bar with the keys that work now, all of which can be changed.
- Every color of both themes, the margins and how much is shown are settings.
- Selecting with the mouse and the keyboard, and copy, cut and paste, in the conversation and wherever text is written. `slab.terminal` has the clipboard for any extension.
- The mouse, for the terminal and for any extension that draws on it.
