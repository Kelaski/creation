class_name Motor
extends Node
## How a player moves: running, sliding, wall runs, wall jumps, mantling and jumping, ported
## from TagRush (scripts/player/player_movement.gd) with every number unchanged. Player's
## _rollback_tick calls begin_tick, then AbilitySlots.tick, then finish_tick. Every field in
## STATE_PROPS is saved and rewound by netfox, so a tick must depend only on them, the input
## and the world. Nothing here plays sound or reads Input: events are counters (jump_count...)
## that PlayerEvents turns into signals.

enum JumpKind { GROUND, WALL, DOUBLE, ROCKET }

# Collision layers (bit values), as in TagRush.
const L_FLOOR: int = 1  ## interior floors and roofs (Phantom can drop through)
const L_WALL: int = 2  ## walls and furniture
const L_PLAYER: int = 4
const L_DOOR: int = 8
const L_SOLID: int = 16  ## ground, roads and the border's floor skirt (never passable)
const L_BOUNCE: int = 32  ## bounce pads
const L_SKY: int = 64  ## sky barrier: stops players
## The arena border's ring (ArenaBorder). Not in any player movement mask: the motor keeps you
## inside its true circle itself (_border_clip / _border_hold), so its 96 flat facets never stop
## you at a seam. Everything else that meets the border (shots, grenades, hooks, warps, the
## wall-run rays in MotorProbe) includes this bit. Bit 8: bit 6 (32) is already L_BOUNCE.
const L_BORDER: int = 128
## Labeled rooms and open windows (BuildingLabels, Area3Ds): only the motor's own queries see them.
const L_INTERIOR: int = 256
const L_WINDOW: int = 512
## Hitboxes (docs/decisions/2026-12-19-hitboxes.md). A model whose simple collision covers gaps you
## can see through has that collision on L_OPEN (a wall or furniture) or L_OPEN_FLOOR, which stop
## bodies only, and its drawn surface on L_SHOT, which stops shots only.
const L_SHOT: int = 2048  ## bit 1024 is Ragdoll.LAYER
const L_OPEN: int = 4096
const L_OPEN_FLOOR: int = 8192
const WALLS: int = L_WALL | L_OPEN  ## every wall and piece of furniture a body meets
const FLOORS: int = L_FLOOR | L_OPEN_FLOOR  ## every floor and roof a body meets
const MASK_FULL: int = FLOORS | WALLS | L_DOOR | L_SOLID | L_SKY  ## players never collide with players (nor the border ring: see L_BORDER)
const BORDER_EPS: float = 0.0001  ## a move ending this close outside the border circle is held on it without counting as contact
const OOB_Y: float = -25.0
## A wall run stops dead on hitting a face turned back against the run by more than this (dot of
## its flat normal with the run direction): about 15 degrees off the wall's own plane.
const RUN_HIT_DOT: float = -0.25
const OOB_RESET_Y: float = 2.0
const VAULT_HEAD_SPARE: float = 0.3  ## a crouched body may come in this far above a window's sill

const STATE_PROPS: PackedStringArray = [
	"pitch", "crouching", "sliding", "sprinting", "wallrunning",
	"slide_dir", "slide_cooldown", "coyote", "bounce_cooldown", "dj_ready",
	"wall_normal", "wall_follow_dist", "wallrun_t", "wallrun_cooldown", "last_wall_normal",
	"wall_touch_t", "wall_touch_n", "wall_jump_t", "wall_jump_n", "wall_jumps",
	"land_arc_left", "slope_t", "air_fall", "recent_fall", "recent_fall_t",
	"jump_buffer_left", "land_grace_left", "air_side_key", "slide_boost_cooldown", "slide_pending_boost", "slide_hop", "slide_count",
	"mantle_cooldown", "mantle_t", "mantle_dir", "mantle_top", "mantle_speed", "mantle_slide_t",
	"vault_t", "vault_dir", "vault_face", "vault_top", "vault_speed", "vault_exit", "vault_heading",
	"jump_count", "last_jump_kind", "land_count", "last_land_speed", "bounce_count", "mantle_count", "wall_side",
	"contact_floor", "contact_wall", "contact_ceiling", "contact_floor_normal", "contact_wall_normal",
	"valid", "spawn_freeze_left", "push_count", "push_key", "push_tick", "eye_drop", "eye_drop_v",
]
static var _NET: PackedState = PackedState.new(STATE_PROPS)
## What other players' games get instead (see Player.view_state): the fields anything outside this
## component reads (events, visuals, abilities, combat). The rest only drives this player's own
## simulation, which only its own game and the host run.
const VIEW_PROPS: PackedStringArray = [
	"pitch", "crouching", "sliding", "sprinting", "wallrunning", "dj_ready",
	"mantle_t", "vault_t", "jump_count", "last_jump_kind", "land_count", "last_land_speed", "bounce_count",
	"mantle_count", "wall_side", "valid", "spawn_freeze_left", "eye_drop",
]
static var _VIEW: PackedState = PackedState.new(VIEW_PROPS)
var view_state: Variant:
	get:
		return _pack_view()
	set(v):
		_unpack_view(v)
## All of STATE_PROPS as one value: what netfox records and sends (see PackedState).
var net_state: Variant:
	get:
		return _pack_state()
	set(v):
		if not _unpack_state(v):
			valid = false  # an empty netfox state: Player keeps the last good place

const FOLLOW_SAME_DEG: float = 0.01  ## a re-sampled wall normal this close is the same wall (float noise)
const FOLLOW_OFF: float = -1.0  ## wall_follow_dist once a run has met a curve too tight to follow
const MAX_PUSHES: int = 16  ## push requests kept (far more than a 12-tick rewind can reach back over)

@export var tuning: MoveTuning

var slots: AbilitySlots  ## set by Player; null means no abilities
var weapon: PlayerWeapon  ## set by Player; null means no weapon speed change

# --- State (rewound by netfox)
var pitch: float = 0.0
var crouching: bool = false
var sliding: bool = false
var sprinting: bool = false
var wallrunning: bool = false
var slide_dir: Vector3 = Vector3.ZERO
var slide_cooldown: float = 0.0
var coyote: float = 0.0
var bounce_cooldown: float = 0.0  ## stops a bounce pad firing again while you leave it
var dj_ready: bool = true  ## Double Jump is ready (resets on landing)
var wall_normal: Vector3 = Vector3.ZERO
var wall_follow_dist: float = 0.0  ## meters run along the wall since wall_normal last turned; FOLLOW_OFF: not following (see _follow_wall)
var wallrun_t: float = 0.0
var wallrun_cooldown: float = 0.0
var last_wall_normal: Vector3 = Vector3.ZERO
var wall_touch_t: float = 0.0  ## coyote: recently touched a wall in the air
var wall_touch_n: Vector3 = Vector3.ZERO
var wall_jump_t: float = 0.0  ## coyote: recently left a wall run
var wall_jump_n: Vector3 = Vector3.ZERO
var wall_jumps: int = 0  ## wall jumps since you last touched the floor
var land_arc_left: float = 0.0  ## time left in which turning arcs (see land_arc_time)
var slope_t: float = 0.0
var air_fall: float = 0.0  ## fastest you were falling since you left the ground
var recent_fall: float = 0.0  ## how hard you last landed, for a slide started just after
var recent_fall_t: float = 0.0  ## ...and how long that still counts
var jump_buffer_left: float = 0.0  ## a jump press waiting for you to land
var land_grace_left: float = 0.0  ## time left without ground friction after landing
## The side key held alone (A -1, D +1, else 0) on your last tick in the air: landing with it still
## held keeps the hop window, so strafe hops need no forward key (2026-12-11-no-forward-needed).
var air_side_key: int = 0
var slide_boost_cooldown: float = 0.0
var slide_pending_boost: bool = false  ## a slide started in the air gets its boost when it lands
var slide_hop: bool = false  ## a jump ended a slide and you haven't landed since (slide_hop_reslide)
var slide_count: int = 0  ## slides started, for checks
var mantle_cooldown: float = 0.0
var mantle_t: float = 0.0  ## time left in a mantle
var mantle_dir: Vector3 = Vector3.ZERO
var mantle_top: float = 0.0  ## height of the ledge being climbed
var mantle_speed: float = 0.0
var mantle_slide_t: float = 0.0  ## a slide now gets mantle_slide_boost
var vault_t: float = 0.0  ## time left in a window vault (counts as a mantle for events)
var vault_dir: Vector3 = Vector3.ZERO  ## straight through the window
var vault_face: Vector3 = Vector3.ZERO  ## the window's face at its middle, at sill height
var vault_top: float = 0.0  ## the sill's top
var vault_speed: float = 0.0
var vault_exit: float = 0.0  ## meters past vault_face (along vault_dir) where you're through
var vault_heading: Vector3 = Vector3.ZERO  ## the way you were going in: you come out going that way

# --- Event counters (rewound too, so a replayed tick never repeats an event)
var jump_count: int = 0
var last_jump_kind: int = JumpKind.GROUND
var land_count: int = 0
var last_land_speed: float = 0.0
var bounce_count: int = 0
var mantle_count: int = 0
var wall_side: int = 0  ## during a wall run: -1 wall on your left, +1 on your right

## Always true in a real state. netfox can send a state for a tick the host never recorded,
## which decodes with every value null: then this reads false and Player won't simulate from it.
var valid: bool = true
## Just after spawning, movement keys and presses do nothing for this long (looking still works).
var spawn_freeze_left: float = 0.0
## Meters your eyes are below standing height now, and how fast that changes: eased between standing,
## crouched and sliding, so shots start where you see from (PlayerCamera eases the same way per frame).
var eye_drop: float = 0.0
var eye_drop_v: float = 0.0
## Blast pushes (the Life pattern): push_key / push_tick name the last push request applied, and
## push_count counts the ones that moved you. Requests apply in (tick, key) order, once each.
var push_count: int = 0
var push_key: String = ""
var push_tick: int = -1

## Push requests from the host's blasts, in (tick, key) order: {key, tick, vel}. Not rewound on
## purpose: a replay from before a request's tick has to find it again.
var _pushes: Array[Dictionary] = []

# --- Contacts from the last move (rewound too). CharacterBody3D's own is_on_floor() and friends
# describe its latest move_and_slide, which on a replayed tick is a later tick's: reading them
# would make replays disagree with the original run.
var contact_floor: bool = false
var contact_wall: bool = false
var contact_ceiling: bool = false
var contact_floor_normal: Vector3 = Vector3.UP
var contact_wall_normal: Vector3 = Vector3.ZERO

# --- Worked out at the start of each tick, used by the steps after it (not state)
var hvel: Vector3 = Vector3.ZERO
var _input: PlayerInput
var _frozen: bool = false  ## the pre-round freeze is on this tick (Player says so)
var _move_in: Vector2 = Vector2.ZERO
var _wish: Vector3 = Vector3.ZERO
var _air_side: Vector3 = Vector3.ZERO  ## the A / D part of your input (air strafing)
var _yaw: float = 0.0
var _crouch_tap: bool = false
var _any_crouch_tap: bool = false
var _want_crouch: bool = false
var _jump_tap: bool = false
var _on_floor: bool = false
var _landed_fall: float = 0.0  ## how hard you just landed, 0 if you didn't
var _speed_now: float = 0.0
var _forward_in: bool = false
var _side_only: bool = false  ## A / D held with neither forward nor backward
var _sprint_in: bool = false
var _mantling: bool = false
var _vaulting: bool = false

@onready var _body: CharacterBody3D = get_parent() as CharacterBody3D
@onready var _shape: CollisionShape3D = _body.get_node(^"CollisionShape3D") as CollisionShape3D
var _probe: MotorProbe
## _door_ahead's query and answers, kept between ticks (see MotorProbe's).
var _door_query := PhysicsShapeQueryParameters3D.new()
var _door_cast := PhysicsCastMotionResult3D.new()
var _door_touch := PhysicsIntersectShapeResult3D.new()
var _border: ArenaBorder  ## cached by arena_border()
var _border_serial: int = -1  ## ArenaBorder.serial when _border was looked up
var _border_touch: bool = false  ## this tick's move met the border circle (read by _record_contacts in the same tick; not state)


func _ready() -> void:
	_shape.shape = _shape.shape.duplicate()  # crouching changes its height: one per player
	_probe = MotorProbe.new(_body, _shape, tuning, arena_border)
	_body.collision_mask = MASK_FULL
	_door_query.shape = _shape.shape
	_door_query.collision_mask = L_DOOR
	_door_query.exclude = [_body.get_rid()]
	_door_touch.max_intersections = 4


## Back to standing still with nothing running (spawning, tests). push_key / push_tick stay:
## they're what stops a push that already happened (or was skipped) applying again.
func reset_state() -> void:
	var fresh := Motor.new()
	for prop: String in STATE_PROPS:
		if prop != "push_key" and prop != "push_tick":
			set(prop, fresh.get(prop))
	fresh.free()
	hvel = Vector3.ZERO
	_set_crouch_shape(false)


# ------------------------------------------------------------------ pushes

## Host (Combat, through _ev_pushed): a blast adds `vel` to this player on `tick`. `key` names the
## request ("push@<grenade>@<player>"), so asking again changes nothing.
func request_push(key: String, tick: int, vel: Vector3) -> void:
	for r: Dictionary in _pushes:
		if r["key"] == key:
			return
	var at: int = _pushes.size()
	while at > 0 and _push_after(int(_pushes[at - 1]["tick"]), String(_pushes[at - 1]["key"]), tick, key):
		at -= 1
	_pushes.insert(at, {"key": key, "tick": tick, "vel": vel})
	if _pushes.size() > MAX_PUSHES:
		_pushes.pop_front()


## Start of each tick (Player, right after Life's requests, alive or not): applies, in order and
## once each, every push due by `tick` after the last applied one. With `allowed` false (dead or
## spawn-protected on that tick) a due push is used up without moving you. As TagRush push():
## adds the speed, ends a slide and a wall run. True if a push moved you.
func tick_pushes(tick: int, allowed: bool) -> bool:
	var moved: bool = false
	for req: Dictionary in _pushes:
		var t: int = req["tick"]
		if t > tick:
			break
		if not _push_after(t, req["key"], push_tick, push_key):
			continue
		push_tick = t
		push_key = req["key"]
		if not allowed:
			continue
		_body.velocity += req["vel"] as Vector3
		sliding = false
		if wallrunning:
			end_wallrun()
		push_count += 1
		moved = true
	return moved


## True if push (t, key) comes after (t2, key2).
func _push_after(t: int, key: String, t2: int, key2: String) -> bool:
	return t > t2 or (t == t2 and key > key2)


# ------------------------------------------------------------------ tick

## Everything up to (not including) moving the body: player.gd:391-407 in TagRush.
## `frozen` (the pre-round freeze): the move, jump and crouch keys do nothing this tick; looking
## around still works.
func begin_tick(input: PlayerInput, delta: float, frozen: bool = false) -> void:
	_input = input
	_frozen = frozen
	_set_crouch_shape(crouching)  # match the shape to the (possibly rewound) state
	_body.collision_mask = slots.collision_mask_now() if slots else MASK_FULL  # ...and the mask (Phantom)
	_sync_body()
	slide_cooldown = maxf(0.0, slide_cooldown - delta)
	wallrun_cooldown = maxf(0.0, wallrun_cooldown - delta)
	_read_input(delta)
	_update_ground(delta)
	_update_wall_contact(delta)
	_try_start_mantle()
	_try_start_vault()
	_try_start_wallrun()
	_try_start_slide()
	if wallrunning:
		_run_on_wall(delta)
	elif sliding:
		_slide_along(delta)
	else:
		_walk_or_steer(delta)
	_set_crouch_shape(crouching)
	_climb_mantle(delta)
	_climb_vault(delta)
	if not _on_floor and not wallrunning and not _mantling and not _vaulting:
		var fall_mult: float = tuning.fall_gravity_mult if _body.velocity.y < 0.0 else 1.0
		_body.velocity.y -= tuning.gravity * gravity_mult() * fall_mult * delta
	_try_jump()


## Applies the speed worked out this tick and moves the body.
func finish_tick(delta: float) -> void:
	if hvel.length() > _speed_cap():
		hvel = hvel.normalized() * _speed_cap()
	# This tick's move is hvel * delta at any frame rate (physics_factor below only undoes
	# move_and_slide's own frame delta), so the border is checked against exactly that move.
	hvel = _border_clip(hvel, delta)
	_body.velocity.x = hvel.x
	_body.velocity.z = hvel.z
	_body.collision_mask = slots.collision_mask_now() if slots else MASK_FULL
	bounce_cooldown -= delta
	_check_bounce_pad(delta)
	if sliding and _on_floor:
		_probe.slide_step(hvel, delta)
	# move_and_slide moves velocity * its own frame delta (the physics step inside a physics frame,
	# else the process frame's): scale so it moves exactly one tick's worth. Not netfox's
	# physics_factor, which divides integers in a physics frame (60 Hz physics / 128 Hz ticks = 0).
	var frame_dt: float = _body.get_physics_process_delta_time() if Engine.is_in_physics_frame() else _body.get_process_delta_time()
	var f: float = delta / frame_dt if frame_dt > 0.0 else 1.0
	var start: Vector3 = _body.global_position
	var v0: Vector3 = _body.velocity
	var scaled: Vector3 = v0 * f
	_body.velocity = scaled
	_body.move_and_slide()
	# f depends on this machine's frame time: dividing back would round differently on the host and
	# on a joiner, and the joiner would take its own prediction for wrong (a replay). Unchanged by the
	# move (nothing hit): keep the velocity exactly.
	_body.velocity = v0 if _body.velocity == scaled else _body.velocity / f
	if tuning.cap_after_move:
		# A fast landing on a slope turns fall speed into horizontal speed: hold the cap here too.
		var h: Vector3 = Vector3(_body.velocity.x, 0.0, _body.velocity.z)
		if h.length() > _speed_cap():
			h = h.normalized() * _speed_cap()
			_body.velocity.x = h.x
			_body.velocity.z = h.z
	_border_hold(start)
	_record_contacts()
	_slam_doors()
	if wallrunning and _hit_ahead():
		# Ran into something on the wall (a sign, an AC unit, a corner): stop dead and drop beside
		# the wall, rather than being turned away from it.
		_body.velocity.x = 0.0
		_body.velocity.z = 0.0
		hvel = Vector3.ZERO
		end_wallrun()
	if _body.global_position.y < OOB_Y:
		_body.global_position = Vector3(_body.global_position.x, OOB_RESET_Y, _body.global_position.z)
		_body.velocity = Vector3.ZERO
		refresh_contacts()
	wall_side = 0
	if wallrunning:
		var right: Vector3 = Basis(Vector3.UP, _yaw).x
		wall_side = 1 if wall_normal.dot(right) < 0.0 else -1
	_ease_eye(delta)


## Running at door_slam_speed or faster directly at a door (door_fling_cone_deg) flings it away from
## you, shut or open (TagRush; keter 2026-12-05 and 2026-12-10): the doors this move hit, and the
## first one your capsule would reach within door_fling_ahead seconds at this speed, so it is swinging
## clear before you get there. DoorSystem.slam (the host decides, a joiner predicts its own). Phasing
## (Phantom) leaves doors alone.
func _slam_doors() -> void:
	if hvel.length() < tuning.door_slam_speed or (_body.collision_mask & L_DOOR) == 0:
		return
	var doors: DoorSystem = DoorSystem.find(get_tree())
	if doors == null:
		return
	var run: Vector3 = Vector3(hvel.x, 0.0, hvel.z).normalized()
	var cone: float = cos(deg_to_rad(tuning.door_fling_cone_deg))
	for i: int in _body.get_slide_collision_count():
		var c: Object = _body.get_slide_collision(i).get_collider()
		if c != null and c.has_meta(&"door"):
			var hit: Door = c.get_meta(&"door") as Door
			if doors.run_at(hit, run, cone):
				doors.slam(hit, _body.global_position)
	var ahead: Door = _door_ahead()
	if ahead != null and doors.run_at(ahead, run, cone):
		doors.slam(ahead, _body.global_position)


## The first door (any leaf on L_DOOR) the capsule would meet moving door_fling_ahead seconds along
## hvel, or null. Doors only: a wall in between doesn't hide one (the reach is about a meter).
func _door_ahead() -> Door:
	var motion: Vector3 = Vector3(hvel.x, 0.0, hvel.z) * tuning.door_fling_ahead
	if motion.is_zero_approx():
		return null
	var space: PhysicsDirectSpaceState3D = _body.get_world_3d().direct_space_state
	_door_query.transform = _shape.global_transform
	_door_query.motion = motion
	if not space.cast_motion_into(_door_query, _door_cast) or _door_cast.unsafe_fraction >= 1.0:
		return null
	_door_query.transform.origin += motion * _door_cast.unsafe_fraction
	if not space.intersect_shape_into(_door_query, _door_touch):
		return null
	for i: int in _door_touch.get_intersection_count():
		var c: Object = _door_touch.get_collider(i)
		if c != null and c.has_meta(&"door"):
			return c.get_meta(&"door") as Door
	return null


## This tick's move ran into something facing back against the run (more than RUN_HIT_DOT):
## an object on the wall, or a wall across your path. Only this move's collisions decide it.
func _hit_ahead() -> bool:
	var run: Vector3 = Vector3(hvel.x, 0.0, hvel.z)
	if run.length_squared() < 0.0001:
		return false
	run = run.normalized()
	for i: int in _body.get_slide_collision_count():
		var n: Vector3 = _body.get_slide_collision(i).get_normal()
		if absf(n.y) < 0.7 and Vector3(n.x, 0.0, n.z).normalized().dot(run) < RUN_HIT_DOT:
			return true
	return false


# ------------------------------------------------------------------ the arena border
# The ring (ArenaBorder) is 96 flat facets, and pushing into the seam between two of them stopped
# you dead: move_and_slide left only their vertical crease. So the ring is on L_BORDER, out of the
# movement mask, and the motor holds you inside its true circle instead: the inner face `radius`
# round the border's XZ center, less the capsule radius and safe margin (border_limit). At the
# circle you are against a wall whose normal is the inward radial (_record_contacts), so wall runs,
# wall jumps and the side rule see it as any wall. Only the border's center and radius and the
# body's (rewound) transform decide it, never the frame rate: replays match.

## The border keeping this body in (cached; looked up again only when ArenaBorder.serial
## changes, i.e. a border joined or left the tree), or null: no constraint (test scenes).
func arena_border() -> ArenaBorder:
	if _border_serial != ArenaBorder.serial or (_border != null and not is_instance_valid(_border)):
		_border_serial = ArenaBorder.serial
		_border = ArenaBorder.for_world(_body.get_world_3d())
	return _border


## Farthest the body's center may be from the border's center (XZ), or -1 with no border.
func border_limit() -> float:
	var b: ArenaBorder = arena_border()
	if b == null or b.radius <= 0.0:
		return -1.0
	return b.radius - (_shape.shape as CapsuleShape3D).radius - _body.safe_margin


## The body's XZ offset from the border's center (y = 0). Only call with a border.
func _border_offset() -> Vector3:
	var c: Vector3 = _border.global_position
	return Vector3(_body.global_position.x - c.x, 0.0, _body.global_position.z - c.z)


## Before the move: the outward part of `v` (this tick's horizontal speed, moving for `dt`) that
## would carry you past the border circle is dropped, keeping what only takes you up to it, so you
## reach the circle exactly and slide round it.
func _border_clip(v: Vector3, dt: float) -> Vector3:
	_border_touch = false
	var lim: float = border_limit()
	if lim <= 0.0 or dt <= 0.0:
		return v
	var end: Vector3 = _border_offset() + Vector3(v.x, 0.0, v.z) * dt
	var r: float = end.length()
	if r <= lim:
		return v
	var n: Vector3 = end / r
	var out: float = v.dot(n)
	if out <= 0.0:
		return v
	_border_touch = true
	return v - n * minf(out, (r - lim) / dt)  # with all of it gone, end lands on the circle at n


## After the move (which began at `start`): a body that ended outside the border circle (the
## curve under a move along it, or a slide off something else) goes back onto it radially, and its
## outward speed goes. Nothing else keeps you in (the ring is out of your mask), so the circle is
## never left, beyond the couple of millimeters Jolt's recovery (keeping safe_margin off a wall)
## can push a body resting in a crease (2.3 mm measured). When a wall blocks that step back:
## - the tick began inside the circle: you were pushed out along the back of something set close
##   to the ring (a Rim dome: a gap narrower than you), wedged between it and the border. You stop
##   at the last free point of this tick's own travel that is still on the circle (the crease),
##   as against any two walls, keeping your speed along it; nothing squeezes into the gap;
## - the tick began outside (a depenetration, a teleport): you step back in as far as the wall
##   lets you, and never end further out than you started, so each tick gets you nearer.
## The body's contacts stay those of this tick's move_and_slide (the walls it met; the floor
## under a point at most one tick's travel away).
func _border_hold(start: Vector3) -> void:
	var lim: float = border_limit()
	if lim <= 0.0:
		return
	var p: Vector3 = _border_offset()
	var r: float = p.length()
	if r <= lim:
		return
	var n: Vector3 = p / r
	var c: Vector3 = _border.global_position
	var back: Vector3 = Vector3(c.x + n.x * lim, _body.global_position.y, c.z + n.z * lim) - _body.global_position
	if not _blocked(back):
		_body.global_position += back
	else:
		var s0: Vector2 = Vector2(start.x - c.x, start.z - c.z)
		if s0.length() > lim + BORDER_EPS:
			_step_in(back, s0.length(), start)
		else:
			_stop_at_crease(start, lim)
	_strip_outward()
	if r > lim + BORDER_EPS:
		_border_touch = true


## Wedged (the tick began inside the circle at `start`): the body goes as far as it can from
## `start` straight towards where its move would have ended, put back on the circle (radially).
## Both ends are on or inside the circle (start within Jolt's recovery of it) and it is convex, so
## the whole path is too; the wall that pushed you out stops you on it (move_and_collide): you
## rest in the crease. Horizontal first, then the tick's vertical part.
func _stop_at_crease(start: Vector3, lim: float) -> void:
	var end: Vector3 = _body.global_position
	var c: Vector3 = _border.global_position
	var n: Vector2 = Vector2(end.x - c.x, end.z - c.z).normalized()
	var target: Vector2 = Vector2(c.x, c.z) + n * lim
	_body.global_position = start
	var flat: Vector3 = Vector3(target.x - start.x, 0.0, target.y - start.z)
	if flat.length_squared() > 0.00000001:
		_body.move_and_collide(flat, false, _body.safe_margin)
	var rise: Vector3 = Vector3(0.0, end.y - start.y, 0.0)
	if rise.length_squared() > 0.00000001:
		_body.move_and_collide(rise, false, _body.safe_margin)


## The tick began `r_start` out from the border's center, beyond the circle: step along `back`
## (towards the circle) as far as walls allow, and if the body still ended further out than it
## started, put it back where the tick began (X and Z), which was free.
func _step_in(back: Vector3, r_start: float, start: Vector3) -> void:
	_body.move_and_collide(back, false, _body.safe_margin)
	if _border_offset().length() > r_start:
		_body.global_position = Vector3(start.x, _body.global_position.y, start.z)


## The body's speed out of the circle (along the radial where it is now) goes.
func _strip_outward() -> void:
	var n: Vector3 = _border_offset().normalized()
	var out: float = _body.velocity.x * n.x + _body.velocity.z * n.z
	if out > 0.0:
		_body.velocity.x -= n.x * out
		_body.velocity.z -= n.z * out


## A wall (not a floor or slope) in the way of moving the body by `step`.
func _blocked(step: Vector3) -> bool:
	if step.length_squared() < 0.00000001:
		return false
	var hit: KinematicCollision3D = _body.move_and_collide(step, true, _body.safe_margin, false, 4)
	if hit == null:
		return false
	for i: int in hit.get_collision_count():
		var hn: Vector3 = hit.get_normal(i)
		if absf(hn.y) < 0.7 and hn.dot(step) < 0.0:
			return true
	return false


## Works out floor / wall contact where the body is now, without moving it (spawning, teleports).
func refresh_contacts() -> void:
	var v: Vector3 = _body.velocity
	_body.velocity = Vector3.ZERO
	_body.move_and_slide()
	_body.velocity = v
	_border_touch = false  # a move of zero never pushes into the border
	_record_contacts()


## CharacterBody3D remembers things from its last move_and_slide (whether it was on the floor,
## which decides floor snapping). After netfox rewinds the transform that memory belongs to a
## later tick, so a replay would move differently. A move of zero from the rewound spot resets
## it. The contacts Motor reads stay the recorded ones; on the floor, the floor is found again.
func _sync_body() -> void:
	var v: Vector3 = _body.velocity
	var snap: float = _body.floor_snap_length
	_body.velocity = Vector3.ZERO
	_body.floor_snap_length = 0.0  # only refresh its memory: never move (snap) the rewound body
	_body.move_and_slide()
	_body.floor_snap_length = snap
	# That zero move also forgot whether the body was on the floor, and the tick's real move only
	# snaps down to the floor (as TagRush's does) when it was. Standing on the floor in the rewound
	# state: re-find it, so running never flickers into the air for a tick (air control, then a
	# "landing" that slows turning). Deterministic: only the rewound transform and contacts decide it.
	if contact_floor:
		_body.apply_floor_snap()
	_body.velocity = v


func _record_contacts() -> void:
	contact_floor = _body.is_on_floor()
	contact_wall = _body.is_on_wall()
	contact_ceiling = _body.is_on_ceiling()
	contact_floor_normal = _body.get_floor_normal() if contact_floor else Vector3.UP
	contact_wall_normal = _body.get_wall_normal() if contact_wall else Vector3.ZERO
	if _border_touch and not contact_wall:
		# Against the border circle: a wall facing the center (a real wall met in the same move wins).
		contact_wall = true
		contact_wall_normal = -_border_offset().normalized()


## World queries (abilities use them too).
func probe() -> MotorProbe:
	return _probe


## The CharacterBody3D this moves (abilities read and set its velocity and position).
func body() -> CharacterBody3D:
	return _body


## Where the player's eyes are (aim origin): eye height follows crouching and sliding, eased.
func eye_position() -> Vector3:
	return _body.global_position + Vector3(0.0, tuning.eye_stand - eye_drop, 0.0)


## How far below standing height the eyes are heading (meters).
func eye_drop_target() -> float:
	if sliding:
		return tuning.eye_stand - tuning.eye_slide
	return tuning.eye_stand - tuning.eye_crouch if crouching else 0.0


## How fast they get there (see SmoothDamp).
func eye_ease_rate() -> float:
	return tuning.eye_ease if contact_floor or eye_drop_target() > eye_drop else tuning.eye_ease_air


## Rounded to steps a 32-bit float holds exactly: a state that went over the network then replays to
## the same values as the one that never left.
func _ease_eye(delta: float) -> void:
	var to: float = eye_drop_target()
	var next: Vector2 = SmoothDamp.step(Vector2(eye_drop, eye_drop_v), to, eye_ease_rate(), delta)
	if absf(next.x - to) < 0.001 and absf(next.y) < 0.02:
		next = Vector2(to, 0.0)
	eye_drop = snappedf(next.x, 1.0 / 8192.0)
	eye_drop_v = snappedf(next.y, 1.0 / 1024.0)


## The way the player is looking (from this tick's yaw and pitch).
func aim_dir() -> Vector3:
	return -(Basis(Vector3.UP, _yaw) * Basis(Vector3.RIGHT, pitch)).z


## This tick's movement input as a world direction (length up to 1).
func wish_dir() -> Vector3:
	return _wish


## This tick's velocity as worked out so far (before finish_tick moves the body), the horizontal
## part held to the speed cap as the move will hold it.
func velocity_now() -> Vector3:
	var h: Vector3 = hvel.limit_length(_speed_cap())
	return Vector3(h.x, _vertical_now(), h.z)


## This tick's vertical speed. Standing on the floor, the pull that holds you to it is not speed.
func _vertical_now() -> float:
	return maxf(_body.velocity.y, 0.0) if _on_floor else _body.velocity.y


## The bat's swing: your whole speed (vertical included) gains `boost`, without passing `cap`
## (faster than that, it is kept), and all of it points along `dir` (unit length). Aiming down on
## the ground sends you along it. Ends a wall run; a slide carries on the new way unless the swing
## lifts you off the ground. Nothing during a mantle or a window vault (they move you themselves).
## False if it did nothing. Call between begin_tick and finish_tick.
func redirect(dir: Vector3, boost: float, cap: float) -> bool:
	if mantle_t > 0.0 or vault_t > 0.0:
		return false
	if _on_floor and dir.y < 0.0:
		var flat := Vector3(dir.x, 0.0, dir.z)
		dir = flat.normalized() if flat.length() > 0.001 else Basis(Vector3.UP, _yaw) * Vector3.FORWARD
	var speed: float = Vector3(hvel.x, _vertical_now(), hvel.z).length()
	speed += clampf(cap - speed, 0.0, boost)
	var v: Vector3 = dir * speed
	hvel = Vector3(v.x, 0.0, v.z)
	_body.velocity.y = v.y
	if wallrunning:
		end_wallrun()
	if sliding:
		if _on_floor and v.y > 0.0:
			sliding = false
			slide_pending_boost = false
			slide_cooldown = tuning.slide_cd
		elif hvel.length() > 0.001:
			slide_dir = hvel.normalized()
	return true


## Standing on the floor at the start of this tick.
func on_floor_now() -> bool:
	return _on_floor


# ------------------------------------------------------------------ hooks from abilities

## The held weapon's speed (the bat's bonus) times the passive's, as TagRush.
func _speed_mult() -> float:
	var w: float = weapon.stats().speed_mult if weapon != null and weapon.stats() != null else 1.0
	return w * (slots.speed_mult(self) if slots else 1.0)


func _speed_cap() -> float:
	return tuning.speed_cap + (slots.speed_cap_bonus() if slots else 0.0)


func _free_wall_jumps() -> int:
	return tuning.walljump_free + (slots.extra_wall_jumps() if slots else 0)


func _wall_fatigue() -> float:
	return MoveMath.wall_fatigue(wall_jumps, _free_wall_jumps(), tuning)


func _fatigue_gravity() -> float:
	return MoveMath.fatigue_gravity(wall_jumps, _free_wall_jumps(), tuning)


## Gravity multiplier now: wall-jump fatigue, and Moonwalker on top (Rocket Jump uses it).
func gravity_mult() -> float:
	return _fatigue_gravity() * (slots.gravity_mult() if slots else 1.0)


## Upward speed for a jump; an armed rocket jump launches higher. Counts the jump (abilities use it too).
func launch(v: float, kind: int) -> float:
	var out: float = slots.jump_speed(v, self) if slots else v
	jump_count += 1
	last_jump_kind = JumpKind.ROCKET if out > v + 0.01 else kind
	return out


# ------------------------------------------------------------------ steps

func _set_crouch_shape(c: bool) -> void:
	var capsule := _shape.shape as CapsuleShape3D
	var h: float = tuning.crouch_h if c else tuning.stand_h
	if not is_equal_approx(capsule.height, h):
		capsule.height = h
		_shape.position.y = h * 0.5


## Reads this tick's input: movement, look, crouch and jump.
func _read_input(delta: float) -> void:
	_move_in = _input.move
	_yaw = _input.yaw
	pitch = _input.pitch
	_body.rotation.y = _yaw
	var basis := Basis(Vector3.UP, _yaw)
	_wish = basis * Vector3(_move_in.x, 0.0, _move_in.y)
	_air_side = basis * Vector3(_move_in.x, 0.0, 0.0)
	if _wish.length() > 1.0:
		_wish = _wish.normalized()
	# Crouch / Slide (crouch_pressed) also starts slides; Crouch (crouch_only) only ever crouches.
	_crouch_tap = _input.crouch_pressed
	_any_crouch_tap = _crouch_tap or _input.crouch_only_pressed
	_want_crouch = _input.crouch_held
	_jump_tap = _input.jump_pressed
	var spawning: bool = spawn_freeze_left > 0.0
	if spawning:
		spawn_freeze_left -= delta
	if spawning or _frozen:
		_move_in = Vector2.ZERO
		_wish = Vector3.ZERO
		_air_side = Vector3.ZERO
		_crouch_tap = false
		_any_crouch_tap = false
		_want_crouch = false
		_jump_tap = false
	# A jump pressed just before you land happens the moment you touch down.
	jump_buffer_left = tuning.jump_buffer if _jump_tap else jump_buffer_left - delta


## Landing, leaving the ground, and the timers that depend on them.
func _update_ground(delta: float) -> void:
	_on_floor = contact_floor
	_landed_fall = 0.0
	recent_fall_t -= delta
	if _on_floor:
		_landed_fall = air_fall
		air_fall = 0.0
		if _landed_fall > 0.0:
			recent_fall = _landed_fall
			recent_fall_t = 0.3
			land_arc_left = tuning.land_arc_time
			land_grace_left = tuning.land_grace  # no ground friction for a moment: time a hop to keep your speed
			land_count += 1
			last_land_speed = _landed_fall
	else:
		air_fall = maxf(air_fall, -_body.velocity.y)
	land_grace_left -= delta
	land_arc_left -= delta
	if _on_floor:
		coyote = 0.12
		last_wall_normal = Vector3.ZERO
		if wallrunning:
			end_wallrun()
		dj_ready = true  # Double Jump resets on landing
		wall_jumps = 0  # ...and so does wall-jump fatigue
	else:
		coyote -= delta
	slide_boost_cooldown -= delta
	mantle_cooldown -= delta
	mantle_slide_t -= delta
	hvel = Vector3(_body.velocity.x, 0.0, _body.velocity.z)
	_speed_now = hvel.length()
	_forward_in = _move_in.y < -0.3
	# Sprint is the default pace: moving forward or sideways is always a sprint, except while
	# crouching or sliding, so nobody has to hold forward to keep up. Backward is a walk.
	_sprint_in = true
	_side_only = absf(_move_in.x) > 0.3 and absf(_move_in.y) <= 0.3
	if not _on_floor:
		air_side_key = signi(roundi(_move_in.x)) if _side_only else 0
	sprinting = _sprint_in and (_forward_in or _side_only) and not sliding and not _want_crouch


## Wall contact, remembered for 0.1 s.
func _update_wall_contact(delta: float) -> void:
	wall_touch_t -= delta
	wall_jump_t -= delta
	if not _on_floor and contact_wall:
		wall_touch_t = 0.1
		wall_touch_n = contact_wall_normal
	elif not _on_floor and not wallrunning and _speed_now > tuning.wallrun_min_speed:
		# A wall just beside you counts too, so running alongside one (without steering into it)
		# still starts a wall run.
		var side_n: Vector3 = _probe.side_wall(Basis(Vector3.UP, _yaw).x)
		if side_n != Vector3.ZERO:
			wall_touch_t = 0.1
			wall_touch_n = side_n


## Hold jump while you jump at a ledge (or fall past one), pushing into it, and you climb straight
## up onto it, keeping some of your speed. Works on window sills and roof parapets too.
func _try_start_mantle() -> void:
	var facing: Vector3 = Basis(Vector3.UP, _yaw) * Vector3.FORWARD
	if vault_t <= 0.0 and not _on_floor and not wallrunning and _forward_in and _input.jump_held and not _frozen and mantle_cooldown <= 0.0 and wall_touch_t > 0.0 and _body.velocity.y < tuning.mantle_max_up and facing.dot(-wall_touch_n) > 0.5:
		var into: Vector3 = -Vector3(wall_touch_n.x, 0.0, wall_touch_n.z).normalized()
		var mh: float = _probe.mantle_height(into, tuning.mantle_max)
		if mh > -1.0:
			mantle_t = tuning.mantle_time
			mantle_dir = into
			mantle_top = _body.global_position.y + maxf(mh, 0.0)
			mantle_speed = maxf(_speed_now * tuning.mantle_keep, tuning.mantle_push)
			mantle_cooldown = 0.5
			wall_touch_t = 0.0
			mantle_count += 1


## Airborne, moving along a wall, and either holding forward, holding a movement key into the
## wall, or hugging it. A run starts at least at wallrun_start, lifts you a little, and can't go
## straight back onto the wall you just left (another wall, or the floor, resets that). Never
## inside a building: in a labeled room, or (on an unlabeled building) with a building floor or
## roof overhead within wallrun_roof_check (MotorProbe.wall_indoors).
func _try_start_wallrun() -> void:
	var phasing: bool = slots != null and slots.collision_mask_now() != MASK_FULL
	if vault_t <= 0.0 and not _on_floor and not wallrunning and not phasing and wallrun_cooldown <= 0.0 and wall_touch_t > 0.0:
		var n: Vector3 = wall_touch_n
		var n_flat: Vector3 = Vector3(n.x, 0.0, n.z).normalized()
		var into_wall: bool = _wish.length() > 0.3 and _wish.normalized().dot(-n_flat) > 0.25
		var hugging: bool = contact_wall and contact_wall_normal.dot(n_flat) > 0.9
		var along: float = hvel.normalized().dot(n)
		var same_wall: bool = last_wall_normal != Vector3.ZERO and n_flat.dot(last_wall_normal) > 0.9
		# The wall must be at your side: its normal within wallrun_side_max_deg of your left/right.
		var facing: Vector3 = Basis(Vector3.UP, _yaw) * Vector3.FORWARD
		var beside: bool = absf(facing.dot(n_flat)) <= sin(deg_to_rad(tuning.wallrun_side_max_deg)) + 0.0001
		# Manual wall runs (the player's setting, sent as input): only while A or D is held into the
		# wall; otherwise the wall grabs you when you move along, into or against it.
		var wants: bool = (_air_side.length() > 0.3 and _air_side.normalized().dot(-n_flat) > 0.25) if _input.wallrun_manual else (_forward_in or into_wall or hugging)
		if beside and wants and absf(n.y) < 0.3 and _speed_now > tuning.wallrun_min_speed and _body.velocity.y > -9.0 and absf(along) < 0.9 and not same_wall and _probe.wall_runnable(n_flat) and not _probe.wall_indoors(n_flat, tuning.wallrun_roof_check):
			wallrunning = true
			wall_normal = n_flat
			# As if the wall had run straight long enough for any turn under the per-step cap: a run
			# started just before a seam turns at it (gated by wallrun_follow_deg alone).
			wall_follow_dist = tuning.wallrun_follow_deg / tuning.wallrun_follow_max_deg_per_m if tuning.wallrun_follow_max_deg_per_m > 0.0 else 0.0
			wallrun_t = 0.0
			# Entering a run catches your fall and gives a small lift (runs stay roughly level and
			# sink slowly at the end).
			_body.velocity.y = clampf(_body.velocity.y, tuning.wallrun_lift, tuning.wallrun_lift * 1.6)
			sliding = false


## Crouch / Slide while sprinting (or fast, or in the air: then it starts when you land).
## Momentum carries straight in, and the boost only comes back after slide_boost_cd, so
## slide-hopping keeps speed without stacking boosts.
func _try_start_slide() -> void:
	# Slide-hop chain (slide_hop_reslide): landing with Crouch / Slide still held slides again. The
	# jump that ended the last slide set slide_cooldown, which this landing skips. No boost on a
	# re-slide, and it costs slide_hop_loss of your speed (round 4).
	var reslide: bool = slide_hop and _on_floor and _want_crouch and tuning.slide_hop_reslide
	if _on_floor or wallrunning or _mantling or _vaulting:
		slide_hop = false  # the chain ends at the first landing (a jump on it starts the next)
	if (_crouch_tap or reslide) and vault_t <= 0.0 and not sliding and not wallrunning and (slide_cooldown <= 0.0 or reslide) and _speed_now > tuning.slide_start_min and (_sprint_in or _speed_now > tuning.sprint or not _on_floor):
		slide_count += 1
		sliding = true
		slope_t = 0.0
		slide_dir = hvel.normalized()
		# Round 4: only the first slide of a chain boosts; each re-slide costs slide_hop_loss of your
		# speed (a hard landing still adds its landing bonus, in _slide_along).
		slide_pending_boost = slide_boost_cooldown <= 0.0 and not reslide
		if reslide:
			hvel *= 1.0 - tuning.slide_hop_loss
		if mantle_slide_t > 0.0:
			hvel += slide_dir * tuning.mantle_slide_boost  # sliding out of a mantle
			mantle_slide_t = 0.0
	if sliding and _on_floor and slide_pending_boost:
		slide_pending_boost = false
		slide_boost_cooldown = tuning.slide_boost_cd
		var fall: float = recent_fall if recent_fall_t > 0.0 else 0.0
		hvel = slide_dir * MoveMath.slide_boosted_speed(hvel.length(), _speed_mult(), MoveMath.landing_bonus(fall, tuning), tuning)
		recent_fall_t = 0.0
		_landed_fall = 0.0  # already used


## Ends a wall run (abilities call it when they take over your movement).
func end_wallrun() -> void:
	if wallrunning:
		last_wall_normal = wall_normal
		wall_jump_t = 0.1
		wall_jump_n = wall_normal
	wallrunning = false
	wallrun_cooldown = 0.3


func _run_on_wall(delta: float) -> void:
	wallrun_t += delta
	_follow_wall(delta)
	var tangent: Vector3 = Vector3.UP.cross(wall_normal).normalized()
	if tangent.dot(hvel) < 0.0:
		tangent = -tangent
	# Wall runs speed you up towards wallrun_speed (never slowing you if you came in faster), but
	# not once wall-jump fatigue sets in.
	var run_speed: float = maxf(hvel.length(), tuning.wallrun_start * _speed_mult() * _wall_fatigue())
	var top: float = tuning.wallrun_speed * _speed_mult() * _wall_fatigue()
	if run_speed < top:
		run_speed = minf(top, run_speed + tuning.wallrun_accel * delta)
	hvel = tangent * run_speed - wall_normal * 1.0
	# Gravity on the wall starts light and builds, so a run slowly sinks.
	var fg: float = _fatigue_gravity()
	var g: float = lerpf(tuning.wallrun_gravity, tuning.wallrun_gravity_end, clampf(wallrun_t / tuning.wallrun_time, 0.0, 1.0))
	_body.velocity.y = maxf(_body.velocity.y - g * fg * delta, -3.0 * fg)
	# A little further than side_wall looks, or a run started by that check ends at once.
	var still_on_wall: bool = _probe.ray_hits(_body.global_position + Vector3(0, 1.0, 0), -wall_normal * (tuning.radius + 0.5))
	# A run lasts while you hold any movement key (forward, or along / into the wall), and never
	# carries into a labeled room (through a wide doorway).
	if wallrun_t >= tuning.wallrun_time or not still_on_wall or _wish.length() < 0.3 or _any_crouch_tap or _probe.indoors():
		end_wallrun()
		# Off the wall: drop the push that held you to it. Kept, it drifts you sideways into a gap
		# (a doorway, a window) and the next wall piece's edge turns your speed away from the wall.
		hvel = tangent * run_speed
	crouching = false


## A run follows a gently curving wall (the arena border): the wall beside you is sampled again
## along -wall_normal (the reach still_on_wall uses) and its normal adopted when it is still a wall
## (near-vertical), within wallrun_follow_deg of the current one, and the turn is gentle: at most
## wallrun_follow_max_deg_per_m for each meter run since the normal last turned (wall_follow_dist).
## Otherwise wall_normal stays and the run ends as before once the wall is out of reach: past an
## outside corner, a chamfer, or a seam of a small round tower. A turn refused for being too fast
## per meter stops following for the rest of the run (wall_follow_dist = FOLLOW_OFF). A run
## starts with wall_follow_dist = wallrun_follow_deg / wallrun_follow_max_deg_per_m, so its first
## turn is gated by the cap alone. Only the world and rewound state (wall_normal,
## wall_follow_dist) decide it, so replays match.
func _follow_wall(delta: float) -> void:
	if wall_follow_dist < 0.0:
		return  # this run met a curve too tight to follow: it ends as without following
	wall_follow_dist += hvel.length() * delta
	var n: Vector3 = _probe.ray_normal(_body.global_position + Vector3(0, 1.0, 0), -wall_normal * (tuning.radius + 0.5))
	if n == Vector3.ZERO or absf(n.y) >= 0.3:
		return
	var n_flat: Vector3 = Vector3(n.x, 0.0, n.z).normalized()
	var turn: float = rad_to_deg(n_flat.angle_to(wall_normal))
	if turn < FOLLOW_SAME_DEG or turn > tuning.wallrun_follow_deg:
		return  # the same wall (keep counting), or a corner / bend (the run ends where it would)
	if turn > tuning.wallrun_follow_max_deg_per_m * wall_follow_dist:
		# Turning too fast for the meters run: a tight curve (small facets round a tower). Stop
		# following for the rest of the run; else the stale normal would carry on straight until
		# enough meters passed and the same curve got followed anyway, only slower.
		wall_follow_dist = FOLLOW_OFF
		return
	wall_normal = n_flat
	wall_follow_dist = 0.0


func _slide_along(delta: float) -> void:
	var spd: float = hvel.length()
	if _on_floor:
		# Landing hard in a slide turns some of the fall into speed.
		spd += MoveMath.landing_bonus(_landed_fall, tuning)
		var n: Vector3 = contact_floor_normal
		var downhill: float = Vector3(n.x, 0.0, n.z).dot(slide_dir)
		if downhill > 0.05:
			# Sliding downhill: accelerate (more on steeper slopes), and keep accelerating the
			# longer you stay on the slope.
			slope_t += delta
			spd += tuning.gravity * downhill * (1.0 + slope_t * tuning.slope_accel_ramp) * delta
		else:
			# Flat or uphill: gravity slows you going up, plus friction, plus drag above sprint
			# speed so a big boost still falls off.
			slope_t = 0.0
			spd += tuning.gravity * downhill * delta
			var over: float = maxf(0.0, spd - tuning.sprint * _speed_mult())
			spd -= (tuning.slide_friction + over * tuning.slide_drag * tuning.slide_friction) * delta
	# A slide keeps going the way you were moving; steering only bends it a little.
	if _wish != Vector3.ZERO:
		slide_dir = (slide_dir + _wish * delta * tuning.slide_steer).normalized()
	# Slopes and landings can't take a slide past max_slide_speed, but a faster slide (from a fall,
	# a grapple, a wall kick) isn't cut down to it either: friction slows it like a slower one.
	hvel = slide_dir * clampf(spd, 0.0, maxf(tuning.max_slide_speed * _speed_mult(), _speed_now))
	# Midair slides carry on until you land; on the ground they run until momentum is gone.
	if (_on_floor and spd < tuning.slide_end) or not _want_crouch:
		sliding = false
		slide_pending_boost = false
		slide_cooldown = tuning.slide_cd
	crouching = sliding or _want_crouch


## Normal movement: on the ground, and steering in the air.
func _walk_or_steer(delta: float) -> void:
	crouching = _want_crouch or (crouching and not _probe.can_stand())
	var base: float = tuning.walk
	if crouching:
		base = tuning.crouch_speed
	elif sprinting:
		base = tuning.sprint
	base *= _speed_mult()
	var target: Vector3 = _wish * base
	if _on_floor and tuning.grippy_ground:
		_grip_ground(base, target, delta)
	elif _on_floor:
		if land_grace_left > 0.0 and _speed_now > base and _wish != Vector3.ZERO:
			# Just landed faster than you run: no friction yet, so a hop now keeps it all. Only
			# while you hold a movement key: with none you stop (below).
			hvel = _air_strafe(base, delta)
		elif land_arc_left > 0.0 and _wish != Vector3.ZERO and _speed_now > 0.5:
			# Just landed and steering somewhere new: swing round towards it at land_turn_rate,
			# easing to your run speed, rather than sliding on and then lurching sideways.
			var old: Vector3 = hvel / _speed_now
			var ang: float = old.signed_angle_to(_wish.normalized(), Vector3.UP)
			var turn: float = tuning.land_turn_rate * delta
			if absf(ang) <= turn:
				land_arc_left = 0.0
			var spd: float = move_toward(_speed_now, base * minf(_wish.length(), 1.0), (tuning.overspeed_friction if _speed_now > base else tuning.accel) * delta)
			hvel = old.rotated(Vector3.UP, clampf(ang, -turn, turn)) * spd
		elif _wish == Vector3.ZERO:
			# No movement keys: stop as quickly as from a walk, whatever your speed.
			hvel = hvel.move_toward(Vector3.ZERO, tuning.decel * delta)
		elif _speed_now > base + 0.2:
			# Faster than you run (after a slide or hops): bleed it off quickly, while you can steer.
			var spd2: float = maxf(base, _speed_now - tuning.overspeed_friction * delta)
			var dir: Vector3 = (hvel / _speed_now).lerp(_wish, clampf(6.0 * delta, 0.0, 1.0)).normalized()
			hvel = dir * spd2
		else:
			hvel = hvel.move_toward(target, (tuning.accel if _wish != Vector3.ZERO else tuning.decel) * delta)
	else:
		hvel = _air_strafe(base, delta)


## Grippy ground movement (tuning.grippy_ground): like _walk_or_steer's old branches, minus the
## landing arc, with the hop window only while you keep heading the way you're moving, and with
## speed above your run speed kept only along your keys.
func _grip_ground(base: float, target: Vector3, delta: float) -> void:
	if _wish == Vector3.ZERO:
		# No movement keys: stop as quickly as from a walk, whatever your speed.
		hvel = hvel.move_toward(Vector3.ZERO, tuning.decel * delta)
		return
	var wn: Vector3 = _wish.normalized()
	var along: float = hvel.dot(wn)
	var strafe_hop: bool = jump_buffer_left > 0.0 and _side_only and air_side_key != 0 and signi(roundi(_move_in.x)) == air_side_key
	if land_grace_left > 0.0 and _speed_now > base and (strafe_hop or along >= _speed_now * cos(deg_to_rad(tuning.grip_grace_deg))):
		# Just landed faster than you run, still heading the same way (or strafing with the side key
		# you held alone in the air and a jump coming this tick): no friction yet, so a hop now
		# keeps it all. Without that jump a held side key grips: it would carry you on forward.
		hvel = _air_strafe(base, delta)
		return
	if _speed_now <= base + 0.2:
		hvel = hvel.move_toward(target, tuning.accel * delta)
		return
	# Faster than you run: what isn't along your keys goes at ground acceleration; speed along
	# them bleeds off slowly (or builds up to your run speed).
	var across: Vector3 = (hvel - wn * along).move_toward(Vector3.ZERO, tuning.accel * delta)
	var cap: float = base * minf(_wish.length(), 1.0)
	var spd: float = maxf(cap, along - tuning.overspeed_friction * delta) if along > cap else move_toward(along, cap, tuning.accel * delta)
	hvel = across + wn * spd


func _air_strafe(base: float, delta: float) -> Vector3:
	var am: float = slots.air_accel_mult() if slots else 1.0
	var sm: float = slots.air_strafe_mult() if slots else 1.0
	return MoveMath.air_strafe(hvel, _wish, _air_side, base, _speed_mult(), am, sm, tuning, delta)


## Rise up the face until your feet clear the ledge, then carry over the top (so it works even on
## narrow ledges like a car roof).
func _climb_mantle(delta: float) -> void:
	_mantling = mantle_t > 0.0
	if not _mantling:
		return
	mantle_t -= delta
	var y: float = _body.global_position.y
	if contact_ceiling or (mantle_t < tuning.mantle_time - 0.4 and y < mantle_top + 0.08):
		# Blocked overhead, or not clearing it: give up and fall back.
		mantle_t = 0.0
		_mantling = false
	elif y < mantle_top + 0.08:
		# Up the face quickly; speed along the wall carries on, only the push into it waits
		# (pushing in would catch on the lip).
		_body.velocity.y = clampf((mantle_top + 0.12 - y) / tuning.mantle_rise_time, tuning.mantle_rise, tuning.mantle_rise_max)
		hvel -= mantle_dir * hvel.dot(mantle_dir)
	else:
		_body.velocity.y = minf(_body.velocity.y, 1.0)
		hvel = mantle_dir * mantle_speed + (hvel - mantle_dir * hvel.dot(mantle_dir))
		mantle_t = minf(mantle_t, 0.12)  # a moment over the top, then you're free
		mantle_slide_t = tuning.mantle_slide_window


## Window vault (docs/decisions/2026-12-08-window-vault.md): moving into an open window with jump
## held, or sliding into it while airborne, carries you through it crouched (forward alone never
## does: keter, 2026-12-08). Sills up to mantle_max above your feet. Never while phasing (Phantom
## goes through walls).
func _try_start_vault() -> void:
	if vault_t > 0.0 or mantle_t > 0.0 or wallrunning or _frozen or mantle_cooldown > 0.0:
		return
	var air_slide: bool = sliding and not _on_floor
	var jump: bool = _input.jump_held and _forward_in
	if not (jump or air_slide):
		return
	if slots != null and slots.collision_mask_now() != MASK_FULL:
		return
	var dir: Vector3
	if air_slide and not jump:
		dir = hvel if _speed_now > 0.5 else slide_dir  # a slide goes where it's going
	else:
		dir = _wish if _wish.length() > 0.3 else Basis(Vector3.UP, _yaw) * Vector3.FORWARD
	var look: Vector3 = Basis(Vector3.UP, _yaw) * Vector3.FORWARD
	var w: Dictionary = _probe.window_vault(dir, look, tuning.vault_look_deg, tuning.vault_ahead + _speed_now * tuning.vault_ahead_time,
			tuning.vault_sill_min if _on_floor else -tuning.vault_air_above, tuning.mantle_max,
			tuning.vault_max_deg, tuning.vault_drop_max, tuning.vault_lintel_max)
	if w.is_empty():
		return
	vault_t = tuning.vault_time
	vault_dir = w["into"]
	vault_face = w["face"]
	vault_top = w["sill"]
	vault_exit = w["exit"]
	vault_heading = Vector3(dir.x, 0.0, dir.z).normalized()
	# At least run pace (a short run-up is still speeding up), more if you came in faster.
	vault_speed = maxf(_speed_now, tuning.sprint * _speed_mult()) * tuning.mantle_keep
	sliding = false
	slide_pending_boost = false
	mantle_count += 1  # sounds treat it as a mantle


## Up to the sill (stopping short of the wall under it), then straight across it crouched at
## vault_speed, pulled toward the opening's middle, until you're clear of the far side.
func _climb_vault(delta: float) -> void:
	_vaulting = vault_t > 0.0
	if not _vaulting:
		return
	vault_t -= delta
	var pos: Vector3 = _body.global_position
	var depth: float = (pos - vault_face).dot(vault_dir)  # below 0: still outside the face
	if depth >= vault_exit:
		_end_vault()
		# Out the far side on the heading you came in on (across the sill it's straight through).
		if vault_heading.dot(vault_dir) > 0.2:
			hvel = vault_heading * vault_speed
		return
	if vault_t <= 0.0:
		_end_vault()
		return
	crouching = true
	_set_crouch_shape(true)
	# Feet onto the sill: up from below it, or down from a jump's height above it, quickly.
	var target_y: float = vault_top + 0.06
	var off_y: float = target_y - pos.y
	var vy: float = clampf(off_y / tuning.mantle_rise_time, -tuning.mantle_rise_max, tuning.mantle_rise_max)
	if off_y > 0.02:
		if vault_t < tuning.vault_time - 0.4:
			_end_vault()  # not getting up there (something overhead): give up
			return
		vy = maxf(vy, tuning.mantle_rise)
	_body.velocity.y = vy
	# Pace the run-in to reach the wall as your feet settle onto the sill (no stop at the face),
	# and slide over to the opening's middle by then (at speed there's little time for it).
	# Below the sill, wait for the feet to clear it; above it, only when high enough for the head
	# to meet the lintel (a crouched body has room to spare in any window it found).
	var settle_left: float = 0.0
	if off_y > 0.02:
		settle_left = off_y / maxf(vy, 0.1)
	elif off_y < -VAULT_HEAD_SPARE:
		settle_left = (-off_y - VAULT_HEAD_SPARE) / maxf(-vy, 0.1)
	var room: float = maxf(-depth - tuning.radius - 0.03, 0.0)
	var fwd: float = vault_speed if settle_left <= delta else minf(vault_speed, room / settle_left)
	var along: Vector3 = Vector3(-vault_dir.z, 0.0, vault_dir.x)
	var lateral: float = (vault_face - pos).dot(along)
	var to_face: float = maxf(-depth, 0.0) / maxf(fwd, 0.5)
	var side_max: float = maxf(tuning.vault_center_max, vault_speed * 0.5)
	var side_v: float = clampf(lateral / maxf(to_face, 1.0 / tuning.vault_center_rate), -side_max, side_max)
	hvel = vault_dir * fwd + along * side_v


func _end_vault() -> void:
	vault_t = 0.0
	_vaulting = false
	mantle_cooldown = 0.3
	mantle_slide_t = tuning.mantle_slide_window


## A wall kick, a jump, or an air jump from an ability (Double Jump), whichever applies.
func _try_jump() -> void:
	if jump_buffer_left <= 0.0:
		return
	if vault_t > 0.0:
		jump_buffer_left = 0.0  # no jumping out of a window vault (jump held only picks higher sills)
		return
	if wallrunning or (wall_jump_t > 0.0 and not _on_floor):
		# Kick off the wall: out, up, and along it, keeping (and adding to) your speed so it
		# chains into the next wall run, a slide, or a slide-hop. Also works up to 0.1 s after
		# leaving the wall. Fatigue: from the 4th wall jump without touching the floor, each kick
		# loses speed instead.
		var n: Vector3 = wall_normal if wallrunning else wall_jump_n
		wall_jumps += 1
		var fatigue: float = _wall_fatigue()
		_body.velocity.y = launch(tuning.walljump_up * lerpf(0.5, 1.0, fatigue), JumpKind.WALL)
		var along_wall: Vector3 = hvel - n * hvel.dot(n)
		if fatigue < 1.0:
			along_wall *= fatigue
		elif along_wall.length() > 0.5:
			along_wall += along_wall.normalized() * tuning.walljump_boost
		hvel = along_wall + n * tuning.walljump_out * fatigue
		end_wallrun()
		last_wall_normal = Vector3.ZERO  # a kick can be followed by another off the same wall
		wall_jump_t = 0.0
		wall_touch_t = 0.0
		jump_buffer_left = 0.0
	elif coyote > 0.0:
		# Jumping keeps all your speed: slide-hops and bunny hops chain.
		if crouching and not sliding and _probe.can_stand():
			crouching = false
			_set_crouch_shape(false)
		_body.velocity.y = launch(tuning.jump_v, JumpKind.GROUND)
		coyote = 0.0
		jump_buffer_left = 0.0
		land_grace_left = 0.0
		if sliding:
			sliding = false
			slide_pending_boost = false
			slide_cooldown = tuning.slide_cd
			crouching = false
			_set_crouch_shape(false)
			slide_hop = true  # landing with Crouch / Slide held slides again (slide_hop_reslide)
	elif _jump_tap and slots != null and slots.try_air_jump(self):
		jump_buffer_left = 0.0
		if sliding:
			sliding = false
			slide_cooldown = tuning.slide_cd


func _check_bounce_pad(delta: float) -> void:
	if _body.velocity.y > 0.5 or bounce_cooldown > 0.0 or contact_floor:
		return
	if not _probe.bounce_pad_hit(_body.velocity, delta):
		return
	bounce_cooldown = 0.25
	_body.velocity.y = tuning.bounce_v()
	coyote = 0.0
	dj_ready = true
	bounce_count += 1


#region generated: packed state (tests/headless/packed_codegen_check -- --write). Do not edit.
# The same bytes as PackedState gives for STATE_PROPS and VIEW_PROPS, reading the fields directly.

func _pack_state() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(8)
	b.seek(8)
	var m0: int = 0
	var m1: int = 0
	var m2: int = 0
	var m3: int = 0
	var m4: int = 0
	var m5: int = 0
	var m6: int = 0
	var m7: int = 0
	if pitch != 0.0:
		b.put_float(pitch)
		m0 |= 1
	if crouching:
		m0 |= 2
	if sliding:
		m0 |= 4
	if sprinting:
		m0 |= 8
	if wallrunning:
		m0 |= 16
	if slide_dir != Vector3.ZERO:
		b.put_float(slide_dir.x)
		b.put_float(slide_dir.y)
		b.put_float(slide_dir.z)
		m0 |= 32
	if slide_cooldown != 0.0:
		b.put_float(slide_cooldown)
		m0 |= 64
	if coyote != 0.0:
		b.put_float(coyote)
		m0 |= 128
	if bounce_cooldown != 0.0:
		b.put_float(bounce_cooldown)
		m1 |= 1
	if dj_ready:
		m1 |= 2
	if wall_normal != Vector3.ZERO:
		b.put_float(wall_normal.x)
		b.put_float(wall_normal.y)
		b.put_float(wall_normal.z)
		m1 |= 4
	if wall_follow_dist != 0.0:
		b.put_float(wall_follow_dist)
		m1 |= 8
	if wallrun_t != 0.0:
		b.put_float(wallrun_t)
		m1 |= 16
	if wallrun_cooldown != 0.0:
		b.put_float(wallrun_cooldown)
		m1 |= 32
	if last_wall_normal != Vector3.ZERO:
		b.put_float(last_wall_normal.x)
		b.put_float(last_wall_normal.y)
		b.put_float(last_wall_normal.z)
		m1 |= 64
	if wall_touch_t != 0.0:
		b.put_float(wall_touch_t)
		m1 |= 128
	if wall_touch_n != Vector3.ZERO:
		b.put_float(wall_touch_n.x)
		b.put_float(wall_touch_n.y)
		b.put_float(wall_touch_n.z)
		m2 |= 1
	if wall_jump_t != 0.0:
		b.put_float(wall_jump_t)
		m2 |= 2
	if wall_jump_n != Vector3.ZERO:
		b.put_float(wall_jump_n.x)
		b.put_float(wall_jump_n.y)
		b.put_float(wall_jump_n.z)
		m2 |= 4
	if wall_jumps != 0:
		b.put_32(wall_jumps)
		m2 |= 8
	if land_arc_left != 0.0:
		b.put_float(land_arc_left)
		m2 |= 16
	if slope_t != 0.0:
		b.put_float(slope_t)
		m2 |= 32
	if air_fall != 0.0:
		b.put_float(air_fall)
		m2 |= 64
	if recent_fall != 0.0:
		b.put_float(recent_fall)
		m2 |= 128
	if recent_fall_t != 0.0:
		b.put_float(recent_fall_t)
		m3 |= 1
	if jump_buffer_left != 0.0:
		b.put_float(jump_buffer_left)
		m3 |= 2
	if land_grace_left != 0.0:
		b.put_float(land_grace_left)
		m3 |= 4
	if air_side_key != 0:
		b.put_32(air_side_key)
		m3 |= 8
	if slide_boost_cooldown != 0.0:
		b.put_float(slide_boost_cooldown)
		m3 |= 16
	if slide_pending_boost:
		m3 |= 32
	if slide_hop:
		m3 |= 64
	if slide_count != 0:
		b.put_32(slide_count)
		m3 |= 128
	if mantle_cooldown != 0.0:
		b.put_float(mantle_cooldown)
		m4 |= 1
	if mantle_t != 0.0:
		b.put_float(mantle_t)
		m4 |= 2
	if mantle_dir != Vector3.ZERO:
		b.put_float(mantle_dir.x)
		b.put_float(mantle_dir.y)
		b.put_float(mantle_dir.z)
		m4 |= 4
	if mantle_top != 0.0:
		b.put_float(mantle_top)
		m4 |= 8
	if mantle_speed != 0.0:
		b.put_float(mantle_speed)
		m4 |= 16
	if mantle_slide_t != 0.0:
		b.put_float(mantle_slide_t)
		m4 |= 32
	if vault_t != 0.0:
		b.put_float(vault_t)
		m4 |= 64
	if vault_dir != Vector3.ZERO:
		b.put_float(vault_dir.x)
		b.put_float(vault_dir.y)
		b.put_float(vault_dir.z)
		m4 |= 128
	if vault_face != Vector3.ZERO:
		b.put_float(vault_face.x)
		b.put_float(vault_face.y)
		b.put_float(vault_face.z)
		m5 |= 1
	if vault_top != 0.0:
		b.put_float(vault_top)
		m5 |= 2
	if vault_speed != 0.0:
		b.put_float(vault_speed)
		m5 |= 4
	if vault_exit != 0.0:
		b.put_float(vault_exit)
		m5 |= 8
	if vault_heading != Vector3.ZERO:
		b.put_float(vault_heading.x)
		b.put_float(vault_heading.y)
		b.put_float(vault_heading.z)
		m5 |= 16
	if jump_count != 0:
		b.put_32(jump_count)
		m5 |= 32
	if last_jump_kind != 0:
		b.put_32(last_jump_kind)
		m5 |= 64
	if land_count != 0:
		b.put_32(land_count)
		m5 |= 128
	if last_land_speed != 0.0:
		b.put_float(last_land_speed)
		m6 |= 1
	if bounce_count != 0:
		b.put_32(bounce_count)
		m6 |= 2
	if mantle_count != 0:
		b.put_32(mantle_count)
		m6 |= 4
	if wall_side != 0:
		b.put_32(wall_side)
		m6 |= 8
	if contact_floor:
		m6 |= 16
	if contact_wall:
		m6 |= 32
	if contact_ceiling:
		m6 |= 64
	if contact_floor_normal != Vector3.ZERO:
		b.put_float(contact_floor_normal.x)
		b.put_float(contact_floor_normal.y)
		b.put_float(contact_floor_normal.z)
		m6 |= 128
	if contact_wall_normal != Vector3.ZERO:
		b.put_float(contact_wall_normal.x)
		b.put_float(contact_wall_normal.y)
		b.put_float(contact_wall_normal.z)
		m7 |= 1
	if valid:
		m7 |= 2
	if spawn_freeze_left != 0.0:
		b.put_float(spawn_freeze_left)
		m7 |= 4
	if push_count != 0:
		b.put_32(push_count)
		m7 |= 8
	if not push_key.is_empty():
		b.put_utf8_string(push_key)
		m7 |= 16
	if push_tick != 0:
		b.put_32(push_tick)
		m7 |= 32
	if eye_drop != 0.0:
		b.put_float(eye_drop)
		m7 |= 64
	if eye_drop_v != 0.0:
		b.put_float(eye_drop_v)
		m7 |= 128
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	out[2] = m2
	out[3] = m3
	out[4] = m4
	out[5] = m5
	out[6] = m6
	out[7] = m7
	return out


func _unpack_state(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 8:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(8)
	var m0: int = d[0]
	var m1: int = d[1]
	var m2: int = d[2]
	var m3: int = d[3]
	var m4: int = d[4]
	var m5: int = d[5]
	var m6: int = d[6]
	var m7: int = d[7]
	pitch = b.get_float() if m0 & 1 else 0.0
	crouching = m0 & 2 != 0
	sliding = m0 & 4 != 0
	sprinting = m0 & 8 != 0
	wallrunning = m0 & 16 != 0
	slide_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 32 else Vector3.ZERO
	slide_cooldown = b.get_float() if m0 & 64 else 0.0
	coyote = b.get_float() if m0 & 128 else 0.0
	bounce_cooldown = b.get_float() if m1 & 1 else 0.0
	dj_ready = m1 & 2 != 0
	wall_normal = Vector3(b.get_float(), b.get_float(), b.get_float()) if m1 & 4 else Vector3.ZERO
	wall_follow_dist = b.get_float() if m1 & 8 else 0.0
	wallrun_t = b.get_float() if m1 & 16 else 0.0
	wallrun_cooldown = b.get_float() if m1 & 32 else 0.0
	last_wall_normal = Vector3(b.get_float(), b.get_float(), b.get_float()) if m1 & 64 else Vector3.ZERO
	wall_touch_t = b.get_float() if m1 & 128 else 0.0
	wall_touch_n = Vector3(b.get_float(), b.get_float(), b.get_float()) if m2 & 1 else Vector3.ZERO
	wall_jump_t = b.get_float() if m2 & 2 else 0.0
	wall_jump_n = Vector3(b.get_float(), b.get_float(), b.get_float()) if m2 & 4 else Vector3.ZERO
	wall_jumps = b.get_32() if m2 & 8 else 0
	land_arc_left = b.get_float() if m2 & 16 else 0.0
	slope_t = b.get_float() if m2 & 32 else 0.0
	air_fall = b.get_float() if m2 & 64 else 0.0
	recent_fall = b.get_float() if m2 & 128 else 0.0
	recent_fall_t = b.get_float() if m3 & 1 else 0.0
	jump_buffer_left = b.get_float() if m3 & 2 else 0.0
	land_grace_left = b.get_float() if m3 & 4 else 0.0
	air_side_key = b.get_32() if m3 & 8 else 0
	slide_boost_cooldown = b.get_float() if m3 & 16 else 0.0
	slide_pending_boost = m3 & 32 != 0
	slide_hop = m3 & 64 != 0
	slide_count = b.get_32() if m3 & 128 else 0
	mantle_cooldown = b.get_float() if m4 & 1 else 0.0
	mantle_t = b.get_float() if m4 & 2 else 0.0
	mantle_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m4 & 4 else Vector3.ZERO
	mantle_top = b.get_float() if m4 & 8 else 0.0
	mantle_speed = b.get_float() if m4 & 16 else 0.0
	mantle_slide_t = b.get_float() if m4 & 32 else 0.0
	vault_t = b.get_float() if m4 & 64 else 0.0
	vault_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m4 & 128 else Vector3.ZERO
	vault_face = Vector3(b.get_float(), b.get_float(), b.get_float()) if m5 & 1 else Vector3.ZERO
	vault_top = b.get_float() if m5 & 2 else 0.0
	vault_speed = b.get_float() if m5 & 4 else 0.0
	vault_exit = b.get_float() if m5 & 8 else 0.0
	vault_heading = Vector3(b.get_float(), b.get_float(), b.get_float()) if m5 & 16 else Vector3.ZERO
	jump_count = b.get_32() if m5 & 32 else 0
	last_jump_kind = b.get_32() if m5 & 64 else 0
	land_count = b.get_32() if m5 & 128 else 0
	last_land_speed = b.get_float() if m6 & 1 else 0.0
	bounce_count = b.get_32() if m6 & 2 else 0
	mantle_count = b.get_32() if m6 & 4 else 0
	wall_side = b.get_32() if m6 & 8 else 0
	contact_floor = m6 & 16 != 0
	contact_wall = m6 & 32 != 0
	contact_ceiling = m6 & 64 != 0
	contact_floor_normal = Vector3(b.get_float(), b.get_float(), b.get_float()) if m6 & 128 else Vector3.ZERO
	contact_wall_normal = Vector3(b.get_float(), b.get_float(), b.get_float()) if m7 & 1 else Vector3.ZERO
	valid = m7 & 2 != 0
	spawn_freeze_left = b.get_float() if m7 & 4 else 0.0
	push_count = b.get_32() if m7 & 8 else 0
	push_key = b.get_utf8_string() if m7 & 16 else ""
	push_tick = b.get_32() if m7 & 32 else 0
	eye_drop = b.get_float() if m7 & 64 else 0.0
	eye_drop_v = b.get_float() if m7 & 128 else 0.0
	return true


func _pack_view() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(3)
	b.seek(3)
	var m0: int = 0
	var m1: int = 0
	var m2: int = 0
	if pitch != 0.0:
		b.put_float(pitch)
		m0 |= 1
	if crouching:
		m0 |= 2
	if sliding:
		m0 |= 4
	if sprinting:
		m0 |= 8
	if wallrunning:
		m0 |= 16
	if dj_ready:
		m0 |= 32
	if mantle_t != 0.0:
		b.put_float(mantle_t)
		m0 |= 64
	if vault_t != 0.0:
		b.put_float(vault_t)
		m0 |= 128
	if jump_count != 0:
		b.put_32(jump_count)
		m1 |= 1
	if last_jump_kind != 0:
		b.put_32(last_jump_kind)
		m1 |= 2
	if land_count != 0:
		b.put_32(land_count)
		m1 |= 4
	if last_land_speed != 0.0:
		b.put_float(last_land_speed)
		m1 |= 8
	if bounce_count != 0:
		b.put_32(bounce_count)
		m1 |= 16
	if mantle_count != 0:
		b.put_32(mantle_count)
		m1 |= 32
	if wall_side != 0:
		b.put_32(wall_side)
		m1 |= 64
	if valid:
		m1 |= 128
	if spawn_freeze_left != 0.0:
		b.put_float(spawn_freeze_left)
		m2 |= 1
	if eye_drop != 0.0:
		b.put_float(eye_drop)
		m2 |= 2
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	out[2] = m2
	return out


func _unpack_view(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 3:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(3)
	var m0: int = d[0]
	var m1: int = d[1]
	var m2: int = d[2]
	pitch = b.get_float() if m0 & 1 else 0.0
	crouching = m0 & 2 != 0
	sliding = m0 & 4 != 0
	sprinting = m0 & 8 != 0
	wallrunning = m0 & 16 != 0
	dj_ready = m0 & 32 != 0
	mantle_t = b.get_float() if m0 & 64 else 0.0
	vault_t = b.get_float() if m0 & 128 else 0.0
	jump_count = b.get_32() if m1 & 1 else 0
	last_jump_kind = b.get_32() if m1 & 2 else 0
	land_count = b.get_32() if m1 & 4 else 0
	last_land_speed = b.get_float() if m1 & 8 else 0.0
	bounce_count = b.get_32() if m1 & 16 else 0
	mantle_count = b.get_32() if m1 & 32 else 0
	wall_side = b.get_32() if m1 & 64 else 0
	valid = m1 & 128 != 0
	spawn_freeze_left = b.get_float() if m2 & 1 else 0.0
	eye_drop = b.get_float() if m2 & 2 else 0.0
	return true

#endregion
