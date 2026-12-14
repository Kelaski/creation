@tool
class_name MoveTuning
extends Resource
## Every movement number, ported unchanged from TagRush (player_movement.gd and player_state.gd).
## Speeds in m/s, times in seconds, distances in meters.

@export_group("Body")
# 12% smaller than TagRush's body (1.8 / 1.15 / 0.38 / 1.62 / 1.02), decision 2026-12-01; the
# movement numbers below are unchanged.
@export var stand_h: float = 1.584
@export var crouch_h: float = 1.012
@export var radius: float = 0.334
@export var eye_stand: float = 1.426
@export var eye_crouch: float = 0.898
## Eye height in a slide: lower than a crouch, so the ground rushes past.
@export var eye_slide: float = 0.62
## How fast the eyes ease between those heights (see SmoothDamp: 16 is there in about 0.3 s).
@export var eye_ease: float = 16.0
## The same for standing up in the air, slower: the view rises with your jump, not on top of it.
@export var eye_ease_air: float = 6.0

@export_group("Ground")
@export var walk: float = 5.0
@export var sprint: float = 7.4
@export var crouch_speed: float = 2.8
@export var ads_mult: float = 0.62
@export var accel: float = 60.0
@export var decel: float = 45.0
@export var overspeed_friction: float = 8.0  ## how fast speed above your run speed bleeds off on the ground
@export var land_grace: float = 0.12  ## no ground friction for this long after landing, so hops keep speed
@export var land_arc_time: float = 0.5  ## after landing, a new direction arcs round...
@export var land_turn_rate: float = 5.0  ## ...at up to this many radians a second

@export_group("Experimental")
## Grippy ground movement (decision 2026-12-09-grippy-ground, a test): on the ground above your
## run speed, and just after landing, momentum you aren't steering along dies at `accel`, so you
## can cut sideways or back at once; speed along your keys still bleeds at overspeed_friction.
## No landing arc, and the land_grace hop window only while you hold within grip_grace_deg of
## your motion. Slides are untouched. Off = the old movement, exactly.
@export var grippy_ground: bool = true
@export_range(0.0, 90.0, 0.5) var grip_grace_deg: float = 45.0
## Round 2 (2026-12-09): each switch set back to its "old" value restores the old movement.
## The speed cap also holds after the move: landing fast on a slope can't turn fall speed into
## horizontal speed past the cap for a tick. Off = old.
@export var cap_after_move: bool = true
## How hard a slide bends toward your keys (1.0 = old, about 57 deg/s; 3.0 about 170). Speed unchanged.
@export var slide_steer: float = 3.0
## Gravity while falling (velocity going down) times this; the rise is unchanged, so jump height
## is the same and you land a little sooner. Wall runs, mantles and vaults untouched. 1.0 = old.
@export var fall_gravity_mult: float = 1.25
## Round 3 (2026-12-09): hopping with Crouch / Slide held after a slide-hop slides again on each
## landing (faster than slide_start_min): slide friction on the ground (no boost after the first slide, see
## slide_hop_loss), air strafing between hops. Off = the old movement (the landings don't slide).
@export var slide_hop_reslide: bool = true
## Round 4 (2026-12-09): a re-slide in a slide-hop chain gets no slide boost and keeps (1 - this)
## of your horizontal speed on its landing tick, so a chain always fades (strafing slows the fade).
## A hard landing still adds its landing bonus. 0 = re-slides lose nothing.
@export_range(0.0, 0.5, 0.01) var slide_hop_loss: float = 0.05

@export_group("Air")
@export var air_accel: float = 19.2  ## air control below your run speed
@export var air_strafe_accel: float = 40.0
@export var air_wish_cap: float = 0.8
@export var air_speed_limit: float = 17.0
## Global top speed (horizontal), whatever you're doing: 22 m/s since 2026-12-07 (20 on 2026-12-05; TagRush: 30).
## Unstoppable still adds its bonus on top.
@export var speed_cap: float = 22.0
@export var gravity: float = 16.0
@export var jump_v: float = 6.4
@export var jump_buffer: float = 0.1  ## a jump pressed this long before landing still happens

@export_group("Mantle")
@export var mantle_min: float = -0.2  ## ledges from about level with your feet...
@export var mantle_max: float = 1.9  ## ...up to this high can be mantled onto
@export var mantle_max_up: float = 4.0  ## only while not still rising faster than this
@export var mantle_push: float = 3.5  ## forward speed over the ledge
@export var mantle_rise: float = 6.0  ## climbing speed up the face
@export var mantle_time: float = 0.6  ## longest a mantle can take
@export var mantle_keep: float = 0.92  ## share of your speed carried over the ledge
@export var mantle_rise_max: float = 14.0  ## fastest climb up the face
@export var mantle_rise_time: float = 0.12
@export var mantle_slide_boost: float = 4.0  ## extra speed for a slide started just after a mantle...
@export var mantle_slide_window: float = 0.6  ## ...within this long
@export var mantle_reach: PackedFloat32Array = PackedFloat32Array([0.15, 0.45])  ## past the wall's face to look for the top

@export_group("Window vault")
@export var vault_sill_min: float = 0.25  ## on the ground, a sill at least this high above your feet (up to mantle_max)
@export var vault_air_above: float = 0.7  ## in the air, your feet may be up to this far above the sill (you drop onto it)
@export var vault_lintel_max: float = 2.2  ## a window has a top this close over its sill (open sky: a wall, the mantle's)
@export var vault_max_deg: float = 70.0  ## moving at most this far off straight into the window...
@export var vault_look_deg: float = 15.0  ## ...and looking at it: the opening within this of your view
@export var vault_ahead: float = 0.3  ## looks this far past your capsule for the wall...
@export var vault_ahead_time: float = 0.15  ## ...plus this many seconds of your speed
@export var vault_drop_max: float = 1.0  ## how far the probe looks below the sill for the far floor (reported as a drop)
@export var vault_time: float = 0.9  ## longest a vault can take
@export var vault_center_rate: float = 12.0  ## pull toward the opening's middle (per second of offset)...
@export var vault_center_max: float = 3.0  ## ...at most this fast sideways

@export_group("Slide")
@export var slide_step_max: float = 0.65  ## a slide rides up over anything this low
@export var slope_accel_ramp: float = 0.6  ## extra downhill acceleration per second on the slope
@export var max_slide_speed: float = 20.0
@export var slide_start_min: float = 5.5
@export var slide_friction: float = 3.2
@export var slide_drag: float = 0.12  ## extra slowdown per m/s above sprint speed
@export var slide_boost: float = 3.6  ## speed a slide adds when it starts...
@export var slide_boost_cd: float = 2.0  ## ...at most once every this many seconds
@export var land_slide_min_fall: float = 7.0  ## landing in a slide faster than this (down)...
@export var land_slide_gain: float = 0.45  ## ...turns this share of the extra fall speed into slide speed
@export var slide_end: float = 3.6
@export var slide_cd: float = 0.6

@export_group("Wall run")
@export var wallrun_min_speed: float = 3.0
@export var wallrun_time: float = 1.75  ## longest a single wall run lasts
@export var wallrun_gravity: float = 2.5  ## gravity on the wall at the start of a run...
@export var wallrun_gravity_end: float = 9.0  ## ...building to this, so a run slowly sinks
@export var wallrun_start: float = 7.0  ## a run starts at least this fast
@export var wallrun_speed: float = 10.5  ## and speeds you up towards this
@export var wallrun_accel: float = 4.0
@export var wallrun_lift: float = 1.4  ## a little upward pop when a run starts
## No wall run starts with a building floor or roof this close above your waist: indoors.
@export var wallrun_roof_check: float = 6.0
## A run only starts off a wall at your side: its normal may be at most this far off your left or
## right (your facing), so a wall in front of you or behind you never starts one.
@export_range(0.0, 90.0, 0.5) var wallrun_side_max_deg: float = 45.0
## A run turns with a curving wall (the arena border) when the wall beside you is within this
## angle of the one you're running on; a sharper turn (a corner, a bend) ends the run instead.
## The border's facets turn 3.75 degrees (96 segments, every radius): 8 leaves margin.
@export_range(0.0, 89.0, 0.5) var wallrun_follow_deg: float = 8.0
## ...and only a gentle curve: the wall may turn at most this much per meter run along it since it
## last turned (the border turns ~0.8-1.5 deg/m). Round towers' 15-degree facets already fail the
## cap above; this catches tight curves of small facets (7-degree facets every meter = 7 deg/m).
## A run starts as if wallrun_follow_deg / this many meters had passed, so its first turn is
## gated by the cap alone.
@export_range(0.0, 45.0, 0.1) var wallrun_follow_max_deg_per_m: float = 4.0

@export_group("Wall jump")
@export var walljump_boost: float = 2.5
@export var walljump_out: float = 6.0
@export var walljump_up: float = 6.2
@export var walljump_free: int = 3  ## wall jumps before fatigue sets in
@export var walljump_fatigue: float = 0.75  ## each later wall jump keeps 75% of the previous one's speed
@export var fatigue_gravity_step: float = 0.5  ## ...and adds +50% gravity
@export var fatigue_gravity_max: float = 6.0  ## up to 600%

@export_group("World")
## Moving this fast or faster into a shut door flings it open: any run (walk 5.0, sprint 7.4), but not
## a crouch (2.8) or an aimed walk (3.1), so you can still creep up to a door. Was 5.5 (sprint only).
@export var door_slam_speed: float = 4.0
## ...and a door this many seconds ahead at your speed flings open before you reach it. Was 0.15
## (about 1.1 m at a sprint); 0.05 is about 0.37 m, and DoorSystem.swing_time (0.06 s) still clears
## the leaf before you reach it at every speed up to the cap (keter 2026-12-10: "must be closer").
@export var door_fling_ahead: float = 0.05
## ...but only when you run directly at it: your movement within this many degrees of straight at
## the leaf's face, or at the doorway while heading into the leaf (DoorSystem.run_at). A glancing
## bump stops you like a wall.
@export var door_fling_cone_deg: float = 30.0
@export var rocket_flame_time: float = 0.6


## Bounce pads: sqrt(2) x jump speed = 2x the jump height.
func bounce_v() -> float:
	return jump_v * 1.4142
