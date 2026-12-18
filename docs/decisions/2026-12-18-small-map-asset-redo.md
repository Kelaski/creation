# Small map asset redo: decisions

keter, 2026-12-18: "lets start redoing all the assets for the small map, before the script cost change",
each one separate so all are equally high quality. Asked six questions, keter answered: "go all
recommended. Also make sure lighting is properly placed, emitted, and glows right. (accurately)".
The list, current state and order: `docs/notes/small-map-asset-inventory.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| One at a time | **Every asset gets its own references, 3 sketches, build, close-up pictures and quality check.** Rejected: a shared batch setup | keter: "all equally high quality" | — |
| Sketch picks overnight | **Claude builds the sketch that best fits the rules and saves the other two**, so keter can swap any later. For this job only; elsewhere keter picks first | keter (recommended) | the overnight run is over |
| Buildings | **Everything you see is redone; footprints, floors, doors, windows, blown walls and routes stay.** Rejected: new layouts | keter (recommended): the map plays the same | a building plays badly |
| Statue and bus | **The selfie statue's figure stays as it is; the bus is redone** | keter (recommended) | — |
| Repeats | **2 or 3 versions of the most repeated props (tree, car wreck, dumpster and the like), and furniture that fits each building** | keter (recommended) | — |
| Medium and large maps | **They get the new shared models too, at the same outer size and collision.** Rejected: small-map-only copies | keter (recommended) | their own art pass |
| Order | **Cars and wrecks, street furniture, yards, plants, road damage, border and landmarks, then each building with its furniture** | keter (recommended) | — |
| Lighting | **Every light is accurate: it sits inside its modeled fixture, shines the way that fixture really would (direction, spread, color, reach), and only the part that really glows glows.** Checked by day and at night for each asset that has a light | keter: "properly placed, emitted, and glows right. (accurately)" | — |

Told to keter and not objected to: road and ground textures stay; painted wear goes on all props and
cars (`2026-12-13-art-direction.md`); the work comes as several PRs that wait for keter's test.
