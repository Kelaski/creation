class_name Minimap
extends Control
## The minimap, top left (docs/decisions/2026-12-04-hud-sounds-minimap.md): a round window on the
## map around you, turned so the way you face is up. It shows you (an arrow in the middle), your
## living teammates (dots in their color), the tag in tag mode (where it lies, or on its runner),
## and enemies (Scrapyard robots too) only while your team's UAV runs, where they are (UavScan). Whatever
## is past the edge sits on the rim. The map under it is one top-down picture of the arena taken
## when the HUD is bound (capture), so it costs nothing per frame. Drawn in code; reads only.
## HUD > Minimap's options (GameSettings.minimap_*, after Counter-Strike 2's radar) set its
## size, zoom, turning or north up, centered on you or the whole arena, marker size, shape, opacity,
## or hide it. With `preview` it is the settings screen's: in the same spot over the menu, over a
## picture of the small arena (loaded once in the background, in a world of its own, then kept),
## with a made-up you, teammate, enemy and tag; the HUD's own hides meanwhile (`previewing`).

const BASE_SIZE: float = 127.0  ## px across at size 100% (152 px at 1080p)
const MARGIN: float = 23.0  ## px from the screen's corner
const BASE_RANGE: float = 30.0  ## m from the middle to the rim at zoom 1x
const MARKER_RADIUS: float = 3.5  ## px at marker size 100%
const CAPTURE_PX: int = 1024  ## the map picture's size
const CAPTURE_HEIGHT: float = 150.0  ## m above the map the picture is taken from
const RIM_SEGMENTS: int = 64
const TICKS: int = 12  ## short marks round the inside of the rim
const TICK: float = 5.0  ## px long
const TAG_COLOR: Color = Color(1.0, 0.82, 0.25)
const ENEMY_COLOR: Color = Color(1.0, 0.3, 0.3)

const PREVIEW_MAP: String = "res://maps/arena_small_01.tscn"
const PREVIEW_ME := Vector3(6, 0, 16)  ## the made-up you, in the small arena

static var previewing: bool = false  ## the settings show their preview: the HUD's minimap hides
static var _preview_map: Texture2D  ## the small arena's picture, taken once
static var _preview_half: float = 0.0
static var _preview_loading: bool = false

var tag_match: TagMatch
var preview: bool = false  ## the settings screen's: no player, made-up markers
var _player: Player
var _combat: Combat
var _map: Texture2D  ## the top-down picture of the arena (null: a plain disc)
var _map_half: float = 60.0  ## m from the picture's middle (the world origin) to its edge


var _t: float = 0.0  ## preview: seconds, to turn the made-up view


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = Vector2(MARGIN, MARGIN)
	_fit()
	if preview:
		_use_preview_map()


## How far down the screen the minimap reaches (px), for what sits under it (DebugStats).
static func screen_bottom() -> float:
	return MARGIN + (BASE_SIZE * GameSettings.minimap_size if GameSettings.minimap_show else 0.0)


func _fit() -> void:
	var px: float = BASE_SIZE * GameSettings.minimap_size
	custom_minimum_size = Vector2(px, px)  # first: a smaller size is held up by the old minimum
	size = custom_minimum_size


## Meters from the middle to the rim: BASE_RANGE / zoom centered on you, else the whole arena.
func view_range() -> float:
	if not GameSettings.minimap_centered:
		return _map_half
	return BASE_RANGE / GameSettings.minimap_zoom


## The world point at the middle: you, or the arena's middle.
func view_center() -> Vector3:
	if not GameSettings.minimap_centered:
		return Vector3.ZERO
	if preview:
		return PREVIEW_ME
	return _player.global_position if _bound() else Vector3.ZERO


## The way that is up on the minimap: the way you face (rotating), or north (-z).
func view_forward() -> Vector3:
	if not GameSettings.minimap_rotate:
		return Vector3.FORWARD
	if preview:
		return Vector3(sin(_t * 0.4), 0.0, -cos(_t * 0.4))
	return _forward() if _bound() else Vector3.FORWARD


func marker_radius() -> float:
	return MARKER_RADIUS * GameSettings.minimap_icon_scale


## `at` (px from the middle) pulled in onto the rim if it is past it, for the shape in use.
func to_edge(at: Vector2) -> Vector2:
	var lim: float = size.x * 0.5 - marker_radius() - 2.0
	if GameSettings.minimap_shape == 1:
		var m: float = maxf(absf(at.x), absf(at.y))
		return at * (lim / m) if m > lim else at
	return at.normalized() * lim if at.length() > lim else at


func bind(p: Player, c: Combat, tm: TagMatch, arena: Node3D) -> void:
	_player = p
	_combat = c
	tag_match = tm
	var radius: float = arena.call(&"map_radius") if arena != null and arena.has_method(&"map_radius") else 0.0
	if radius > 0.0 and _map == null and DisplayServer.get_name() != "headless":
		capture(radius + 4.0)


## Takes the top-down picture of the map: an orthographic camera straight down over the origin,
## `half` meters to each edge, under a flat light of its own (no fog or night). Players are hidden
## for the one frame it is drawn in.
func capture(half: float) -> void:
	_map_half = half
	var vp := SubViewport.new()
	vp.world_3d = get_viewport().world_3d
	var hidden: Array[Node3D] = []
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Node3D
		if p.visible:
			p.visible = false
			hidden.append(p)
	_map = await _shoot(vp, half)
	for p: Node3D in hidden:
		if is_instance_valid(p):
			p.visible = true


## The preview's picture: the small arena's, taken once (the arena loaded in the background and
## put in a world of its own for one frame), then kept for every later preview.
func _use_preview_map() -> void:
	if _preview_map != null:
		_map = _preview_map
		_map_half = _preview_half
		return
	if _preview_loading or DisplayServer.get_name() == "headless":
		return
	_preview_loading = true
	ResourceLoader.load_threaded_request(PREVIEW_MAP)
	while ResourceLoader.load_threaded_get_status(PREVIEW_MAP) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		await get_tree().process_frame
	var scene := ResourceLoader.load_threaded_get(PREVIEW_MAP) as PackedScene
	if scene == null or not is_inside_tree():
		_preview_loading = false
		return
	var vp := SubViewport.new()
	vp.own_world_3d = true
	var arena: Node = scene.instantiate()
	_strip_net(arena)
	vp.add_child(arena)
	var radius: float = arena.call(&"map_radius") if arena.has_method(&"map_radius") else 39.0
	_preview_half = radius + 4.0
	_preview_map = await _shoot(vp, _preview_half)
	_preview_loading = false
	if is_inside_tree():
		_map = _preview_map
		_map_half = _preview_half


## Takes out of the preview's arena everything that would join the match's rollback (the doors
## make a RollbackSynchronizer): the preview must stay render-only, even opened mid-match.
static func _strip_net(n: Node) -> void:
	for c: Node in n.get_children():
		if c is DoorSystem or c is RollbackSynchronizer:
			n.remove_child(c)
			c.free()
		else:
			_strip_net(c)


## Draws `vp`'s world once from straight above the origin, `half` meters to each edge, under a
## flat light of its own (no fog or night), and gives the picture; `vp` is freed.
func _shoot(vp: SubViewport, half: float) -> Texture2D:
	vp.size = Vector2i(CAPTURE_PX, CAPTURE_PX)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = half * 2.0
	cam.near = 1.0
	cam.far = CAPTURE_HEIGHT + 50.0
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.08, 0.09, 0.11)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.9
	cam.environment = env
	vp.add_child(cam)
	add_child(vp)
	cam.global_transform = Transform3D(Basis.looking_at(Vector3.DOWN, Vector3.FORWARD), Vector3(0, CAPTURE_HEIGHT, 0))
	await RenderingServer.frame_post_draw
	var tex := ImageTexture.create_from_image(vp.get_texture().get_image())
	vp.queue_free()
	return tex


## The part of the outline `pts` (px, middle at `c`) the map picture covers: the outline clipped to
## the picture's square, so the picture is never drawn past its own edge (that clamped its edge
## pixels into stretched streaks of grass near the arena's rim); past it is the plain disc.
func map_polygons(pts: PackedVector2Array, c: Vector2, mid: Vector3, fwd: Vector3, scale: float) -> Array[PackedVector2Array]:
	var sq := PackedVector2Array()
	for k: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		sq.append(c + to_map(mid, fwd, Vector3(k.x * _map_half, 0.0, k.y * _map_half), scale))
	var out: Array[PackedVector2Array] = []
	for part: PackedVector2Array in Geometry2D.intersect_polygons(pts, sq):
		if part.size() >= 3:  # both are convex: one piece, no holes
			out.append(part)
	return out


## The map picture's UVs for the minimap points `pts` (px, middle at `c`).
func _map_uvs(pts: PackedVector2Array, c: Vector2, mid: Vector3, fwd: Vector3, scale: float) -> PackedVector2Array:
	var f := Vector2(fwd.x, fwd.z).normalized() if Vector2(fwd.x, fwd.z).length() > 0.0001 else Vector2(0, -1)
	var right := Vector2(-f.y, f.x)
	var uvs := PackedVector2Array()
	for pt: Vector2 in pts:
		var sp: Vector2 = pt - c
		var w: Vector2 = Vector2(mid.x, mid.z) + (right * sp.x - f * sp.y) / scale
		uvs.append((w + Vector2(_map_half, _map_half)) / (_map_half * 2.0))
	return uvs


## Where world point `p` is on the minimap, in px from its middle, for you at `me` facing `fwd`
## (up on the minimap), at `scale` px a meter.
static func to_map(me: Vector3, fwd: Vector3, p: Vector3, scale: float) -> Vector2:
	var f := Vector2(fwd.x, fwd.z)
	f = f.normalized() if f.length() > 0.0001 else Vector2(0, -1)
	var r := Vector2(-f.y, f.x)
	var d := Vector2(p.x - me.x, p.z - me.z)
	return Vector2(d.dot(r), -d.dot(f)) * scale


## What is on the minimap now: {kind ("mate", "enemy", "tag"), pos (world), color}.
func markers() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if preview:
		out.append({"kind": "mate", "pos": PREVIEW_ME + Vector3(8, 0, -14), "color": Color(0.3, 0.75, 1.0)})
		out.append({"kind": "enemy", "pos": PREVIEW_ME + Vector3(-16, 0, -6), "color": ENEMY_COLOR})
		out.append({"kind": "tag", "pos": PREVIEW_ME + Vector3(-12, 0, 6), "color": TAG_COLOR})
		return out
	if not _bound():
		return out
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p == null or p == _player or not p.life.alive or p.team != _player.team:
			continue
		out.append({"kind": "mate", "pos": p.global_position, "color": p.body_color()})
	if _combat != null and _combat.scan != null:
		for id: int in _combat.scan.revealed_ids():
			var e: Player = _combat.scan.revealed_player(id)
			if e != null:
				out.append({"kind": "enemy", "pos": e.global_position, "color": ENEMY_COLOR})
		for r: RobotView in _combat.scan.revealed_robots():
			out.append({"kind": "enemy", "pos": r.global_position, "color": ENEMY_COLOR})
	var tag: Variant = _tag_pos()
	if tag != null:
		out.append({"kind": "tag", "pos": tag, "color": TAG_COLOR})
	return out


func _bound() -> bool:
	return _player != null and is_instance_valid(_player) and _player.is_inside_tree()


## The tag's place while a round is on: on its runner, or where it lies.
func _tag_pos() -> Variant:
	if tag_match == null or not is_instance_valid(tag_match) or tag_match.state == null:
		return null
	var s: TagRound = tag_match.state
	if s.phase == TagRound.Phase.IDLE or s.phase == TagRound.Phase.MATCH_END:
		return null
	if s.holder != 0 and _combat != null:
		var runner: Player = _combat.player_of(s.holder)
		if runner != null:
			return runner.global_position
	return s.tag_pos


func _process(delta: float) -> void:
	_t += delta
	visible = GameSettings.minimap_show and (preview or (_bound() and not previewing))
	_fit()
	if visible:
		queue_redraw()


func _forward() -> Vector3:
	var cam: Camera3D = _player.head.camera if _player.head != null else null
	return -cam.global_basis.z if cam != null else -_player.global_basis.z


## Your own facing, for the arrow.
func _facing() -> Vector3:
	if preview:
		return Vector3(sin(_t * 0.4), 0.0, -cos(_t * 0.4))
	return _forward()


func _draw() -> void:
	if not preview and not _bound():
		return
	var c := size * 0.5
	var rad: float = size.x * 0.5
	var scale: float = rad / view_range()
	var mid: Vector3 = view_center()
	var fwd: Vector3 = view_forward()
	var me: Vector3 = PREVIEW_ME if preview else _player.global_position
	var alpha: float = GameSettings.minimap_opacity
	var square: bool = GameSettings.minimap_shape == 1
	# The outline (disc or square), with the map picture turned under it.
	var pts := PackedVector2Array()
	if square:
		for sp: Vector2 in [Vector2(-rad, -rad), Vector2(rad, -rad), Vector2(rad, rad), Vector2(-rad, rad)]:
			pts.append(c + sp)
	else:
		for i: int in RIM_SEGMENTS:
			var a: float = TAU * float(i) / float(RIM_SEGMENTS)
			pts.append(c + Vector2(cos(a), sin(a)) * rad)
	draw_colored_polygon(pts, Color(0.06, 0.07, 0.09, 0.85 * alpha))
	if _map != null:
		for part: PackedVector2Array in map_polygons(pts, c, mid, fwd, scale):
			draw_polygon(part, PackedColorArray([Color(0.75, 0.75, 0.8, alpha)]), _map_uvs(part, c, mid, fwd, scale), _map)
	elif preview:
		for r: float in [10.0, 20.0, 30.0, 40.0, 50.0]:
			if r * scale < rad:
				draw_arc(c + to_map(mid, fwd, Vector3.ZERO, scale), r * scale, 0.0, TAU, RIM_SEGMENTS, Color(1, 1, 1, 0.12 * alpha), 1.0, true)
	# Markers: anything past the rim sits on it.
	var mr: float = marker_radius()
	for k: Dictionary in markers():
		var at: Vector2 = to_edge(to_map(mid, fwd, k.pos as Vector3, scale))
		var col: Color = k.color as Color
		match k.kind as String:
			"tag":
				var s: float = mr * 1.75
				var dia := PackedVector2Array([c + at + Vector2(0, -s), c + at + Vector2(s, 0), c + at + Vector2(0, s), c + at + Vector2(-s, 0)])
				draw_colored_polygon(dia, col)
				dia.append(dia[0])
				draw_polyline(dia, Color(0, 0, 0, 0.8), 1.5)
			_:
				draw_circle(c + at, mr + 1.0, Color(0, 0, 0, 0.8))
				draw_circle(c + at, mr, col)
	# You: an arrow the way you face.
	var you: Vector2 = c + to_edge(to_map(mid, fwd, me, scale))
	var face: Vector2 = to_map(Vector3.ZERO, fwd, _facing(), 1.0)
	var turn: float = Vector2(0, -1).angle_to(face) if face.length() > 0.0001 else 0.0
	var k_px: float = mr / MARKER_RADIUS
	var arrow := PackedVector2Array()
	for v: Vector2 in [Vector2(0, -8), Vector2(6, 6), Vector2(0, 3), Vector2(-6, 6)]:
		arrow.append(you + (v * k_px).rotated(turn))
	draw_colored_polygon(arrow, GameTheme.TEXT)
	arrow.append(arrow[0])
	draw_polyline(arrow, Color(0, 0, 0, 0.8), 1.5)
	# The rim: a thin ring and its tick marks.
	var line := Color(GameTheme.TEXT, 0.5 * maxf(alpha, 0.5))
	for i: int in TICKS:
		var dir: Vector2 = Vector2.from_angle(TAU * float(i) / float(TICKS))
		var rim: Vector2 = dir * (rad / maxf(absf(dir.x), absf(dir.y)) if square else rad)
		draw_line(c + rim - dir * TICK, c + rim, line, 1.2, true)
	if square:
		draw_rect(Rect2(Vector2.ZERO, size), line, false, 1.2)
	else:
		draw_arc(c, rad, 0.0, TAU, RIM_SEGMENTS, line, 1.2, true)
