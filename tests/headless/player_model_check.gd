extends MoveTestBase
## The player model and its hitboxes (docs/decisions/2026-12-07-player-model-hitboxes.md): every model
## part sits inside its hitbox, the hitboxes stay within the movement capsule's height,
## the crouch pose keeps the legs joined, and the body others see takes the crouch pose and the
## player's color, with its arms (drawn only, not hittable) holding the gun.
##   godot --headless --path . res://tests/headless/player_model_check.tscn

## How far a model vertex may stand outside its hitbox (m): the nose, ears and toes.
const TOL: float = 0.045
## How far a hitbox may poke past the capsule's top or below the floor (m): the hair and the soles.
const CAP_TOL: float = 0.03


func _ready() -> void:
	await _setup()
	_model_inside_hitboxes()
	_hitboxes_inside_capsule()
	_crouch_keeps_joints()
	_arms_stay_on_shoulders()
	await _visuals()
	_finish()


func _model_inside_hitboxes() -> void:
	var v: PlayerVisuals = _p.visuals
	for part: Dictionary in PlayerHitboxes.PARTS:
		var mi: MeshInstance3D = v.part_mesh(part.name)
		_check(mi != null, "the model has a mesh for %s" % part.name)
		if mi == null:
			continue
		var worst: float = 0.0
		var a: Vector3 = part.a
		var b: Vector3 = part.b
		for s: int in mi.mesh.get_surface_count():
			var verts: PackedVector3Array = mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
			for p: Vector3 in verts:
				worst = maxf(worst, Geometry3D.get_closest_point_to_segment(p, a, b).distance_to(p) - float(part.r))
		_check(worst <= TOL, "%s: the model stays inside its hitbox (worst %.3f m out, allowed %.3f)" % [part.name, worst, TOL])


func _hitboxes_inside_capsule() -> void:
	var t: MoveTuning = _p.motor.tuning
	for c: float in [0.0, 1.0]:
		var h: float = t.crouch_h if c > 0.5 else t.stand_h
		var top: float = 0.0
		for part: Dictionary in PlayerHitboxes.PARTS:
			for p: Vector3 in PlayerHitboxes.segment(part, c):
				top = maxf(top, p.y + float(part.r))
				_check(p.y + float(part.r) <= h + CAP_TOL and p.y - float(part.r) >= -CAP_TOL,
						"%s %s: within the capsule's height" % [part.name, "crouched" if c > 0.5 else "standing"])
		_check(top > h - 0.15, "%s: the head reaches near the capsule top (%.2f of %.2f m)" % ["crouched" if c > 0.5 else "standing", top, h])


func _crouch_keeps_joints() -> void:
	for side: String in ["r", "l"]:
		var th: Dictionary = PlayerHitboxes.part_named("thigh_" + side)
		var sh: Dictionary = PlayerHitboxes.part_named("shin_" + side)
		for c: float in [0.0, 0.5, 1.0]:
			var knee_a: Vector3 = PlayerHitboxes.segment(th, c)[1]
			var knee_b: Vector3 = PlayerHitboxes.segment(sh, c)[0]
			_check(knee_a.distance_to(knee_b) < 0.01, "%s knee stays joined at crouch %.1f (%.3f m apart)" % [side, c, knee_a.distance_to(knee_b)])
		var ankle: float = PlayerHitboxes.segment(sh, 1.0)[1].y
		_check(ankle < 0.2, "%s crouched ankle stays near the floor (%.2f m)" % [side, ankle])


## The crouch shapes keep the parts joined: wherever two parts share a standing vertex (the seams:
## neck, shoulders, hips, knees, ankles), both put it in the same place when crouched (each part
## moved by its crouch transform plus its own shape; the arms by their shape alone).
func _arms_stay_on_shoulders() -> void:
	var seen: Dictionary[Vector3i, Vector3] = {}  # standing spot -> where the first part put it crouched
	var owner: Dictionary[Vector3i, String] = {}
	var seam: int = 0
	var worst: float = 0.0
	var worst_at: String = ""
	for name: String in ["head", "chest", "pelvis", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l", "arms"]:
		var mi: MeshInstance3D = _p.visuals.part_mesh(name)
		var m := mi.mesh as ArrayMesh if mi != null else null
		_check(m != null and m.get_blend_shape_count() == 1, "%s has a crouch shape" % name)
		if m == null or m.get_blend_shape_count() != 1:
			continue
		var tf: Transform3D = Transform3D.IDENTITY
		if name != "arms":
			tf = PlayerHitboxes.part_transform(PlayerHitboxes.part_named(name), 1.0)
		var base: PackedVector3Array = _shape_verts(m, false)
		var shape: PackedVector3Array = _shape_verts(m, true)
		for i: int in base.size():
			var k := Vector3i((base[i] * 1000.0).round())
			var at: Vector3 = tf * shape[i]
			if seen.has(k):
				if owner[k] != name:
					seam += 1
					var d: float = seen[k].distance_to(at)
					if d > worst:
						worst = d
						worst_at = "%s/%s" % [owner[k], name]
			else:
				seen[k] = at
				owner[k] = name
	_check(seam > 100, "the parts meet at seams (%d vertices)" % seam)
	_check(worst < 0.01, "crouched, every seam stays joined (worst %.3f m apart, %s)" % [worst, worst_at])


## Every surface's vertices, standing or in the crouch shape (absolute positions).
func _shape_verts(m: ArrayMesh, crouched: bool) -> PackedVector3Array:
	var out := PackedVector3Array()
	for s: int in m.get_surface_count():
		var base: PackedVector3Array = m.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
		if not crouched:
			out.append_array(base)
			continue
		var shape: PackedVector3Array = m.surface_get_blend_shape_arrays(s)[0][Mesh.ARRAY_VERTEX]
		if m.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE:
			for i: int in base.size():
				shape[i] += base[i]
		out.append_array(shape)
	return out


func _visuals() -> void:
	var v: PlayerVisuals = _p.visuals
	v.setup(false)  # drawn as someone else
	var torso: Dictionary = PlayerHitboxes.part_named("chest")
	var mi: MeshInstance3D = v.part_mesh("chest")
	v.set_crouched(true)
	for i: int in 30:
		await get_tree().process_frame
	_check(is_equal_approx(v.crouch_blend(), 1.0), "crouching eases the body into the crouch pose (%.2f)" % v.crouch_blend())
	_check(mi.transform.is_equal_approx(PlayerHitboxes.part_transform(torso, 1.0)), "...the torso where its crouched hitbox is")
	_check(is_equal_approx(v.scale.y, 1.0), "...posed, not squashed (scale %.2f)" % v.scale.y)
	var wm := v.get_node(^"WorldModel") as Node3D
	_check(wm.position.is_equal_approx(PlayerHitboxes.ARMS_CROUCH_SHIFT), "...and the gun drops with the torso (%.2f)" % wm.position.y)
	var arms: MeshInstance3D = v.part_mesh("arms")
	var key: int = arms.find_blend_shape_by_name(&"crouch") if arms != null else -1
	_check(key >= 0 and is_equal_approx(arms.get_blend_shape_value(key), 1.0), "...and the arms take their crouch shape (key %d)" % key)
	v.set_crouched(false)
	for i: int in 30:
		await get_tree().process_frame
	_check(mi.transform.is_equal_approx(Transform3D.IDENTITY) and wm.position.is_zero_approx(), "standing again puts it back")
	# colors: the whole body (no clothes yet), arms included, in the player's color
	var c := Color(0.2, 0.5, 0.9)
	v.set_color(c)
	var painted: int = 0
	for part: MeshInstance3D in v.body_meshes():
		for s: int in part.mesh.get_surface_count():
			var m := part.get_surface_override_material(s) as StandardMaterial3D
			if m != null and m.albedo_color == c:
				painted += 1
	_check(painted >= v.body_meshes().size(), "every body part takes the player's color (%d surfaces)" % painted)
	_outline(v)


## Every body part has the outline behind its own material, so Hider's cloak (material_override)
## hides it with the body, and walls cover it (it is depth tested: no seeing players through walls).
func _outline(v: PlayerVisuals) -> void:
	for part: MeshInstance3D in v.body_meshes():
		var m: Material = part.get_surface_override_material(0)
		var line: ShaderMaterial = m.next_pass as ShaderMaterial if m != null else null
		_check(line != null and line.shader != null, "%s has an outline" % part.name)
		if line != null and line.shader != null:
			_check(not line.shader.code.contains("depth_test_disabled"), "...that walls hide")
		_check(part.material_overlay == null and part.material_override == null, "...not as an overlay or override, which the cloak and Phantom use")
