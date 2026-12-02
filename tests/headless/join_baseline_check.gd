extends Node
## A player who was already in the match when you join: your game spawns it with every counter at
## zero, then the host's first state brings its real death / respawn / shot / reload / jump counts.
## None of that is news, so nothing may fire for it, and its body must show what its Life says
## (dead stays hidden). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/join_baseline_check.tscn

const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")

var _failed: int = 0
var _got: Array[String] = []


## A peer that is connected as a joiner (id 2) and never sends or receives anything.
class JoinerPeer:
	extends MultiplayerPeerExtension

	func _get_unique_id() -> int:
		return 2

	func _get_connection_status() -> MultiplayerPeer.ConnectionStatus:
		return MultiplayerPeer.CONNECTION_CONNECTED

	func _is_server() -> bool:
		return false

	func _poll() -> void:
		pass

	func _get_available_packet_count() -> int:
		return 0

	func _get_packet_script() -> PackedByteArray:
		return PackedByteArray()

	func _put_packet_script(_buffer: PackedByteArray) -> Error:
		return OK

	func _get_max_packet_size() -> int:
		return 1 << 20

	func _get_packet_peer() -> int:
		return 1

	func _get_packet_channel() -> int:
		return 0

	func _get_packet_mode() -> MultiplayerPeer.TransferMode:
		return MultiplayerPeer.TRANSFER_MODE_RELIABLE

	func _set_transfer_channel(_channel: int) -> void:
		pass

	func _get_transfer_channel() -> int:
		return 0

	func _set_transfer_mode(_mode: MultiplayerPeer.TransferMode) -> void:
		pass

	func _get_transfer_mode() -> MultiplayerPeer.TransferMode:
		return MultiplayerPeer.TRANSFER_MODE_RELIABLE

	func _set_target_peer(_peer: int) -> void:
		pass

	func _is_server_relay_supported() -> bool:
		return false

	func _close() -> void:
		pass

	func _disconnect_peer(_peer: int, _force: bool) -> void:
		pass


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await test_join_baseline()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func test_join_baseline() -> void:
	var world := Node3D.new()
	world.name = "World"
	add_child(world)
	var api := SceneMultiplayer.new()
	api.multiplayer_peer = JoinerPeer.new()
	get_tree().set_multiplayer(api, world.get_path())
	var p := PLAYER_SCENE.instantiate() as Player
	world.add_child(p)  # someone else's player (authority 1, we are 2), counters all zero
	await get_tree().process_frame
	_check(not p.multiplayer.is_server() and not p.input.is_multiplayer_authority(),
		"the player is someone else's, on a joiner")
	var ev: PlayerEvents = p.events
	ev.fired.connect(func(_w: String) -> void: _got.append("fired"))
	ev.reloaded.connect(func() -> void: _got.append("reloaded"))
	ev.died.connect(func() -> void: _got.append("died"))
	ev.respawned.connect(func() -> void: _got.append("respawned"))
	ev.jumped.connect(func(_k: int) -> void: _got.append("jumped"))
	await get_tree().process_frame
	_check(_got.is_empty(), "nothing fires before the host's state (%s)" % [_got])

	# The host's first state for this player arrives and the rollback loop displays it: they have
	# died 3 times, respawned twice (dead now), fired 40 shots, reloaded 5 times, jumped 9 times.
	p.life.alive = false
	p.life.death_count = 3
	p.life.respawn_count = 2
	p.weapon.shot_count = 40
	p.weapon.reload_count = 5
	p.motor.jump_count = 9
	p.rollback._history_transmitter._latest_state_tick = p._setup_state_tick + 10
	NetworkRollback.after_loop.emit()
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_got.is_empty(), "the first host state is the baseline: nothing fires for it (%s)" % [_got])
	_check(not p.visuals.visible, "a player dead at join time is not drawn standing")

	# From here on, changes are news.
	p.weapon.shot_count += 1
	await get_tree().process_frame
	_check(_got == ["fired"], "the next shot fires once (%s)" % [_got])
	_got.clear()
	p.life.alive = true
	p.life.respawn_count += 1
	await get_tree().process_frame
	_check(_got == ["respawned"], "their respawn fires once (%s)" % [_got])
	_check(p.visuals.visible, "and they are drawn again")
	_got.clear()
	p.life.alive = false
	p.life.death_count += 1
	await get_tree().process_frame
	_check(not p.visuals.visible, "dying hides them again (%s)" % [_got])
	get_tree().set_multiplayer(null, world.get_path())
