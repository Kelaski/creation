# Training, a tidier lobby and the news window — decisions

keter, 2026-12-11: "the lobby menu is getting quite cluttered so look into cleaning it up and organizing
it. Add a training option to the main menu which opens up a local lobby for only the player so they can
mess around without needing steam open. [...] On the main menu add a news section that takes up a little
window on the top right of the screen, which will display patch notes and future changes."
Grilled the same day; keter: "1. Recommended 2. For now use standing target dummies 3. reccommended
4. recommended".

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Lobby layout (Q1) | Players and your color on the left, loadout on the right. Match settings fold into **one summary line**; the host's **Change** button opens them in a panel grouped **Mode, Map, Rules, Privacy** | Tabs (Players / Match / Loadout): they hide who is ready while you pick a loadout | more settings than the panel holds |
| Training targets (Q2) | **Standing target dummies, "for now"** | Bots (`PR 80`): they can come later | bots are merged |
| Training rules (Q3) | A solo lobby: pick a map and loadout, Start. **No kill target, no time limit, loadout changes any time**, alive too | Normal match rules | — |
| News source (Q4) | **GitHub, read once per launch**: patch notes from the published releases, "Coming next" from the "Release notes" sections of the PRs merged to main since the last release (user, 2026-12-11; it was `unreleased.md`, which is now only written at release time). Offline: the notes packed with the build | A hand-written news file (one more thing to keep up) | — |

## Lobby follow-ups (user, 2026-12-11)
- The loadout side is wider with smaller buttons and text, so every option shows at 1080p (in matches too).
- Kick and Ban sit in a small dropdown at the end of a player's card.
- A ready player's name is green; the Ready / Not ready label is gone.
- The bots' number and level have their own section in the Change panel, and the match line shows them.
- With the day/night cycle on, the match line says "Random start time": the pick is only where the clock starts.

## How it is built
- **Training session**: the game hosts itself over ENet bound to `127.0.0.1` on a free port, refusing
  every connection (`NetSession.host_training`). Rejected: `OfflineMultiplayerPeer`, which netfox's
  clock doesn't start on, and a server process (nobody joins). `2026-12-02-local-server.md` still holds:
  release builds take no joins outside Steam.
- **Training mode** (`Lobby.TRAINING`) is not in `Lobby.MODES`, so no lobby, browser or quick play can
  pick it.
- **Dummies**: on the player's own hitboxes (`PlayerHitboxes`), so practice carries over; 100 health,
  knocked flat and back up 2 s later. They are `CombatTargets`, as Scrapyard's robots are. Kills count on
  the scoreboard and refresh on-kill passives. Spread over the map's spawn field, and respawns keep clear
  of them.
- **Bat**: `CombatTargets.box` is new, so the bat hits dummies.

## Open / deferred
- The bat does not hit Scrapyard's robots (it only ever tested players). Not changed here.
- Ready is hidden in Training: Start starts at once (**assumed**).
- 10 dummies, 2 s down (**assumed**); tuned on `TrainingMatch`.
