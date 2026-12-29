# Status

The row above the conversation shows what is happening now. To choose what goes on it, edit `terminal.status` in settings or put this in `zunk.toml`:

```toml
[setting.terminal]
status = ["state", "work", "tasks", "git"]
```

That is the default. Earlier parts get room first. Remove a name to leave it out, move it up to give it priority, or use `[]` for no status text. Repeated names count once. Missing extensions and empty parts take no space.

| Name | What it shows |
| --- | --- |
| `state` | The current activity. |
| `work` | Active jobs and agents. Click a count to see them. |
| `tasks` | The first task ready to start, or one in progress if none is ready. Tasks assigned to agents are left out. Click to open Tasks. |
| `git` | The branch or short commit ID, with changed files (`*3`), commits ahead (`↑2`) and behind (`↓1`) when nonzero. Click to open Git. |

Git reads local state when asked and after changes in the session. The status does not open a view, poll a forge or fetch from a remote. A change made outside zunk may not appear until the next turn.

## Add a part

Provide `status.NAME` in an [extension](extensions.md). The name appears in the choices for `terminal.status`. Add `NAME` to the list to show it. `state` and `work` belong to the terminal.

```mevl
use zunk.journal
use zunk.role

var shown: bool = false
var latest: str = ""

# call this when a result changes, with "" when there is nothing to show
fun result_set(said: str) do
    latest = said
    if shown do
        journal.tell("status", { name: "tests", text: latest })
    end
end

role.provide("status.tests", fun(sent: any) any do
    shown = sent.shown != false
    if shown do
        result_set(latest)
    end
    ret nil
end)
```

The terminal sends `{}` when there is room and `{ shown: false }` when space runs out or the part is removed. Send the current text on each request, then changes only while shown. Use `journal.tell`, not `append`. Keep it event-driven. Reuse what the extension already knows rather than opening views or starting a polling loop.

Only the extension answering the role can supply its text. No terminal permission is needed. Use a short plain line. The terminal makes control characters visible and limits each contribution to 36 columns. It handles clicks itself, opening `view.NAME` only if the same extension provides it.
