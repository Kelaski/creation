extends MoveTestBase
## ScopeGlint: the flash at the front of a scoped gun that other players see while it aims in.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/glint_check.tscn


func _ready() -> void:
	await _setup()
	var w: PlayerWeapon = _p.weapon
	w.weapon_id = "ar"
	await get_tree().process_frame
	_check(_p.world_model.glint() == null, "the AR (no scope) has no glint")
	w.weapon_id = "sniper"
	w.reloading = 0.0
	w.ads_t = 0.0
	await get_tree().process_frame
	var g: ScopeGlint = _p.world_model.glint()
	_check(g != null, "the sniper has a glint")
	if g == null:
		_finish()
		return
	_check(not g.visible, "hip fire: no glint")
	w.ads_t = 1.0
	await get_tree().process_frame
	_check(g.visible, "scoped in: the glint shows")
	var fwd: Vector3 = -g.global_basis.z
	_check(fwd.dot(_p.motor.aim_dir()) > 0.99, "it faces where the player aims (%.3f)" % fwd.dot(_p.motor.aim_dir()))
	_check(ScopeGlint.facing_strength(fwd, fwd) > 0.99 and ScopeGlint.facing_strength(fwd, -fwd) == 0.0 			and ScopeGlint.facing_strength(fwd, fwd.rotated(Vector3.UP, deg_to_rad(60.0))) < 0.05,
			"brightest looking down the scope, none from the side or behind")
	# A player this game only draws (someone else's): its motor never runs here, so the glint must
	# follow the body's turn (view_place) and the sent pitch, not the motor's own yaw.
	_p.view_place = Vector4(_p.position.x, _p.position.y, _p.position.z, 2.0)
	_p.motor.pitch = 0.3
	await get_tree().process_frame
	var seen: Vector3 = -(Basis(Vector3.UP, 2.0) * Basis(Vector3.RIGHT, 0.3)).z
	fwd = -g.global_basis.z
	_check(fwd.dot(seen) > 0.99, "a player only drawn here: it faces where their body turns and looks (%.3f)" % fwd.dot(seen))
	_p.life.alive = false
	await get_tree().process_frame
	_check(not g.visible, "dead: no glint")
	_p.life.alive = true
	w.ads_t = 0.3
	await get_tree().process_frame
	_check(not g.visible, "scoping out (ads below the scope share): no glint")
	_finish()
