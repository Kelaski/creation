extends MoveTestBase
## The player model and its hitboxes (docs/decisions/2026-12-07-player-model-hitboxes.md): the model
## (one skinned mesh) stands inside the hitboxes, arms aside (drawn only, not hittable), the hitboxes
## stay within the movement capsule's height, the crouch pose keeps the legs joined, and the body
## others see crouches by its animation and takes the player's color.
##   godot --headless --path . res://tests/headless/player_model_check.tscn

## How far a model vertex may stand outside the hitboxes (m): the nose, ears and toes.
const TOL: float = 0.045
## How far a hitbox may poke past the capsule's top or below the floor (m): the hair and the soles.
const CAP_TOL: float = 0.03
const ARM_BONES: Array[String] = ["upperarm_r", "forearm_r", "hand_r", "upperarm_l", "forearm_l", "hand_l"]


func _ready() -> void:
	await _setup()
	_model_inside_hitboxes()
	_hitboxes_inside_capsule()
	_crouch_keeps_joints()
	await _visuals()
	_finish()


## Standing (the rest pose), every vertex that is not mostly an arm's is inside some hitbox.
func _model_inside_hitboxes() -> void:
	var mi: MeshInstance3D = _p.visuals.body_mesh()
	_check(mi != null and mi.skin != null, "the model is one skinned mesh")
	if mi == null or mi.skin == null:
		return
	var sk := mi.get_node_or_null(mi.skeleton) as Skeleton3D
	_check(sk != null and sk.get_bone_count() == 17, "...on the 17-bone skeleton")
	var arm: Dictionary[int, bool] = {}
	for i: int in mi.skin.get_bind_count():
		var bone: String = String(mi.skin.get_bind_name(i))
		if bone == "" and sk != null:
			bone = sk.get_bone_name(mi.skin.get_bind_bone(i))
		arm[i] = bone in ARM_BONES
	var worst: float = 0.0
	var body: int = 0
	for s: int in mi.mesh.get_surface_count():
		var arrays: Array = mi.mesh.surface_get_arrays(s)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		var per: int = bones.size() / maxi(verts.size(), 1)
		for i: int in verts.size():
			var arm_w: float = 0.0
			for k: int in per:
				if arm.get(bones[i * per + k], false):
					arm_w += weights[i * per + k]
			if arm_w > 0.2:
				continue
			body += 1
			var out: float = INF
			for part: Dictionary in PlayerHitboxes.PARTS:
				var a: Vector3 = part.a
				var b: Vector3 = part.b
				out = minf(out, Geometry3D.get_closest_point_to_segment(verts[i], a, b).distance_to(verts[i]) - float(part.r))
			worst = maxf(worst, out)
	_check(body > 1000, "the body has vertices to check (%d)" % body)
	_check(worst <= TOL, "the model stays inside the hitboxes (worst %.3f m out, allowed %.3f)" % [worst, TOL])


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
	var an: PlayerAnimator = v.animator()
	_check(an != null and an.pose() != null, "the body has its animator")
	if an == null or an.pose() == null:
		return
	var head: int = (an.pose().get_skeleton()).find_bone("head")
	for i: int in 30:
		await get_tree().process_frame
	var stand_y: float = an.pose().final[head].origin.y
	_p.motor.crouching = true
	for i: int in 40:
		await get_tree().process_frame
	var crouch_y: float = an.pose().final[head].origin.y
	var t: MoveTuning = _p.motor.tuning
	_check(an.state() == &"crouch", "crouching: the body plays its crouch (%s)" % an.state())
	_check(crouch_y < t.crouch_h and crouch_y < stand_y - 0.3, "...the head down inside the crouched capsule (%.2f from %.2f, capsule %.2f)" % [crouch_y, stand_y, t.crouch_h])
	_check(is_equal_approx(v.scale.y, 1.0), "...posed, not squashed (scale %.2f)" % v.scale.y)
	var wm := v.get_node(^"WorldModel") as WorldModel
	var hand: int = an.pose().get_skeleton().find_bone("hand_r")
	_check(wm.position.y < -0.2, "...and the gun comes down with the torso (%.2f)" % wm.position.y)
	_check(an.pose().final[hand].origin.distance_to(wm.gun_transform().origin) < 0.45, "...still in the hands")
	_p.motor.crouching = false
	for i: int in 40:
		await get_tree().process_frame
	_check(an.state() == &"stand" and absf(an.pose().final[head].origin.y - stand_y) < 0.03, "standing again puts it back")
	# colors: the whole body (no clothes yet), arms included, in the player's color
	var c := Color(0.2, 0.5, 0.9)
	v.set_color(c)
	var painted: int = 0
	for part: MeshInstance3D in v.body_meshes():
		for s: int in part.mesh.get_surface_count():
			var m := part.get_surface_override_material(s) as ShaderMaterial
			if m != null and m.get_shader_parameter(&"body_color") == c:
				painted += 1
	_check(painted >= v.body_meshes().size(), "every body part takes the player's color (%d surfaces)" % painted)
	_outline(v)
	_stands_out(v, c)


## A living body is brighter than its own dead one and has a pale edge in its color
## (docs/decisions/2026-12-19-player-visibility.md); a corpse keeps the plain skin, so it never reads
## as someone alive. Tag's wall highlight still gets its stencil from both of the body's passes.
func _stands_out(v: PlayerVisuals, c: Color) -> void:
	var live := v.body_mesh().get_surface_override_material(0) as ShaderMaterial
	var dead := v.skin() as StandardMaterial3D
	_check(live != null and dead != null and dead.albedo_color == c, "a living skin, and a plain one in the same color for the dead")
	if live == null or dead == null:
		return
	_check(float(live.get_shader_parameter(&"self_light")) > dead.emission_energy_multiplier, "the living body is the brighter one")
	_check(float(live.get_shader_parameter(&"rim")) > 0.0, "...with a rim light")
	var edge: Color = live.get_shader_parameter(&"rim_color")
	_check(edge.get_luminance() > c.get_luminance() + 0.1 and absf(edge.h - c.h) < 0.02, "...paler than the body, in the same hue (%s)" % edge)
	v.set_highlight(Color.RED, 1.0)
	_check(v.body_marks_stencil() and live.shader.code.contains("stencil_mode write"), "highlighted: the body writes the stencil")
	v.set_highlight(Color.RED, 0.0)
	_check(not v.body_marks_stencil() and not live.shader.code.contains("stencil_mode write"), "...and stops after")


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
