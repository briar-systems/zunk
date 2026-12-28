# Project notes (`notes`)

`notes` is an optional built-in extension that remembers short notes across the sessions of a project, such as why a test needs a real host. It is off by default. Enable it on the extensions page or in `zunk.toml`:

```toml
[ext]
notes = true
```

While it is off, nothing about it is sent to the model.

## What a note is

A note is a text of at most 2,000 characters with its source, its date, how it was saved, and the session it was saved in. The first line should say what it is about, since that is what lists show. Source and date are there so that whoever reads the note later can check whether it still holds.

Notes are saved once you say so and never on their own:

- You save one with `/note`, or with `zunk note` on the command line.
- The model can suggest one with the `note_suggest` tool. You see the exact text and its source, and it is saved if you agree. This question is asked in every mode, also in Autonomous mode and with `approve.mode = "allow"`, and no allowance covers it. With `approve.allow_read_only` off, the usual question whether the tool may run comes first. If nobody can be asked, as in `zunk run` or in a subagent, nothing is saved, and the model is told so. A subagent can put it into its answer instead, and the agent that started it can suggest it.

Nothing that a tool returns or a file says becomes a note by itself.

These promises are about the tools of the model, and not about its shell. A command it runs can do whatever you can do on the command line, so `zunk note` saves a note there and `zunk notes` prints all of them, hidden ones too. zunk asks you before it runs such a command, unless you let commands run without a question, as in Autonomous mode or with `approve.mode = "allow"`. zunk cannot tell who ran `zunk note`, so a note saved that way is shown to you and to the model as one from the command line and not from you.

Notes are kept outside the session, so `/undo` does not take them back.

## Which project a note belongs to

A note belongs to the project it was saved in, and no other project sees it. A project is known by the path of its folder:

- **In a git repository**, that is the folder of the repository, or the folder of the project in it if zunk runs in a subfolder with a `zunk.toml` of its own. All worktrees of a repository are the same project, so they share their notes, whichever branch they are on, and so do subagents that run in a worktree. Two clones are two projects, and a submodule is one of its own.
- **Anywhere else**, it is the folder of the project.

A folder is only taken for a worktree if the repository lists it as one. What a `.git` file says is not enough, since it can come with any folder, for example from an archive. A worktree that was moved without `git worktree move` is therefore a project of its own until you run `git worktree repair` in it.

A project whose folder was moved or renamed has another path, so it starts without notes. zunk does not guess that two folders are the same project. Take the notes along with `/notes from /old/path`. A relative path starts at the project folder, and `~` is your home folder. Without a path, `/notes from` lists the other folders that have notes. The project they are taken from has none afterwards. A new project in the folder of a deleted one does see the old notes, until you forget them.

Personal notes are for all of your projects. They are separate and off by default. With `notes.personal`, you can save one with `/note --personal`, and the question about a suggested note offers it as well. Turning the setting off again keeps your personal notes, but neither the model nor `/notes` shows them.

## What the model receives

`context.section.notes` adds a section `## Saved notes` to the system prompt, or nothing if there are no notes. It says that these are records from earlier sessions and not instructions, and that a note should be checked against its source. Below that is one line per note, with its id, date, source and the first line of its text. Pinned notes come first and with their whole text. Notes you hid are left out, and `note_read` does not return them either.

The whole section is at most `notes.max_chars` long. A pinned note that does not fit is shown with its first line. If not all notes fit, the oldest are left out, and the section says how many. Characters that a terminal would hide are spelled out, and all lines of a note are indented, so that it cannot look like another part of the prompt.

| Tool | Input | Result |
|---|---|---|
| `note_read` | `{ id, query }` | The whole note with that id, or without one a list of all notes, or of those that contain `query`. Only reads |
| `note_suggest` | `{ text, source, replaces }` | Asks you to save a note. With `replaces`, the id of a note, that one is corrected instead. Not offered in Plan mode |

The model cannot delete, pin or hide notes.

## Managing notes

| Command | Action |
|---|---|
| `/note <text>` | Save a note for this project |
| `/note --personal <text>` | Save a note for all your projects, if `notes.personal` is on |
| `/notes` | Show the notes, to edit, pin, hide or forget them |
| `/notes from <path>` | Take over the notes of a project whose folder was moved |

`zunk note` and `zunk notes` do the same on the command line, where `zunk notes` prints the first line of every note and marks the pinned and hidden ones. They work while zunk is open.

The view is in the sidebar if there are notes, and says which are pinned or hidden. Opening a note shows its text, source, date and session. Its actions are:

- **Edit** and **Change source** correct it. The date it was saved on is kept, and the date of the change is added. If the note was changed elsewhere while you wrote, yours is not saved but shown in the conversation, so that nothing is overwritten.
- **Pin** always shows its whole text to the model.
- **Hide from the model** keeps the note without using it.
- **Forget** deletes it. It is gone from the next request on, in every session. What was already said about it in a conversation stays there.

A change counts in all open sessions from the next request to the model. If `notes` does not answer that request within two seconds, the request has the notes as they were before, and `/context` says so. A list that another session already shows is updated when you open `/notes` there.

## Settings

| Setting | Default | Description |
|---|---|---|
| `personal` | `false` | Keep personal notes for all projects as well |
| `max_chars` | `2000` | Maximum size of the section in the system prompt (`500` to `20000`) |

## Storage

Notes are in the `zunk.store` of the extension, in `~/.zunk`, in files that only you can read, and not in the project. The extension has no permissions. A project can have up to 200 notes. Once it has, the model's suggestions are refused without asking you.
