# Terminal themes

Press `f2` and choose **Theme** under **terminal**. The picker lists the built-in themes first, then themes from enabled extensions. Changes take effect immediately.

| Theme | Colors |
| --- | --- |
| `dark` (default) | Neutral grays on near-black, with blue highlights |
| `light` | Purple on pale gray |
| `classic` | The original dark theme with purple highlights |
| `tide` | Turquoise on deep blue |
| `ember` | Orange on warm charcoal |
| `paper` | Forest green on ivory |

Try one for a single run with `zunk -s terminal.theme=tide`. To keep it, use the picker or set it in [zunk.toml](guide.md#configuration). Each built-in theme also has its own color settings. For example, to change only the accent in `tide`:

```toml
[setting.terminal]
theme = "tide"
tide = { accent = "#ffbacc" }
```

If a saved theme is unavailable, zunk uses `dark` and says so in Settings. It keeps the saved name, so enabling the extension again restores the theme unless you choose another one.

## Contribute a theme

An [extension](extensions.md) can provide one or more `theme.<name>` roles. The terminal reads the role metadata, not the function's return value. No terminal or settings grant is needed.

```toml
# sky/extension.toml
name    = "sky"
version = "0.1.0"
about   = "Blue highlights on a light background"
```

```
# sky/main.mevl
use zunk.role

role.provide("theme.sky", fun(_: any) any do
    ret nil
end, {
    base: "light",
    colors: { accent: "#004488", select: "#bfdbf5" }
})
```

Install and approve the extension, then choose `sky` in Settings or use `theme = "sky"` under `[setting.terminal]`.

- **Name:** Use 1 to 64 lowercase ASCII letters, digits, dots, underscores or hyphens after `theme.`. Pick a stable, unique name. Built-in names are reserved.
- **`base`:** Name a built-in theme. Omitted colors follow that theme, including the user's customizations.
- **`colors`:** Override at least one of the fields below with a `#rrggbb` string. The picker skips invalid contributions.

| Fields | Used for |
| --- | --- |
| `text`, `muted`, `accent` | Main text, secondary text and highlights |
| `page`, `panel`, `inset` | Background, menus and code, input and dialogs |
| `person`, `ask` | Your messages and prompts |
| `select`, `marked` | Selected text and the highlighted menu row |
| `good`, `warn`, `bad` | Success, warnings and errors |
| `added`, `removed` | Diff backgrounds behind `good` and `bad` text |
