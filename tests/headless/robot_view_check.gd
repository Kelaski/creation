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
		# Walking: push two snapshots a step apart, show it moving, and the legs swing apart.
		for i: int in 6:
			v.push(0.1 * i, Vector3(0, 0, -0.5 * i), 0.0, Robot.Move.WALK, Vector4(1.1 * i, 0.7, 0.0, 0.0))
		for i: int in 5:
			v.show_at(0.1 * i + 0.05)
		var l: Node3D = v.part("LegL")
		var r: Node3D = v.part("LegR")
		_check(l != null and r != null and absf(l.rotation.x - r.rotation.x) > 0.05, "%s: legs swing as it walks" % id)
		v.queue_free()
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
