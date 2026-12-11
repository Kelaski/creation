# Small map ground: decisions

keter asked (2026-12-10) to develop the rest of the small map's ground: blown-out patches, broken
road and sidewalk, alleys, nature in planter boxes or wild, and no single repeating texture, with
"any ideas you think would fit". The choices below are Claude's within that brief; any of them
can be reopened.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Lawn variety | Baked ground zones: gravel lots, cracked hardpan, meadow, blended in the ground shader from a zone mask (`maps/ground/<arena>_zones.png`) | One more mask next to the wear mask; no new meshes, no collision, edges ragged by noise. Rejected: separate ground meshes per lot (seams, z-fighting, more draw calls) | a zone needs its own footstep sound or gameplay effect |
| Where zones go | Gravel where vehicles were kept (scrap lot, drill yard, motel service strip); hardpan where nothing grows back (south end, the corner past the motel, north end); meadow where nobody mows (north-east lot, south, west and east verges) | Every zone has a reason on the map | lots change use |
| Wear on zones | Gravel and hardpan shrug off most of the wear mask; meadow wears like lawn | Bare earth over gravel hid the gravel | |
| Medium and large maps | Unchanged: `zone_strength` defaults to 0 and they have no GroundZones | Small map first | their art pass |
| Road and sidewalk damage | Flat models with no collision, laid on the surface: blast holes, cracks, tar repairs, manholes, curb drains, heaved sidewalk flags, puddles | Movement stays identical; a hole with real depth would change collision and netcode-tested movement. Rejected: cutting holes in the road mesh | real craters are wanted as cover |
| Road pieces and paint | Road pieces sit at the paint's height (2 cm), so a blast hole covers the lane lines it lies across | The lines would otherwise show through or z-fight | |
| Yard and alley props | Solid, low (1.05 m or less), each with collision: trash bags, pallets, crates, oil drums, cardboard, planter boxes, tree pits, stumps, logs | They read as solid, so they are solid; low enough to add no perch or sightline | cover balance is reviewed |
| Placement rule | Every piece has a reason (see the comments in `tools/blender/small_arena_layout.py`): drains at the curb, tree pits curb-side, planters at the building line, each yard pile by its building's back door or dumpster | keter's brief: explainable placement | |

## Sightlines
`tests/tools/sightline_probe` against the map before the roundabout, after this work: offset 0
129 added (the same 129 as before the ground work, all from the removed signal poles), offset 0.5
134 added (135 before). Two planter boxes first placed on Main Street's north sidewalk (laundromat,
cinema) were removed: standing on either one gave a new line onto TeamZoneA across the crossing.

## Open / deferred
- Road and sidewalk materials themselves are still one tiling texture each; the damage pieces
  break them up. A stain and patch layer in those materials is a possible follow-up.

2026-12-11, the wall's inner edge (keter: "the inner edge around the small map needs some more stuff as it feels quite empty"): the back lots along the wall carry the old power line on eight poles, wash lines behind the laundromat, motel and fire station, wood stores, vegetable beds and a camp with a lit lantern, plus barrels, crates, pallets and brush. Rules that shaped it: nothing solid within 1.2 m of the wall (the border run's lane, `arena_contract_check`), no perch (pointed posts, roofs over 50 degrees, the loaded barrow is a ridge), nothing within 5 m of a spawn or on a gate's sidewalk, and no step-up that opens a line onto a zone (two vegetable beds were dropped for that; sightline probe: 0 new positions, about 150 fewer).
