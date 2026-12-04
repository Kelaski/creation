class_name Minimap
extends Control
## The minimap, top left (docs/decisions/2026-12-04-hud-sounds-minimap.md): a round window on the
## map around you, turned so the way you face is up. It shows you (an arrow in the middle), your
## living teammates (dots in their colour), the tag in tag mode (where it lies, or on its runner),
## and enemies only while your team's UAV shows them (where the pulse saw them, UavScan). Whatever
## is past the edge sits on the rim. The map under it is one top-down picture of the arena taken
## when the HUD is bound (capture), so it costs nothing per frame. Drawn in code; reads only.

const SIZE: float = 180.0  ## px across
const MARGIN: float = 16.0  ## px from the screen's corner
const RANGE: float = 30.0  ## m from the middle to the rim
const CAPTURE_PX: int = 1024  ## the map picture's size
const CAPTURE_HEIGHT: float = 150.0  ## m above the map the picture is taken from
const RIM_SEGMENTS: int = 64
const TAG_COLOR: Color = Color(1.0, 0.82, 0.25)
const ENEMY_COLOR: Color = Color(1.0, 0.3, 0.3)

var tag_match: TagMatch
var _player: Player
var _combat: Combat
var _map: Texture2D  ## the top-down picture of the arena (null: a plain disc)
var _map_half: float = 60.0  ## m from the picture's middle (the world origin) to its edge


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = Vector2(MARGIN, MARGIN)
	size = Vector2(SIZE, SIZE)
	custom_minimum_size = size


func bind(p: Player, c: Combat, tm: TagMatch, arena: Node3D) -> void:
	_player = p
	_combat = c
	tag_match = tm
	var radius: float = arena.call(&"map_radius") if arena != null and arena.has_method(&"map_radius") else 0.0
	if radius > 0.0 and _map == null and DisplayServer.get_name() != "headless":
		capture(radius + 4.0)


## Takes the top-down picture of the map: an orthographic camera straight down over the origin,
## `half` metres to each edge, under a flat light of its own (no fog or night). Players are hidden
## for the one frame it is drawn in.
func capture(half: float) -> void:
	_map_half = half
	var vp := SubViewport.new()
	vp.size = Vector2i(CAPTURE_PX, CAPTURE_PX)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	vp.world_3d = get_viewport().world_3d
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
	var hidden: Array[Node3D] = []
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Node3D
		if p.visible:
			p.visible = false
			hidden.append(p)
	await RenderingServer.frame_post_draw
	for p: Node3D in hidden:
		if is_instance_valid(p):
			p.visible = true
	_map = ImageTexture.create_from_image(vp.get_texture().get_image())
	vp.queue_free()


## Where world point `p` is on the minimap, in px from its middle, for you at `me` facing `fwd`
## (up on the minimap), at `scale` px a metre.
static func to_map(me: Vector3, fwd: Vector3, p: Vector3, scale: float) -> Vector2:
	var f := Vector2(fwd.x, fwd.z)
	f = f.normalized() if f.length() > 0.0001 else Vector2(0, -1)
	var r := Vector2(-f.y, f.x)
	var d := Vector2(p.x - me.x, p.z - me.z)
	return Vector2(d.dot(r), -d.dot(f)) * scale


## What is on the minimap now: {kind ("mate", "enemy", "tag"), pos (world), color}.
func markers() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not _bound():
		return out
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p == null or p == _player or not p.life.alive or p.team != _player.team:
			continue
		out.append({"kind": "mate", "pos": p.global_position, "color": p.body_color()})
	if _combat != null and _combat.scan != null:
		for id: int in _combat.scan.revealed_ids():
			var still: Node3D = _combat.scan.still_of(id)
			if still != null and is_instance_valid(still):
				out.append({"kind": "enemy", "pos": still.global_position, "color": ENEMY_COLOR})
	var tag: Variant = _tag_pos()
	if tag != null:
		out.append({"kind": "tag", "pos": tag, "color": TAG_COLOR})
	return out


func _bound() -> bool:
	return _player != null and is_instance_valid(_player)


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


func _process(_delta: float) -> void:
	visible = _bound()
	if visible:
		queue_redraw()


func _forward() -> Vector3:
	var cam: Camera3D = _player.head.camera if _player.head != null else null
	return -cam.global_basis.z if cam != null else -_player.global_basis.z


func _draw() -> void:
	if not _bound():
		return
	var c := Vector2(SIZE, SIZE) * 0.5
	var rad: float = SIZE * 0.5
	var scale: float = rad / RANGE
	var me: Vector3 = _player.global_position
	var fwd: Vector3 = _forward()
	# The disc, with the map picture turned under it.
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var f := Vector2(fwd.x, fwd.z).normalized() if Vector2(fwd.x, fwd.z).length() > 0.0001 else Vector2(0, -1)
	var right := Vector2(-f.y, f.x)
	for i: int in RIM_SEGMENTS:
		var a: float = TAU * float(i) / float(RIM_SEGMENTS)
		var sp := Vector2(cos(a), sin(a)) * rad
		pts.append(c + sp)
		var w: Vector2 = Vector2(me.x, me.z) + (right * sp.x - f * sp.y) / scale
		uvs.append((w + Vector2(_map_half, _map_half)) / (_map_half * 2.0))
	draw_colored_polygon(pts, Color(0.06, 0.07, 0.09, 0.85))
	if _map != null:
		draw_polygon(pts, PackedColorArray([Color(0.75, 0.75, 0.8, 0.9)]), uvs, _map)
	# Markers: teammates and the tag clamped to the rim, enemies too.
	for k: Dictionary in markers():
		var at: Vector2 = to_map(me, fwd, k.pos as Vector3, scale)
		var edge: bool = at.length() > rad - 6.0
		if edge:
			at = at.normalized() * (rad - 6.0)
		var col: Color = k.color as Color
		match k.kind as String:
			"tag":
				var s: float = 7.0
				var dia := PackedVector2Array([c + at + Vector2(0, -s), c + at + Vector2(s, 0), c + at + Vector2(0, s), c + at + Vector2(-s, 0)])
				draw_colored_polygon(dia, col)
				dia.append(dia[0])
				draw_polyline(dia, Color(0, 0, 0, 0.8), 1.5)
			"enemy":
				draw_circle(c + at, 5.0, Color(0, 0, 0, 0.8))
				draw_circle(c + at, 4.0, col)
			_:
				draw_circle(c + at, 5.0, Color(0, 0, 0, 0.8))
				draw_circle(c + at, 4.0 if not edge else 3.0, col)
	# You: an arrow pointing up.
	var arrow := PackedVector2Array([c + Vector2(0, -8), c + Vector2(6, 6), c + Vector2(0, 3), c + Vector2(-6, 6)])
	draw_colored_polygon(arrow, GameTheme.ACCENT)
	arrow.append(arrow[0])
	draw_polyline(arrow, Color(0, 0, 0, 0.8), 1.5)
	# The rim.
	draw_arc(c, rad, 0.0, TAU, RIM_SEGMENTS, GameTheme.LINE, 2.0, true)
