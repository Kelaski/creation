# Art direction — decisions

keter, 2026-12-13, in the project review: "I want a gritty yet cartoony game that takes place in
the post-apocalyptic towns we have been building. These towns should feel abandoned and look like
theyve been going through years of decay (our small map is a pretty good example.) With some vibrant
and poppy lighting." Round 3 answers: "recommendations", "Yes", "recommendations".

Builds on `2026-12-08-style-kit.md` and `docs/art/style-kit.md`; the look test below decides that
file's deferred "toon / rim-light shader" and "photo textures" rows.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| The look | **Chunky cartoon shapes; a town abandoned for years** (rust, grime, boarded windows, overgrowth, broken things); **muted, worn surfaces; bright, poppy light on top** (neon, signs, colored lamps, glowing windows) | keter's description | — |
| The bar | **The small map** is the benchmark every model is measured against | keter: "our small map is a pretty good example" | — |
| References | **Team Fortress 2** for shapes and readability, **Overwatch's Junkertown** for painted wear on clean chunky shapes, **Arcane** and **Rage 2** for vivid colored light over dull, worn material. Rejected: Borderlands' ink outlines (`2026-12-08-style-kit.md`, "No ink outlines") | keter (recommended); they had no references of their own | — |
| Shader and surface detail | **Decided by eye from a look test**, not by description: one small-map building corner and one weapon, each shown as it is now, with a cartoon shader (soft shading bands, rim highlight), with painted wear, and with both plus punchier lighting. Nothing from the test is merged until keter picks | keter (Q10 yes) | the pick is made: record it here |
| Daylight color | **Keep the day-night cycle and push color by day too**: stronger colored signs, warm window glow, more saturated sky tints. Rejected: matches mostly at dusk and night (hurts visibility) | keter (recommended) | — |
| Existing models | keter expects **every weapon model to be redone** once the look is picked; the weapon rebuild PRs (93 shotgun, 94 sniper) stay paused until then | keter, round 2 | the look test is picked |

## Look test picks (keter, 2026-12-13: "Round 4 all recommendations")

Sheets from `tests/tools/look_test/look_shots.tscn` (the cinema and the AK in four looks; today's
lighting against a punchier one).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Weapons | **Cartoon shader plus painted wear** (look 4). The wear is placed on purpose by each gun's generator when it is redone (edges, grips, around bolts), not scattered at random as in the test. Rejected: today's clean flat color (reads as a clean toy) | keter (recommended) | — |
| Buildings | **Stay as they are** (look 1): their walls already carry painted texture and grime. Rejected: the cartoon shader on buildings (a cost for a change that hardly shows) | keter (recommended) | — |
| Flat-painted props and cars | **Get the painted wear** (look 3) | keter (recommended) | — |
| Lighting by day | **The punchier version as shown**: a more saturated sky with a warm horizon, a warmer sun, bloom, a little more saturation, brighter signs and lamps | keter (recommended) | — |
| Lighting at dusk | **About halfway** between today's and the test's: the colored sky and the sign glow stay, with less colored wash on walls so players stay readable. Rejected: the full test version (player colors get lost) | keter (recommended) | playtests |
| Consistency | **The art stays consistent across the whole game**: one look for every asset class, the HUD and the menus; nothing ships in the old look beside the new one within the same class | keter: "lets obviously make sure art stays consistent across the entire game" | — |

## Open / deferred
- Whether painted wear is baked by the generators (vertex color or textures) or drawn by a shader: decided from the pick.
