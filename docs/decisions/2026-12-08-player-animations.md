# Player animations — decisions (2026-12-08)

The MPFB placeholder body gets real animation for what other players see. keter, 2026-12-08
(round 1, Q1-Q4: "go with recommended"; round 2, Q5-Q8: "go with recommended"; round 3, Q9-Q12: "recommended").

| Decision | Choice | Why | Revisit when |
|---|---|---|---|
| First-pass scope | **Every movement state plus one hold per weapon**: idle, run, crouch idle, crouch walk, slide, jump, fall, land, wall-run left and right, wall jump, mantle; holds for rifle, shotgun, sniper, launcher and bat, each with fire and reload. **Ability poses** (grapple, Phantom, Warp and the rest) are a second pass in the same thread. Rejected: everything in one pass; a small slice first | Covers what others see every second; ability poses are easier to judge on top of the base set | — |
| How they are made | **Keyframed clips written by the Python generator on the MPFB rig**, exported inside `player.glb` and blended in Godot with an `AnimationTree`. Aim pitch and the hands staying on the gun are code on top. Rejected: retargeted motion-capture clips (less cartoony, outside files, no wall-run or slide clips); fully procedural code (robotic legs, every state hand-tuned math) | Regenerable from the script like every asset; poses can be pushed toward the TF2 look; survives a new body | the real character model; a clip library is wanted |
| Body export | The body ships **skinned to its skeleton** (today it ships as rigid parts with one "crouch" shape and the rig is deleted before export). The generator keeps measuring the hitboxes from the stand and crouch poses | A consequence of keyframed clips | — |
| Hitboxes | **Unchanged: stand and crouch poses only; animation is visual.** A leg swung far out in a run or slide can leave its hitbox, so a shot at that visible leg can miss. Rejected: a few extra fixed poses by movement state (a cheap later step); hitboxes following the bones every tick (animation timing would enter rollback) | Render-only rule; the 12-07 hitbox decision | playtests show unfair misses |
| Who sees it | **Other players only.** Your own view keeps `ViewHands` and the view model. Rejected: your own legs and body when looking down; real arms in first person | First person is its own large job; 12-03 view-hands decision | a first-person body is wanted |
| Style | **Snappy and exaggerated, like TF2**: big arm and leg swings, a forward lean in the run, strong squash on landing, poses that read as silhouettes from far away. Rejected: realistic and restrained; in between | The project's cartoony style; readable at range | — |
| Direction of travel | **The upper body faces the aim; the legs run the way the player moves** (forward, backward and strafe clips blended, 8 directions). Rejected: forward cycle only (strafing skates); the whole body turning to the travel direction (hides the aim) | Others read both where you go and where you aim | — |
| Looking up and down | **The spine, head and arms bend together to follow the aim** (`Player.seen_aim_dir()`), spread over chest and neck, so the gun points where the player aims. Visual only: at steep angles the drawn head sits a little off its hitbox. Rejected: arms and gun only; a 30-degree limit on the body bend | Looks right and shows the aim; the mismatch only shows near straight up or down | playtests show unfair head misses |
| Fire and reload seen by others | **A recoil kick per shot and a real reload per weapon**, as long as the first-person one: magazine swap (rifle), shell by shell (shotgun), bolt (sniper), grenades (launcher), a full swing (bat). Rejected: one generic reload gesture; recoil only | Seeing an enemy reload is useful in a fight; the timings already exist in the weapon tables | — |
| Left hand on the guns (replaced 2026-12-15, see `2026-12-15-animation-redo.md`) | **Each weapon has its own left-hand spot at the nearest point the arm can reach**, so the hand always touches the gun. Rejected: pulling the guns closer in third person (moves the gun and muzzle others see); one hold for every gun | No change to the gun's place or muzzle; closes the 12-07 open item | gun sizes change |
| Ability poses | Made right after the movement and weapon set, from Claude's designs, reviewed together with the rest: grapple throws the left arm at the hook and the body trails; double jump tucks the knees; rocket jump is a legs-up tuck; Warp a crouched dash lean; Phantom a low hunched prowl; Hider arms hugged in; Magnet and Interlink an open left hand toward the target | keter (Q10 A): poses are cheap to change once seen | keter's review |
| Delivery | One PR for the whole pass, pushed step by step, screenshots and a capture at the end | Steps build on each other | — |
| Netcode | Nothing new in rollback. Clips are driven on each client from state it already has (motor state, velocity, `PlayerEvents` counters, weapon state, `seen_aim_dir()`) | Render-only rule | — |

## How it is built
- `assets/source/characters/player_py/player_anim.py` holds every clip as a pose function; `player_model.py` bakes them into `player.glb` (one skinned mesh, 17 bones, 31 clips). `player_anim_preview.py` renders a contact sheet per clip.
- `player/player_animator.gd` builds the AnimationTree in code and picks the state from the velocity, the motor's view state and the ability view state. Airborne is worked out from the jump and land counters plus the vertical speed, since other players' floor contact is not sent.
- `player/player_pose.gd` (a SkeletonModifier3D) adds the legs' turn in slides and wall runs, the aim bend, the gun's place and both arms' IK onto it, and the left arm's reach for a grapple hook or a Magnet / Interlink target.
- `player/world_model.gd` poses the held gun with the first-person weapon tables, so reloads match.
- The landing squash (a scale on the whole body) is replaced by the landing clip. The UAV outline and Warp's afterimage copy the body in its drawn pose.
- Checks: `tests/headless/player_anim_check`, `player_model_check`; screenshots: `tests/tools/player_anim_shots`.

## Open / deferred
- Death and hit reactions: left as they are for this pass (keter, Q9 A); decide after the movement set is in.
- Taunts and idle fidgets.
- Third-person game references for wall-run, crouch walk and double jump are still missing in `creation-reference/animation`.
