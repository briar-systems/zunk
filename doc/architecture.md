# Architecture

## The parts

```
src/core/      what no extension can replace
  journal/     the session's events, and file contents by hash
  ext/         an extension's files, manifest, settings, approval and vm
  role/        mailboxes and the calls between extensions
  grant.mach   what an extension may do outside slab
  core.mach    opens a session, loads extensions, delivers entries
  shared.mach  values in the folder all slabs of a person share
src/api/       the modules extensions import, one folder each
src/project/   the workspace, and putting it all together
  config/      slab.toml: reading it, and changing it for a person
  ext/         the carried extensions, and finding, adding and switching any
src/cli/       the commands
src/util/      memory, json, paths, clocks, running programs
src/test/      whole sessions with a scripted model
ext/           the extensions slab carries
example/       extensions to start from
```

Each layer only uses the ones above it in this list, and `util`: `cli` uses `project`, `project` and `api` use `core`, and `core` knows nothing of models, prompts, tools or screens.

## The journal

A session is an append-only list of entries `{ id, at, by, kind, data }`, stored as one line of json each. It is the only state that matters. What the model is shown, what the screen draws, what undo restores and what `slab -c` continues from are all derived from it.

A summary of a long conversation is an entry like any other. It says which entries it stands for, and `context` tells it in their place, so taking it back is one more entry and an undo that reaches behind it brings back what it covered.

A session belongs to one slab at a time, which holds a lock under `.slab/lock` while it has it open. Another one is told that it is open and does not write to it.

An entry is on disk before anyone hears of it. After a crash, a last line that was cut short is dropped and the session goes on from the entry before.

Changes to files are journaled before they are made, with the hash of what the file held before and after. The contents are stored under `.slab/blob`. That is what makes a turn a transaction: undo has everything it needs even when slab died halfway through a write.

## Extensions

Each extension has its own vm, its own thread and a mailbox. It handles one message at a time. Values pass between extensions as json text, so there is no shared memory, and anything that can be passed can also be stored and replayed.

What an extension opened while it handled a message, such as a connection, is closed when the message is done.

## Roles

An extension provides a role by name, and others call the name.

| Role | Does | Provided by |
|---|---|---|
| `loop` | takes one turn | `loop` |
| `context` | builds what the model is shown | `context` |
| `step.*` | sees to what the model is about to be told | `compact` |
| `compact` | sums up the conversation | `summary` |
| `context.model` | tells which model is asked | `context` |
| `usage.look` | tells what each provider took | `usage` |
| `model` | answers it | `models` |
| `model.about`, `model.list` | which model is asked, and which there are | `models` |
| `model.look`, `model.choose` | tells the models of every provider, and chooses one | `models` |
| `provider.*` | answers for the models of one api | `chatgpt`, and `openai` for many |
| `tool.*` | a tool the model can call | `files`, `shell`, `jobs`, `agents`, `sessions` |
| `gate.*` | may refuse a tool call | `approve` |
| `check.*` | may refuse the end of a turn | `check` |
| `ask` | puts a question to the person | `terminal` |
| `command.*` | a command, as `slab undo` and `/undo` | `undo`, `sessions`, `compact` |
| `page.*` | a page over the whole terminal | `provider`, `usage`, `compact`, `context`, `jobs`, `agents`, `undo`, `extensions`, and `terminal` has two of its own |
| `side.*` | a part of the side view, with what goes on now | `context`, `usage`, `agents`, `jobs`, `check`, `undo` |
| `choice.*` | tells which values a setting can have | `models`, `chatgpt`, `context`, `summary`, `approve` |

An extension you add takes a role from a carried one. Two that you add cannot share a role until `[role]` in slab.toml names one. The provider that lost a role stays below the new one, which reaches it by calling its own role.

`role.list` names everyone who provides a role, and which of them slab.toml chose.

A call that would make extensions wait for each other in a circle is refused.

## Settings

The core has the settings, so whatever shows them stays replaceable. A manifest declares each one with a default, what it is for and the values it can have. Your slab.toml overrides the default, the project's overrides yours, and the command line overrides both.

A change goes through the core: it is checked against the manifest, kept, applied, and written to the journal. A grant that takes its scope from a setting is worked out again, so an api at another address can be reached without a restart. Whoever changes settings needs a `setting` grant, since that can widen what others may do. Of the carried extensions only the terminal has it.

`src/project` keeps a change in the slab.toml that sets it now, or in yours. It changes only that value in the text, reads the result back, and leaves the file alone if anything is not as it should be.

## Changing what runs

Which extensions there are is in slab.toml, and which files a person approved is beside it, by hash. `slab.extension` lists, adds, switches, approves and removes them, for whoever has an `extension` grant, which of the carried ones is only `extensions`. The core passes this on to the store that `src/project` gives it, so it still knows nothing of files.

Extensions are not swapped while they run. The core is closed once no turn runs, and a new one is opened on the same session, whose journal has everything that matters. What is not in there, such as a half written message, an extension keeps with `session.keep` when it hears a `reopen` entry, and gets back with `session.kept`. `session.open` goes to another session of the project the same way, or to a new one.

An extension is found by looking at it first: its files are read, or cloned into a folder of slab's own, and shown with their hash. Only that hash can be added. slab deletes no extension's files. A copy it made and replaces or forgets stays there as `name.old`, or `name.old2` and so on.

One that should run and cannot may have been there to refuse something. On the terminal slab starts without it, so it can be put right there, but the core refuses every tool call until then. `slab run` does not start.

## Grants

Every function that reaches outside slab checks a grant, then writes a journal entry, then acts. The grants come from the manifest, so they are known before the extension's code runs. Paths are compared after their links are followed.

Gates are asked by the core and not by the loop. A replaced loop therefore cannot skip approval.

`.slab` and `slab.toml` can be written by no extension at all, since one that could would be held to nothing.

## Secrets

What a person signs in with is theirs and not a project's, so it is in neither the settings nor the journal. `slab.secret` keeps it in files only they can read, in the folder their slabs share, for extensions with a `secret` grant for its name. No extension can reach these files as files, whatever its grants say, except by running a program, which can do anything the person can.

A token that is renewed is often good for one use, while several slabs and agents share it. Whoever renews it holds the secret meanwhile, with a lock the host takes back should slab die, and reads it again first, since another may have been faster.

## Usage

An answer says what it took, and the loop journals that with it, so a session's sum is derived from its journal like everything else. What an agent used is appended there too, as a `usage` entry, because an agent has a journal of its own. The sums over all sessions are the one thing kept elsewhere, in the `slab.store` of `usage`: a value for each day with what every model took in each hour, so its size goes by the number of models and not of answers. An agent adds its own answers there, and the session it works for only those of itself, so nothing counts twice.

Nobody in the chain guesses. A provider leaves out what its api does not say, `slab.provider` fills in what the list of models says, and `usage` what the person set.

## Models

The loop calls `model` and knows nothing else. `models` answers it: it finds which model the person chose, and hands the request to the `provider.*` role of whoever has that model. Without a choice it takes the first there is, and it does not pass over a provider that fails, since the next one may cost something.

Some apis want parts of an answer back with the next request, such as what a model thought, which only they can read. A provider returns them as `kept`, the loop stores them with the message, and `models` gives them back to the same provider for the same model. To any other model the message is its text and its calls.

What providers have in common is in three modules, all in mevl. `slab.account` keeps who signed in and renews their tokens, `slab.login` has the ways to sign in, and `slab.provider` makes the roles of a provider out of what only it knows. None is needed: a provider is whoever has the roles.

The page of the providers is an extension of its own and not a part of `models`, which waits for as long as a model answers. It knows no provider by name and waits for none. It shows what each has told last.

## Other sessions

Slabs that run at the same time share a folder of the person's, `~/.local/state/slab` on Linux. Each session that is open keeps a file there that says so, and has a folder for what is sent to it. Files are the same on every host, need no port, and what is sent to a session that just ended is there when it is opened again.

A thread of `slab.peer` looks into that folder and journals what came as `mail`. The rest is the `sessions` extension: the tools an agent has for it, what the others are told, and turning `mail` into something the model is told. It gives the model's side no more rights than any message, and the session that receives one asks for approval as always.

## Agents

An agent is a second core in the same process, with a journal of its own under `.slab/agent` and the same extensions as the session it works for, except for the terminal and whatever needs other sessions. It is opened for a turn and closed after it, and goes on from its journal the next time. The core knows its owner, which is what keeps it to the same rules: its tools ask the gates of the session a person sits at, however deep it is, and each of its effects is journaled there too, so undo finds them.

`slab.agent` runs them. Which kinds there are, what they are told and how their answer comes back is the `agents` extension. It tells the model with the same `say` and `work.end` entries as a command in the background, so the loop and the terminal need to know nothing of agents.

## Threads

The main thread owns the terminal. Extensions run on their own threads and only leave frames for it to draw. A model that hangs, a tool that loops and a screen that draws slowly do not hold each other up.

Stopping has two steps. The first makes whatever an extension waits for fail with `stopped`, so it can clean up. The second interrupts its program.
