# Local Skills (`skills`)

`skills` is a built-in extension that discovers local `SKILL.md` skills from project and user directories, enforces explicit opt-in for project skills, advertises only enabled skills in the model's context, and loads full skill instructions on demand.

## Discovery locations

`skills` scans immediate subdirectories (`*/SKILL.md`) in four locations:

| Scope | Folders | Default state |
|---|---|---|
| Project | `.zunk/skills`, `.agents/skills` | `disabled` until explicitly enabled |
| User | `~/.zunk/skills`, `~/.agents/skills` | `enabled` when `skills.auto_enable_user` is `true` |

When multiple enabled skills share the same `name`, precedence is deterministic:

1. Enabled project skills take precedence over enabled user skills.
2. Within project folders, `.zunk/skills` takes precedence over `.agents/skills`.
3. Within user folders, `~/.zunk/skills` takes precedence over `~/.agents/skills`.

A disabled or changed project skill never shadows an enabled user skill.

## `SKILL.md` format

Each skill lives in its own folder containing a `SKILL.md` file with optional YAML frontmatter and markdown instructions:

```markdown
---
name: release-check
description: Verify tests, formatting, and release checklist before tagging
---

Run `mach test .` and verify all checks pass before creating a tag.
```

- `name`: optional skill identifier (defaults to the containing folder name if omitted or unsafe).
- `description`: optional concise summary shown in `/skills` and in the `## Skills` prompt section.
- The details in `/skills` list the files beside `SKILL.md`, including hidden files. `tool.skill` lists non-hidden files. Checking an approval reads files to hash them, but does not execute them or send their contents to the model.

Frontmatter scanning is bounded and never executes code.

## Trust and opt-in

Project repositories can contain untrusted `SKILL.md` instructions, so `skills` enforces explicit user approval:

1. **Project skills never auto-enable**: Every project skill starts `disabled` and is excluded from the model's context, `tool.skill`, and `/skill` until you enable it in `/skills` with confirmation.
2. **Whole-skill approvals**: `zunk.store` records the path and SHA-256 hash of `SKILL.md` and a hash of the names and contents of all files beside it. Adding, removing, renaming or editing a file can change what the skill does. For example, a pull can replace `scripts/run.sh` without touching the instructions that tell the model to run it. The same check applies to local edits, including edits by zunk.
3. **One approval for all worktrees**: An approval also holds in the other worktrees of the same git repository, see [below](#worktrees).
4. **User skills**: Skills under `~/.agents/skills` and `~/.zunk/skills` are enabled automatically when `skills.auto_enable_user` is `true`, and can be toggled individually in `/skills`.
5. **Minimal grants**: `skills` holds only `read` permission on `.`, `~/.agents/skills`, and `~/.zunk/skills`. It has no `run`, `write`, `net`, or `setting` grants.

### Worktrees

An approval holds in every worktree of the repository, **including the one where you approved it**, only while the skill is in the same folder and both hashes match. Each worktree can have its own version approved. Disabling a project skill disables it in all worktrees.

If the skill no longer matches an approval, it is marked `changed`, left out of the model's next context and blocked from loading. `/skills`, `/skill` and `tool.skill` explain whether `SKILL.md` or a file beside it changed. Restore an approved version or review the folder and re-enable the skill in `/skills`. If a file changes after you open the list, zunk refuses the approval. Older approvals that did not record the files beside `SKILL.md` require a fresh review.

Zunk cannot enable a skill if it cannot check the whole folder. The files beside `SKILL.md` must be readable, with no broken links, at most 100 files, 4,000,000 bytes in total and 4 levels of subfolders. Hidden files count too.

The hash covers nothing outside the skill's folder. A `SKILL.md` that refers to other files of the project gets those of the worktree the session is in.

A folder only counts as a worktree if the repository lists it as one. A copy of the project, or a folder that merely claims to be a worktree, needs its own approval.

## Settings

Configure `skills` under `[setting.skills]` in `zunk.toml` or from the settings page:

| Setting | Type | Default | Description |
|---|---|---|---|
| `auto_enable_user` | `switch` | `true` | Automatically enable skills found under `~/.agents/skills` and `~/.zunk/skills`. |
| `max_chars` | `number` | `16000` | Maximum characters returned when loading a skill via `tool.skill` or `/skill` (`500` to `100000`). |

## Context, tool, and commands

- **`context.section.skills`**: Emits a concise sorted `## Skills` section listing only currently enabled skills (`name: description`) and telling the model to call `skill` when relevant. When no skill can be loaded, or the model is not offered `skill`, for example because you turned the tool off, it returns `nil`.
- **`tool.skill`** (`{ name }`): Read-only, parallel-safe tool (`is_read_only: true`, `is_parallel: true`) that loads an enabled skill's instructions bounded by `skills.max_chars` and lists sibling files under the skill folder. Rejects unknown, disabled, or `changed` skills, and checks the whole project skill again on each call.
- **`applies.skills`**: Leaves `tool.skill` out of the model's tools unless at least one skill can be loaded. The section and the tool therefore come and go together: both are in the next request after you enable the first skill, and both are gone after you disable the last one or its approval becomes invalid. A model that calls the tool anyway is told that no skill is enabled, and which project skills changed since you approved them. Workspaces without an enabled skill add zero tokens. `/skills` and `/skill` are always available.
- **`/skills [query]`**: Opens the **Skills** sidebar view (`view.skills`), optionally filtered by `query`, showing source (`project` or `user`), status (`enabled`, `disabled`, or `changed`), description, sibling files, full `SKILL.md` inspection in details, and `Enable` / `Disable` actions (with confirmation before enabling a project skill).
- **`/skill <name> [note]`**: Loads an enabled skill bounded by `skills.max_chars` and appends it as a `say` entry for the model (with an optional user note), or refuses disabled and `changed` skills with instructions to enable them in `/skills`.
