class_name SprayLayer
extends Node3D
## Sprays in a match (docs/decisions/2026-12-03-sprays.md). The spray key (T) casts from the local
## player's camera; a hit on a wall or floor within `reach` asks the host, which checks the player is
## alive, the cooldown, the distance from its own copy of the player's eyes and the line of sight,
## then tells every game to put that player's spray there (one each: a new one replaces the old).
## The picture itself came earlier (SprayShare). A late joiner gets every spray already placed from
## the host as it connects (catch_up). Decals are render-only, outside rollback, and go with the
## match.

const SPRAY_ACTION: StringName = PlayerInput.SPRAY_ACTION
const SURFACES: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_SHOT  ## not doors (they move) nor the sky
const SLACK: float = 0.75  ## extra reach the host allows: its copy of the player lags a little

@export var combat: Combat
@export var reach: float = 4.0
@export var cooldown: float = 10.0
@export var spray_size: float = 1.1  ## meters across

var _decals: Dictionary[int, Decal] = {}
var _host_last: Dictionary[int, int] = {}  ## host: peer id -> msec of their last spray
## host: peer id -> [point, normal, yaw] of their spray on the map, for late joiners
var _placed: Dictionary[int, Array] = {}
## peer id -> [point, normal, yaw] of a spray whose picture hasn't arrived yet
var _waiting: Dictionary[int, Array] = {}
var _my_last: int = -1000000  ## msec of our last request
var _shown: bool = true  ## GameSettings.show_sprays as last applied


func _ready() -> void:
	_shown = GameSettings.show_sprays
	Lobby.sprays.image_changed.connect(_on_image_changed)
	multiplayer.peer_connected.connect(_on_peer_connected)


func _process(_delta: float) -> void:
	if _shown != GameSettings.show_sprays:
		_shown = GameSettings.show_sprays
		for id: int in _decals:
			_decals[id].visible = _visible_for(id)


## The decal of a player's spray, or null.
func decal_of(id: int) -> Decal:
	return _decals.get(id) as Decal


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(SPRAY_ACTION) and not event.is_echo() and not PlayerInput.menu_open:
		if try_spray():
			get_viewport().set_input_as_handled()


## Asks the host to spray where our player looks. False when it can't: no living player, no spray,
## still cooling down, or nothing within reach.
func try_spray() -> bool:
	var me: Player = _local()
	if me == null or combat == null or not combat.is_alive(me):
		return false
	if Lobby.sprays.texture_of(multiplayer.get_unique_id()) == null:
		return false
	if Time.get_ticks_msec() - _my_last < int(cooldown * 1000.0):
		return false
	var cam: Camera3D = me.head.camera
	var from: Vector3 = cam.global_position
	var hit: Dictionary = _ray(from, from - cam.global_basis.z * reach)
	if hit.is_empty():
		return false
	_my_last = Time.get_ticks_msec()
	req_spray.rpc_id(Lobby.HOST_ID, hit.position as Vector3, hit.normal as Vector3, me.input.yaw)
	return true


@rpc("any_peer", "call_local", "reliable")
func req_spray(point: Vector3, normal: Vector3, yaw: float) -> void:
	if not multiplayer.is_server() or combat == null:
		return
	var id: int = multiplayer.get_remote_sender_id()
	if id == 0:
		id = multiplayer.get_unique_id()
	var p: Player = combat.player_of(id)
	if p == null or not combat.is_alive(p) or Lobby.sprays.texture_of(id) == null:
		return
	if not point.is_finite() or not normal.is_finite() or not is_finite(yaw) or normal.length() < 0.5:
		return
	var now: int = Time.get_ticks_msec()
	if _host_last.has(id) and now - _host_last[id] < int(cooldown * 1000.0) - 250:
		return
	var eye: Vector3 = p.motor.eye_position()
	if eye.distance_to(point) > reach + SLACK:
		return
	var hit: Dictionary = _ray(eye, point + (point - eye).normalized() * 0.1)
	if hit.is_empty() or (hit.position as Vector3).distance_to(point) > 0.3:
		return
	_host_last[id] = now
	_placed[id] = [point, normal.normalized(), yaw]
	_ev_spray.rpc(id, point, normal.normalized(), yaw)


@rpc("authority", "call_local", "reliable")
func _ev_spray(id: int, point: Vector3, normal: Vector3, yaw: float) -> void:
	place(id, point, normal, yaw)


## Host: sends peer `id` every spray already on the map (they just joined). Their pictures went first
## (SprayShare relays them on peer_connected too, on the same reliable channel).
func catch_up(id: int) -> void:
	for owner: int in _placed:
		var at: Array = _placed[owner]
		_ev_spray_quiet.rpc_id(id, owner, at[0] as Vector3, at[1] as Vector3, at[2] as float)


@rpc("authority", "call_local", "reliable")
func _ev_spray_quiet(id: int, point: Vector3, normal: Vector3, yaw: float) -> void:
	place(id, point, normal, yaw, true)


## Puts player `id`'s spray at `point` on a surface facing `normal`. On a wall the picture stands
## upright; on a floor or ceiling its top points the way the player looked (`yaw`). `quiet` (a late
## joiner catching up): no spray sound. Without the picture yet, it waits for it.
func place(id: int, point: Vector3, normal: Vector3, yaw: float, quiet: bool = false) -> void:
	var tex: Texture2D = Lobby.sprays.texture_of(id)
	if tex == null:
		_waiting[id] = [point, normal, yaw]
		return
	_waiting.erase(id)
	var d: Decal = _decals.get(id) as Decal
	if d == null:
		d = Decal.new()
		d.name = "Spray%d" % id
		d.normal_fade = 0.3
		d.upper_fade = 0.05
		d.lower_fade = 0.05
		add_child(d)
		_decals[id] = d
	d.texture_albedo = tex
	d.size = Vector3(spray_size, 0.3, spray_size)
	var y: Vector3 = normal.normalized()
	var top: Vector3 = Vector3.UP
	if absf(y.y) > 0.7:
		top = Vector3(-sin(yaw), 0.0, -cos(yaw))
	top = (top - y * top.dot(y)).normalized()
	var z: Vector3 = -top  # a decal's picture has its top towards -Z
	d.global_transform = Transform3D(Basis(y.cross(z), y, z), point)
	d.visible = _visible_for(id)
	if d.visible and not quiet:
		Sfx.play_at("spray", point)


func _visible_for(id: int) -> bool:
	return id == multiplayer.get_unique_id() or GameSettings.show_sprays


func _on_image_changed(id: int) -> void:
	var tex: Texture2D = Lobby.sprays.texture_of(id)
	if tex == null:
		_placed.erase(id)
		_waiting.erase(id)
	elif _waiting.has(id):
		var at: Array = _waiting[id]
		place(id, at[0] as Vector3, at[1] as Vector3, at[2] as float, true)
	var d: Decal = _decals.get(id) as Decal
	if d == null:
		return
	if tex == null:
		_decals.erase(id)
		d.queue_free()
	else:
		d.texture_albedo = tex


func _on_peer_connected(id: int) -> void:
	if multiplayer.is_server():
		catch_up(id)


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to, SURFACES)
	return get_world_3d().direct_space_state.intersect_ray(q)


func _local() -> Player:
	return combat.player_of(multiplayer.get_unique_id()) if combat != null else null
