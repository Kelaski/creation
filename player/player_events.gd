class_name PlayerEvents
extends Node
## Turns changes in a player's rewound state into signals, once per rendered frame. Motor and
## AbilitySlots keep event counters (jump_count, land_count...) and flags (sliding, wallrunning)
## as state, so this works the same for your own player and for others (whose state netfox just
## applies), and a replayed tick that ends the same way never fires anything twice. Sound and
## visuals listen here; nothing in a rollback tick plays sound or animation.

signal jumped(kind: int)  ## Motor.JumpKind
signal landed(fall_speed: float)
signal slide_started
signal slide_ended
signal wallrun_started(side: int)  ## -1 wall on the left, +1 on the right
signal wallrun_ended
signal mantle_started
signal bounced
signal crouch_changed(crouching: bool)
signal ability_used(slot: int, ability: Ability)
signal grapple_changed(state: int)  ## AbilitySlots.GrappleState
signal fired(weapon_id: String)  ## a shot or a bat swing
signal reloaded  ## a reload (or one round of a round-by-round reload) started
signal bubble_changed(up: bool)  ## Bubble started or ended (a break too)
signal died
signal respawned

const ACTIVE_SLOT: int = 0

var _motor: Motor
var _slots: AbilitySlots
var _jump_count: int = 0
var _land_count: int = 0
var _mantle_count: int = 0
var _bounce_count: int = 0
var _use_count: int = 0
var _sliding: bool = false
var _wallrunning: bool = false
var _crouching: bool = false
var _grapple: int = AbilitySlots.GrappleState.NONE
var _bubble_up: bool = false
var _weapon: PlayerWeapon
var _shot_count: int = 0
var _reload_count: int = 0
var _life: Life
var _death_count: int = 0
var _respawn_count: int = 0
var _waiting: bool = false  ## see wait_for_baseline


## Starts watching; what the components hold now is the baseline (nothing fires for it).
func bind(motor: Motor, slots: AbilitySlots, weapon: PlayerWeapon = null, life: Life = null) -> void:
	_motor = motor
	_slots = slots
	_weapon = weapon
	_life = life
	rebase()


## Until rebase(): fire nothing. A joiner's copy of a player starts with every counter at zero, and
## the host's first state then brings the real ones (deaths, shots... from before you joined).
func wait_for_baseline() -> void:
	_waiting = true


## Whether this is waiting for its first real state (see wait_for_baseline).
func is_waiting() -> bool:
	return _waiting


## What the components hold now is the new baseline: nothing fires for it, and watching resumes.
func rebase() -> void:
	_waiting = false
	if _life != null:
		_death_count = _life.death_count
		_respawn_count = _life.respawn_count
	if _weapon != null:
		_shot_count = _weapon.shot_count
		_reload_count = _weapon.reload_count
	var motor: Motor = _motor
	var slots: AbilitySlots = _slots
	_jump_count = motor.jump_count
	_land_count = motor.land_count
	_mantle_count = motor.mantle_count
	_bounce_count = motor.bounce_count
	_use_count = slots.active_use_count
	_sliding = motor.sliding
	_wallrunning = motor.wallrunning
	_crouching = motor.crouching
	_grapple = slots.grapple_state
	_bubble_up = slots.bubble_t > 0.0


func _process(_delta: float) -> void:
	if _motor != null:
		poll()


## Compares the components with what was seen last frame and emits for what changed. A counter
## that went back (a correction undid a predicted event) just resets the baseline.
func poll() -> void:
	if _waiting:
		return
	if _motor.jump_count > _jump_count:
		jumped.emit(_motor.last_jump_kind)
	_jump_count = _motor.jump_count
	if _motor.land_count > _land_count:
		landed.emit(_motor.last_land_speed)
	_land_count = _motor.land_count
	if _motor.mantle_count > _mantle_count:
		mantle_started.emit()
	_mantle_count = _motor.mantle_count
	if _motor.bounce_count > _bounce_count:
		bounced.emit()
	_bounce_count = _motor.bounce_count
	if _motor.sliding != _sliding:
		_sliding = _motor.sliding
		if _sliding:
			slide_started.emit()
		else:
			slide_ended.emit()
	if _motor.wallrunning != _wallrunning:
		_wallrunning = _motor.wallrunning
		if _wallrunning:
			wallrun_started.emit(_motor.wall_side)
		else:
			wallrun_ended.emit()
	if _motor.crouching != _crouching:
		_crouching = _motor.crouching
		crouch_changed.emit(_crouching)
	if _slots.active_use_count > _use_count:
		ability_used.emit(ACTIVE_SLOT, _slots.active)
	_use_count = _slots.active_use_count
	if _slots.grapple_state != _grapple:
		_grapple = _slots.grapple_state
		grapple_changed.emit(_grapple)
	if (_slots.bubble_t > 0.0) != _bubble_up:
		_bubble_up = _slots.bubble_t > 0.0
		bubble_changed.emit(_bubble_up)
	if _weapon != null:
		if _weapon.shot_count > _shot_count:
			fired.emit(_weapon.weapon_id)
		_shot_count = _weapon.shot_count
		if _weapon.reload_count > _reload_count:
			reloaded.emit()
		_reload_count = _weapon.reload_count
	if _life != null:
		if _life.death_count > _death_count:
			died.emit()
		_death_count = _life.death_count
		if _life.respawn_count > _respawn_count:
			respawned.emit()
		_respawn_count = _life.respawn_count
