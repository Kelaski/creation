# Lobby auto-start — decisions

Revisits the "What ready does: shows only" row of `2026-12-03-lobby-ready.md` (its "revisit when playtests
want a lock or auto-start"). User, 2026-12-09: when every player in the lobby is ready, show a 5 s
countdown and start the match on its own; host-authoritative; cancel when someone un-readies or joins or leaves.
Everything else in the ready-up decisions stands (Start still works, ready clears after a match).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Trigger | Every player in the lobby ready, **at least 2 players** (`Lobby.AUTO_START_MIN_PLAYERS`) | A solo host readying up while waiting for friends shouldn't be dropped into an empty match; alone, Start still plays (recommended answer) | the user wants solo auto-start |
| Countdown | **5 s** (`Lobby.auto_start_seconds`), shown in place of the "N/M READY" count as "STARTING IN 5..1"; then the host calls `start_match()` | User | playtests |
| Cancels | Someone un-readies; someone joins (they arrive not ready); the match starts | User | — |
| Starts over | Someone leaves while the rest are ready; the host changes a match setting (mode, map, time of day, cycle, kill target, time limit, shuffle, quick play). A loadout or color change, or privacy, keeps it going | Nobody is surprised by a last-second change | — |
| Start button | Still starts at once during the countdown (and still asks first when not everyone is ready) | The host isn't made to wait | — |
| Netcode | The host's `Lobby.countdown` (seconds left) is the truth and rides in the lobby snapshot; clients count their copy down between snapshots for the screen, clamped to 30 s. Nothing in rollback | Same host-authoritative snapshot path as ready-up | — |
