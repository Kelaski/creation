# Ability effects (Warp, Phantom, Hider, Interlink) and sound gaps — decisions

Follows `2026-12-04-ability-models.md` (Open / deferred: "Warp, Phantom, Hider and Interlink visuals: the effects pass") and `2026-12-04-hud-sounds-minimap.md` (placeholder sounds). Planned in the project's spec "Spec: ability effects and sounds", 2026-12-05. User, 2026-12-05: resume and build it. Rows marked **assumed** were open questions in the spec: best guesses, easy to change.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Warp | Others see a **violet afterimage** of the body where they blinked from, a **streak** to where they landed and a **ring** bursting there (0.3 to 0.45 s). Your own screen gets a 0.3 s burst of violet speed lines (`AbilityFx`, `AbilityScreenFx`). The blink is found as the drawn body jumping 1.5 m to (dist + 1) m in one frame within 0.5 s of a Warp use (RemoteView draws others late, so the use comes first); never for a respawn | Where they came from and went, at a glance, without blinding anyone | — |
| Phantom | A **mint ghost glow** over the body (`phantom.gdshader`, additive rim and bands, a material overlay) with wisps trailing off it; **red and throbbing while stuck** in something. Your screen: a wavering mint edge, red when stuck. The body is not made see-through | See-through would read like Hider and make a phaser harder to spot | — |
| Hider | A **cartoon smoke puff** where a player vanishes and where they reappear, seen by others (not on death, never in your own face). Your screen: a faint smoky edge. Body opacity unchanged | A tell at the moment of choice only; hidden players stay as hard to see as before | **assumed**: the spec asked whether the puff gives too much away. Change to no puff, or a puff only on reappearing, if it does |
| Interlink | A **gold cord** chest to chest, beads of light running along it within the link's reach (sharing), dim and slow past it, gone the moment the link breaks; a gold ring round both and a chime as the link is made (`LinkBeams`). **Everyone sees it** | Matches "a fair tell for enemies" (`2026-12-04-ability-models.md`) | **assumed**: the spec asked whether enemies should see it or only the linked team |
| Interlink networking | The host sends who is linked with whom in a render-only RPC (`Combat._ev_link_view`, `Combat.link_view`); a cord shows only while the user's own rewound `link_on` holds. Late joiners don't see links made before they joined | CLAUDE.md: render-only stays out of rollback. The partner's id in `AbilitySlots` would have been new rollback state | late joiners should see existing links |
| Colors | Warp violet, Phantom mint (red stuck), Hider slate gray, Interlink gold | The per-ability accent rule | — |
| Sounds | Warp gets its own **blink** zap (respawning keeps "warp"; they shared one); a **buzz** when Phantom gets stuck; a **chime** when the host makes a link; your own only: **Reloader** refilling, **Cooldown Kill** cutting your cooldown, each **Killstreak** stack (higher per stack). Synthesized in `Sfx`, leveled by its groups (abilities -16, cues -25) | Fills the gaps; stat passives have no moment to mark | the ElevenLabs pass; Blast Shield wants a sound (needs a host hit event) |

## Open / deferred
- Late joiners don't see Interlink cords made before they joined.
- Blast Shield has no sound.
- Real sounds (ElevenLabs): still deferred.
