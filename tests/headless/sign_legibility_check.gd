extends Node
## Sign legibility (small arena): every Building's sign label can be read from the street. From
## street viewpoints in front of each sign -- eye height EYE over the first street surface (road
## or sidewalk) at least NEAR_MIN m out along the label's facing, the first road point, and the
## first sidewalk point past the road (across the street), each also LATERAL m to either side (see
## _viewpoints for a sign with no street in front) --
## rays go to a SAMPLES_X x SAMPLES_Y grid over the label's text box. A ray is blocked when it
## crosses any visible mesh triangle (props, poles, the building's own dressing, the carrier)
## before the label; at least MIN_CLEAR of a building's rays must be clear, and MIN_VIEW of every
## single viewpoint's.
## Meshes, not collision: decay and dressing are visual only and hide text just the same.
##   tests/tools/run_headless.sh sign_legibility_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const EYE: float = 1.6
const NEAR_MIN: float = 3.0
const MARCH_STEP: float = 0.5
const MARCH_MAX: float = 20.0
const FALLBACK: Array[float] = [4.0, 7.0]
const LATERAL: float = 1.5
const SAMPLES_X: int = 7
const SAMPLES_Y: int = 3
## Samples sit this far in from the text box's edges (a fraction of its size).
const INSET: float = 0.1
## A ray stops this short of the label (the face is SIGN_PROUD behind it).
const SHORT: float = 0.02
## A building's share of clear rays that passes, and the least any one viewpoint may see (none may
## lose half the text: a pole or prop parked across one view).
const MIN_CLEAR: float = 0.9
const MIN_VIEW: float = 0.5
const STREET_BODIES: Array[String] = ["Roads", "Sidewalks"]
const MASK_GROUND: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID

var _failed: int = 0
## MeshInstance3D -> its triangles in world space (PackedVector3Array, 3 points a triangle).
var _faces: Dictionary = {}


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var meshes: Array[MeshInstance3D] = []
	for n: Node in arena.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh != null and mi.is_visible_in_tree():
			meshes.append(mi)
	var checked: int = 0
	for n: Node in arena.get_node(^"Buildings").get_children():
		var b: Building = n as Building
		if b == null or b.sign_label() == null:
			continue
		_sign(b, meshes)
		checked += 1
	_check(checked >= 6, "checked every building's sign in small (%d)" % checked)
	_finish()


func _finish() -> void:
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _sign(b: Building, meshes: Array[MeshInstance3D]) -> void:
	var l: Label3D = b.sign_label()
	var box: AABB = l.get_aabb()
	var pts: Array[Vector3] = []
	for i: int in SAMPLES_X:
		for j: int in SAMPLES_Y:
			var u: float = lerpf(INSET, 1.0 - INSET, float(i) / float(SAMPLES_X - 1))
			var v: float = lerpf(INSET, 1.0 - INSET, float(j) / float(SAMPLES_Y - 1))
			pts.append(l.global_transform * Vector3(box.position.x + box.size.x * u, box.position.y + box.size.y * v, 0.0))
	var eyes: Array[Vector3] = _viewpoints(b, l)
	_check(not eyes.is_empty(), "%s: there is street in front of its sign (%d viewpoints)" % [b.name, eyes.size()])
	if eyes.is_empty():
		return
	var region: AABB = AABB(pts[0], Vector3.ZERO)
	for p: Vector3 in pts + eyes:
		region = region.expand(p)
	region = region.grow(0.1)
	var tris: PackedVector3Array = _triangles(meshes, region)
	var clear: int = 0
	var total: int = 0
	var worst: String = ""
	var worst_clear: float = 2.0
	for e: Vector3 in eyes:
		var ok: int = 0
		for p: Vector3 in pts:
			var to: Vector3 = p - (p - e).normalized() * SHORT
			if not _blocked(e, to, tris):
				ok += 1
		clear += ok
		total += pts.size()
		var f: float = float(ok) / float(pts.size())
		if f < worst_clear:
			worst_clear = f
			worst = "%s %.0f%%" % [e.snappedf(0.01), f * 100.0]
	var frac: float = float(clear) / float(total)
	_check(frac >= MIN_CLEAR and worst_clear >= MIN_VIEW, "%s: its sign '%s' reads from the street (%.0f%% of %d rays clear >= %.0f%%; worst viewpoint %s >= %.0f%%)" % [b.name, l.text, frac * 100.0, total, MIN_CLEAR * 100.0, worst, MIN_VIEW * 100.0])


## Eye points in front of the label: over the first street surface NEAR_MIN m out or more, the
## first road point and the first sidewalk just past that road (across the street), each straight
## on and LATERAL m to either side. A sign with no street within MARCH_MAX m in front (a yard sign
## facing the park) is read from FALLBACK m out instead (the path past it), over whatever ground is there.
func _viewpoints(b: Building, l: Label3D) -> Array[Vector3]:
	var space: PhysicsDirectSpaceState3D = b.get_world_3d().direct_space_state
	var gy: float = b.global_position.y
	var n: Vector3 = l.global_basis.z
	n.y = 0.0
	n = n.normalized()
	var side: Vector3 = Vector3(n.z, 0.0, -n.x)
	var base: Vector3 = l.global_position
	var picks: Array[float] = []
	var got_road: bool = false
	var last: String = ""
	var d: float = NEAR_MIN
	while d <= MARCH_MAX:
		var kind: String = _ground(space, base + n * d, gy)
		if kind != "" and picks.is_empty():
			picks.append(d)
		if kind == "Roads" and not got_road:
			got_road = true
			picks.append(d)
		if kind == "Sidewalks" and last == "Roads":
			picks.append(d)
			break
		last = kind
		d += MARCH_STEP
	if picks.is_empty():
		picks = FALLBACK.duplicate()
	var out: Array[Vector3] = []
	for pd: float in picks:
		for s: float in [0.0, -LATERAL, LATERAL]:
			var p: Vector3 = base + n * pd + side * s
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, gy + 3.0, p.z), Vector3(p.x, gy - 1.0, p.z), MASK_GROUND))
			if not hit.is_empty():
				out.append((hit["position"] as Vector3) + Vector3(0.0, EYE, 0.0))
	return out


## "Roads" / "Sidewalks" when the first thing straight down at p (from 3 m over ground height gy)
## is a street surface, else "".
func _ground(space: PhysicsDirectSpaceState3D, p: Vector3, gy: float) -> String:
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, gy + 3.0, p.z), Vector3(p.x, gy - 1.0, p.z), MASK_GROUND))
	if hit.is_empty():
		return ""
	var c: Node = hit["collider"] as Node
	return c.name if c != null and String(c.name) in STREET_BODIES else ""


## World triangles of every mesh whose box meets region, kept when their own box meets it.
func _triangles(meshes: Array[MeshInstance3D], region: AABB) -> PackedVector3Array:
	var out: PackedVector3Array = PackedVector3Array()
	for mi: MeshInstance3D in meshes:
		if not (mi.global_transform * mi.get_aabb()).intersects(region):
			continue
		if not _faces.has(mi):
			var local: PackedVector3Array = mi.mesh.get_faces()
			var world: PackedVector3Array = PackedVector3Array()
			world.resize(local.size())
			var xf: Transform3D = mi.global_transform
			for i: int in local.size():
				world[i] = xf * local[i]
			_faces[mi] = world
		var f: PackedVector3Array = _faces[mi]
		for t: int in range(0, f.size(), 3):
			var tb: AABB = AABB(f[t], Vector3.ZERO).expand(f[t + 1]).expand(f[t + 2])
			if tb.intersects(region):
				out.append(f[t])
				out.append(f[t + 1])
				out.append(f[t + 2])
	return out


func _blocked(from: Vector3, to: Vector3, tris: PackedVector3Array) -> bool:
	for t: int in range(0, tris.size(), 3):
		if Geometry3D.segment_intersects_triangle(from, to, tris[t], tris[t + 1], tris[t + 2]) != null:
			return true
	return false
