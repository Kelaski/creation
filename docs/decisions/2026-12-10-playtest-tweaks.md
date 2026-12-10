# Playtest tweaks: bat, AR, Sharpshooter, UAV, Reload on Kill

keter, 2026-12-10, after a playtest: "values for the bat should be as follows: Swing time(sec): 0.5,
Hit Box Length(m): 3.0, Hit Box Width(m): 2.0, Hit Box height(m): 2.0, Thrown gun damage: 300. For the
AK, the values should be Head damage: 30, Magazine size: 35. For the Passive sharpshooter, make the
headshot damage multiplier 2.0. Rework UAV give the user highlighted enemies through walls for 5
seconds when its activated with a 15 second cooldown. enemies can be both players or robots in the
scrapyard gamemode. reload on kill should not have a cooldown."

The names are the Dev Balancing panel's (`net/dev_balance_info.gd`). Values applied as given.

| Value | Was | Now | File |
|---|---|---|---|
| Bat swing time | 0.25 s | **0.5 s** (a swing every 1.75 s with the 1.25 s cooldown) | `weapons/bat.tres` `swing_time` |
| Bat hit box length / width / height | 1 / 0.5 / 0.5 m | **3 / 2 / 2 m** | `reach`, `box_width`, `box_height` |
| Thrown gun damage | 70 | **300** (one hit kills from full health) | `thrown_damage` |
| AR head damage | 34 | **30**: 4 headshots kill (was 3); far head 27 and body 20/15 unchanged | `weapons/ar.tres` `head`, `max_damage` 30 |
| AR magazine | 25 | **35** | `mag` |
| Sharpshooter headshot multiplier | 1.2 | **2.0**: two AR headshots kill | `abilities/passive/sharpshooter.tres` `mult` |
| Reload on Kill cooldown | 3.5 s | **none**: every kill reloads (the bat still never does) | `abilities/passive/reloader.tres` `cd` |

Updates `2026-12-09-ak-balance.md` (shots to kill, magazine) and `2026-12-10-bat-rework.md` (hit
box, swing time).

## UAV rework

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| What it does | **Every live enemy shows through walls for 5 s** (`UavAbility.duration`) from the use, live, wherever they go; then a **15 s** cooldown (`cd`). Replaces the 5 pulses of growing rings that showed frozen outlines (TagRush's UAV) | — | playtests |
| Who counts as an enemy | Players on other teams, and **Scrapyard's robots** (answers the open Scrapyard question: UAV shows robots, on screen and on the minimap) | — | — |
| Who sees it | **The user and their team** (in free-for-all, only the user), as UAV always did (`2026-11-11-combat.md`, `2026-12-03-ffa-match-flow.md`). keter's words were "give the user"; the team part was kept from the existing decisions | The user only | keter wants it user-only |
| Look | **The Tag runner's wall highlight** in the UAV's scan red: the body drawn again as a solid glowing shell only where something stands in front of it (`PlayerVisuals.set_highlight`; robots get the same from `RobotView.set_highlight`). The minimap shows the same enemies as red dots where they are now | A full-screen outline pass; flat on-screen markers | — |
| Hider | A cloaked enemy is highlighted at full strength (as the old outline showed them) | Fading with the cloak | Hider feels useless against UAV |
| Netcode | The 5 s countdown is the user's rewound ability state (`AbilitySlots.uav_t`, sent to other games in the view state). **Each game draws the highlight itself** (`UavScan`) from its own player's team's `uav_t`; nothing about the highlight is in rollback, and the host no longer sends pulses (`CombatTeam` UAV code and `Combat._ev_uav_pulse` removed) | Keeping host-sent pulses | — |
| Death | Dying ends it and starts the cooldown (as the pulses did); it stays a Support ability (its cooldown survives a death) | — | — |
| Cooldown on Kill | A kill while it runs skips the cooldown that follows (unchanged rule) | — | — |
| Dev Balancing | One value: "Highlight time (sec)" (`active/uav:duration`), plus the usual cooldown | — | — |

The drone still rises while it runs and leaves when it ends; the HUD slot fills over the 5 s and
sends one wave out on use.
