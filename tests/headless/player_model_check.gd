extends MoveTestBase
## The player model and its hitboxes (docs/decisions/2026-12-07-player-model-hitboxes.md): every model
## part sits inside its hitbox, the hitboxes stay within the movement capsule's radius and height,
## the crouch pose keeps the legs joined, and the body others see takes the crouch pose, the
## player's colors and the ball hands on the gun.
##   godot --headless --path . res://tests/headless/player_model_check.tscn

## How far a model vertex may stand outside its hitbox (m): the nose, goggles and boot toes.
const TOL: float = 0.045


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
		var worst: float = -1.0
		for part: Dictionary in PlayerHitboxes.PARTS:
			for p: Vector3 in PlayerHitboxes.segment(part, c):
				var out: float = Vector2(p.x, p.z).length() + float(part.r) - t.radius
				worst = maxf(worst, out)
				_check(p.y + float(part.r) <= h + 0.001 and p.y - float(part.r) >= -0.001,
						"%s %s: within the capsule's height" % [part.name, "crouched" if c > 0.5 else "standing"])
		_check(worst <= 0.001, "%s: every hitbox is within the movement capsule's radius (worst %.3f m)" % ["crouched" if c > 0.5 else "standing", worst])


func _crouch_keeps_joints() -> void:
	for side: String in ["r", "l"]:
		var th: Dictionary = PlayerHitboxes.part_named("thigh_" + side)
		var sh: Dictionary = PlayerHitboxes.part_named("shin_" + side)
		for c: float in [0.0, 0.5, 1.0]:
			var knee_a: Vector3 = PlayerHitboxes.segment(th, c)[1]
			var knee_b: Vector3 = PlayerHitboxes.segment(sh, c)[0]
			_check(knee_a.distance_to(knee_b) < 0.01, "%s knee stays joined at crouch %.1f (%.3f m apart)" % [side, c, knee_a.distance_to(knee_b)])
		var seg: Array[Vector3] = PlayerHitboxes.segment(sh, 1.0)
		var want: Vector3 = sh.cb
		_check(seg[1].distance_to(want) < 0.01, "%s shin reaches its crouched ankle (%.3f m off)" % [side, seg[1].distance_to(want)])


func _visuals() -> void:
	var v: PlayerVisuals = _p.visuals
	v.setup(false)  # drawn as someone else
	var torso: Dictionary = PlayerHitboxes.part_named("torso")
	var mi: MeshInstance3D = v.part_mesh("torso")
	v.set_crouched(true)
	for i: int in 30:
		await get_tree().process_frame
	_check(is_equal_approx(v.crouch_blend(), 1.0), "crouching eases the body into the crouch pose (%.2f)" % v.crouch_blend())
	_check(mi.transform.is_equal_approx(PlayerHitboxes.part_transform(torso, 1.0)), "...the torso where its crouched hitbox is")
	_check(is_equal_approx(v.scale.y, 1.0), "...posed, not squashed (scale %.2f)" % v.scale.y)
	var wm := v.get_node(^"WorldModel") as Node3D
	_check(wm.position.y < -0.4, "...and the gun drops with the torso (%.2f)" % wm.position.y)
	v.set_crouched(false)
	for i: int in 30:
		await get_tree().process_frame
	_check(mi.transform.is_equal_approx(Transform3D.IDENTITY) and wm.position.is_zero_approx(), "standing again puts it back")
	# colors: shirt and pants in the player's color (pants darker); skin keeps its paint
	var c := Color(0.2, 0.5, 0.9)
	v.set_color(c)
	var shirt: Color = Color.BLACK
	var pants: Color = Color.BLACK
	for part: MeshInstance3D in v.body_meshes():
		for s: int in part.mesh.get_surface_count():
			var m := part.get_surface_override_material(s) as StandardMaterial3D
			var nm: String = part.mesh.surface_get_material(s).resource_name
			if nm.ends_with("shirt") and m != null:
				shirt = m.albedo_color
			elif nm.ends_with("pants") and m != null:
				pants = m.albedo_color
			elif m != null:
				_check(false, "%s keeps its own paint (%s)" % [nm, part.name])
	_check(shirt == c, "the shirt takes the player's color (%s)" % shirt)
	_check(pants == c.darkened(PlayerVisuals.PANTS_SHADE), "the pants a darker shade (%s)" % pants)
	# ball hands on the gun others see
	var hands: ViewHands = (wm as WorldModel).hands()
	_check(hands != null, "the gun others see has hands")
	if hands != null:
		for h: StringName in ViewHands.HANDS:
			var ball := hands.node(h) as MeshInstance3D
			_check(ball != null and ball.layers == 1 and ball.is_visible_in_tree(), "hand %s shows to others" % h)
