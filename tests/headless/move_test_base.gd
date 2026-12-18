class_name MoveTestBase
extends Node
## Shared helpers for the headless movement checks: a player in the test arena, input set
## directly, and one tick per physics frame (netfox's clock is not started, so only the
## movement code runs).

const DT: float = 1.0 / 60.0
const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")
const ARENA_SCENE: PackedScene = preload("res://maps/test_arena.tscn")

var _failed: int = 0
var _p: Player
var _tick: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## Arena and player in the tree, with a time limit on the whole run.
func _setup(limit_s: float = 120.0) -> void:
	# These checks step the game by hand, one DT per tick, inside 60 Hz physics frames, and count
	# ticks at that rate; the game's own tick rate (netfox/time/tickrate) is covered by the net checks.
	NetworkTime._tickrate = roundi(1.0 / DT)
	get_tree().create_timer(limit_s).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	add_child(ARENA_SCENE.instantiate())
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame


func _finish() -> void:
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## Puts the player somewhere with a fresh movement state.
func _place(pos: Vector3, vel: Vector3 = Vector3.ZERO, yaw: float = 0.0) -> void:
	_p.motor.reset_state()
	_p.global_position = pos
	_p.velocity = Vector3.ZERO
	_p.motor.refresh_contacts()  # floor / wall contact for the new spot
	_p.velocity = vel
	_set_input(Vector2.ZERO, yaw)
	await get_tree().physics_frame


func _set_input(move: Vector2, yaw: float, jump_pressed: bool = false, jump_held: bool = false, crouch_held: bool = false, crouch_pressed: bool = false) -> void:
	var i: PlayerInput = _p.input
	i.move = move
	i.yaw = yaw
	i.pitch = 0.0
	i.jump_pressed = jump_pressed
	i.jump_held = jump_held
	i.crouch_held = crouch_held
	i.crouch_pressed = crouch_pressed
	i.crouch_only_pressed = false
	i.ability_pressed = false
	i.ability_held = false
	i.interact_pressed = false
	i.wallrun_manual = false


## One tick, inside a physics frame (physics_factor is 1 there; a match ticks from the process
## loop, which _process_loop_ticks_move_the_same in movement_check covers).
func _step() -> void:
	await get_tree().physics_frame
	_tick += 1
	_p._rollback_tick(DT, _tick, true)


func _hspeed() -> float:
	return Vector2(_p.velocity.x, _p.velocity.z).length()


## How many objects the engine has made so far, give or take a constant: every new one takes the next
## number, kept in its instance ID above the 24 slot bits (ObjectDB in the engine's core/object/object.h).
func _objects_made() -> int:
	return (RefCounted.new().get_instance_id() >> 24) & ((1 << 39) - 1)


## Everything netfox saves for a player (as Player.configure_rollback lists it).
func _snapshot(p: Player = null) -> Dictionary:
	p = p if p else _p
	var d: Dictionary = {":transform": p.global_transform, ":velocity": p.velocity}
	for prop: String in Motor.STATE_PROPS:
		d["Motor:" + prop] = p.motor.get(prop)
	for prop: String in AbilitySlots.STATE_PROPS:
		d["AbilitySlots:" + prop] = p.slots.get(prop)
	for prop: String in PlayerWeapon.STATE_PROPS:
		d["PlayerWeapon:" + prop] = p.weapon.get(prop)
	for prop: String in Life.STATE_PROPS:
		d["Life:" + prop] = p.life.get(prop)
	return d


## Puts a _snapshot() back, as netfox does before replaying from that tick.
func _restore(d: Dictionary, p: Player = null) -> void:
	p = p if p else _p
	p.global_transform = d[":transform"]
	p.velocity = d[":velocity"]
	for key: String in d:
		if key.begins_with("Motor:"):
			p.motor.set(key.substr(6), d[key])
		elif key.begins_with("AbilitySlots:"):
			p.slots.set(key.substr(13), d[key])
		elif key.begins_with("PlayerWeapon:"):
			p.weapon.set(key.substr(13), d[key])
		elif key.begins_with("Life:"):
			p.life.set(key.substr(5), d[key])
