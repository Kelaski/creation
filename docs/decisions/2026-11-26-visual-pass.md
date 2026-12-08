# Visual pass (sky, time of day, glass, holes, textures) — decisions

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope | Buildings, glass, holes and interior lights in the **small** arena; sky, ground and time of day in **all three** arenas | User, 2026-11-26 (Q1, as recommended): only small has detailed buildings; the sky system is shared | medium/large get detailed buildings |
| Time-of-day model | **One random fixed preset per round** (day, golden hour, overcast, dusk, night); no running cycle in a round | User (Q2): everyone gets the same light all round; cheap; determinism-irrelevant | a running cycle is wanted |
| Who chooses | **Lobby option**, default "Random", plus each preset; the host's choice (or roll) goes to every client at round start | User (Q3) | — |
| Night darkness | **Readable night**: cool moonlight, lit windows, lamps and signs carry the scene; players easy to see | User (Q4): hard-to-see players feel unfair in a movement shooter | — |
| Glass windows | **See-through, blocks players and bullets** (collision unchanged) | User (Q5): keeps fairness checks valid; shattering needs network sync — later | shattering glass is wanted |
| Damage holes | **See-through and shoot-through; collision cut to match.** A hole that opens a new long sightline onto a spawn or zone is shrunk or moved | User (Q6) | — |
| Ground beyond the arena | **Ground to the horizon fading into fog, low hills and fields, and a distant city skyline on the sky.** Reopens `2026-11-16-border-fence.md` "Skybox city: deferred" | User (Q7): the sun needs a real horizon; cheap to draw | — |
| Interior lights | **React to time of day**: off in daylight (shops may keep fluorescents), warm windows at dusk/night, some broken or flickering in run-down buildings | User (Q8) | — |
| Texture variety | Several dirty-wall variants, mixed at random so the repeat doesn't show; every texture audited against its object type, new ones added where needed | User, 2026-11-26 | — |

## Open / deferred
- Running day/night cycle within a round: built, see `2026-12-08-day-night-cycle.md`.
- Shattering glass — later (needs rollback sync).
