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
	_check(v.part_mesh("arms").position.is_equal_approx(PlayerHitboxes.ARMS_CROUCH_SHIFT), "...and the arms with it")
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
