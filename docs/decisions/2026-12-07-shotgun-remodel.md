# Shotgun remodel

User, 2026-12-07: "the shotgun could use a remodel as some parts of the gun don't even connect and
aren't smoothed out. Remodel it and redo the animations to make it take up less screen space."
Earlier the same day: reloads point downward. Rows marked **assumed** were picked while building.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Remodel | Slimmer, rounded, one connected object (`audit.py` "floating groups" is 0 for it); the style and orange identity of `2026-12-02-weapon-models.md` stay | User | — |
| Side-saddle shells | Gone from the left of the receiver; spare shells sit in a strap on the right of the stock | **assumed**: they were the bulkiest thing in your view | you miss them |
| Loading gate | On the **left side of the receiver, forward of the grip**, not underneath | **assumed**: a port under the receiver is below the bottom of the screen at this hold | you want a bottom port |
| Reload pose | Muzzle down, rolled so the gate faces you; the shell comes up from below and the hand holds it from underneath | User (muzzle down) | — |
| Check | `shotgun_view_check`: each shell and its hand on screen, the hand not covering the shell, the muzzle down | keeps the loading visible | — |
