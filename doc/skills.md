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
- Sibling files in the skill folder (such as scripts or reference documents) are listed when inspecting the skill or loading it via `tool.skill`, without executing or reading them automatically.

Frontmatter scanning is bounded and never executes code.

## Trust and opt-in

Project repositories can contain untrusted `SKILL.md` instructions, so `skills` enforces explicit user approval:

1. **Project skills never auto-enable**: Every project skill starts `disabled` and is excluded from the model's context, `tool.skill`, and `/skill` until you enable it in `/skills` with confirmation.
2. **Hash-pinned approvals**: Project skill opt-ins are stored in `zunk.store` keyed by `(workspace, name)` together with the `SKILL.md` SHA-256 hash. Any modification to an approved project `SKILL.md` immediately invalidates its approval, marks it `changed`, removes it from context, and blocks loading until you review it and re-enable it. Enabling approves the version you were shown, and is refused when the file has changed since.
3. **User skills**: Skills under `~/.agents/skills` and `~/.zunk/skills` are enabled automatically when `skills.auto_enable_user` is `true`, and can be toggled individually in `/skills`.
4. **Minimal grants**: `skills` holds only `read` permission on `.`, `~/.agents/skills`, and `~/.zunk/skills`. It has no `run`, `write`, `net`, or `setting` grants.

## Settings

Configure `skills` under `[setting.skills]` in `zunk.toml` or from the settings page:

| Setting | Type | Default | Description |
|---|---|---|---|
| `auto_enable_user` | `switch` | `true` | Automatically enable skills found under `~/.agents/skills` and `~/.zunk/skills`. |
| `max_chars` | `number` | `16000` | Maximum characters returned when loading a skill via `tool.skill` or `/skill` (`500` to `100000`). |

## Context, tool, and commands

- **`context.section.skills`**: Emits a concise sorted `## Skills` section listing only currently enabled skills (`name: description`) and telling the model to call `skill` when relevant. When no skill can be loaded, or the model is not offered `skill`, for example because you turned the tool off, it returns `nil`.
- **`tool.skill`** (`{ name }`): Read-only, parallel-safe tool (`is_read_only: true`, `is_parallel: true`) that loads an enabled skill's instructions bounded by `skills.max_chars` and lists sibling files under the skill folder. Rejects unknown, disabled, or `changed` skills, and checks the hash of a project skill again on each call.
- **`applies.skills`**: Leaves `tool.skill` out of the model's tools unless at least one skill can be loaded. The section and the tool therefore come and go together: both are in the next request after you enable the first skill, and both are gone after you disable the last one or its approval becomes invalid. A model that calls the tool anyway is told that no skill is enabled, and which project skills changed since you approved them. Workspaces without an enabled skill add zero tokens. `/skills` and `/skill` are always available.
- **`/skills [query]`**: Opens the **Skills** sidebar view (`view.skills`), optionally filtered by `query`, showing source (`project` or `user`), status (`enabled`, `disabled`, or `changed`), description, sibling files, full `SKILL.md` inspection in details, and `Enable` / `Disable` actions (with confirmation before enabling a project skill).
- **`/skill <name> [note]`**: Loads an enabled skill bounded by `skills.max_chars` and appends it as a `say` entry for the model (with an optional user note), or refuses disabled and `changed` skills with instructions to enable them in `/skills`.
