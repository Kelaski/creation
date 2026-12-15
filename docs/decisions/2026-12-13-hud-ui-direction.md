# HUD and menu direction — decisions

keter, 2026-12-13, in the project review: the HUD and UI "need a redesign to better match the games
upcoming art change" (`2026-12-13-art-direction.md`). Six sketches were shown at 1920x1080
(`tests/tools/look_test/hud_mock.tscn`). The first three (today's dark glass, painted scrap signs,
neon tubes) were turned down: "very cartoony. I want it to be clean, gritty, and not take up lots of
space. maybe centralize the bottom hud elements to be in the bottom middle of the screen." Of the
next three keter picked the worn strip and shaped it over two rounds ("Looks good"). The parts left open then were picked on 2026-12-15 (second table).

**Replaces the look, the HUD layout and the font row of `2026-12-03-ui-modern.md`**; that file's
theme-in-code, UI scale, ability feedback and crosshair editor rows stand. Nothing here is built yet.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Style | **Clean, gritty, compact: scuffed dark steel.** Dark, slightly see-through steel with cut corners, a thin pale edge line, faint scratches, a rust-worn edge and a small hazard-stripe tick. The grit is texture on a clean shape. Bone-colored numbers, muted gray labels, one muted orange accent; red, green and blue only for meaning. Rejected: today's dark glass + amber (a modern tactical look, not this town), painted scrap-sign plates and neon-tube numbers (too cartoony), bare numbers with no backing (lost against the brighter lighting) | keter | — |
| Layout | **One bar at the bottom middle** holds health, the ability and ammo, as Valorant groups them. Health on the left (big number, "HP", a segmented bar); the active ability's icon in the middle; the weapon's name, then the big magazine count and the small magazine size on the right. Replaces health bottom-left and ammo bottom-right | keter: "centralize the bottom hud elements" | — |
| Ability | **An icon per ability in the middle of the bar**, its key on a corner tag, a shaded band draining as the cooldown runs. **The active's name above the icon, the passive's name and count directly under it** (below the bar) | keter: "ability names, ability icon in the center"; "put the passive name under the active icon" | — |
| Weapon name | **In the bar, left of the ammo count** | keter: "use the empty space on the left of the Ammo count" | — |
| Size | The bar is **about a quarter of the screen's width** (about 500 px at 1080p); the HUD size slider makes it bigger. Rejected: smaller (health hard to read in a fight) | keter (recommended) | — |
| Minimap, timer, kill feed | A smaller minimap with a thin ring and tick marks; the timer and kill feed as plain text with a soft shadow, no panels | Shown in the picked sketch | — |
| Menus | **The same scuffed-steel look** (dark steel panels, thin lines, the muted orange accent) **over a live view of the small map**, replacing the flat dark backdrop. Rejected: a separate menu style | keter (recommended); the consistency rule | — |
| Fonts | Barlow Condensed stays for numbers and body text. **Other fonts may be used wherever needed, as long as they fit the style** (free licenses, kept in `assets/fonts/` with their license) | keter: "Different fonts can be used for anything needed, as long as it fits the style" | — |
| Baseline | Designed, tested and screenshotted at 1920x1080 | Project rule | — |

## Picks for the build (keter, 2026-12-15: "go all recommended")

Sketches: `tests/tools/look_test/interface_sketch.tscn`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Main menu layout | **One steel column on the left** (title, list, party) over a street-level view of the square, the news window top right. Keeps the list of `2026-12-08-main-menu-play.md`. Rejected: a button bar at the bottom middle (the Play list is cramped in it); loose plates over a bird's-eye view (text harder to read) | keter (recommended) | — |
| Ability icons | **Solid stencil shapes** in bone, one drawn by hand per active ability. Orange stays free to mean "running". Rejected: thin lines (weak at 52 px); two-tone with an orange part (clashes with the running state) | keter (recommended) | — |
| Low health | The number, the segments and the bar's edge line turn **red** | keter (recommended) | — |
| Reload | An **orange fill runs left to right across the ammo side** | keter (recommended) | — |
| Ability states | Cooling: a **dark band drains** and the seconds left sit over the icon. Running: the slot and its frame turn **orange** and the band **empties** with the time left. **Replaces the counter-clockwise fill of `2026-12-04-hud-sounds-minimap.md`**; the push, shake, UAV wave and Interlink tether stay | keter (recommended) | — |
| Kill | The bar's edge line **flashes orange** and the passive's count pops | keter (recommended); the calmer option was no flash | it distracts in fights |
| Menu map | The small map **live, always at dusk, a slow camera drifting between a few street spots**. The statue is shown from its front (keter, 2026-12-15). Rejected: one still camera; the time of day changing in the menu | keter (recommended): the neon looks best and text stays readable | — |
| Menu map on weak PCs | The **Low preset shows a still picture** instead, and so does every screen until the map has loaded. The game takes that picture itself and keeps it in the player's folder (`user://menu_still_*.jpg`), and takes a new one for each game version; the very first start shows a plain steel gradient for about two seconds | keter (recommended) | — |

## Open / deferred
- Tag mode, Scrapyard and free-for-all HUD pieces, the scoreboard, death screen and loadout screen take the same look; keter sees pictures before testing.
