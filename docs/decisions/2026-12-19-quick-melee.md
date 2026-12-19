# Quick melee — decisions

keter, 2026-12-19: "make a light melee system where the player preforms a quick punch with their
weapon. Make an animation for each gun in the game. Each melee does 10 dmg and another quick melee can
follow .7 seconds after. make all of these values adjustable in dev tweaking." Grilled in four questions;
keter answered "1. recommended 2. bat gets a handle jab also 3. you can shoot and punch at the same time,
but a punch interrupts reloads. 4. only the 10 dmg, make the range about 2m". Later the same day, after
seeing the rifle's options: "A, don't auto select options. Also do not allow shooting at the same time as
meleeing".

Builds on `2026-11-11-combat.md` (host decides hits, lag compensation), `2026-12-10-bat-rework.md`,
`2026-12-10-dev-balancing.md` and `2026-12-15-animation-redo.md` (others see what you see).

| Decision | Choice | Rejected | Revisit when |
|---|---|---|---|
| Key | **V, rebindable; Inspect moves to Y** (replaces the Inspect key row of `2026-12-15-animation-redo.md`) | Q for melee, Inspect staying on V | — |
| Who has one | **Every weapon, the bat too** (a jab with its handle, usable between swings) | Guns only (recommended: the jab fills the wait that balances the swing) | the bat feels too strong |
| With shooting | **Never at the same time** (replaces the first answer, both at once) | Punching and shooting together | — |
| Rifle's animation | **A, the muzzle rammed straight ahead** | B, a sideways shove; C, the stock swung up | — |
| Shotgun's animation | **C, the barrel swiped across** | A, a sideways shove; B, the stock hooked around | — |
| Sniper's animation | **C, held slanted across you and pushed out** | A, the stock swung up; B, the barrel thrust ahead | — |
| Launcher's animation | **A, heaved up and slammed down** | B, the muzzle driven ahead; C, the barrel swung up | — |
| Bat's animation | **C, the handle's end swung up from below** | A, a straight jab; B, hammered down | — |
| With reloading | **A punch interrupts a reload.** Rounds already loaded stay in | Waiting for the reload to finish | — |
| What a hit does | **10 damage, nothing else**: no lunge, push or headshot bonus | A small push; a short lunge | — |
| Speed | **0.7 s from one punch to the next** | — | — |
| Reach | **About 2 m** | — | playtests |

## How (mine, open to change)
- `WeaponStats` has a "Quick melee" group, so every weapon has its own values in Dev Balancing:
  `melee_damage` 10, `melee_interval` 0.7 s, `melee_reach` 2 m, `melee_width` and `melee_height` 0.8 m,
  `melee_time` 0.1 s (how long the hit box stays live, following your aim), `melee_fire_delay` 0.35 s.
- A punch holds shooting for `melee_fire_delay` from its start; a trigger held through it fires right after.
  The bat's jab waits for a swing in progress to end.
- One enemy per punch, the nearest. Never through walls. It hits at once, like the bat's swing.
- Holding the key punches again as soon as it can.
- An interrupted reload starts over; with an empty gun it starts again by itself once the punch is over.
- Aiming stays up, except the sniper: its scope drops for the punch (it would hide it), as for its bolt,
  and goes back up if aim is still held.
- A punch ends Hider and spawn protection, as a shot does. Teammates take no damage.
- A kill by punch shows as "Melee"; it never throws the victim's gun (that stays the bat swing's).

## Open / deferred
- Bots don't punch yet.
