# Doors fling only on a direct run: decisions

keter, 2026-12-10: "Make doors only open when a player is running directly at them, and make the
distance it opens from shorter so a player must be closer, but make sure it opens fast enough to not
block a player. and if a player slams into a door from the other side such as when its open, have it
fling the other way. Also ... make sure all doors are 2 way open and close." Grilled; keter took
every recommendation ("all recommended"), but turned Q4 into a rule for later (below).
This updates the When it flings and Swing time rows of `2026-12-05-faster-doors.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| "Running directly at" | Your **movement** (horizontal velocity) points within **30°** of straight at the leaf: of the leaf's face as it stands now, or of the doorway while heading into the leaf. Speed stays `door_slam_speed` (4.0, any run). A glancing bump no longer flings: the leaf stops you like a wall and you slide along it | Movement, not view, so slides and backpedals behave alike; 30° rules out grazing. Rejected: 45° (grazes still fling), view facing too (a slide or a backpedal couldn't open doors) | players miss flings they meant |
| Open distance | A leaf flings when your capsule would reach it within **0.05 s** at your speed (`door_fling_ahead`, was 0.15): about 0.37 m at a sprint, 0.7 m at 14 m/s, 1.1 m at the 22 m/s cap (was about 1.1 m at a sprint) | "Must be closer" | — |
| Swing time | **0.06 s** shut to fully open (was 0.12) | Geometry: at 0.12 s a sprinter must be 0.55 m out or the leaf hits them; at 0.06 s the 0.05 s lead clears the leaf at every speed up to the cap. Rejected: 0.08 s swing / 0.07 s lead (0.52 m at a sprint), 0.12 s / 0.11 s (0.81 m) | it reads as a pop: 0.08 s / 0.07 s |
| Slamming an open door | Running (the rule above) into the face of an **open or opening** leaf flings it **away from you**, through shut and open onto the far side. Someone on the far side stops it short, as today. Scrapyard robots (they call `DoorSystem.slam` on contact) do the same | "Fling the other way". Rejected: it only slams shut | — |
| Two-way doors | **Rule for the rebuilt small map and every later map: every working door swings fully (FULL_SWING) both ways.** Not changed now: today 3 of the 16 small-map leaves have a short side (57°, 60°, 80°) and still open toward you from that side | The small map is being rebuilt, so fixing the old doorways now is wasted work | the rebuilt small map lands: add the both-ways check to `door_check` |

Unchanged: Interact (E) toggles; a leaf never shoves anyone and swings back off a player it would
shut on; Phantom (phasing) doesn't fling doors; host-authoritative and rolled back, joiners predict
their own.

2026-12-10, rebuilt small map: all 14 working doors swing a full 90 degrees both ways; `door_check` (m) now enforces it.

2026-12-11 (keter: "Look into doors getting stuck when theyre next to a sidewalk, maybe just have them clip through"): a leaf swings through sidewalks and curbs. The streets' sidewalk body is in the group `door_passes`, which the swing measurement leaves out; walls and stairs still stop a leaf. `door_curb_check` covers it.
