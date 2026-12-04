# Death screen — decisions

User, 2026-12-04: "When a player dies, show who killed them and with what weapon, a respawn timer, what health the enemy had at the time they killed you, a red vignette over the screen, and that they can open their loadout with their respective keybind."

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The killer's health | **Sent by the host with the death** (`Combat._ev_died`'s `killer_hp`, `killer_max`): the host's own number as the kill lands, before the kill's heal (which starts 0.3 s later). Rejected: reading the killer's health on the victim's game, which can be a heal or a hit early or late | The host decides health, so its number is the true one | — |
| How it reaches the HUD | `Combat.died(info)` on every game; the HUD's `DeathScreen` shows it only for you. Render-only: nothing goes back into the rollback state | Same pattern as the kill feed | — |
| What it shows | On a glass panel (the menus' style) under the crosshair, top to bottom: "Respawn in 3.7" counting down (then "Respawning..." while the loadout screen holds it), "Killed by NAME with the WEAPON (headshot)", "They had 63 / 150 health" with a red bar, "Press B to change your loadout" with the key as bound now ("Bind Loadout in Settings..." if unbound). Killing yourself: "You killed yourself", no health; no killer: "You died" | User (panel, timer on top, smaller, 2026-12-04); wording **assumed** | playtests |
| Vignette | Red round the edges (a light tint in the middle), fading in and out over 0.25 s, like the Bubble's | User; strength **assumed** | it reads too strong or faint |
| When it goes | Once the respawn time is up **and** you're alive again (so a respawn the loadout screen holds keeps it up) | — | — |
| Countdown | Counted on your own game from the death's respawn time; it can be off by your ping | Render-only, no extra messages | it needs to be exact |
