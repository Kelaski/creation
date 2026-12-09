extends Node
## Scrapyard robot art: each kind's view shows its generated model (assets/models/robots/<id>.glb)
## rather than the stand-in, with legs and arms found by name (LegL/LegR, ArmL/ArmR) that swing as
## it walks, a head, glowing eyes, and a height close to the kind's hit capsule. A kind without a
## model still gets the stand-in.
##   tests/tools/run_headless.sh robot_view_check
## Exits 0 on a pass.

const KINDS: Array[String] = ["standard", "runner", "heavy"]

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _run() -> void:
	for id: String in KINDS:
		var k: RobotKind = load("res://modes/scrapyard/%s.tres" % id) as RobotKind
		_check(k.model != null, "%s: the kind has its model" % id)
		var v: RobotView = RobotView.create(k)
		add_child(v)
		_check(v.uses_model(), "%s: the view shows the model, not the stand-in" % id)
		for part: String in ["LegL", "LegR", "ArmL", "ArmR", "Head"]:
			_check(v.part(part) != null, "%s: has its %s" % [id, part])
		var top: float = _top(v)
		_check(absf(top - k.height) < k.height * 0.15, "%s: about as tall as its capsule (%.2f m vs %.2f)" % [id, top, k.height])
		_check(_glows(v), "%s: has glowing eyes" % id)
		# Shots at what players see count: each arm's middle and its outermost point (standing) lie
		# in the kind's body capsule or one of its arm capsules (ScrapyardTargets).
		for arm: String in ["ArmL", "ArmR"]:
			var box: AABB = _box(v.part(arm))
			var far: float = box.position.x if box.get_center().x < 0.0 else box.end.x
			for pt: Vector3 in [box.get_center(), Vector3(far, box.get_center().y, box.get_center().z)]:
				_check(ScrapyardTargets.inside(pt, Vector3.ZERO, 0.0, k, 0.04), "%s: %s's hit shape covers %s" % [id, arm, pt])
		# Walking: push two snapshots a step apart, show it moving, and the legs swing apart.
		for i: int in 6:
			v.push(0.1 * i, Vector3(0, 0, -0.5 * i), 0.0, Robot.Move.WALK)
		for i: int in 5:
			v.show_at(0.1 * i + 0.05)
		var l: Node3D = v.part("LegL")
		var r: Node3D = v.part("LegR")
		_check(l != null and r != null and absf(l.rotation.x - r.rotation.x) > 0.05, "%s: legs swing as it walks" % id)
		v.queue_free()
	# The arm shapes turn with the robot: the heavy's right fist is at +x facing -z (yaw 0), at -z
	# turned a quarter left (yaw PI/2, facing -x), and never in front of it.
	var hv: RobotKind = load("res://modes/scrapyard/heavy.tres") as RobotKind
	var fist: float = hv.arm_offset
	_check(ScrapyardTargets.inside(Vector3(fist, 0.7, 0), Vector3.ZERO, 0.0, hv), "heavy facing -z: its fist at +x is hit")
	_check(ScrapyardTargets.inside(Vector3(0, 0.7, -fist), Vector3.ZERO, PI / 2, hv), "heavy turned: its fist is at -z")
	_check(not ScrapyardTargets.inside(Vector3(0, 0.7, -fist - 0.1), Vector3.ZERO, 0.0, hv), "heavy facing -z: nothing out in front")
	var bare: RobotKind = RobotKind.new()
	var s: RobotView = RobotView.create(bare)
	add_child(s)
	_check(not s.uses_model() and _top(s) > 1.0, "no model: the stand-in is built")
	s.queue_free()


func _top(n: Node) -> float:
	var top: float = 0.0
	for m: Node in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m as MeshInstance3D
		if mi.mesh == null:
			continue
		var box: AABB = mi.global_transform * mi.mesh.get_aabb()
		top = maxf(top, box.end.y)
	return top


func _box(n: Node3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for m: Node in [n] + n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var b: AABB = mi.global_transform * mi.mesh.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out


func _glows(n: Node) -> bool:
	for m: Node in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = m as MeshInstance3D
		if mi.mesh == null:
			continue
		for i: int in mi.mesh.get_surface_count():
			var mat: BaseMaterial3D = mi.get_active_material(i) as BaseMaterial3D
			if mat != null and mat.emission_enabled:
				return true
	return false
