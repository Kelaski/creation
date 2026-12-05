# Faster doors that fling open: decisions

keter, 2026-12-05: "doors will open a lot faster and automatically fling open when a player is
running into them". This updates the Opening and Swing rows of `2026-12-01-size-doors-windows.md`.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Swing time | **0.12 s** shut to fully open (was 0.3 s), for Interact and flings alike | "A lot faster" | it reads as a pop rather than a swing |
| Who flings a door | **Any run**: moving at 4.0 m/s or more (`door_slam_speed`, was 5.5, sprint only). Walk is 5.0, sprint 7.4; a crouch (2.8) or an aimed walk (3.1) still bumps a door without opening it | "Running into them"; creeping up to a door stays possible (**assumed**) | players want to peek doors at a walk |
| When it flings | **Before you touch it**: a shut door your capsule would reach within 0.15 s (`door_fling_ahead`) at your speed flings open, so it is swinging clear when you get there and you keep your speed. A door you already hit still flings too | The old slam stopped you dead against the leaf first | — |
| Unchanged | Away from the runner; never shoves anyone; swings back off a player it would shut on; Phantom (phasing) doesn't fling doors; host-authoritative and rolled back, joiners predict their own | — | — |

## As built (2026-12-05)
- `door_check` (d): a run at full input flings the door about 1.4 m out, the runner never drops
  below 7.4 m/s and comes out the other side; a creep leaves it shut.
- `net_check door` and `door-lag` pass.
