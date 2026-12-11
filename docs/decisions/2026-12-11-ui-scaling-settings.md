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
| Settings tabs (Q3) | **General** (toggle crouch, wall run, sprays, debug stats), **Controls**, **Crosshair**, **HUD**, **Video**, **Audio**, like CS2 and Valorant | Today's tabs, tidied | — |
| Settings navigation (Q4) | Top tabs, with **sub-tabs** on the busy ones: Controls (Mouse, Key bindings), HUD (HUD, Minimap), Video (Display, Graphics). A **Reset tab to defaults** button by Back resets the open tab (and its sub-tabs; Controls includes the bindings, Crosshair the crosshair) after a confirmation | A left sidebar; collapsible sections | — |

## Where things went
- Video > Display: display mode, monitor, V-Sync, frame rate limit, FOV, weapon FOV, brightness.
  Video > Graphics: preset, shadows, anti-aliasing, ambient occlusion, bloom, render scale, upscaling.
- HUD > HUD: Menu and HUD size, damage number size, name tag size, speedometer. The minimap preview
  shows only on HUD > Minimap.
- Plain defaults live in `GameSettings.DEFAULTS`; `reset()` and the per-tab reset read them.

## Open / deferred
- The Ready button keeps its text "Ready" (keter wrote "Ready Up" in the order; **assumed** a name, not a relabel).
- keter's own monitor is 1440p: compare scaling screenshots at 1440p against the 1080p baseline.
