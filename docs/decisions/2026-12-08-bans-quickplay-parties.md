# Ban lists, quick play, parties — decisions

User, 2026-12-08: picked "Ban lists, parties and matchmaking beyond the lobby browser" from the deferred
list of `2026-11-12-steam-networking.md`. Answered all ten questions with "all recommended".

Already settled, not re-asked: Steam only, the host's PC runs the server process
(`2026-12-02-local-server.md`), no backend of our own, 4 to 10 players, app 480 with the `creation` tag.
With no central server, skill-based queues and global bans are out.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Build order (Q1) | One thread, three PRs in order: bans, quick play, parties | Each piece is testable on its own; bans are the smallest | — |
| What a ban covers (Q2) | **Your personal list**, saved on your PC, applied to every lobby you host | A ban that resets each lobby is just Kick | — |
| Rejected: per-lobby bans | Not used | Forgotten when the lobby closes | — |
| How long (Q3) | **Until you unban**, with a "Banned players" list in the menu to undo it | Simple; always reversible | players ask for timed bans |
| Rejected: timed bans | Not used | More UI for little gain at this scale | — |
| Both ways (Q4) | Lobbies hosted by someone you banned are **hidden from your browser** and skipped by quick play | If you banned someone you likely don't want to land in their game | — |
| Matchmaking (Q5) | **Quick Play button**: joins the best open public lobby (same version, has room, nearest first) | Reuses the browser's data; no population needed | the game has enough players for a queue |
| Rejected: a queue that forms new lobbies | Not used | Needs a steady population to ever fill | — |
| Quick play filters (Q6) | Mode pick (Any, Free-for-all, Tag, Scrapyard), default Any | More filters, fewer matches found | — |
| Nothing found (Q7) | Host a public lobby for you and wait for others | Two people pressing Quick Play end up together | — |
| Start in public lobbies (Q8) | Unchanged: the host presses Start, Ready only shows (`2026-12-03-lobby-ready.md`) | — | playtests with strangers want auto-start |
| Parties (Q9) | A group with a leader that persists across lobbies. When the leader hosts, joins or quick plays, everyone follows. Anyone can leave; if the leader leaves, the next member leads. Runs on a second Steam lobby | What players expect from the word; no backend | — |
| Rejected: "bring my lobby with me" button only | Not used | Not a party; lost on any disconnect | — |
| Party size (Q10) | Up to 4. Quick play only picks lobbies with room for the whole party | A party must fit into someone else's lobby; 10 can just host | — |

## Ban list: how it works (facts, PR 1)

- Keyed by Steam id, with the name at the time of the ban for the list. `BanList` (`net/ban_list.gd`),
  saved to `user://bans.cfg` by the game with the host's controls (never by a headless game).
- The server process is headless and keeps no files: the owner's game sends it the ids
  (`Lobby._req_owner("set_bans", ...)`, owner only) when it gets the controls and on every change.
  The server turns a banned Steam id away in the handshake ("The host has banned you from their
  games.") and removes one already in the room.
- Ban sits next to Kick in the lobby room. A player with no Steam id (local ENet debug) is only kicked.
- The Steam lobby carries its host's Steam id (`host`), so the browser can hide a banned host's lobbies.
  A modified game could lie about it; then the lobby merely shows up.

## Quick play: how it works (facts, PR 2)

- `SteamLobbies.pick_quick` takes the browser's list in its order (friends' lobbies, then Steam's list,
  nearest first) and picks the first on our version, with someone in it and room, in the picked mode,
  not hosted by a banned player. A match in progress counts (drop-in).
- A join that fails moves to the next lobby, up to 3 (`QuickPlay`); then it hosts.
- Hosting for quick play opens the Steam lobby public and sets the mode (`Lobby.set_quick`), without
  touching the privacy remembered for the player's own lobbies.
- Scrapyard joins the mode list by itself once it is in `Lobby.MODES`.

## Parties: how they work (facts, PR 3)

- The party is a second Steam lobby, type invisible (Steam allows one regular lobby plus invisible
  ones per player), tagged `creation-party` so no browser lists it. `Party` (`net/party.gd`) holds the
  rules; `SteamPartyApi` is its only way to Steam, so the rules run headless against a stand-in.
- The leader is the party lobby's owner. Steam hands ownership to the next member when the owner leaves.
- The leader's game writes the game lobby it is in to the party lobby (`go`), once it is in that
  lobby's room. Members whose game is elsewhere join it. A member who can't get in (full, private)
  lands on the menu with the reason and is not pulled again until the leader moves.
- The leader going back to the menu moves nobody: members stay in the game they are in.
- Members can't Host, Browse or Quick play (the leader picks); they can still accept a lobby invite.
- The party strip is on the main menu: members, Invite to party (the first invite starts the party),
  Leave party. Party invites use the same corner card as lobby invites.

## Open / deferred
- Parties are shown on the main menu only, not in the lobby room or in a match.

## Steam test (2026-12-08, two PCs, two accounts)

`tests/tools/steam_party_pair.tscn`, host on the main PC and friend on the second: both PASS. Shown on
real Steam: a player is in a game lobby and a party lobby at once; a party invite arrives in the game
as a party's; the member is told to follow and joins the game lobby while staying in the party; the
game lobby is listed with its host's Steam id (so a ban hides it and quick play can pick it) and still
shows as a friend's lobby; the party passes to the next member when its leader leaves.

Not run on Steam yet: a ban, quick play and a party follow through the full game (menus, server
process). Those paths run over ENet in the headless and net checks.
- Steam's own block list is not read; only this game's ban list counts.
- A banned player can still enter the Steam lobby (Steam has no lobby kick); they never reach the game.
