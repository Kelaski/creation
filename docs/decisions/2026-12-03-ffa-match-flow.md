# Free-for-all match flow — decisions

Builds on `2026-11-12-steam-networking.md` ("Free-for-all end": first to the kill target, default 20,
host-set; 10 s end screen; back to the lobby; self-kills don't count). Not re-asked here.
Confirms two assumptions from `2026-11-11-combat.md` (UAV and Interlink in free-for-all).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | Free-for-all match-flow polish only (time limit, start countdown, scores on screen). No new mode | Tag already covers teams; a good free-for-all loop is what friend playtests need | a team deathmatch is wanted |
| Time limit | First to 20 kills **within 10 minutes**. The host sets both the kill target and the limit in the lobby | User decision, 2026-12-03 | playtests |
| Time-limit setting | 1–30 min, plus "No limit" (today's behavior), next to the kill target in the lobby | Keeps the uncapped match available | — |
| Time runs out | Most kills wins. Tied lead: **overtime**, where the next kill by one of the tied leaders wins | Always one winner, like tag's overtime | — |
| Match start | 3 s frozen countdown, as tag's PREROUND: you can look around but not move, and nobody takes damage | Fair start; covers players loading in | — |
| Mid-match joiners | Start at 0 kills and spawn at once at the spawn farthest from enemies | Simplest; matches tag's drop-in rule | — |
| Top-of-screen bar | CS2-deathmatch style (user's screenshot): the timer at the top center, with a small "First to N" under it. Below that, a row of player tiles sorted by kills, each tile showing the player's picture with their kill count underneath. Your own tile is underlined | User decision, 2026-12-03 | HUD/UI pass restyles it |
| Tile picture | The player's Steam avatar. When there isn't one (local ENet test runs), a colored tile with the player's initial | Matches the screenshot; the fallback covers tests | — |
| Dead players | Their tile is dimmed until they respawn | Shows who's out of the fight at no extra cost | — |
| Scoreboard | Hold Tab: name, kills, deaths, ping. Free-for-all is sorted by kills, then fewer deaths. Tag uses the same columns, grouped under each team with its round score. The end screen shows the final scoreboard under the winner | One scoreboard for both modes, mid-match and at the end | — |
| UAV and Interlink in free-for-all | **Confirmed**: UAV reveals everyone; Interlink isn't available | No allies to link with | — |
| Respawn time | **3 s** in free-for-all (`FfaRules.RESPAWN_TIME`). Tag keeps TagRush's 6 s (+1 s for the holding team). The loadout screen can still hold a respawn | User decision, 2026-12-05: TagRush's 6 s was tuned for tag's team rounds and left free-for-all players watching the death screen | playtests |

## Open / deferred
- Tag mode's top bar stays as it is (round timer and team scores).
- Exact tile size, colors and layout: the HUD/UI pass, not a grill decision.
