extends Node
## Mounted things match their surface (keter, 2026-12-10): every wall-mounted sign carrier sits
## flush on its building's wall and follows the wall's slant. Four rays from in front of the sign's
## corners, along the carrier's own "into the wall" axis, must all meet the wall at the carrier's
## back plane: equal depths (no tilt against the wall) and no gap or burial.
##   tests/tools/run_headless.sh sign_mount_check

const BUILDINGS: String = "res://props/buildings/"
## Carriers whose origin lies on a wall, back plane = their local z 0, out towards -Z.
const WALL_STYLES: Array[StringName] = [
	&"wall", &"panel", &"frieze", &"pediment", &"brass", &"marquee", &"arch", &"channel", &"cast",
	&"tile", &"letterboard", &"hatch", &"banner", &"fin", &"scoreboard", &"enamel", &"pixel",
	&"firehouse", &"vacancy", &"coffee", &"wrench", &"bubbles", &"rialto",
]
## Where the rays start, in the carrier's frame (x, y); they start START in front of the wall.
const CORNERS: Array[Vector2] = [Vector2(-2.3, -0.35), Vector2(2.3, -0.35), Vector2(-2.3, 0.35), Vector2(2.3, 0.35)]
const START: float = 2.0
const REACH: float = 4.0
## The wall may lean this much against the sign's back across its width / height (m of depth).
const TILT_TOL: float = 0.03
## The sign's back may stand this far off the wall, or sink this far into it.
const GAP_TOL: float = 0.05

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void: get_tree().quit(1))
	var seen: int = 0
	for file: String in DirAccess.get_files_at(BUILDINGS):
		if not file.ends_with(".tscn"):
			continue
		var b: Building = (load(BUILDINGS + file) as PackedScene).instantiate() as Building
		if b == null:
			continue
		if not b.sign_style in WALL_STYLES:
			b.free()
			continue
		b.position = Vector3(0.0, 0.0, 300.0 * float(seen))
		add_child(b)
		seen += 1
		await get_tree().physics_frame
		await get_tree().physics_frame
		_mount(b, file.get_basename())
		remove_child(b)
		b.queue_free()
	_check(seen >= 15, "wall-mounted signs were measured (%d buildings)" % seen)
	print("TEST %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	get_tree().quit(0 if _failed == 0 else 1)


func _mount(b: Building, nm: String) -> void:
	var marker: Node3D = b.find_child("Sign", true, false) as Node3D
	var carrier: Node3D = marker.get_node_or_null(^"SignCarrier") as Node3D if marker != null else null
	if carrier == null:
		return
	var xf: Transform3D = carrier.global_transform
	var space: PhysicsDirectSpaceState3D = b.get_world_3d().direct_space_state
	var gaps: PackedFloat32Array = PackedFloat32Array()
	# The carrier's own solid parts (a blade standing off the wall on brackets) are not the wall.
	var own: Array[RID] = []
	for n: Node in carrier.find_children("*", "CollisionObject3D", true, false):
		own.append((n as CollisionObject3D).get_rid())
	for c: Vector2 in CORNERS:
		var from: Vector3 = xf * Vector3(c.x, c.y, -START)
		var to: Vector3 = xf * Vector3(c.x, c.y, REACH - START)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, Motor.MASK_FULL)
		q.exclude = own
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty():
			continue
		gaps.append(from.distance_to(hit["position"] as Vector3) - START)
	_check(gaps.size() == CORNERS.size(), "%s (%s): the wall is behind all four corners of the sign (%d of %d rays hit)" % [nm, b.sign_style, gaps.size(), CORNERS.size()])
	if gaps.size() < 2:
		return
	var lo: float = INF
	var hi: float = -INF
	for g: float in gaps:
		lo = minf(lo, g)
		hi = maxf(hi, g)
	_check(hi - lo <= TILT_TOL, "%s (%s): the sign follows its wall's slant (depths differ %.3f m across it, tolerance %.2f)" % [nm, b.sign_style, hi - lo, TILT_TOL])
	_check(lo >= -GAP_TOL and hi <= GAP_TOL, "%s (%s): the sign sits flush on its wall (gap %.3f .. %.3f m; + floats, - sunk)" % [nm, b.sign_style, lo, hi])
