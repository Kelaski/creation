# Window vault: decisions

keter, 2026-12-08: getting through an open window took precise movement. Open windows are
about 1.4 m tall with the sill about 1 m up (school), lower than the 1.58 m standing capsule,
so the mantle (which needs room to stand on the ledge) never fired; only a hand-aimed
crouch-jump got through. keter picked every recommendation in both grill rounds.

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Pattern | **Window vault**: a new short move next to the mantle. Ducks to crouch height, lifts over the sill, steers to the opening's center and carries out the far side. Rejected: mantle into crouch (aim and timing stay hard), assist-only (still needs a timed jump) | The only option that removes the precision | — |
| Trigger | ~~Forward alone for sills up to 1.3 m~~ **Jump held (with forward), or sliding while airborne**, for sills up to mantle_max (1.9 m). Forward alone never vaults; neither does a slide on the ground. keter after the first build, 2026-12-08: "dont auto mantle players through windows, they have to hold jump or slide while airborne to go through" | A deliberate input; no surprise vaults | — |
| Speed | **Keep momentum**: mantle_keep (92%) of your speed, and at least 92% of run speed (a short run-up is still speeding up when the vault starts; on keter's PC it went through at 4.6-5.2 m/s), and the mantle's slide boost right after | Matches the mantle | — |
| Finding windows | **Shape probe**: any gap with room for a crouched body under a lintel (a top at most 2.2 m over the sill), sill in reach, counts. Open sky over it is a wall's top, left to the mantle. (Built first as "crouch fits, standing doesn't"; the small arena's 1.8-1.9 m shop windows have room to stand and stayed stuck, so the rule became "has a top".) Rejected: tagged windows (every generator edited and regenerated, new buildings need tagging). Other low gaps of that shape vault too, accepted | No authoring; static geometry, so rollback replays match | a gap vaults when it shouldn't |
| Angle | ~~45, then 25 degrees~~ (keter, 2026-12-08, after playtests): **moving up to 70 degrees off straight on, and looking at the window: its middle within 15 degrees of your view**. You cross the sill straight through and come out on the heading you went in on. A pull toward the middle of the opening | Windows can be taken from an angle, but only the one you look at | — |
| Drops | ~~Out over a drop needs jump held~~ Superseded by the trigger change: every vault is deliberate now, so drops need nothing extra | — | — |
| Shooting | **Allowed** during the vault, as during the mantle | Consistent, doesn't punish moving | — |
| Sound / animation | **Reuse the mantle** sound; the body shows the **crouch** pose (moving) | The mantle clip keeps the torso high: on keter's PC the head went through the top of the window (2026-12-08), so the crouch pose replaced it | a vault clip is wanted |

## Facts decided (not asked)
- Vault state lives in the motor's rolled-back state (netfox), like the mantle; the probe only
  reads static geometry, so replays match.

## Open / deferred
- A dedicated vault animation clip and sound.
