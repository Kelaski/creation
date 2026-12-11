# Lobby layout, UI scaling and the settings menu — decisions

keter, 2026-12-11: move the Match settings bar under the players and loadout, make its left side a
"Match Settings" button, reorder the ready bar, make the UI scale better with resolution, and
reorganize the cluttered settings menu. Grilled the same day; keter: "all recommended".
**Revises the "UI scale" row of `2026-12-03-ui-modern.md`** (the UI grew slower than the window).

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Lobby layout (asked directly) | Players and loadout on top, then the match bar (a **Match Settings** button, then the one-line summary), then the action bar: **Leave, Settings, Invite friends, space, Dev Balancing, Join match, Ready, Start**. Everyone sees Match Settings; only the host in LOBBY can open it, others get a tooltip saying why | — | — |
| Scaling rule (Q1) | **Proportional to the window height** ("shortest side" in Unreal, Canvas Scaler matched to height in Unity): the UI covers the same share of the screen at every resolution. At 1080p the canvas-to-window scale is **x1.2** (keter, 2026-12-11: "scaled down a bit"; it was x1.36), 1440p x1.6, 4K x2.4. Set through `Window.content_scale_factor` on the `canvas_items` / `expand` stretch (`GameSettings.ui_scale_for`) | The old slower-than-window growth (UI shrank in share on big monitors); a fixed pixel size (tiny at 4K) | text reads too big or small at some size |
| Size slider (Q1) | "Menu and HUD size" goes down to **50%**. Its top stays **125%**: the layouts need at least 1152 x 648 of canvas, which caps the UI at about 123% on any 16:9 screen, so a higher top would do nothing (assumed; keter was offered 150%) | 150% top | the layouts are made to fit a smaller canvas |
| Ultrawide (Q2) | **Menus stay in a centered 16:9 area** (main menu, browser, lobby; centered panels already are) with the backdrop still filling the screen (`MenuFrame`). The HUD anchors to the real screen edges | Stretching menus to the full width | — |
| Settings tabs (Q3) | **General** (toggle crouch, wall run, sprays, debug stats), **Controls**, **Crosshair**, **HUD** (renamed **Interface** the same day), **Video**, **Audio**, like CS2 and Valorant | Today's tabs, tidied | — |
| Settings navigation (Q4) | Top tabs, with **sub-tabs** on the busy ones: Controls (Mouse, Key bindings), HUD (HUD, Minimap), Video (Display, Graphics). A **Reset tab to defaults** button by Back resets the open tab (and its sub-tabs; Controls includes the bindings, Crosshair the crosshair) after a confirmation | A left sidebar; collapsible sections | — |

## Per-screen sizes (keter, 2026-12-11: "the overall options should be scaled down a bit [...] add a scaling slider for each menu"; "all recommended")

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Default size | About 12% smaller: 1080p x1.2 instead of x1.36 | — | — |
| How sliders combine (Q1) | One **Overall size** slider plus one per screen: **Main menu and pause menu** (also the server browser), **Lobby**, **Settings**, **Loadout picker (in a match)**, **Scoreboard**, **HUD**. Each multiplies the overall size | Per-screen sliders only | — |
| Range (Q2) | **50 to 150%** per screen; a screen stops growing once its 16:9 area would have less than 1152 x 648 of room (`MenuFrame.scale_for`) | 75 to 125% | — |
| Where (Q3) | A **Sizes** sub-tab; the HUD tab is renamed **Interface** (HUD, Minimap, Sizes) | A Sizes section on General | — |
| How it is built | Menu screens: `MenuFrame.attach(screen, full, setting)` scales the screen root and sizes it to cover the window, checked every frame. HUD: each panel (health, ammo, ability bar, kill feed, speedometer, FFA bar, tag texts) grows around the corner it is pinned to; the scoreboard has its own size. Not scaled by HUD size: crosshair, minimap, damage numbers, name tags (they have their own sizes). Saved under `[interface]` in `settings.cfg` | — | — |

- Video > Display: display mode, monitor, V-Sync, frame rate limit, FOV, weapon FOV, brightness.
  Video > Graphics: preset, shadows, anti-aliasing, ambient occlusion, bloom, render scale, upscaling.
- HUD > HUD: Menu and HUD size, damage number size, name tag size, speedometer. The minimap preview
  shows only on HUD > Minimap.
- Plain defaults live in `GameSettings.DEFAULTS`; `reset()` and the per-tab reset read them.

## Open / deferred
- The Ready button keeps its text "Ready" (keter wrote "Ready Up" in the order; **assumed** a name, not a relabel).
- keter's own monitor is 1440p: compare scaling screenshots at 1440p against the 1080p baseline.
