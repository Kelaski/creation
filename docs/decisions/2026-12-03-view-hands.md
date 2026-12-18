# First-person hands — decisions

Replaces the weapon-models row "First-person hands: none for now" (2026-12-02).

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Hands | **Floating cartoon balls, no arms** | User, 2026-12-03 | the player character pass |
| Who sees them | **First person only**; others keep the placeholder body | The body is a placeholder; the character pass gives it hands | the player character pass |
| Which hands | **Both**: right on the grip, left under the front of the gun (the shotgun's pump); the bat's both on its handle | User (Q2) | — |
| Look *(shape replaced by `2026-12-15-animation-redo.md`: mitts)* | ~~Off-white glove~~ your body's color since `2026-12-10-hud-weapon-tweaks.md`. Was: **Off-white glove** (`ViewHands.COLOR`), drawn like your gun (its layer and depth range) | User (Q3) | menu / HUD restyle |
| Size | **9 cm** across (`ViewHands.RADIUS`), the same on every gun | User (Q4) | — |
| Motion | **They work the gun**: the left hand takes the rifle's magazine out and in and racks the charging handle (from empty), feeds each shotgun shell and rides the pump, loads each launcher grenade from below; the right hand works the sniper's bolt and feeds its round, on reloads and between shots. Each hand travels to a new hold in 0.12 s (`ViewHands.REACH_TIME`). Holds live with the gun's keyframed tracks (`WeaponModel.HAND_REST` and each table's "hands" windows) | User (Q5: "move with reloads and animations") | the player character pass |

## Notes
- The close Counter-Strike hold keeps the grip, the charging handle and the sniper's bolt below or behind the screen, so the right hand and those moves mostly show only as the gun moves.
- Screenshots of every pose: `tests/tools/view_hands_shots.tscn` (needs a window).
