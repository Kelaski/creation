# Movement without holding forward: decisions

keter, 2026-12-10 (4:47 PM): "Make movement move you same whether you are or aren't holding W, so
players that prefer to not hold it aren't at a disadvantage, also remove the mouse strafing
option as that isn't needed." keter picked the recommendation on all three questions.

Measured before (tests/headless/no_forward_check): air strafing above run speed was already the
same with or without W. 4 s of strafed bunny hops from 12 m/s ended at 15.42 m/s with W + A / D
and 9.58 with A / D alone, because the grippy-ground hop window only kept speed with keys within
`grip_grace_deg` of your motion. A / D or S alone moved at walk pace (5.0) on the ground and
steered up to it in the air; W at sprint pace (7.4).

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Bunny hop landings | **A / D alone keeps the hop window when you held that same key alone on your last tick in the air** (`Motor.air_side_key`, rollback state), like keys within `grip_grace_deg` of your motion. Pressing a side key only on landing still grips (landing_control_check unchanged). No keys still stops you | Any side key on landing (landing then right slid 1.41 m instead of 0.57); keeping speed with no keys held | keter's playtest |
| Pace without W | **A / D alone is a sprint** (7.4) on the ground and in the air. Anything with backward held stays a walk (5.0) | Every direction sprints (backpedaling at full speed in gunfights); paces left alone | keter's playtest |
| Mantle and window vault | **Unchanged**: still forward + jump (they mean "push into the ledge"). Wall runs already start without forward | Dropping the forward key from them | — |
| Mouse-only air strafe | **Removed** (setting, `strafe_turn` input field, motor stand-in). Replaces the row in `2026-12-01-playtest-movement.md` | Keeping it as an option | — |

After: A / D alone hops 15.42 m/s at 4 s, the same as W + A / D; A / D alone runs at 7.40.

Side effect: with `grippy_ground` off, the old path's reference carries change (landing at 7.4 m/s
then right 2.12 m, was 1.98; sprint then right 0.59 m, was 1.21), because right alone is a sprint.
