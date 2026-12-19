extends Node
## Two instances: a host and a player joined to it (directly, or through tests/tools/lag_proxy.py).
## The player's game plays a scripted input track; both write a log that
## tests/tools/compare_net.py checks. Run with tests/tools/run_net_check.sh (lan | lag | combat | combat-lag | dead-join | tag).
## With --combat (on both) the host's own player is a target bot strafing at 10 m/s, and the player
## shoots it with the AR, one shot every 10 ticks, each aimed at where the player's game shows it.
## With --tag (on both; the host also gets --mode=tag) the host plays tag mode with a 12 s countdown, so the
## other game joins inside it. Once its clock has settled the joiner holds forward, aimed at the tag: it is
## frozen until the countdown ends, then walks to the tag and takes it. Both log the tag state as they have it.
## With --door (on both) a working door stands across the joiner's path, 1.4 m ahead of its spawn:
## the joiner presses Interact at DOOR_INTERACT_AT (predicted in its game, decided by the host),
## then walks through the open doorway. Both log the door's state (DOOR tick frac target).
##   host:   godot --headless --path . res://tests/headless/net_check.tscn -- --host --port=27205 --log=host.log
##   player: godot --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --port=27205 --log=client.log

const TRACK_SECONDS: float = 11.0
const HOST_TIMEOUT: float = 60.0
const COMBAT_SECONDS: float = 26.0  ## the combat track's length
const DEAD_JOIN_SECONDS: float = 12.0  ## --dead-join: how long the joiner watches
const COMBAT_FIRE_FROM: float = 3.0  ## s into it that the player starts shooting
const FIRE_EVERY: int = 10  ## ticks between shots (the AR could go every 7), so each is attributable
const CHEST: float = 1.2  ## m above the target's feet that shots aim at: the chest hitbox's middle (PlayerHitboxes "chest"), not the waist between chest and pelvis
const TARGET_SPEED: float = 10.0  ## m/s the target strafes at
const TARGET_LEG: float = 0.5  ## s it strafes one way before turning round
const TARGET_RESET_HP: float = 40.0  ## the host tops the target up when it gets this low, so it never dies
const PLAYER_LEG: float = 0.8  ## s the shooter strafes one way
const SETTLE_TICKS: int = 60  ## the joiner's movement track starts once its clock is within a tick of the host's this long (as compare_net)
const TAG_PREROUND: float = 12.0  ## --tag: the countdown's length (s), so the join and the clock settling fit inside it
const TAG_SPEED: float = 10.0  ## --tag: walking speed (m/s; a zone can be 90 m from the tag)
const TAG_LOG_EVERY: int = 60  ## --tag: ticks between samples of the tag state
const TAG_HELD_TICKS: int = 240  ## --tag: the joiner stops this long after it sees the tag held
const TAG_TIMEOUT: float = 40.0  ## --tag: ...or this long (s) after its track started (compare_net then fails it)
const DOOR_SLOT_AT: Vector3 = Vector3(4.7, 0.0, 3.6)  ## --door: the hinge (the joiner spawns at 5.4, 5)
const DOOR_W: float = 1.4
const DOOR_INTERACT_AT: float = 0.5  ## --door: s into the track the joiner presses Interact
const DOOR_WALK: Array[float] = [1.2, 3.0]  ## --door: s into the track it walks forward
const RESPAWN_WALK: float = 4.0  ## --respawn: m each player walks off its spawn before the host kills both
const RESPAWN_AFTER: float = 2.0  ## --respawn: s the joiner keeps logging after its own respawn
const RESPAWN_TIMEOUT: float = 30.0  ## --respawn: ...or this long after its track started (compare_net then fails it)
const BLACKOUT_LEAD: int = 3  ## --blackout-port: ticks before the respawn is announced that the proxy goes dark...
const BLACKOUT_MS: int = 50  ## ...and for how long
const SETTLE_TIMEOUT: float = 15.0  ## s after spawning it starts anyway (compare_net then reports the clock never settled)

var _log: FileAccess
var _host_player: Player
var _host_spawn: Vector3 = Vector3.ZERO
var _me: Player
var _start_tick: int = -1
var _yaw: float = 0.0
var _lines: PackedStringArray = []  ## written at the end, so logging doesn't slow the run
var _combat_mode: bool = false
var _dead_join: bool = false  ## --dead-join: the host's player is dead when the other joins; the joiner logs its health
var _last_hp_tick: int = -1
var _respawn_mode: bool = false  ## --respawn: both players walk off their spawns, die and respawn; both games log how they draw them
var _respawn_killed: bool = false  ## --respawn, host: both have been killed
var _respawn_still: int = 0  ## --respawn, host: frames both have stood still, away from their spawns
var _respawn_end_tick: int = -1  ## --respawn, joiner: when it stops (a while after its own respawn)
var _blackout_port: int = 0  ## --blackout-port, host: lag_proxy.py's control port, told to lose the respawn's announcement
var _respawn_died: bool = false  ## --respawn, joiner: it has seen itself dead
var _bodies_logged: bool = false
var _combat: Combat
var _host_start_tick: int = -1  ## host: when the target started strafing
var _shot_ticks: Dictionary[int, bool] = {}  ## shots already logged (a shot's tick can be simulated again)
var _hshot_ticks: Dictionary[int, bool] = {}
var _cur_shot_tick: int = -1  ## host: the client's latest shot, so the damage Combat deals for it can be named after it
var _confirms: int = 0
var _aim_point: Vector3 = Vector3.ZERO  ## client: where the last shot was aimed
var _track_started: bool = false  ## joiner: its movement track has started (after its clock settled)
var _tag_mode: bool = false  ## --tag: tag mode's state on the joiner against the host's
var _tag: TagMatch
var _joiner: Player  ## --tag: the joining player's character (on both games)
var _join_logged: bool = false
var _held_since: int = -1  ## --tag, joiner: the tick it first saw the tag held
var _door_mode: bool = false  ## --door: a door in the joiner's path (see above)
var _bat_mode: bool = false  ## --bat: the movement track with the bat (the host runs --weapon=bat), swinging as it goes
var _swings: int = 0  ## --bat: swings this game's player started
var _doors: DoorSystem
var _settle_from: int = -1  ## joiner: tick since which its clock has been within a tick of the host's
var _crowd: bool = false  ## --crowd (host): several joiners; the host stops once the last has left
var _remote: Player  ## the other game's player as this game shows it (host: the joiner's; joiner: the host's)
var _loop_start_us: int = -1  ## this frame's netfox tick loop began (usec), -1: no tick this frame
var _rb_ticks: int = 0  ## rollback ticks simulated this frame
var _stage_us: PackedInt64Array = [0, 0, 0]  ## this frame's rollback time in prepare, simulate, record (usec)
var _stage_at: int = 0  ## when the current rollback stage began (usec)
var _tick_loop_us: int = 0  ## this frame's tick loop before the rollback (usec)
var _rb_end_us: int = -1  ## when this frame's rollback loop ended (usec)


func _ready() -> void:
	Engine.max_fps = 120
	# Run after every player's TickInterpolator, so the aim below is the position this frame
	# renders (interpolated), as a person would see it, not the previous frame's.
	process_priority = 100
	var path: String = "net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--log="):
			path = arg.substr(6)
		elif arg == "--combat":
			_combat_mode = true
		elif arg == "--dead-join":
			_dead_join = true
		elif arg == "--tag":
			_tag_mode = true
		elif arg == "--crowd":
			_crowd = true
		elif arg == "--door":
			_door_mode = true
		elif arg == "--respawn":
			_respawn_mode = true
		elif arg.begins_with("--blackout-port="):
			_blackout_port = arg.get_slice("=", 1).to_int()
		elif arg == "--bat":
			_bat_mode = true
	_log = FileAccess.open(path, FileAccess.WRITE)
	# FRM lines (every mode): the frame's cost and the other player's shown position, for
	# tests/tools/net_smooth.py. The time runs from netfox's tick loop to this node's _process
	# (process_priority 100: after the tick loop, the rollback and every TickInterpolator).
	NetworkTime.before_tick_loop.connect(func() -> void:
		_loop_start_us = Time.get_ticks_usec()
		_rb_ticks = 0)
	# Connected before any synchronizer's: each "on_" handler here runs first in its stage, each
	# "after_" one first after the stage (record ends at the next prepare, or after_loop).
	NetworkRollback.before_loop.connect(func() -> void:
		_stage_at = -1
		if _loop_start_us >= 0:
			_tick_loop_us = Time.get_ticks_usec() - _loop_start_us)
	NetworkRollback.on_prepare_tick.connect(func(_t: int) -> void:
		_stage_end(2)
		_stage_at = Time.get_ticks_usec())
	NetworkRollback.after_prepare_tick.connect(func(_t: int) -> void: _stage_end(0))
	NetworkRollback.on_process_tick.connect(func(_t: int) -> void:
		_rb_ticks += 1
		_stage_at = Time.get_ticks_usec())
	NetworkRollback.after_process_tick.connect(func(_t: int) -> void: _stage_end(1))
	NetworkRollback.on_record_tick.connect(func(_t: int) -> void: _stage_at = Time.get_ticks_usec())
	NetworkRollback.after_loop.connect(func() -> void:
		_stage_end(2)
		_rb_end_us = Time.get_ticks_usec())
	var map: NetTestMap = (load("res://maps/net_test.tscn") as PackedScene).instantiate() as NetTestMap
	map.player_spawned.connect(_on_player_spawned)
	_combat = map.get_node(^"Combat") as Combat
	if _tag_mode:
		_tag = map.get_node(^"TagMatch") as TagMatch
		var tuning: TagTuning = (load(TagMatch.TUNING_PATH) as TagTuning).duplicate() as TagTuning
		tuning.preround_time = TAG_PREROUND
		_tag.tuning = tuning  # before its _ready, which builds the round from it
	if _door_mode:
		var slot := Marker3D.new()
		slot.name = "DoorSlot"
		slot.position = DOOR_SLOT_AT
		slot.set_meta(&"extras", {"w": DOOR_W, "h": 2.2, "paint": "paintwood"})
		map.add_child(slot)
		_doors = DoorSystem.new()
		_doors.name = "Doors"
		map.add_child(_doors)  # after the slot: it builds its doors from the map's slots on ready
		NetworkTime.after_tick.connect(func(_dt: float, tick: int) -> void:
			if not _doors.doors.is_empty():
				_lines.append("DOOR %d %.4f %d" % [tick, _doors.door_frac[0], _doors.door_target[0]]))
	add_child(map)
	if _tag_mode:
		NetworkTime.after_tick.connect(_log_tag)  # connected after TagMatch's: the state once it has moved on
		if multiplayer.is_server():
			_tag.state_changed.connect(func() -> void: _lines.append("TAGEV %d %d" % [NetworkTime.tick, _tag.state.holder]))
	if multiplayer.is_server():
		multiplayer.peer_disconnected.connect(func(_id: int) -> void:
			if not _crowd or multiplayer.get_peers().is_empty():
				_finish_host())
		get_tree().create_timer(HOST_TIMEOUT).timeout.connect(_finish_host)


func _on_player_spawned(peer_id: int, p: Player) -> void:
	if _combat_mode:
		p.motor.tuning.walk = TARGET_SPEED  # let the target go as fast as it must...
		p.motor.tuning.sprint = TARGET_SPEED  # ...sideways alone is a sprint since 2026-12-11
	if _tag_mode:
		p.motor.tuning.walk = TAG_SPEED
		_lines.append("TEAM %d %d" % [peer_id, p.team])
		if peer_id != 1:
			_joiner = p
	if (peer_id == 1) != multiplayer.is_server():
		_remote = p
	if peer_id == 1:
		_host_player = p
		_host_spawn = p.global_position
		if _dead_join and multiplayer.is_server():
			_kill_host_player.call_deferred()  # Combat registers it just after this
		if _respawn_mode and multiplayer.is_server():
			p.input.set_process(false)  # _process_respawn drives it
		if _combat_mode and multiplayer.is_server():
			p.input.set_process(false)  # the bot below drives it
			p.ticked.connect(func(tick: int, _fresh: bool) -> void: _record_target(p, tick))
			_combat.damaged_me.connect(_on_target_damaged)
		return
	p.ticked.connect(func(tick: int, is_fresh: bool) -> void: _record(p, tick, is_fresh))
	if _combat_mode:
		p.weapon.shot.connect(_on_shot.bind(p))
		if multiplayer.is_server():
			_host_start_tick = NetworkTime.tick
	if peer_id == multiplayer.get_unique_id():
		_me = p
		_start_tick = NetworkTime.tick
		if _tag_mode:
			_lines.append("ME %d" % peer_id)
		_combat.hit_confirmed.connect(func(_v: int, _a: float, _h: bool, _k: bool) -> void: _confirms += 1)
		var ok: bool = p.get_multiplayer_authority() == 1 and p.input.get_multiplayer_authority() == peer_id
		_log.store_line("AUTH %s" % ("ok" if ok else "bad"))
		p.input.set_process(false)  # the track below drives the input instead of the keyboard


## Host: every result for the player's character (the last one per tick wins). Player: its
## prediction, the first time each tick runs.
func _record(p: Player, tick: int, is_fresh: bool) -> void:
	if _log != null and (multiplayer.is_server() or is_fresh):
		var pos: Vector3 = p.global_position
		_lines.append("POS %d %.5f %.5f %.5f" % [tick, pos.x, pos.y, pos.z])
		_lines.append("IN %d %s %s %s %s" % [tick, p.input.move, p.input.jump_pressed, p.input.crouch_held, p.input.ability_pressed])
		if _combat_mode:
			_lines.append("AMMO %d %d" % [tick, p.weapon.ammo])
			_lines.append("VT %d %d" % [tick, p.input.view_tick])
		if not multiplayer.is_server():  # the joiner's clock against the host's, and the round trip
			_lines.append("CLK %d %.5f %.4f %.5f" % [tick, NetworkTime.clock_offset, NetworkTime.remote_rtt, NetworkTime.remote_clock_offset])


## Host: the target's position, last result per tick.
func _record_target(p: Player, tick: int) -> void:
	var pos: Vector3 = p.global_position
	_lines.append("TPOS %d %.4f %.4f" % [tick, pos.x, pos.z])


## Both: the player's game logs each shot the first time (host: and the shots the host simulated).
## Host: remembers the shot, because Combat (connected after this) resolves it straight away.
func _on_shot(tick: int, _dirs: PackedVector3Array, p: Player) -> void:
	if multiplayer.is_server():
		_cur_shot_tick = tick
		if not _hshot_ticks.has(tick):
			_hshot_ticks[tick] = true
			_lines.append("HSHOT %d %d %d %s" % [tick, NetworkTime.tick, p.input.view_tick, p.rollback.is_predicting()])
	elif p == _me and not _shot_ticks.has(tick):
		_shot_ticks[tick] = true
		var at: Vector3 = _aim_point
		_lines.append("SHOT %d %.4f %.4f %.4f" % [tick, at.x, at.y, at.z])


## Host: the target took damage. It came from the shot Combat is resolving; log that shot, and
## top the target up so it stays alive.
func _on_target_damaged(_amount: float, _from_pos: Vector3) -> void:
	_lines.append("HIT %d %d %.1f" % [_cur_shot_tick, NetworkTime.tick, _combat.hp_of(1)])
	if _combat.hp_of(1) <= TARGET_RESET_HP:
		_combat.register(_host_player)


func _kill_host_player() -> void:
	_combat.hurt(1, 0, 1000.0, false, "ar")


## --dead-join: log what this game thinks the host's player's health is, twice a second.
func _process_dead_join() -> void:
	if _host_player == null or NetworkTime.tick == _last_hp_tick or NetworkTime.tick % 30 != 0:
		return
	_last_hp_tick = NetworkTime.tick
	_lines.append("HPH %d %.1f %.1f %s" % [NetworkTime.tick, _host_player.health.hp, _host_player.health.max_hp, _host_player.life.alive])
	if not multiplayer.is_server() and float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate >= DEAD_JOIN_SECONDS:
		_flush_lines()
		get_tree().quit(0)


func _process(delta: float) -> void:
	_log_frame(delta)
	if _dead_join:
		_process_dead_join()
		return
	if _me != null and not _track_started and not _combat_mode:  # (combat's track is long enough to judge after it)
		if not _clock_settled() and float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate < SETTLE_TIMEOUT:
			return  # the join window: stand still until the clock sync settles, so the track is judged
		_track_started = true
		_start_tick = NetworkTime.tick
		_lines.append("TRACK %d" % _start_tick)
	if _combat_mode:
		_process_combat()
		return
	if _respawn_mode:
		_process_respawn()
		return
	if _me == null:
		return
	if _tag_mode:
		_process_tag()
		return
	var t: float = float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate
	if t >= TRACK_SECONDS:
		_flush_lines()
		get_tree().quit(0)
		return
	if _door_mode:
		_me.input.yaw = 0.0
		_me.input.latch_interact(t >= DOOR_INTERACT_AT and t < DOOR_INTERACT_AT + 0.1)
		var walk: bool = t >= DOOR_WALK[0] and t < DOOR_WALK[1]
		_me.input._latch(false, false, false, false, Vector2(0, -1) if walk else Vector2.ZERO)
		return
	var move := Vector2(0, -1)
	if t >= 8.0:
		_yaw += 1.0 * delta
		move = Vector2(1, -1)
	_me.input.yaw = _yaw
	var jump: bool = _in(t, [1.0, 2.0, 3.0, 3.8, 4.6, 5.4])
	var crouch: bool = t >= 6.0 and t < 7.0
	var ability: bool = _in(t, [7.5])
	if _bat_mode:
		# Swings all along the track (the fire key held for half of every 1.5 s), aimed up and down
		# as it goes: each one is a dash the joiner predicts and the host must agree with.
		_me.input.pitch = 0.5 * sin(t * 1.3)
		var fire: bool = fmod(t, 1.5) < 0.75
		_me.input._latch(jump, crouch, false, ability, move, fire)
		if _me.weapon.shot_count != _swings:
			_swings = _me.weapon.shot_count
			_lines.append("SWING %d" % NetworkTime.tick)
		return
	_me.input._latch(jump, crouch, false, ability, move)


func _process_combat() -> void:
	if multiplayer.is_server():
		if _host_start_tick >= 0 and _host_player != null:  # the target: strafe back and forth
			var ht: float = float(NetworkTime.tick - _host_start_tick) / NetworkTime.tickrate
			var dir: float = 1.0 if int(ht / TARGET_LEG) % 2 == 0 else -1.0
			_host_player.input._latch(false, false, false, false, Vector2(dir, 0.0))
		return
	if _me == null or _host_player == null:
		return
	var t: float = float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate
	if t >= COMBAT_SECONDS:
		_lines.append("CONFIRMS %d" % _confirms)
		_flush_lines()
		get_tree().quit(0)
		return
	# Aim at the host player where this game shows it right now, at chest height.
	_aim_point = _host_player.global_position + Vector3.UP * CHEST
	var d: Vector3 = _aim_point - _me.motor.eye_position()
	_me.input.yaw = atan2(-d.x, -d.z)
	_me.input.pitch = asin(clampf(d.y / d.length(), -1.0, 1.0))
	var fire: bool = false
	if t >= COMBAT_FIRE_FROM and _me.weapon.ammo > 0 and _me.weapon.reloading <= 0.0:
		fire = (NetworkTime.tick - _start_tick) % FIRE_EVERY < 2
	var side: float = 1.0 if int(t / PLAYER_LEG) % 2 == 0 else -1.0
	_me.input._latch(false, false, false, false, Vector2(side, 0.0), fire, true)  # aiming down the sights, so spread isn't what misses


## --respawn. Both players walk sideways off their spawns and stop; the host then kills both, and
## they respawn (Combat picks where). Every frame each game logs how it draws the other's player
## (RV: body shown or not, and where) and its own (OV: alive or not, and where the camera's body
## is), for compare_net --respawn: a respawned player must never be shown where it died.
func _process_respawn() -> void:
	if not _bodies_logged and _combat != null:  # their ragdolls: where each fell and blew up
		_bodies_logged = true
		_combat.ragdolls.dropped.connect(func(id: int, b: Ragdoll) -> void:
			_lines.append("BODY %d drop %d %.3f %.3f %.3f" % [NetworkTime.tick, int(id != 1), b.center().x, b.center().y, b.center().z]))
		_combat.ragdolls.burst.connect(func(id: int, at: Vector3) -> void:
			_lines.append("BODY %d burst %d %.3f %.3f %.3f" % [NetworkTime.tick, int(id != 1), at.x, at.y, at.z]))
	if _remote != null and is_instance_valid(_remote):
		var rp: Vector3 = _remote.global_position
		_lines.append("RV %d %d %.4f %.4f %.4f" % [NetworkTime.tick, int(_remote.visuals.visible), rp.x, rp.y, rp.z])
	if multiplayer.is_server():
		if _host_player == null or _remote == null:
			return
		var far: bool = _host_player.global_position.distance_to(_host_spawn) > RESPAWN_WALK
		_host_player.input._latch(false, false, false, false, Vector2.ZERO if far or _respawn_killed else Vector2(-1, 0))
		var joiner_far: bool = _remote.global_position.distance_to(NetTestMap.PLAYER_SPAWN) > RESPAWN_WALK
		var still: bool = _host_player.velocity.length() < 0.01 and _remote.velocity.length() < 0.01
		_respawn_still = _respawn_still + 1 if far and joiner_far and still else 0
		if not _respawn_killed and _respawn_still > 120:
			_respawn_killed = true
			_lines.append("KILL %d" % NetworkTime.tick)
			_combat.hurt(1, 0, 1000.0, false, "ar")
			_combat.hurt(_remote.input.get_multiplayer_authority(), 0, 1000.0, false, "ar")
		if _blackout_port > 0 and _respawn_killed and _combat._dead.has(1) \
				and NetworkTime.tick >= int(_combat._dead[1]["respawn_tick"]) - Combat.respawn_lead() - BLACKOUT_LEAD:
			var udp := PacketPeerUDP.new()
			udp.set_dest_address("127.0.0.1", _blackout_port)
			udp.put_packet(str(BLACKOUT_MS).to_utf8_buffer())
			_blackout_port = 0
			_lines.append("BLACKOUT %d" % NetworkTime.tick)
		return
	if _me == null:
		return
	var mp: Vector3 = _me.global_position
	_lines.append("OV %d %d %.4f %.4f %.4f" % [NetworkTime.tick, int(_me.life.alive), mp.x, mp.y, mp.z])
	var t: float = float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate
	var walking: bool = not _respawn_died and mp.distance_to(NetTestMap.PLAYER_SPAWN) <= RESPAWN_WALK + 1.0
	_me.input.yaw = 0.0
	_me.input._latch(false, false, false, false, Vector2(1, 0) if walking else Vector2.ZERO)
	if not _me.life.alive:
		_respawn_died = true
	elif _respawn_died and _respawn_end_tick < 0:
		_respawn_end_tick = NetworkTime.tick + roundi(RESPAWN_AFTER * NetworkTime.tickrate)
	if (_respawn_end_tick >= 0 and NetworkTime.tick >= _respawn_end_tick) or t >= RESPAWN_TIMEOUT:
		_flush_lines()
		get_tree().quit(0)


## --tag, joiner: hold forward, aimed at the tag (frozen during the countdown, then it walks there and takes
## it); stand still once it holds the tag, and stop a while after.
func _process_tag() -> void:
	var s: TagRound = _tag.state
	var me: int = multiplayer.get_unique_id()
	if s.phase == TagRound.Phase.HELD and _held_since < 0:
		_held_since = NetworkTime.tick
	var spent: float = float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate
	if (_held_since >= 0 and NetworkTime.tick - _held_since >= TAG_HELD_TICKS) or spent >= TAG_TIMEOUT:
		_flush_lines()
		get_tree().quit(0)
		return
	var d: Vector3 = s.tag_pos - _me.global_position
	if s.holder != me and Vector2(d.x, d.z).length() > 0.5:
		_yaw = atan2(-d.x, -d.z)
	_me.input.yaw = _yaw
	_me.input._latch(false, false, false, false, Vector2.ZERO if s.holder == me else Vector2(0, -1))


## --tag, both: the tag state as this game has it after every TAG_LOG_EVERY-th tick, and once, when the
## joiner's player is there (on its own game the state must already be: the host sends it first), the freeze window it got.
func _log_tag(_delta: float, tick: int) -> void:
	var s: TagRound = _tag.state
	if _joiner != null and not _join_logged:
		_join_logged = true
		_lines.append("TAGJOIN %d %d %d %d %d %d" % [tick, s.phase, s.freeze_from_tick, s.freeze_until_tick, _joiner.frozen_from_tick, _joiner.frozen_until_tick])
	if tick % TAG_LOG_EVERY == 0:
		_lines.append("TAG %d %d %d %d %d %d" % [tick, s.phase, s.time_left_ticks(tick), s.holder, s.freeze_from_tick, s.freeze_until_tick])


## FRM <tick> <frame_ms> <netfox_us> <rollback_ticks> <x> <z> <prepare_us> <simulate_us> <record_us> <tickloop_us> <tail_us>:
## this frame's length, what netfox's tick loop and rollback took (-1: no tick ran), where the other
## player is shown, the rollback's time in each stage, the tick loop's before the rollback, and the
## time from the rollback's end to here (display state, interpolators, other nodes' _process).
func _log_frame(delta: float) -> void:
	if _remote == null or not is_instance_valid(_remote):
		return
	var us: int = Time.get_ticks_usec() - _loop_start_us if _loop_start_us >= 0 else -1
	var pos: Vector3 = _remote.global_position
	var tail: int = Time.get_ticks_usec() - _rb_end_us if _rb_end_us >= 0 and us >= 0 else 0
	_lines.append("FRM %d %.3f %d %d %.4f %.4f %d %d %d %d %d" % [NetworkTime.tick, delta * 1000.0, us, _rb_ticks, pos.x, pos.z,
			_stage_us[0], _stage_us[1], _stage_us[2], _tick_loop_us if us >= 0 else 0, tail])
	_tick_loop_us = 0
	_rb_end_us = -1
	_loop_start_us = -1
	_rb_ticks = 0
	_stage_us = [0, 0, 0]


## Ends rollback stage `i` (0 prepare, 1 simulate, 2 record) if one is running.
func _stage_end(i: int) -> void:
	if _stage_at >= 0:
		_stage_us[i] += Time.get_ticks_usec() - _stage_at
	_stage_at = -1


## Joiner: whether its clock has been within one tick of the host's for SETTLE_TICKS ticks.
func _clock_settled() -> bool:
	if absf(NetworkTime.clock_offset) >= 1.0 / NetworkTime.tickrate:
		_settle_from = -1
		return false
	if _settle_from < 0:
		_settle_from = NetworkTime.tick
	return NetworkTime.tick - _settle_from >= SETTLE_TICKS


## True for a moment (one press) at each of the given times.
func _in(t: float, times: Array[float]) -> bool:
	for at: float in times:
		if t >= at and t < at + 0.05:
			return true
	return false


func _finish_host() -> void:
	if _log == null:
		return
	var enet := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if enet != null and enet.host != null:
		var secs: float = Time.get_ticks_msec() / 1000.0
		print("HOST_UPLOAD bytes=%d secs=%.1f" % [enet.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA), secs])
	if _host_player != null:
		var p: Vector3 = _host_player.global_position
		_log.store_line("HOSTPOS %.5f %.5f %.5f %.5f %.5f %.5f" % [p.x, p.y, p.z, _host_spawn.x, _host_spawn.y, _host_spawn.z])
	_flush_lines()
	_log.close()
	_log = null
	get_tree().quit(0)


func _flush_lines() -> void:
	for line: String in _lines:
		_log.store_line(line)
	_lines.clear()
	_log.flush()
