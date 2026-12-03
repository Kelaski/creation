# Steam networking and lobbies — decisions

Builds on `2026-11-11-player-movement.md`. Already settled there, not re-asked:
- Online only over Steam.
- One player hosts from a Steam lobby (listen server).
- netfox over the Steam peer.
- Transport is GodotSteam `SteamMultiplayerPeer` through Steam's relay, with ENet on localhost in debug builds.
- 4–10 players.

Reopens one row of `2026-11-12-tag-mode.md` ("After MATCH_END", see below).
Source project: `~\Documents\TagRush\scripts\autoload\net.gd` (read-only).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | Steam transport **plus** the lobby flow, with a bare-bones lobby screen now: host, browse, join, player list, mode pick, loadout pick, Start. Styling waits for the HUD/UI pass | Playtesting with friends needs a way to find and enter a lobby | HUD/UI pass restyles it |
| App id | Valve's shared test app **480** (Spacewar). Lobbies carry a `game` tag for this project and the browser filters on it, as TagRush does | Works today, no cost; switching is one constant | the game gets its own Steamworks app |
| Finding a lobby | All three TagRush ways: Steam invite, the friends-list "Join Game" (including a `+connect_lobby <id>` launch), and a server browser of open lobbies. The host picks **Public / Friends only / Invite only** | Working TagRush code; the browser allows tests with strangers | — |
| Host leaves | The match ends; everyone returns to the menu with "Lost connection to the host" (TagRush) | Host migration would mean moving rollback history, combat and tag state mid-game | dedicated servers |
| Player names | Steam persona names (sanitized, as TagRush) in the lobby list, kill feed and tag announcements. Local ENet debug falls back to "Player N" | Replaces the peer-id placeholders | — |
| Lobby → match | The lobby is a waiting room: player list, host picks the mode (free-for-all or tag) and presses Start. Players can still join a match in progress (tag mode's drop-in rule) | Replaces `--mode`; the host decides when everyone's ready | — |
| After MATCH_END | **Reopens the tag-mode row** ("a new match starts automatically … until a lobby exists"). After the 10 s end screen everyone returns to the lobby, where the host can change mode and Start again | That row was explicitly temporary until a lobby existed | — |
| Loadouts | Each player picks their own weapon, active and passive in the lobby. Every option in each category is listed out and visible (not dropdowns). The host validates the picks. The full loadout screen comes later | Real matches need per-player loadouts, and joiners over Steam can't pass launch flags. User asked for listed options | the loadout screen / HUD-UI pass |
| Version check | The host turns away joiners whose game version differs, with a message (TagRush) | Strangers on old builds would desync confusingly | — |
| Moderation | The host has a Kick button. No ban list yet | Enough for playtests | public release |
| Real-internet testing | The user's PC plus a friend on their own connection. Local two-window tests stay on ENet, since Steam allows one copy per account | User decision | — |
| Free-for-all end | First player to the **kill target** wins (default 20; the host can change it in the lobby). Then a 10 s end screen showing the winner, then everyone returns to the lobby. Self-kills don't count | User decision, 2026-11-12. Settles the free-for-all win condition the combat record deferred | playtests |
| Debug path (fact) | `--host` / `--join=<ip>` / `--port` keep running ENet locally, in debug builds and in every headless net check. Steam can't run in that harness | Steam's one copy per account; tests need two instances | — |
| ↳ 2026-12-02 | Release builds now ignore the ENet flags, and Host runs a separate server process: `2026-12-02-local-server.md` | User: Steam only | — |

## Open / deferred
- **Assumed:** the lobby's privacy choice is remembered for next time, defaulting to Friends only.
- **Assumed:** a player joining a lobby whose match is in progress sees the lobby screen, picks a loadout, then enters with a Join button.
- **Assumed:** the lobby filter tag value is the project's name (`creation`).
- Loadout changes while dead or mid-match: the later loadout-screen pass (as in the combat record).
- Ban lists, parties, matchmaking beyond the browser: later.
- The ENet throttle fix (`docs/notes/netfox-api.md`) must be rechecked for `SteamMultiplayerPeer`: netfox sends inputs and states unreliably. Steam peers now send without Nagle batching (`2026-12-02-lobby-stutter-linux-settings.md`).
- **Assumed:** a tie on the kill target can't happen (kills land one at a time on the host), so the first to reach it wins.
