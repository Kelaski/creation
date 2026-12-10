# Small map total redesign — decisions

keter, 2026-12-10: "I want a small map total redesign": every building unique, the area in and
around the buildings developed, no texture, prop, placement or alignment issues, no asset reused
unless reuse is its purpose (class desks yes, building signs no), a map that flows, lights that
pop and really come from their fixtures. And: "I want this to feel like a real abandoned city,
make sure buildings have their proper destruction like open windows, destroyed corners, caved in
roofs, and so on."

**Reopens** `2026-11-18-building-models.md` rows "Scope and order" (the small roster) and
"Building signs" (shared carriers with editable text), and `2026-11-26-visual-pass.md` row
"Interior lights" (off in daylight).

Stands: the 39 m arena, border ring and fence; every building enterable; ~4 m storeys; holes open
into lit interiors; glass blocks players and bullets; labeled rooms and windows; the map fairness
rules; lights out of rollback; generators only.

## Round 1 (2026-12-10)

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Scope (Q1) | **C: new buildings, a new street layout and building positions, and a new roster** (building types may be swapped). Rejected by keter: keeping the six types and road skeleton (recommended), or new layout with the same roster | keter's pick: a total redesign | — |
| Unique signs (Q2) | **A: a one-of-a-kind modeled sign per small-map building, built in that building's own generator. Medium and large get a quick fix now: every building gets a different sign shape so the library's wall plaque stops repeating; their bespoke signs wait for their art pass** | As recommended. 16 buildings never set `sign_style` and fell back to `wall` | the medium/large art pass |
| Lights (Q3) | **A: indoor lights always on (softer by day, full at dusk and night); street lamps, signs and neon on from golden hour to dawn. Every bulb, tube and lens glows with bloom; each light sits exactly in its modeled fixture; lamps that point become real cones aimed where the fixture points, with shadows on the key ones.** Rejected: indoor lights off by day; visible light beams in the air | As recommended: lights read as on at every hour and holes always open into lit rooms | frame time on a weaker GPU |
| PRs (Q4) | **A: several PRs, each playable on its own**: lights and signs; audit fixes; the buildings; park, rim and street dressing | As recommended: playtest and steer after each step | — |
| Destruction | **A real abandoned city**: open windows, destroyed corners, caved-in roofs and the like on the buildings | keter, 2026-12-10 | — |

## Open / deferred
- Round 2: the new roster, the street layout concept, how caved roofs and destroyed corners sit
  with the 2-roof-access rule, and the rim pieces.

## Roof access rule reworded (keter, 2026-12-10)
"only on the small map there are 2 direct buildings that give you access onto the roofs, and each
map size scales how many buildings. Other than that anything is allowed to get players onto the
other roofs". So: the small map has exactly 2 buildings with direct roof access (medium 3, large
4, as built), and anything else (abilities, wall-runs, ruins) may get players onto the other
roofs. Replaces the "exactly 2 roof accesses" wording in CLAUDE.md and the project rules. The
no-new-perch and sightline rules still apply to every roof.

## Standing art rule (keter, 2026-12-10)
"work on leaving no gaps in models and smoothing models out a lot more" (seen as two gaps on the
AK's new sight). For every model in this redesign: parts sit flush or are welded, with no visible
gap between pieces, and curved or rounded pieces get more segments and smooth shading.
keter, same day: "still make sure that it keeps the much grittier and tough artstyle of the
abandoned post apocalyptic yet cartoony theme we are going for". Smooth means no faceted curves
and no gaps, not clean or new: wear, grime, dents, rust and breakage stay.
