# Speed cap 20 m/s and lethal sniper headshots (2026-12-05)

From the user's list of 2026-12-05: "cap the default player speed at 20m/s" and "sniper headshot will
kill no matter what". Where the ask could be read more than one way, the most likely reading was taken
(noted below); the user can revisit any line.

| Topic | Decision |
|---|---|
| Speed cap | `MoveTuning.speed_cap` goes from 30 (TagRush's value) to **20 m/s**. It is the global horizontal top speed, applied every tick whatever you're doing: running, sliding, air-strafing, wall runs, wall-jump chains, grapple, blasts. Vertical speed (falls, jumps, bounce pads, rocket jump) is not capped. |
| Abilities above the cap | **Reading taken:** "default" means without a speed perk, so **Unstoppable keeps its +10**: 30 m/s with it (was 40). Every other ability is held to 20; Grapple's own 22 m/s reel limit is now trimmed to 20 by the cap. Warp is a teleport, not a speed. |
| Sniper headshot | **Always kills**, whatever the victim's health or buffs: Juggernaut's extra health, a Bubble (broken by the kill), an Interlink partner (the shared death takes the partner too, as any Interlink death does). The kill feed, death screen and hit confirm show the health the victim had left as its damage. |
| Not overridden | Players a shot can't hit at all stay safe: spawn protection, Phantom phasing, teammates, the dead. These aren't buffs on health; the shot passes through them. |

**Update 2026-12-08:** Phantom no longer makes you unhittable ("When a player enables phantom they seem to become invincible, allow them to take damage and such"). A phasing player takes shots, melee, blasts, pushes and a sniper headshot like anyone else; Phantom only passes through walls, doors and floors. The "Not overridden" line now covers spawn protection, teammates and the dead only. Walls still stop or weaken shots as usual, so a phasing player inside a wall keeps whatever cover the wall gives.

**Update 2026-12-07:** the user raised the default cap to **22 m/s** ("increase the speed cap to 22m/s default"). Unstoppable keeps its +10 (32 m/s), and Grapple's 22 m/s reel limit is no longer trimmed. Bat momentum damage at 22 m/s tops out near 130 (estimate); with Unstoppable it hits the 300 cap. The 20 m/s figures below are from the original call.

## Side effects to watch in playtests
- Bat momentum damage grows with speed above the bat's sprint (8.1 m/s; ×1.1 per m/s, capped at 300). At
  20 m/s it now tops out near 108 (about 281 at the old 30 m/s cap); with Unstoppable (30 m/s), about 281.
  Bat tuning is unchanged.
- Long wall-jump chains now level off at 20 m/s total, so later kicks lose some of their push out.

## Open / deferred
- Whether Unstoppable should also stop at 20, and whether the bat's momentum numbers need retuning for the lower cap: user's call after playing.
