class_name Player
extends CharacterBody3D
## A player: a thin root that wires its components together. The host controls this node;
## the owning player's game controls its PlayerInput. netfox calls _rollback_tick for every
## tick, fresh or replayed; it is the only _rollback_tick under this node, so the order of
## the steps below is fixed.

const GROUP: StringName = &"players"

## After every tick this player simulates, fresh or replayed (debugging and the net check).
signal ticked(tick: int, is_fresh: bool)

## Team (Magnet only pulls teammates). Set when spawning; the team system comes later.
@export var team: int = 0
## Tag: the body is its team's red or blue instead of the player's lobby color.
var team_colors: bool = false
## Seconds after spawning in which movement keys do nothing: covers the moment the joining
## player's game is waiting for the host's first good state.
@export var spawn_freeze: float = 0.5

## The pre-round freeze: on ticks from frozen_from_tick up to (not including) frozen_until_tick
## the player can look around but not move, jump, crouch, fire or use an ability. Not rewound:
## plain values from the host's match state (`from` is the round's start tick), so ticks before
## the round start never freeze, whenever the values arrive. -1 / -1: never.
var frozen_from_tick: int = -1
var frozen_until_tick: int = -1

@onready var input: PlayerInput = $PlayerInput
@onready var motor: Motor = $Motor
@onready var slots: AbilitySlots = $AbilitySlots
@onready var weapon: PlayerWeapon = $PlayerWeapon
@onready var life: Life = $Life
@onready var health: Health = $Health
@onready var head: PlayerCamera = $Head
@onready var visuals: PlayerVisuals = $Visuals
@onready var view_model: ViewModel = $Head/ViewModel
@onready var world_model: WorldModel = $Visuals/WorldModel
@onready var events: PlayerEvents = $PlayerEvents
@onready var ability_visuals: AbilityVisuals = $AbilityVisuals
@onready var rollback: RollbackSynchronizer = $RollbackSynchronizer
@onready var tick_interpolator: TickInterpolator = $TickInterpolator

## How this player is drawn when it is someone else's (see RemoteView).
var remote_view: RemoteView = RemoteView.new(self)
var sounds: PlayerSounds = PlayerSounds.new()  ## the sounds this player makes (made here, bound in _ready)
var swing_trail: SwingTrail = SwingTrail.new()  ## the bat swing's trails (as ability_fx)
var ability_fx: AbilityFx = AbilityFx.new()  ## Warp, Phantom and Hider effects (made here, bound in _ready)
var _view_loadout: Dictionary = {}  ## a game that only draws this player: the respawn's loadout, until it is seen

## The components' packed rollback state (PackedState), as properties of this node. netfox decides
## whether to send a property by its node: one without _rollback_tick (Motor, AbilitySlots...) was
## sent on EVERY replayed tick. When one joiner's late input made the host replay, it re-sent every
## other player's old states, and each joiner, taking the old tick as its newest state, replayed
## from there: with 3+ players the replays fed each other up to netfox's 64-tick limit.
var motor_state: Variant:
	get:
		return motor.net_state
	set(v):
		motor.net_state = v
var slots_state: Variant:
	get:
		return slots.net_state
	set(v):
		slots.net_state = v
var weapon_state: Variant:
	get:
		return weapon.net_state
	set(v):
		weapon.net_state = v
var life_state: Variant:
	get:
		return life.net_state
	set(v):
		life.net_state = v

## What other players' games get of this player instead of the six states above, every second tick
## (docs/decisions/2026-12-03-steam-sending.md): the velocity and each component's VIEW_PROPS (what
## drawing, events and abilities read of someone else), as bytes: velocity (3 floats), then per
## component a u16 length and its view_state. netfox sends it, with view_place, to everyone but
## this player's own game (RollbackSynchronizer.view_state_properties); they do not simulate it.
var view_state: Variant:
	get:
		var b := StreamPeerBuffer.new()
		b.put_float(velocity.x)
		b.put_float(velocity.y)
		b.put_float(velocity.z)
		for part: Variant in [motor.view_state, slots.view_state, weapon.view_state, life.view_state]:
			var bytes: PackedByteArray = part
			b.put_u16(bytes.size())
			b.put_data(bytes)
		return b.data_array
	set(v):
		if not v is PackedByteArray or (v as PackedByteArray).size() < 12:
			return
		var b := StreamPeerBuffer.new()
		b.data_array = v
		velocity = Vector3(b.get_float(), b.get_float(), b.get_float())
		for c: Node in [motor, slots, weapon, life]:
			var n: int = b.get_u16()
			c.set(&"view_state", b.get_data(n)[1])

## Where this player is, for other players' games (with view_state): position and yaw, 20 bytes
## sent instead of a 52-byte Transform3D. The body only ever turns about the up axis (Motor).
var view_place: Vector4:
	get:
		return Vector4(position.x, position.y, position.z, rotation.y)
	set(v):
		transform = place_transform(v)


## The barrel tip this player's shots are drawn from: your view model's on your own game (what you
## see), the held gun's on everyone else's. Purely visual: shots themselves start at the eye.
func shot_muzzle() -> Node3D:
	return view_model.muzzle() if input.is_local() else world_model.muzzle()


## Where shots are drawn from: the barrel tip where it shows on screen (your gun is drawn at the
## weapon FOV, so ViewModel.apparent places it in the world); the eye if there is no barrel.
func shot_from() -> Vector3:
	var m: Node3D = shot_muzzle()
	if m == null:
		return motor.eye_position()
	return view_model.apparent(m.global_position) if input.is_local() else m.global_position


## Where this player looks as drawn on this game: the body's yaw and the motor's pitch. Unlike
## Motor.aim_dir it also holds for a player this game only draws (others' games): their motor never
## runs here, so its yaw stays 0, while the body turns with view_place and RemoteView.
func seen_aim_dir() -> Vector3:
	return -(Basis(Vector3.UP, rotation.y) * Basis(Vector3.RIGHT, motor.pitch)).z


## The transform a view_place stands for.
static func place_transform(place: Vector4) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, place.w), Vector3(place.x, place.y, place.z))

var _setup_state_tick: int = -1  ## netfox's latest known state tick when this player was set up
var _first_host_tick: int = -1  ## tick of the first state the host sent for this player
var _last_good: Transform3D  ## where this player last was in a valid state
var _teleported: bool = false  ## teleport() ran in this frame's ticks (render-side: never rollback state)


func _ready() -> void:
	add_to_group(GROUP)
	collision_layer = Motor.L_PLAYER
	collision_mask = Motor.MASK_FULL
	motor.slots = slots
	motor.weapon = weapon
	input.weapon = weapon
	slots.weapon = weapon
	motor.spawn_freeze_left = spawn_freeze
	_last_good = global_transform
	events.bind(motor, slots, weapon, life)
	if not multiplayer.is_server():
		events.wait_for_baseline()  # counters are zero until the host's first state for this player
	visuals.bind(slots, motor, life)  # dead or alive from Life itself, not from event pairs
	events.landed.connect(head.on_landed)
	events.slide_started.connect(view_model.on_slide_started)
	events.respawned.connect(_on_view_respawned)
	events.bubble_changed.connect(visuals.set_bubble)
	health.struck.connect(visuals.on_struck)
	ability_visuals.bind(self)
	add_child(remote_view)
	sounds.name = &"Sounds"
	add_child(sounds)
	sounds.bind(self)
	ability_fx.name = &"AbilityFx"
	add_child(ability_fx)
	ability_fx.bind(self)
	swing_trail.name = &"SwingTrail"
	add_child(swing_trail)
	swing_trail.bind(self)
	configure_rollback()
	NetworkRollback.after_loop.connect(_on_after_rollback_loop)
	var lobby: Node = get_node_or_null(^"/root/Lobby")
	if lobby != null:
		lobby.connect(&"changed", apply_color)
	refresh_owner()


func _exit_tree() -> void:
	var lobby: Node = get_node_or_null(^"/root/Lobby")
	if lobby != null and lobby.is_connected(&"changed", apply_color):
		lobby.disconnect(&"changed", apply_color)


## The body and the first-person hands take this player's lobby color, or in tag its team's
## (render-only, not rollback state).
func apply_color() -> void:
	visuals.set_color(body_color())
	view_model.set_hand_color(body_color())


func body_color() -> Color:
	if team_colors:
		return PlayerColors.TEAM[clampi(team, 0, 1)]
	return PlayerColors.color_of(input.player_id())


## After netfox's rollback loop has put the displayed state on this player: the first time that is
## the host's state, it is the events' baseline (what happened before you joined isn't news).
func _on_after_rollback_loop() -> void:
	if _teleported:  # drawn at its new place at once, not blended there from the old one
		_teleported = false
		tick_interpolator.teleport()
	if events.is_waiting() and rollback.get_last_known_state() > _setup_state_tick:
		events.rebase()


## Camera, mouse and body visibility for whoever controls this player's input. Call after
## changing PlayerInput's authority.
func refresh_owner() -> void:
	var local: bool = input.is_local()
	# Everyone else is drawn through RemoteView's buffer instead of TickInterpolator's blend, on the
	# host too (a joiner's late input there used to hold them still, then jump them).
	remote_view.active = not local
	tick_interpolator.enabled = not remote_view.active
	head.setup(self, local)
	visuals.setup(local)
	apply_color()
	view_model.setup(self, local)
	world_model.setup(weapon, life, seen_aim_dir, motor)


## Tells netfox what to save and rewind and what input to send, from the components' own
## lists (so a new state field only has to be added to its STATE_PROPS). Call again after
## changing authority.
func configure_rollback() -> void:
	# Each component's STATE_PROPS go as one packed value (PackedState): netfox's cost is per property.
	# They sit on this node, not on the components: netfox only skips sending a player it did not
	# re-simulate when the property's node has _rollback_tick (see the *_state properties).
	var state: Array[String] = [":transform", ":velocity", ":motor_state", ":slots_state", ":weapon_state", ":life_state"]
	var inputs: Array[String] = ["PlayerInput:net_input"]  # every field of INPUT_PROPS, packed
	rollback.state_properties = state
	rollback.input_properties = inputs
	rollback.view_state_properties = [":view_place", ":view_state"]  # for everyone else (view_state)
	# This player's own game gets the whole state every second tick, unacknowledged: nearly every
	# packed component changes each tick, so diffs saved nothing (2026-12-09-netcode-audit.md).
	rollback.owner_plain_states = true
	rollback.owner_state_interval = 2
	# A server state within a hair of the prediction is a match (prediction_close below).
	rollback.prediction_close = prediction_close
	# The server skips a player nothing changed in a replayed tick (a netfox patch): other players
	# change one only through requests and NetworkRollback.mutate (Combat, Magnet), never directly.
	rollback.reuse_idle_states = true
	# A joiner replays its own player only when the host's state differs from its prediction (a
	# netfox patch): it used to replay its whole ping's worth of ticks every frame.
	rollback.replay_only_on_mismatch = true
	_RollbackHistoryTransmitter.refresh_predicted_copies = true  # ...which needs this (see there)
	rollback.process_settings()
	_setup_state_tick = rollback.get_last_known_state()


## How far a server state may be from this game's prediction and still count as the same: the two
## can end a tick a float's last digit apart (a wall contact's normal, the sign of a zero), far
## below anything visible. Past these the prediction was wrong and the game replays from the state.
const CLOSE_POS: float = 0.001  ## m
const CLOSE_VEL: float = 0.01  ## m/s
const CLOSE_FIELD: float = 0.001  ## a packed component's floats (seconds, meters, normals)


## netfox asks this when the server's state for this player is not equal to the prediction (both
## as property path to value): true when every value is within the limits above.
func prediction_close(predicted: Dictionary, actual: Dictionary) -> bool:
	if predicted.size() != actual.size():
		return false
	for key: String in actual:
		if not predicted.has(key):
			return false
		var a: Variant = predicted[key]
		var b: Variant = actual[key]
		if a == b:
			continue
		var ok: bool
		match key:
			":motor_state":
				ok = Motor._NET.close(motor, a, b, CLOSE_FIELD)
			":slots_state":
				ok = AbilitySlots._NET.close(slots, a, b, CLOSE_FIELD)
			":weapon_state":
				ok = PlayerWeapon._NET.close(weapon, a, b, CLOSE_FIELD)
			":life_state":
				ok = Life._NET.close(life, a, b, CLOSE_FIELD)
			_:
				ok = value_close(a, b)
		if not ok:
			return false
	return true


## Two plain state values (the transform, the velocity) within the limits above; anything else
## must be equal.
static func value_close(a: Variant, b: Variant) -> bool:
	if typeof(a) != typeof(b):
		return false
	if a is Transform3D:
		var ta: Transform3D = a
		var tb: Transform3D = b
		return ta.origin.distance_to(tb.origin) <= CLOSE_POS and ta.basis.is_equal_approx(tb.basis)
	if a is Vector3:
		return (a as Vector3).distance_to(b) <= CLOSE_VEL
	return a == b


func _rollback_tick(delta: float, tick: int, is_fresh: bool) -> void:
	if not simulated():
		return  # someone else's player: their state comes from the host (we have no inputs for them)
	if _before_host_history(tick):
		return
	if not motor.valid:
		global_transform = _last_good  # an empty state from netfox: don't move to where it says
		return
	slots.current_tick = tick
	life.tick_requests(self, tick)  # deaths and respawns the host asked for, on their ticks
	motor.tick_pushes(tick, life.alive and not life.is_protected())  # blasts, on their ticks
	if life.alive:  # dead: nothing moves, nothing counts down
		var before: Array = life.activity(self)
		if frozen_from_tick <= tick and tick < frozen_until_tick:  # pre-round: look around, nothing else
			motor.begin_tick(input, delta, true)
			motor.finish_tick(delta)  # gravity still puts you on the floor
		elif not slots.tick_pull(motor, delta, tick):  # Magnet: flying to a teammate, nothing else happens
			motor.begin_tick(input, delta)
			slots.tick(input, motor, delta)
			weapon.tick(input, motor, slots, delta)
			if input.interact_pressed:
				_interact()
			motor.finish_tick(delta)
		life.protection_tick(self, before, delta)  # counts down; doing anything ends it
	_last_good = global_transform
	ticked.emit(tick, is_fresh)


## Interact: opens or shuts the door this player looks at (DoorSystem; the host decides, a joiner predicts its own).
func _interact() -> void:
	var doors: DoorSystem = DoorSystem.find(get_tree())
	if doors != null:
		doors.interact(motor.eye_position(), motor.aim_dir(), global_position, [get_rid()])


## Changes this player's weapon and abilities (ability ids as Loadout lists them, "" for none).
## Only while dead, as a respawn lands (Life): none of it is rollback state, and a dead player's
## ticks never fire or use an ability. True if the active ability changed.
func apply_loadout(weapon_id: String, active_id: String, passive_id: String) -> bool:
	weapon.weapon_id = weapon_id
	var a: Ability = load(Loadout.ACTIVE_DIR + active_id + ".tres") as Ability if active_id != "" else null
	var changed: bool = a != slots.active
	slots.active = a
	slots.passive = load(Loadout.PASSIVE_DIR + passive_id + ".tres") as Ability if passive_id != "" else null
	return changed


## The loadout this player has now ({weapon, active, passive}, ability ids as Loadout lists them).
func current_loadout() -> Dictionary:
	return {
		"weapon": weapon.weapon_id,
		"active": slots.active.resource_path.get_file().get_basename() if slots.active != null else "",
		"passive": slots.passive.resource_path.get_file().get_basename() if slots.passive != null else "",
	}


## True if this game runs this player's ticks (the host, or the player's own game). Elsewhere it
## is only drawn from the host's view state, so Life never applies its respawn requests here.
func simulated() -> bool:
	return multiplayer.is_server() or input.is_multiplayer_authority()


## A game that only draws this player: the loadout the host's respawn carries ({"weapon",
## "active", "passive"}). It is swapped in when the respawn is seen (the drawn gun changes with
## the new life), or at once if the respawn already showed. Render-side only, never rollback state.
func set_view_loadout(loadout: Dictionary) -> void:
	_view_loadout = loadout
	if life.alive:
		_on_view_respawned()


func _on_view_respawned() -> void:
	if _view_loadout.is_empty():
		return
	var lo: Dictionary = _view_loadout
	_view_loadout = {}
	apply_loadout(str(lo.get("weapon", "")), str(lo.get("active", "")), str(lo.get("passive", "")))


## Puts the player at `pos` with no speed, and makes that the last good place (respawning: an
## empty netfox state right after must not put it back where it died).
func teleport(pos: Vector3) -> void:
	global_position = pos
	velocity = Vector3.ZERO
	_last_good = global_transform
	_teleported = true


## On a player's own game (not the host), netfox replays from the earliest input it has. The
## first inputs can be for ticks before the host saved any state for this character; the host
## never simulates those, so simulating them here would put the character a few ticks ahead and
## get it corrected. Skip ticks until the host's first state, and any tick older than it.
func _before_host_history(tick: int) -> bool:
	if is_multiplayer_authority():
		return false
	if _first_host_tick < 0:
		var latest: int = rollback.get_last_known_state()
		if latest <= _setup_state_tick:
			return true  # nothing from the host yet
		_first_host_tick = latest
	return tick < _first_host_tick
