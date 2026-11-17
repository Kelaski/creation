# Edge billboards and welcome signs — decisions

Replaces the rim "facade" pieces from `2026-11-15-city-streets.md` (row "Map edges"). Everything
else in that record and in `2026-11-16-border-fence.md` stands.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| What replaces the facades | **All 12 rim facades become billboards** (small 2, medium 4, large 6); on each map the piece nearest the most-used gate becomes a **"Welcome to Poopville"** sign instead | User, 2026-11-16 (Q1 A): the edge reads as city limits | — |
| City name | **Poopville** — one exported text value, easy to change | User (Q2) | the city is renamed |
| Board content | **Short parody ads in flat TF2 colours**, rendered as text in Godot (`Label3D`), not image textures; slogans are editable exported values | User (Q3 A): crisp at any distance, no texture pipeline needed | painted ad art is wanted |
| Cover | Each billboard/sign stands on a **solid base** (low wall / kiosk / planter, ≥2.0m tall) so it blocks head-height lines like the facade it replaces | User (Q4 A): some facades shield spawns today (e.g. medium SpawnF beside FacadeS) | — |
| Movement | Boards, posts and bases are **solid on `L_WALL`** — wall-rideable and climbable/mantleable like any wall | User (Q5 A): a perch/route along the edge | billboards become an exploit spot |

## Open / deferred
- Which slogans exactly — left to the build, kept short and in the same silly tone as the city name.
