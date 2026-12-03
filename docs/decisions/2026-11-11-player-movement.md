# Player movement — decisions

Source project for movement and ability code: `~\Documents\TagRush` (Godot 4.7, typed GDScript, already on Steam).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| First system | Player movement controller | Abilities, weapons and level scale are all tuned around movement | — |
| Scope | Base that other systems build on | Abilities hook into it from day one | — |
| Dimension / language | 3D, typed GDScript, Godot 4.7 + Jolt | CLAUDE.md | — |
| Player body | `CharacterBody3D`, movement worked out in code | Has to replay deterministically from inputs for prediction | — |
| Mode | Online only over Steam, no single player | User | — |
| Hosting | One player hosts from a Steam lobby (listen server) | No server costs; a host that decides from day one lets dedicated servers come later | dedicated servers are wanted |
| Who plays together | Strangers matched together; friends can party up | User | — |
| Players per match | 4–10 | User | matches grow past 10 |
| Authority | Host decides movement; each player predicts their own movement, and the host corrects it | Strangers play together. **Changes TagRush's model**, where each player decided their own movement and the host only checked speeds | — |
| Prediction framework | **netfox** addon (rollback, tick loop, input sync, interpolation) over the Steam peer | User picked it over writing our own step function and netcode, and over node states + `MultiplayerSynchronizer` | netfox falls behind Godot releases, or blocks grapple/teleport rollback |
| Tick rate | ~~60 Hz fixed physics tick~~ **128 Hz** since 2026-12-02 (user), see `2026-12-02-tickrate-128.md` | Affordable for a home host at 4–10 players | bandwidth trouble at 10 players |
| Other players on screen | Shown slightly in the past, smoothed between snapshots | Standard method; hides jitter | — |
| Transport | GodotSteam (GDExtension) + `SteamMultiplayerPeer` through Steam's relay; ENet on localhost in debug builds | Carried over from TagRush `net.gd` | — |
| Feel | Same as TagRush: every tuning number kept as it was | User: "answered by Q4", the feel comes from the old code | after playtests in the new project |
| Feel vs. multiplayer | Restructure for multiplayer; keep the numbers; compare side by side with TagRush | User | — |
| Structure | Composition: split TagRush's 6-level `PlayerState → … → Player` chain into components. Movement reads an input object, not `Input`; sound and visual effects react to signals instead of being called from movement steps | CLAUDE.md composition rule; prediction needs input and state as data | — |
| Core movement (everyone) | Sprint (the default pace), jump, crouch, slide, air-strafe, bunny-hop (land grace), wall-run, wall jump with fatigue, mantle | TagRush's split | — |
| Abilities (loadout) | Grapple, double jump, rocket jump, Phantom, Warp, Magnet; split into active/passive as in TagRush | TagRush's split; "all of TagRush's movement comes over" | — |
| Map movement objects | Bounce pads (one-way, launch at √2 × jump speed) | All TagRush movement comes over | — |
| Player vs. player collision | None: players pass through everyone, enemies included | Body-blocking causes the worst rollback prediction errors and snags fast movement | TF2-style enemy blocking is wanted |
| Movement events (sounds/animation) | Counters in the state that rolls back (`jump_count`, `land_count`, …); `PlayerEvents` turns their changes into signals once per frame | Works the same for your own player and others' players (whose state netfox just applies); replays never fire twice | — |
| Input broadcast | Off: inputs go only to the host; other players' positions come from the host's state | Bandwidth | other players need predicting locally |
| Dash | **Not added** | User decision; TagRush never had one | a dash is wanted later |
| Grapple input | **Hold** the ability key: letting go ends the grapple (on the rope, or cancels a flying hook with the miss cooldown). Jumping still lets go too | User decision, 2026-11-12 (TagRush: press once, jump to let go) | — |

## Open / deferred
- Lobby and matchmaking flow (parties, how strangers find lobbies, what happens when the host leaves): its own grill, not movement.
- Ability system details (number of slots, cooldown UI, ability data format): its own grill. TagRush uses addon `Resource`s with active/passive slots as the starting point.
- Lag compensation for hits: belongs to the weapons grill.
- Moving doors will cause occasional prediction corrections; accepted for now.
