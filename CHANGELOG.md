# Changelog

## [Unreleased]

### Added

- The core: a journal, grants, roles and extensions in their own vms.
- Nineteen carried extensions: loop, context, compact, summary, models, chatgpt, openai, provider, usage, files, shell, jobs, agents, approve, check, undo, sessions, extensions and terminal.
- `slab`, `slab run`, `slab log`, `slab list`, `slab approve` and `slab eject`, and every command an extension provides.
- Settings that say what they are for, are checked, and can be changed while slab runs, with `slab.setting` for whoever shows them.
- Settings that say what their values are, down to each name of a table and each item of a list, with their ranges, steps and units.
- Pages over the whole terminal, with settings and help, which extensions can add their own to. Values change in place, and open in a box with an editor for their kind, a color picker among them.
- A page with what the model is told: the system prompt as sent, the instruction files that were looked for, and the tools. The prompt is a template, can differ per model, and each tool can be turned off or described differently.
- A page with every extension: its state, what it may do, the roles it answers, its settings and its files. One is added from a folder or a git repository, approved, turned on and off, copied out, removed, and chosen for a role, without leaving the conversation. `slab.extension` is the same for any extension.
- An extension that cannot run no longer keeps slab from starting on the terminal. No tool runs until it is put right.
- Tools to find files by name and to search them for a regular expression, on every system and without a shell. They follow `.gitignore`, and what they pass over and how much they give are settings. `slab.file` has both for any extension.
- `/clear` to begin a new conversation and `/open` to go back to one, with `session.open` for any extension.
- A session is open in one slab at a time, and slabs that begin in the same second have one each.
- Names for sessions, with `/rename`, and `/model` to choose the model. The message box shows both in its corners, where a click changes them.
- Going back to an earlier message, with `/rewind` or esc twice, with the files changed since put back or left. A turn that is undone is gone from the screen too, and its message is handed back.
- A message that waits for the turn to end can be taken back, with up or a click.
- A message that waits can be sent into the turn that runs, or in its place, with enter. `say` entries do the same for any extension.
- Agents can list the other sessions that are open and write to them, in any project. `slab.peer` is the same for any extension, with a grant for the projects it may reach.
- Commands in the background. The model starts one there, or ctrl+b sends the one that runs, and the model is told when it ends. A page shows their output and stops them. `slab.process` can start, look at, wait for, keep and stop a program for any extension.
- Agents. The model gives tasks to agents of its own, several at once, each with its own conversation and only its answer coming back. They are held to the same approvals, undo takes back what they changed, and a page shows what they do, writes to them and stops them. Their kinds are settings, with instructions, a model and tools for each. `slab.agent` is the same for any extension.
- One page for every provider of models, with `/provider`: which are ready, signing in, keys, several accounts, and choosing a model. ChatGPT, Ollama, LM Studio, OpenRouter, OpenAI, Gemini, Groq, Mistral and DeepSeek are on it, and any other api in the OpenAI style can be added there.
- `slab.provider`, `slab.login` and `slab.account`, so that an extension brings another provider with little more than how to ask it. Signing in works with a browser, with a code or with a key.
- Room for long conversations. The model sums up the earlier part before there is no room left, also in the middle of a turn, or with `/compact`, and what a person wrote is kept word by word. `/summary` shows it, to be changed or taken back, and undo works across it. How it is done can be replaced with the role `compact`, and `step.*` roles see to what the model is about to be told.
- How much a model can take is asked of Ollama and LM Studio, which often give it less room than it could have, and the conversation is held to it.
- What was used: tokens, how many of them came from a cache, and cost, for a turn, a conversation with its agents, and every session and project by the hour, day, week and month. The rate at which it goes, the limits of an account and a budget of your own are in the side view and on a page, `/usage`. It works for every provider, prices can be set where one does not tell them, and what is not known is said to be unknown.
- `slab.store`, for what an extension remembers over sessions and projects, and the headers of an answer in `slab.http`.
- `example/check`, which checks that a provider keeps to the contract.
- `slab.browser`, `slab.secret` and `slab.crypto`, for any extension that signs in to something, and forms in `slab.http`.
- A view beside the conversation of what goes on: the model and how much of its context is used, agents, jobs, the last check and the changed files. Extensions add parts to it with a `side.*` role, and where it is, how wide and what is in it are settings.
- Every page can be opened as a command, as `/context`.
- `session.keep` and `session.kept`, for what an extension wants back after slab opened its session again.
- Instructions of your own for every project, in `~/.config/slab/AGENTS.md`.
- A grant can take its scopes from a setting that is a list, or from a field of a table, a name can end in `*`, and `~` is the home folder.
- A bar with the keys that work now, all of which can be changed.
- Every color of both themes, the margins and how much is shown are settings.
- Selecting with the mouse and the keyboard, and copy, cut and paste, in the conversation and wherever text is written. `slab.terminal` has the clipboard for any extension.
- The mouse, for the terminal and for any extension that draws on it.
