# Player model and per-part hitboxes (2026-12-07)

The first step of the character pass: the bean body becomes a basic cartoon model with a head, a
torso and two legs, and shots hit those parts instead of one capsule. keter, 2026-12-07 (round 1:
"1 A, 2 A with clothes in the player's color, 3 hitzones need to become separate hitboxes, 4 A";
round 2: "go with recommendations").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| Pipeline | **A Python generator in Blender** (`assets/source/characters/player_py/player_model.py`), exported to `assets/models/characters/player.glb`, like the weapons | keter (Q1 A); the asset rule | — |
| Look | **Chunky TF2-style mannequin**: big round head with goggles, barrel torso with a belt, two stubby legs in boots, **floating ball hands on the gun, no arms** (the first-person `ViewHands`, now seen by others too) | keter (Q2 A) | real arms or animation are wanted |
| Colors | **Shirt and pants in the player's lobby color**, the pants a darker shade so the waist still reads; boots, belt, gloves' cuffs and goggles dark; head skin colored | keter (Q2 "clothes match the color the player picks", Q4 A; round 2 Q4 A) | team-mode tint |
| Hitboxes | **One simple shape per part**: a sphere for the head, a capsule for the torso, a capsule for each thigh and each shin. They follow the model's standing and crouched poses (`PlayerHitboxes`, the same numbers the generator uses; a check keeps the model inside them). The host tests shots against them at the shooter's view tick, analytically, as lag compensation already did; no physics hitbox nodes. Replaces the height cutoffs (`HEAD_STAND` / `HEAD_CROUCH` / `rel < h * 0.5`) | keter (Q3 "separate hitboxes"; round 2 Q1 A). Moving physics shapes per shot would touch physics state during rollback | — |
| Gaps | **A shot through a gap misses** (between the legs, past the neck). Movement, walls and doors keep the movement capsule | keter (round 2 Q2 A) | — |
| Damage | **Unchanged numbers**: head = head damage, legs = the sniper's `dmg_low` (90), every other weapon treats legs as body. Blasts keep measuring to the movement capsule (no change in blast balance; blast damage has no zones) | keter (round 2 Q3 A) | — |
| Crouch | **A pose, not a squash**: knees bent, torso hunched forward, head lower; the hitboxes take the crouched pose with the motor's crouch. The body eases between poses on screen; the hitboxes snap with the (rewound) crouch state | Keeps the head and gun their real size | — |
| Netcode | The host records each player's yaw beside position and crouch. Model, colors and pose are drawn locally; nothing new in rollback | Render-only rule | — |

## Open / deferred
- Real arms, walk / run animation, team-mode body tint.
- Hand hitboxes: hands are not hittable.
