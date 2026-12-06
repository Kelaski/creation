# Hider cloak look — decisions

User, 2026-12-06: "Make the weapon be the same opacity as the player when invisible, and don't show colors just a blurry invisible player, like the light class' cloak specialization in THE FINALS." Replaces the Hider body look in `2026-12-05-ability-effects.md` ("Body opacity unchanged", i.e. see-through at Hider's opacity) and "Hider on your screen" in `2026-12-04-hud-sounds-minimap.md` (your gun at 0.25 + 2 x your opacity).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Hidden body and held gun | Drawn with **Hider's cloak** (`player/cloak.gdshader`): only a bent, blurred copy of what is behind them, no color or tint of their own. It bends more at the outline and a little more while moving (`cloak_strength`: 0 still, 1 moving, from Hider's still/moving opacity) | User: a blurry invisible player with no colors. Our own shader, kept soft so it reads with the cartoon style | playtests say hidden players are too easy or too hard to spot (tune `cloak_bend` / `cloak_blur`) |
| Your own gun and hands while hidden | The **same cloak at your body's strength** (`player/view_cloak.gdshader`, drawn with the view model's FOV and depth range), no longer a solid-ish see-through gun | User: the weapon the same as the player | — |
| Pattern | The cloak material is swapped onto every mesh (`Cloak.cover`) while hidden and each mesh's own material put back after (`Cloak.uncover`). **Rejected:** keeping `GeometryInstance3D.transparency` (fades the body's own colors, which is what the user asked to drop) and a full-screen post-process mask (needs a mask pass and more code for the same look) | Small, per-player, render-only | — |
| Shadows | A hidden body casts none (kept from PR 6) | A full shadow gave hidden players away | — |
| Unchanged | Name tags, the tag beacon and the minimap still go by Hider's opacity; the smoke puff on vanishing and reappearing stays | Not part of the ask | — |
| Rollback | Render-only: the cloak reads `invis_t`, speed and stance (rewound state) and changes none | Project rule | — |

## Notes
- The cloak samples the screen texture with mipmaps for the blur (Forward+). The cloud check renders with OpenGL, where it compiles and bends but does not blur; the look must be judged on the user's PC.
