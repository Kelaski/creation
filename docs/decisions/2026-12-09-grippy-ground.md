# Grippy ground movement (experimental): decisions

keter, 2026-12-09: "Movement has been feeling quite slippery, for example when landing from
moving in the air it will slide you forward with no choice of direction. Make this an
experimental test that can be easily reverted if it doesn't feel right." keter picked the
recommendation on questions 1-4 and a tuning flag in a test build on question 5.

Measured before (tests/headless/landing_control_check, sprint-speed fall from 1.2 m, forward
held in the air, a new direction from the landing tick): pressing right carried you on 1.98 m
for 0.4 s at 7.4 m/s, 3.69 m at 13 m/s; sprint then right on flat ground, 1.21 m. Causes: the
0.5 s landing arc (turning capped at 5 rad/s), the 0.12 s friction-free hop window whatever
you steer, and above run speed the ground kept your speed and only eased your direction round.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Scope | **Landings and all ground movement above run speed**: momentum not along your keys dies at ground acceleration (`accel`, 60 m/s2); speed along your keys bleeds at overspeed_friction as before. No landing arc | Landings only (sprint-then-strafe would still drift) | keter's playtest |
| Hop window (land_grace, 0.12 s) | **Kept only while you hold within 45 degrees of your motion** (`grip_grace_deg`) | As is; removed (only a buffered jump would keep speed) | — |
| Straight-line speed after landing | **Unchanged** (8 m/s2 to run speed) | Bleed twice as fast | — |
| Slides, crouch landings, mantle/vault boosts | **Untouched**: `_slide_along` is a separate path | Grip on crouch landings | — |
| Switch | **`MoveTuning.grippy_ground`** (Experimental group, on), tried in a test build. Off runs the old code exactly (checked). Revert: set it false, or delete `_grip_ground` and the flag | A Settings checkbox sent with inputs | — |

After: landing at 7.4 m/s then right, 0.57 m; at 13 m/s, 1.30 m (stopping 13 m/s at 60 m/s2
takes 1.4 m at best); sprint then right, 0.40 m. Bhops and crouch-landing slides unchanged.

## Round 2, keter 2026-12-09 1:36 PM: all recommended

Each change has its own switch; set back to its old value, the old behavior returns exactly
(checked in tests/headless/move_round2_check). Air control stays as it is.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Speed cap after the move | **`MoveTuning.cap_after_move`** (on): after `move_and_slide`, horizontal speed is clamped to the cap again (Unstoppable's bonus stays). Revert: set it false | Capping only before the move (as before: something during the move could push you past 22 for a tick) | keter's playtest |
| Slide steering | **`MoveTuning.slide_steer` = 3.0** (about 170 deg/s instead of 57); speed unchanged. Revert: set it to 1.0 | Turning slides into ground strafing | keter's playtest |
| Fall gravity | **`MoveTuning.fall_gravity_mult` = 1.25**, only while falling (velocity going down): same jump height, landing sooner. Wall runs, mantles, vaults untouched. Revert: set it to 1.0 | Higher gravity overall (lower jumps) | keter's playtest |
| Landing camera dip | **`PlayerCamera.land_dip_min` = 0.04 m** for landings faster than 2 m/s (render only). Revert: set it to 0 | — | keter's playtest |

Measured: running off a moving floor at about 20 m/s reached 27.5 m/s with the cap only before
the move, 22.0 with `cap_after_move`; a 20 m/s fall onto a 35-degree slope at 21 m/s peaked at
21.0 either way (the engine keeps horizontal speed on floor landings, so that case was not the
overshoot). Slide holding a side key for 0.3 s: 45.4 deg at 3.0, 16.9 at 1.0, both 13.70 m/s.
Standing jump: apex 1.334 m both ways, air time 0.767 s vs 0.817 (6.1% shorter). Landing dip:
the old dip is already fall speed / 40, which passes 0.04 m from 1.6 m/s, so a 0.04 floor above
2 m/s changes nothing; raise `land_dip_min` (for example 0.08) for a visible difference.

## Round 3, keter 2026-12-09 2:09 PM: re-slide each landing

keter's playtest of build 74e858d: the faster fall feels good; hopping with slide held neither
gained nor lost speed (the jump ended the slide, the landings never slid again, so the slide
boost never came back).

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Hopping with Crouch / Slide held | **`MoveTuning.slide_hop_reslide`** (Experimental, on): a jump out of a slide starts a chain; landing with the key still held (faster than `slide_start_min`) starts a slide that skips `slide_cd`. So the slide boost returns every `slide_boost_cd` (2 s), slide friction acts on ground ticks, and the hops between are normal air strafing. Only a chain that began with a slide re-slides (Crouch and Crouch / Slide both hold `crouch_held`). Revert: set it false | A slow 5% loss per landing with strafing gains; keep it flat (as before) | keter's playtest |
| Fall gravity | **`fall_gravity_mult` 1.25 kept** after the playtest | Tuning it back toward 1.0 | — |

Measured (slide_hop_check, 4 s from 12 m/s, jump every tick, speeds at 1/2/3/4 s): off 15.49
flat (one boost from the first slide); on 15.39, 15.28, 18.76, 18.51 (a boost at the start and
after 2.35 s, about 0.1 m/s lost per landing slide between). Strafing slide-hops (W + A/D, view
turning): 15.93, 16.46, 18.77, 18.25, peak 19.9 (air strafing stops gaining near 17 m/s); the
same strafing hops with no slide: 12.77, 13.70, 14.59, 15.42. Holding crouch in the air changes
nothing about strafing.

The two checks the faster fall broke were test artifacts, not game changes:
- combat_check (spawn farthest from enemies): earlier checks' victims, still dead, respawned onto
  both spawn points during this check, so each spawn had an enemy standing on it and the pick
  was a tie that floating-point leftovers of the old fall used to break. The check now lets them
  respawn and parks them first, so the shooter beside the near spawn decides, as intended.
- building_route_check (medium Nightclub, start -0.2 m in X): the route bot's ledge probe jumped
  onto a parked car's hood (CarE, 1.33 m) on the way to Stair0; with the old fall the landing
  carried it off the far side, with the new one it landed sooner and stopped on the hood. The bot
  counted route points as passed only within 1.2 m of their height, so on the hood it could never
  pass the next one and paced back and forth. A real player just walks off. The bot now also
  passes points up to 2.0 m below it (a storey is about 3 m, so a floor above still doesn't count).

## Round 4, keter 2026-12-09 2:34 PM: lose 5% each, no boost after the first

keter (2:32 PM): every slide-hop after the original should lose a bit of momentum so it can't be
spammed.

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Re-slides in a slide-hop chain | **No slide boost on any re-slide** (whatever `slide_boost_cooldown` says), and each costs **`MoveTuning.slide_hop_loss` = 0.05** (Experimental) of your horizontal speed on its landing tick. The original slide keeps its normal boost rules; a fresh Crouch / Slide press keeps the 2 s boost cooldown. Air strafing between hops unchanged, so strafing well only slows the fade (it tops out near 17 m/s). `slide_hop_reslide` false = pre-round-3 movement exactly; `slide_hop_loss` 0 = re-slides with no loss. Revert: set it to 0 | 8% each with the 2 s boost; a growing loss (3/6/9%) | keter's playtest |
| Landing bonus on re-slides | **Kept**: a hard fall still adds its landing bonus (in `_slide_along`), since it comes from falling, not from spamming the key | Dropping it on re-slides | — |

Measured (slide_hop_check, 4 s from 12 m/s, jump every tick, speeds at 1/2/3/4 s): straight
14.62, 13.79, 13.01, 11.58 (one boost at the start; each re-slide landing keeps 94.3% with the
tick's slide friction); strafing (W + A/D, view turning) 15.18, 15.09, 15.04, 14.17, peak 16.22;
off 15.49 flat (unchanged); loss 0: 15.39, 15.28, 15.18, 14.98.
