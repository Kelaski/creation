# Loadout screen — decisions

Builds on `2026-11-11-combat.md` (one weapon per player, it sets max health), `2026-11-12-steam-networking.md`
(per-player weapon, active and passive picked in the lobby from listed options, host validates) and
`2026-11-12-tag-mode.md` (TagRush's respawn hold deferred to here).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Screens | One loadout screen, used in the lobby and in a match; it replaces the lobby's current picker. Plain style for now | One thing to learn and maintain; menus are restyled together later (`2026-12-02-settings-pause.md`) | the menu restyle pass |
| Changing mid-match | Only while dead (TagRush). The pick applies to the respawn being waited on | User's choice: no loadout planning while alive | playtests want changes while alive |
| Respawn hold | While the screen is open, a dead player's respawn waits until it closes; the timer keeps counting, so closing after it ran out respawns at once (TagRush `set_respawn_hold`) | Never dropped into a fight mid-choice | holding is abused to time spawns |
| What each option shows | Name, a one-line description and key numbers (weapon: health, damage, fire rate; ability: cooldown) | Friends new to the game can pick without asking | — |
| Remembered loadout | The last loadout is saved locally and preselected next time | No re-picking each session | — |
| Open key | **B**, rebindable like the other actions; only opens while dead | CS buy-menu habit; free of F, movement and ability keys | — |
| Self-kill | **Back in dev builds only, 2026-12-09** (keter), behind the same gate as Dev Balancing (`DevBalance.enabled`): K and the pause menu button, a live build shows neither and its host refuses the request. Live: **Removed 2026-12-08** (keter: "disable the ability to suicide"): no key, no pause menu button, no host request. Was: **K** (rebindable) and the pause menu's Kill yourself. The host decides it: a suicide with no credit, only while alive and while combat is live (not tag's countdown or between rounds); an Interlink partner dies too, as with any death | User asked; makes the loadout screen reachable without being shot. Planned in `2026-11-12-tag-mode.md`'s phase gates | griefing a linked partner matters |

## Open / deferred
- Built on `feature/net-linux-settings` (it changes the lobby and main menu code this touches); merge order follows from that.
