# HUD and menu restyle — decisions

The restyle `2026-12-02-settings-pause.md` deferred ("every menu at once"). User, 2026-12-03: all recommended answers.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Palette | **Warm tan**: cream panels (`#efe2c4`) with thick dark-brown rims and rounded corners, dark-brown buttons that turn orange on hover, gold headings; red and blue stay for teams and health | User (Q1) | — |
| Font | **Lilita One** (SIL OFL, `assets/fonts/` with its licence) for titles, headings, buttons, tabs and HUD numbers; body text keeps Godot's default font | User (Q2) | localisation needs other scripts |
| One theme | `ui/theme/game_theme.tres`, merged into Godot's default theme at startup (`GameTheme.install()`, called by Main and PlayerHud) | Every screen and the HUD sit under CanvasLayers, which stop theme inheritance; merging reaches them all with one call. The `gui/theme/custom` setting would mean editing `project.godot` | — |
| Text colour | Dark brown on the cream panels. Over the 3D world, the HUD gets `hud_theme.tres` (outlined cream text) on each of its root Controls | Cream text on cream panels was hard to read | — |
| Type variations | `TitleLabel` (big gold display text), `HeaderLabel` (screen headings), `HudLabel` (outlined HUD numbers), `HudPanel` (dark see-through HUD box) | Scenes pick a look by name instead of overriding fonts one by one | — |
| Backdrop | Screens outside a match (main menu, browser, connecting, lobby, loading) draw `MenuBackdrop`: a dusk gradient with slow diagonal stripes, drawn in code | No texture to make; looks warm, not flat grey | a 3D menu scene is wanted |
| HUD layout | TF2-style corners: health bottom-left (red cross, big number, bar from gold to red as health drops), ammo bottom-right (big count over the magazine size, reload bar); scoreboard in a `HudPanel` | User asked for TF2's look | — |
| Checkboxes, slider knobs | Drawn in code at startup (chunky square, round knob) | No image assets to import | — |

## Open / deferred
- The scope overlay, hit marker, damage numbers and kill-feed colours are unchanged (they already read well over the world).
- Crosshair: its own feature (`2026-12-03-crosshair.md`).
