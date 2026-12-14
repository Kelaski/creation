# Online play, Steam and audio against common practice — decisions

keter, 2026-12-13, in the project review. Round 7 answers: "All recommended, but lets still keep
ElevenLabs sounds on the side for now". Nothing here changes code today.

Big studios rent dedicated servers and run anti-cheat; for a game played among friends, host-run
matches over Steam are the usual indie choice, and this project already runs the match as its own
server process on the host's PC (`2026-12-02-local-server.md`).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Servers | **Host-run matches stay.** Rejected: rented dedicated servers (a monthly cost and operations work) | keter (recommended) | the game goes public |
| Steam app | **Stay on Valve's shared test app (480) until keter decides to release publicly**, then get the game its own app (Valve charges $100 per app, with a 30-day wait before release). With its own app, Steam would deliver updates and the dev channel, replacing the in-game updater and the GitHub download step | keter (recommended) | keter decides to release publicly |
| Anti-cheat | **None beyond the host deciding hits.** Rejected: a third-party anti-cheat now (complicates every build for a problem friends-only lobbies do not have) | keter (recommended) | public release |
| Audio | **One dedicated audio pass after the art and HUD work**: a sound style to match the art (worn, mechanical, punchy), per-surface footsteps, muffling through walls, and one sound list file naming every sound and its source so sounds can be regenerated or swapped without touching code. Rejected: replacing sounds piecemeal as features land | keter (recommended) | — |
| ElevenLabs | **Set aside for now**: the placeholder sounds stay until keter says otherwise; the source of the real sounds is chosen when the audio pass starts | keter: "lets still keep ElevenLabs sounds on the side for now" | the audio pass starts |

## Kept as it is
- 128 Hz, host-decided hits with a capped rewind, the match ending when the host leaves (`2026-11-12-steam-networking.md`, `2026-12-02-tickrate-128.md`, `2026-11-11-combat.md`).
