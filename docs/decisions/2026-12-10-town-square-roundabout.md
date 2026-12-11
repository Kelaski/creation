# Town square roundabout: decisions

keter, 2026-12-10, after playtesting the rebuilt small map: "The town square wouldn't just be placed
in the middle of the road with no dedicated area", then "do a real roundabout".

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Where the town square goes | **A real roundabout where Main Street and Mill Road cross; the square is its center island.** Rejected: a paved plaza laid over the crossing, and a plaza on its own lot off the street. | keter's pick. The square keeps the center of the map and gets a dedicated, explainable place. | the center plays badly |
| How it is built | `CityStreetSpec.roundabout_radius` / `roundabout_island_radius` (0 = plain crossing, so medium and large are unchanged). `StreetLayout` reports the roundabout and treats the ring as road; `StreetMeshes` cuts the sidewalk corners back to the circle with the curb following it and paints the island edge line and yield lines; a roundabout gets no traffic signals. | The street builder stays the single source of road, sidewalk, curb, collision and paint. | another map wants a different ring per crossing |
| Size | Ring radius 6.8 m, island 2.9 m (a 3.9 m lane). | The motel's corner and the gas forecourt start 8.5 m from the center; this leaves a walkable sidewalk at the corners. | buildings at the crossing move |
| Motel pool fence | **A low rail fence (1.0 m) on the pool apron's edge**, a gate on each long side (one open, one off its hinges), one bay kicked flat. Rejected from the motel court card: moving TeamZoneC, leaving the court open. | keter: "give it a low fence", "i meant the motel pool". It cuts about 80 of the long lines onto the court at ground level; players still see over it. | the court zone still plays exposed |
| Island fence | A low iron fence (0.75 m) round the memorial garden, replacing the bollards and chains. Built from a misreading of the line above; kept unless keter wants the bollards back. | Low enough to see and shoot over. | keter says to remove it |
| Furniture | Chevron boards on the island facing each street, a yield sign on the right of each entry, crosswalks set back from the ring. | What a real roundabout has, each with a reason and a facing. | |

## Open / deferred
- Sightlines: the four signal poles at the old crossing each hid a sliver of view. With them gone the
  probe counts about 130 new marker lines through the crossing (TeamZoneC 57, TagSpotB 36 to 48,
  TeamZoneA 15 to 20) and 95 to 160 removed. Reported to keter with the numbers; no cover added yet.
