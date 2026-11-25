extends Node3D
## Draw-call probe (run windowed, not headless: it needs a real renderer): the small arena seen
## from a street view and an interior view of each detailed building, reporting the frame's draw
## calls and objects (RenderingServer's totals, shadow passes included), then the same with the
## building's furniture hidden and with the whole building hidden, so its own share shows.
##   godot --path . res://tests/tools/draw_calls_probe.tscn

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const SETTLE_FRAMES: int = 8
## [label, building, eye, look-at] in world space.
const VIEWS: Array = [
	["school street", "School", Vector3(9.0, 1.7, -9.0), Vector3(9.0, 5.0, 5.0)],
	["school classroom", "School", Vector3(8.0, 2.2, 0.8), Vector3(4.5, 0.6, 5.5)],
	["library street", "Library", Vector3(7.0, 1.7, -11.0), Vector3(7.0, 4.0, -24.0)],
	["library hall", "Library", Vector3(0.4, 2.2, -21.3), Vector3(10.0, 0.8, -30.0)],
	["arcade street", "Arcade", Vector3(28.0, 1.7, -9.0), Vector3(28.0, 4.0, 6.0)],
	["arcade hall", "Arcade", Vector3(30.4, 1.7, 1.0), Vector3(26.0, 1.0, 8.0)],
	["store street", "CornerStore", Vector3(-20.0, 1.7, -10.5), Vector3(-22.0, 2.0, -22.0)],
	["store shop", "CornerStore", Vector3(-18.0, 1.7, -18.0), Vector3(-23.0, 0.8, -24.0)],
	["house north street", "HouseNorth", Vector3(-6.0, 1.7, 27.0), Vector3(4.0, 4.0, 27.0)],
	["house north living", "HouseNorth", Vector3(4.2, 1.7, 28.8), Vector3(5.5, 0.8, 25.0)],
	["bungalow street", "Bungalow", Vector3(22.5, 1.7, -9.0), Vector3(22.5, 2.0, -20.0)],
	["bungalow living", "Bungalow", Vector3(25.5, 1.7, -16.0), Vector3(20.0, 0.8, -18.0)],
	# Task 7: the rim pieces and the lot (a path with a "/" is taken from the arena root).
	["planetarium street", "Rim/Planetarium", Vector3(13.0, 1.7, 21.0), Vector3(23.5, 5.0, 23.5)],
	["dome depot street", "Rim/DomeDepot", Vector3(-11.4, 1.7, 16.1), Vector3(-19.5, 5.0, 27.5)],
	["round bun street", "Rim/RoundBun", Vector3(10.0, 1.7, 21.5), Vector3(14.0, 6.0, 30.5)],
	["lot", "Rim/LotW", Vector3(-25.0, 3.5, -12.0), Vector3(-29.5, 0.3, -17.0)],
]

var _cam: Camera3D


func _ready() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_cam = Camera3D.new()
	_cam.fov = 75.0
	add_child(_cam)
	_cam.current = true
	for v: Array in VIEWS:
		var where: String = String(v[1])
		var b: Node3D = arena.get_node(NodePath(where if where.contains("/") else "Buildings/" + where)) as Node3D
		var furniture: Node3D = b.get_node_or_null(^"Furniture") as Node3D
		_cam.global_position = v[2] as Vector3
		_cam.look_at(v[3] as Vector3)
		var all: Vector2i = await _measure()
		if furniture != null:
			furniture.visible = false
		var bare: Vector2i = await _measure()
		b.visible = false
		var none: Vector2i = await _measure()
		b.visible = true
		if furniture != null:
			furniture.visible = true
		print("DRAWCALLS %s: frame %d draw calls, %d objects; without furniture %d / %d; without the building %d / %d (building %d calls, furniture %d)" % [
			v[0], all.x, all.y, bare.x, bare.y, none.x, none.y, all.x - none.x, all.x - bare.x])
	get_tree().quit()


func _measure() -> Vector2i:
	for i: int in SETTLE_FRAMES:
		await get_tree().process_frame
	return Vector2i(
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME))
