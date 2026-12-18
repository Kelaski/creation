# Occlusion culling instead of fewer triangles: tested, not kept

keter, 2026-12-18: "instead of trimming or limiting triangles, what if we used something like occlusion
culling to keep performance up?", then "all recommended" on the three questions below.

| Topic | Decision | Why |
|---|---|---|
| Scope | Test on the **small map** first; keep it only if it raises the frame rate | Cheap to undo |
| Blocking shapes | **Boxes from the building generators** (made at import from the wall, floor and roof boxes), with an editor-style bake measured beside them | They follow every rebuild; a bake has to be redone by hand |
| Small props | May vanish at a distance only where nobody can notice; cover never | Fairness |
| Result | **Left off.** No frame rate gain in the release setup | Below |

## Measured (main PC, RTX 5060 Ti, ten players, 1080p, Medium; each pair switches on and off in the same match)

| Part | Change in frame time |
|---|---|
| Boxes, night, separate render thread (as Windows releases run) | +0.05, -0.13, -0.02 ms of about 4 ms: nothing |
| Boxes, night, normal thread | +0.01, -0.11 ms, and one pair at -2.18 ms in which the whole PC ran slower; an earlier version -0.60 |
| Boxes, day, normal thread | -0.23, +0.19, -0.53 ms |
| Graphics card time alone, day and night | 0.1 to 1.0 ms less |
| Bake (two pairs, one match) | -0.23, -0.30 ms; 839,007 triangles of blockers against the boxes' 3,648 |
| Godot's automatic simpler meshes, already on | turning them off costs about 0.5 ms (one pair) |
| The same, twice as eager | no gain (one pair) |
| Things vanishing past 100 times their size | no gain (one pair) |

- Still views: 11% fewer triangles, 13% fewer draw calls. 12 of 1,248 views still lost a little of
  the picture (34 of 1,296 with the bake, in an earlier run that also counted some bad eye points).
- Triangles are not what holds the frame rate back on this PC, so the gas station is not trimmed.
- Not measured: a PC with a weak graphics card (it may gain there) and the medium and large maps.

Revisit when a slower PC turns out to be short of graphics card time, or in the large maps' pass.
