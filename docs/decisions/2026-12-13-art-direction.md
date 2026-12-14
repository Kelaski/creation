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

## Open / deferred
- The look test's outcome: which of shader, painted wear and lighting go in, and on which asset classes.
- Whether painted wear is baked by the generators (vertex color or textures) or drawn by a shader: decided from the pick.
