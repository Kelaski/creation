# Player model and per-part hitboxes (2026-12-07)

The first step of the character pass: the bean body becomes a basic cartoon model with a head, a
torso and two legs, and shots hit those parts instead of one capsule. keter, 2026-12-07 (round 1:
"1 A, 2 A with clothes in the player's color, 3 hitzones need to become separate hitboxes, 4 A";
round 2: "go with recommendations").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Pipeline | **A Python generator in Blender** (`assets/source/characters/player_py/player_model.py`), exported to `assets/models/characters/player.glb`, like the weapons. Since 12-08 it builds the body from **MPFB 2 (MakeHuman for Blender)** with fixed macro settings and the default rig, so the human is regenerable from the script (needs the MPFB add-on in Blender) | keter (Q1 A); the asset rule; keter agreed to MPFB ("sure") for a properly proportioned human | — |
| Look | ~~Chunky TF2-style mannequin with goggles, belt and boots~~ Replaced the same evening (keter: "i dislike this. Make them more simple and evenly proportioned Like a Human! no clothes yet"): **a plain, evenly proportioned human figure**: a head about a seventh of the height, shoulders, waist and hips, long legs with knees and feet, a small nose to show which way it faces. ~~Floating ball hands on the gun, no arms~~ 12-08: **the MPFB body's own arms, posed once in a two-handed hold on the gun** at chest height in front of the right shoulder, the left hand cupping the front of the receiver (the guns are long for this body's reach); the same pose for every weapon. Crouched, the arms and the chest's shoulders take a generated "crouch" shape so they stay joined. Others see the arms; your own view keeps `ViewHands` | keter, 2026-12-07; arms chosen on the 12-08 card ("Arms holding the gun") | clothes, per-weapon holds or animation are wanted |
| Colors | **The whole body, arms included, in the player's lobby color** (no clothes yet). Replaces the first cut's shirt-and-pants coloring | keter ("no clothes yet") | clothes; team-mode tint |
| Hitboxes | **One simple shape per part**: a sphere for the head; capsules for the chest and the pelvis (both torso), and for each thigh, shin and foot. The generator measures them from the model and writes them to `player/player_hitboxes_data.gd` (never hand-edited), with each part's crouch pose; `PlayerHitboxes` reads that file and a check keeps the model inside them. **Arms are drawn but not hittable**: shots pass through to the body. Where the head and chest overlap at the neck, **a head hit within 0.12 m of the nearest hit counts as the head** (`HEAD_PRIORITY`). The host tests shots against them at the shooter's view tick, analytically, as lag compensation already did; no physics hitbox nodes. Replaces the height cutoffs (`HEAD_STAND` / `HEAD_CROUCH` / `rel < h * 0.5`) | keter (Q3 "separate hitboxes"; round 2 Q1 A). Moving physics shapes per shot would touch physics state during rollback | — |
| Gaps | **A shot through a gap misses** (between the legs, past the neck). Movement, walls and doors keep the movement capsule | keter (round 2 Q2 A) | — |
| Damage | **Unchanged numbers**: head = head damage, legs = the sniper's `dmg_low` (90), every other weapon treats legs as body. Blasts keep measuring to the movement capsule (no change in blast balance; blast damage has no zones) | keter (round 2 Q3 A) | — |
| Crouch | **A pose, not a squash**: a squat, knees forward, hips back, chest and head lower; the hitboxes take the crouched pose with the motor's crouch. The body eases between poses on screen; the hitboxes snap with the (rewound) crouch state | Keeps the head and gun their real size | — |
| Netcode | The host records each player's yaw beside position and crouch. Model, colors and pose are drawn locally; nothing new in rollback | Render-only rule | — |

## Open / deferred
- Walk / run animation, per-weapon arm holds, team-mode body tint.
- Arm hitboxes: arms are not hittable.
- Per-weapon left-hand placement (the handguard is out of reach with today's gun sizes).
- Crouched and shot from behind at head height, the leaned back covers the lower half of the head (the hit counts as body).
- The slim human body lets more shotgun pellets miss than the old capsule did (a 6-degree cone's outer pellets pass beside the body); retune the shotgun only if playtests say so.
