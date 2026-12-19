# Telling players apart (colors and name tags) — decisions

Players stay bean bodies until the character pass. User, 2026-12-03: recommended answer.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| How | **A body color per player plus a name tag you see when aiming at them** | User (Q4) | the player character pass |
| Colors | 10 distinct cartoony colors (`PlayerColors.PALETTE`: tomato, sky, mustard, grass, grape, tangerine, teal, bubblegum, ~~cocoa~~ lime since `2026-12-19-player-visibility.md`, chalk) | One per player at the 10-player maximum | — |
| Who picks | **Each player in the lobby** (a swatch row under the player list); no two the same. The host grants a request only when the color is free; a joiner gets the first free one on arrival | User (Q4) | — |
| Remembered | The last pick is saved in `user://player.cfg` (not in headless runs) and asked for when the lobby screen first shows | Like the remembered loadout | — |
| Name tag | Over the head, billboarded, a constant size on screen, in a light tint of the player's color. **Shows only while your crosshair is on the player and nothing blocks the view** (it lingers 0.25 s) | No wallhack; no clutter | — |
| Team modes | Teammates' tags show whenever they are on screen and in the open (`rules.team_of`) | Find your team at a glance | — |
| Hidden players | No tag on a dead player or one under Hider's invisibility | A tag must never give a hidden player away | — |
| Netcode | Color lives in the lobby roster ("color", a palette index) and reaches everyone in the lobby snapshot. Body color and tags are drawn locally from what is on screen; nothing goes into rollback | Render-only rule in `CLAUDE.md` | — |

## Open / deferred
- More than 10 players (not possible today): colors would repeat.
- Tag-mode team tint on bodies: not done; team is shown on the HUD and by tags.
