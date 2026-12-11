# Lobby ready-up — decisions

Builds on `2026-11-12-steam-networking.md` ("the host decides when everyone's ready" and presses Start). User,
2026-12-03: recommended answer.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What ready does | **Shows only** (auto-start added by `2026-12-09-lobby-auto-start.md`). Every player (the host too) has a Ready toggle; the player list shows Ready / Not ready per player (since 2026-12-11, user: a ready player's name turns green instead of the text) and the room shows "N/M ready" | User (Q3): the host still decides when to start | playtests want a lock or auto-start |
| Start | Always usable by whoever has the host's controls. When not everyone is ready it asks first, naming who isn't ("Start anyway") | Nobody gets dropped into a match by accident; the host isn't held hostage by an AFK player | — |
| When it clears | When the lobby returns after a match; a new joiner arrives not ready. Changing loadout does not clear it | A fresh check before each match; a loadout tweak isn't a reason to un-ready | — |
| Netcode | `lobby_ready` in the roster entry, set only through `Lobby.req_lobby_ready` (host checks it is the sender's own entry, in LOBBY), and sent in the lobby snapshot like everything else | Same host-authoritative path as loadouts and colors; nothing in rollback | — |
| Name | `lobby_ready`, separate from the roster's existing `ready` | `ready` already means "loaded the map" during match start | — |

## Open / deferred
- Mid-match joiners: ready-up is a lobby-phase thing; the Ready button is hidden outside LOBBY.
