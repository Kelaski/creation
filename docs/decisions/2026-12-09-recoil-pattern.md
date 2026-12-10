# AR recoil pattern — decisions

User, 2026-12-09: "lets make a real recoil pattern". Before this the AR (like the other guns) lifted the aim straight up by a fixed amount per shot. Grilled; keter's answers below.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Shape (Q1) | **Fixed and learnable**: shot n of a spray always kicks the same way, no random jitter. Rejected: random recoil (can't be mastered) | Players can learn and pull against it | — |
| Path (Q2) | **Mostly vertical, a slight sideways drift** (right, back through the middle, a little left, then right again). The climb is strongest at the start and flattens. Rejected: climbing forever (pins the aim to the ceiling) and pure vertical | keter's pick | playtests |
| Reset (Q3) | **0.4 s without a shot restarts the spray** (`RifleStats.pattern_reset`) | Tap fire stays accurate | — |
| Recovery (Q4) | **A very slight partial return**: 10% of the spray's climb comes back over 0.3 s once it ends (`pattern_return`). Rejected: none, and a full return | keter's pick | playtests |
| Hip vs aimed (Q5) | **Same path, scaled by the gun's kick; aimed is 65% of hip (80% showed no clear jump over aimed, 50% felt too low; keter 2026-12-09)** (`kick + ads_kick`), so aiming always kicks less | Matches the earlier "aim less than hip" rule | — |
| Scope (Q6) | **The AR only**; spread unchanged; other guns keep the straight kick (empty `pattern`) | keter's pick | other guns get patterns |

- **Pattern:** `RifleStats.pattern` is a `PackedVector2Array`: shot n kicks by `pattern[n] * kick * 0.35` degrees (x sideways, + right; y up); the last point holds past the end. Its first points climb 2x the old straight kick's size; over its first 20 rounds it adds up to about the old total (shots 21 to 25 hold the last point).
- **Where:** `RecoilState` (combat/recoil_state.gd) keeps your place per shooter; `Effects._kick` applies it to your own look (pitch and yaw) and `_process` gives the return. The path depends on the shot number only, so nothing is synced: it moves your input like the straight kick did. Not rollback state.
- Kick values: the AR's `kick` is 2.64 (hip, keter cut it 20% from 3.3) and `ads_kick` -0.924 (aimed total 1.716).
- **Smooth camera** (keter 2026-12-10: "it feels very snappy"): the look moves through each shot's kick at an even speed over 0.06 s (`RifleStats.pattern_smooth`, `RecoilState.glide`) instead of jumping (0.1 s felt too smooth; keter: "a little rougher"). The kick has landed before the next shot, so the pattern and where shots go are unchanged.
