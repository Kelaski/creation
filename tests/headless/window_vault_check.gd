extends MoveTestBase
## Window vault (docs/decisions/2026-12-08-window-vault.md): moving into an open window with jump
## held, or sliding into it while airborne, carries you through it crouched. Forward alone never
## does (keter, 2026-12-08). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/window_vault_check.tscn
## The windows are built here, far from the test arena's own geometry.

const ORIGIN: Vector3 = Vector3(300, 30, 0)  ## street-level window: wall plane at ORIGIN.z
const UPPER: Vector3 = Vector3(300, 30, 60)  ## upper-floor window: 4 m drop on the far side
const LOW_WALL: Vector3 = Vector3(300, 30, 120)  ## a 1 m wall with open sky over it
const BED: Vector3 = Vector3(300, 30, 240)  ## a window with a bed under it inside (0.55 m tall, 1.6 m deep)
const SHOP: Vector3 = Vector3(300, 30, 180)  ## a tall shop window: sill 0.7 m, 1.9 m gap (room to stand)
const SILL: float = 1.0
const TOP: float = 2.4
const HALF_W: float = 0.8
const THICK: float = 0.3


func _ready() -> void:
	await _setup(400.0)
	_p.visuals.setup(false)  # drawn as someone else sees you, so the animator runs
	_build()
	await get_tree().physics_frame
	await _forward_alone_does_not_vault()
	await _ground_slide_does_not_vault()
	await _straight_on_jump_held()
	await _airborne_slide()
	await _short_run_up_keeps_run_speed()
	await _off_center_at_20_degrees()
	await _angled_approaches_looking_at_it()
	await _not_when_looking_away()
	await _not_at_80_degrees()
	await _not_walking_along_the_wall()
	await _drop_needs_jump_held()
	await _low_open_wall_is_left_to_the_mantle()
	await _tall_shop_window()
	await _fast_run_ins()
	await _over_a_bed_in_a_jump()
	await _replay_matches_through_a_vault()
	_finish()


# ------------------------------------------------------------------ fixture

func _box(layer: int, center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	cs.shape = shape
	body.add_child(cs)
	add_child(body)
	body.global_position = center


## A wall along x at z = o.z (thickness toward -z), from floor_y up 4 m, with a window
## |x| < HALF_W, sill_y..top_y (absolute heights). top_y <= sill_y: no lintel (open above).
func _wall_with_window(o: Vector3, floor_y: float, sill_y: float, top_y: float) -> void:
	var zc: float = o.z - THICK * 0.5
	var h: float = 4.0
	var side_w: float = 9.0 - HALF_W
	_box(Motor.L_WALL, Vector3(o.x - HALF_W - side_w * 0.5, floor_y + h * 0.5, zc), Vector3(side_w, h, THICK))
	_box(Motor.L_WALL, Vector3(o.x + HALF_W + side_w * 0.5, floor_y + h * 0.5, zc), Vector3(side_w, h, THICK))
	_box(Motor.L_WALL, Vector3(o.x, (floor_y + sill_y) * 0.5, zc), Vector3(HALF_W * 2.0, sill_y - floor_y, THICK))
	if top_y > sill_y:
		_box(Motor.L_WALL, Vector3(o.x, (top_y + floor_y + h) * 0.5, zc), Vector3(HALF_W * 2.0, floor_y + h - top_y, THICK))


func _build() -> void:
	# Street-level: one ground slab both sides.
	_box(Motor.L_SOLID, ORIGIN + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	_wall_with_window(ORIGIN, ORIGIN.y, ORIGIN.y + SILL, ORIGIN.y + TOP)
	# Upper floor: a 4 m high floor on the near (+z) side, the street 4 m below on the far side.
	_box(Motor.L_SOLID, UPPER + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	_box(Motor.L_FLOOR, UPPER + Vector3(0, 4.0 - 0.15, 5.0), Vector3(20, 0.3, 10))
	_wall_with_window(UPPER, UPPER.y + 4.0, UPPER.y + 4.0 + SILL, UPPER.y + 4.0 + TOP)
	# Low wall, open above.
	_box(Motor.L_SOLID, LOW_WALL + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	_wall_with_window(LOW_WALL, LOW_WALL.y, LOW_WALL.y + SILL, 0.0)
	_box(Motor.L_WALL, LOW_WALL + Vector3(0, SILL * 0.5, -THICK * 0.5), Vector3(8, SILL, THICK))
	# A window with a bed under it, on the far (-z) side.
	_box(Motor.L_SOLID, BED + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	_wall_with_window(BED, BED.y, BED.y + SILL, BED.y + TOP)
	_box(Motor.L_WALL, BED + Vector3(0, 0.275, -THICK - 0.8), Vector3(2.0, 0.55, 1.6))
	# Tall shop window.
	_box(Motor.L_SOLID, SHOP + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	_wall_with_window(SHOP, SHOP.y, SHOP.y + 0.7, SHOP.y + 2.6)


# ------------------------------------------------------------------ helpers

## Runs `ticks` ticks holding forward at `yaw`. Returns whether a vault started.
func _run(ticks: int, yaw: float, jump_held: bool = true) -> bool:
	var vaulted: bool = false
	for i: int in ticks:
		_set_input(Vector2(0, -1), yaw, false, jump_held)
		await _step()
		vaulted = vaulted or _p.motor.vault_t > 0.0
	return vaulted


## Start spot `back` meters out from the wall at `o`, aimed at x offset `hit_x` along it at `deg`.
func _aimed(o: Vector3, floor_y: float, back: float, deg: float, hit_x: float) -> Vector3:
	return Vector3(o.x + hit_x + back * tan(deg_to_rad(deg)), floor_y + 0.05, o.z + back)


# ------------------------------------------------------------------ cases

func _forward_alone_does_not_vault() -> void:
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 6.0))
	var vaulted: bool = await _run(120, 0.0, false)
	_check(not vaulted, "forward alone: no vault")
	_check(_p.global_position.z > ORIGIN.z, "forward alone: still outside")


func _ground_slide_does_not_vault() -> void:
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 8.0))
	var vaulted: bool = false
	for i: int in 120:
		var crouch: bool = i >= 40
		_set_input(Vector2(0, -1), 0.0, false, false, crouch, i == 40)
		await _step()
		vaulted = vaulted or _p.motor.vault_t > 0.0
	_check(not vaulted, "slide on the ground: no vault")
	_check(_p.global_position.z > ORIGIN.z, "slide on the ground: still outside")


## A slide started in the air (jump, then Crouch / Slide) carries through the window.
func _airborne_slide() -> void:
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 8.0))
	var vaulted: bool = false
	var slid_in_air: bool = false
	for i: int in 150:
		var jump: bool = i == 50
		var crouch: bool = i >= 56
		_set_input(Vector2(0, -1), 0.0, jump, false, crouch, i == 56)
		await _step()
		slid_in_air = slid_in_air or (_p.motor.sliding and not _p.is_on_floor())
		vaulted = vaulted or _p.motor.vault_t > 0.0
	_check(slid_in_air, "airborne slide: the slide started in the air")
	_check(vaulted, "airborne slide: vault starts")
	_check(_p.global_position.z < ORIGIN.z - THICK - 0.3, "airborne slide: through (z %.2f)" % (_p.global_position.z - ORIGIN.z))


func _straight_on_jump_held() -> void:
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 6.0))
	var jumps: int = _p.motor.jump_count
	var mantles: int = _p.motor.mantle_count
	var through_at: int = -1
	var exit_speed: float = 0.0
	var shown: Dictionary[StringName, int] = {}
	var slowest: float = INF
	for i: int in 150:
		_set_input(Vector2(0, -1) if through_at < 0 else Vector2.ZERO, 0.0, false, through_at < 0)
		await _step()
		if _p.motor.vault_t > 0.0:
			await get_tree().process_frame  # the animator steers in _process
			var st: StringName = _p.visuals.animator().state()
			shown[st] = shown.get(st, 0) + 1
			slowest = minf(slowest, _hspeed())
		if through_at < 0 and _p.global_position.z < ORIGIN.z - THICK - 0.6:
			through_at = i
			exit_speed = _hspeed()
	_check(through_at >= 0, "straight on: through the window with jump held (z %.2f)" % (_p.global_position.z - ORIGIN.z))
	_check(_p.motor.jump_count == jumps, "straight on: no jump used (held, never pressed)")
	_check(_p.motor.mantle_count == mantles + 1, "straight on: one vault event (mantle_count)")
	# The mantle clip keeps the torso high and the head went through the top of the window.
	var total: int = 0
	for k: StringName in shown:
		total += shown[k]
	_check(shown.get(&"crouch", 0) >= total - 1 and not shown.has(&"mantle"), "straight on: the body is shown crouched while vaulting (%s)" % str(shown))
	_check(slowest >= 4.0, "straight on: no stop at the wall while rising to the sill (slowest %.2f m/s)" % slowest)
	_check(exit_speed >= 6.0, "straight on: momentum carried through (%.2f m/s)" % exit_speed)
	_check(absf(_p.global_position.y - ORIGIN.y) < 0.1, "straight on: back on the floor inside (y %.2f)" % (_p.global_position.y - ORIGIN.y))
	for i: int in 30:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(not _p.motor.crouching, "straight on: standing again once clear of the window")


## From a standing start 1.6 m out you're still speeding up when the vault starts: it still goes
## through at run pace (keter's PC, 2026-12-08: 4.6-5.2 m/s).
func _short_run_up_keeps_run_speed() -> void:
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 1.6 + 0.334))
	var fastest_in: float = 0.0
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0, false, true)
		await _step()
		if _p.motor.vault_t > 0.0 and _p.global_position.y > ORIGIN.y + SILL:
			fastest_in = maxf(fastest_in, _hspeed())
	_check(fastest_in >= 6.5, "short run-up: across the sill at run pace (%.2f m/s)" % fastest_in)


func _off_center_at_20_degrees() -> void:
	var yaw: float = deg_to_rad(20.0)
	await _place(_aimed(ORIGIN, ORIGIN.y, 3.0, 20.0, 0.5), Vector3.ZERO, yaw)
	var vaulted: bool = await _run(120, yaw)
	_check(vaulted, "20 degrees, 0.5 m off center: vault starts")
	_check(_p.global_position.z < ORIGIN.z - THICK - 0.3, "20 degrees, 0.5 m off center: through (z %.2f)" % (_p.global_position.z - ORIGIN.z))


## Windows can be come at from wide angles, as long as you look at them (keter, 2026-12-08: up to
## 70 degrees off straight on, the opening within 15 degrees of your view). You come out still
## heading the way you went in.
func _angled_approaches_looking_at_it() -> void:
	for deg: float in [35.0, 50.0, 65.0]:
		var yaw: float = deg_to_rad(deg)
		await _place(_aimed(ORIGIN, ORIGIN.y, 2.5, deg, 0.0), Vector3.ZERO, yaw)
		var heading: Vector3 = Vector3(-sin(yaw), 0.0, -cos(yaw))
		var through: bool = false
		var out_dot: float = -2.0
		var was_vaulting: bool = false
		for i: int in 120:
			_set_input(Vector2(0, -1), yaw, false, true)
			await _step()
			if was_vaulting and _p.motor.vault_t <= 0.0 and out_dot < -1.0:
				out_dot = Vector3(_p.velocity.x, 0.0, _p.velocity.z).normalized().dot(heading)  # just out
			was_vaulting = _p.motor.vault_t > 0.0
			if _p.global_position.z < ORIGIN.z - THICK - 0.6 and out_dot > -1.0:
				through = true
				break
		_check(through, "%.0f degrees, looking at it: through" % deg)
		_check(out_dot > cos(deg_to_rad(12.0)), "%.0f degrees: comes out on the same heading (%.1f deg off)" % [deg, rad_to_deg(acos(clampf(out_dot, -1.0, 1.0)))])


## Moving straight at the window but looking 25 degrees to the side of it: no vault.
func _not_when_looking_away() -> void:
	var yaw: float = deg_to_rad(25.0)
	await _place(Vector3(ORIGIN.x, ORIGIN.y + 0.05, ORIGIN.z + 4.0), Vector3.ZERO, yaw)
	var local: Vector3 = Basis(Vector3.UP, -yaw) * Vector3(0, 0, -1)  # straight at the window, in view space
	var vaulted: bool = false
	for i: int in 120:
		_set_input(Vector2(local.x, local.z), yaw, false, true)
		await _step()
		vaulted = vaulted or _p.motor.vault_t > 0.0
	_check(not vaulted, "looking 25 degrees off the window: no vault")
	_check(_p.global_position.z > ORIGIN.z, "looking 25 degrees off the window: still outside")


func _not_at_80_degrees() -> void:
	var yaw: float = deg_to_rad(80.0)
	await _place(_aimed(ORIGIN, ORIGIN.y, 1.0, 80.0, 0.0), Vector3.ZERO, yaw)
	var vaulted: bool = await _run(90, yaw)
	_check(not vaulted, "80 degrees: no vault")
	_check(_p.global_position.z > ORIGIN.z, "80 degrees: still outside")


func _not_walking_along_the_wall() -> void:
	var yaw: float = deg_to_rad(90.0)
	await _place(Vector3(ORIGIN.x + 3.5, ORIGIN.y + 0.05, ORIGIN.z + 0.45), Vector3.ZERO, yaw)
	var vaulted: bool = await _run(90, yaw)
	_check(not vaulted, "along the wall: no vault")
	_check(_p.global_position.z > ORIGIN.z, "along the wall: still outside")


func _drop_needs_jump_held() -> void:  # forward alone never vaults anywhere now; still checked here
	var start: Vector3 = Vector3(UPPER.x, UPPER.y + 4.05, UPPER.z + 5.0)
	await _place(start)
	var vaulted: bool = await _run(120, 0.0, false)
	_check(not vaulted, "over a drop, forward alone: no vault")
	_check(_p.global_position.y > UPPER.y + 3.5, "over a drop, forward alone: still upstairs")
	await _place(start)
	vaulted = await _run(150, 0.0)
	_check(vaulted, "over a drop, jump held: vault starts")
	_check(_p.global_position.z < UPPER.z - THICK - 0.3, "over a drop, jump held: out the window (z %.2f)" % (_p.global_position.z - UPPER.z))


func _low_open_wall_is_left_to_the_mantle() -> void:
	await _place(Vector3(LOW_WALL.x, LOW_WALL.y + 0.05, LOW_WALL.z + 4.0))
	var vaulted: bool = await _run(90, 0.0)
	_check(not vaulted, "low wall with open sky, jump held: no window vault (no lintel)")


func _tall_shop_window() -> void:
	await _place(Vector3(SHOP.x, SHOP.y + 0.05, SHOP.z + 4.0))
	var vaulted: bool = await _run(90, 0.0)
	_check(vaulted, "tall shop window (room to stand): vault starts")
	_check(_p.global_position.z < SHOP.z - THICK - 0.3, "tall shop window: through (z %.2f)" % (_p.global_position.z - SHOP.z))


## High speed (keter, 2026-12-08: "at high speeds it feels like im hitting the window more often
## than going through it"): ground and airborne run-ins at bhop / slide / grapple speeds, straight
## and off center, low and high in the air, all with jump held.
func _fast_run_ins() -> void:
	var fails: PackedStringArray = []
	var tries: int = 0
	for speed: float in [10.0, 14.0, 18.0]:
		for height: float in [0.0, 0.5, 0.9, 1.2, 1.35]:  # feet above the floor at the start
			for lateral: float in [0.0, 0.45]:  # m off the opening's middle
				for deg: float in [0.0, 15.0, 40.0]:
					tries += 1
					var yaw: float = deg_to_rad(deg)
					var back: float = 6.0
					var start: Vector3 = _aimed(ORIGIN, ORIGIN.y, back, deg, lateral)
					start.y = ORIGIN.y + 0.05 + height
					var dir: Vector3 = Vector3(-sin(yaw), 0.0, -cos(yaw))
					# Start low ones on a rising arc that peaks near `height` at the wall.
					var vy: float = 0.0 if height == 0.0 else 2.0
					await _place(start, dir * speed + Vector3(0, vy, 0), yaw)
					var through: bool = false
					for i: int in 90:
						_set_input(Vector2(0, -1), yaw, false, true)
						await _step()
						if _p.global_position.z < ORIGIN.z - THICK - 0.4:
							through = true
							break
					if not through:
						fails.append("%.0f m/s h%.2f off%.2f %.0f deg" % [speed, height, lateral, deg])
	_check(fails.is_empty(), "fast run-ins: %d of %d through (stuck: %s)" % [tries - fails.size(), tries, ", ".join(fails)])


## From inside, jumping over a bed at the window: the bed's front must not stop the search for
## the window's own wall.
func _over_a_bed_in_a_jump() -> void:
	var fails: PackedStringArray = []
	for speed: float in [8.0, 12.0, 16.0]:
		for h: float in [1.05, 1.15, 1.3]:  # feet at or over the sill, near the top of a jump
			await _place(Vector3(BED.x, BED.y + h, BED.z - THICK - 5.0), Vector3(0, 1.2, speed), PI)
			var through: bool = await _through_bed()
			if not through:
				fails.append("%.0f m/s h%.2f" % [speed, h])
	_check(fails.is_empty(), "over a bed in a jump: out the window (stuck: %s)" % ", ".join(fails))


func _through_bed() -> bool:
	for i: int in 90:
		_set_input(Vector2(0, -1), PI, false, true)
		await _step()
		if _p.global_position.z > BED.z + 0.4:
			return true
	return false


## netfox replays: from a state saved mid-vault, the same inputs end in the same place.
func _replay_matches_through_a_vault() -> void:
	await _place(Vector3(ORIGIN.x + 0.3, ORIGIN.y + 0.05, ORIGIN.z + 4.0))
	var saved: Dictionary = {}
	var first: Array[Vector3] = []
	for i: int in 100:
		if saved.is_empty() and _p.motor.vault_t > 0.0:
			saved = _snapshot()
			first.clear()
		_set_input(Vector2(0, -1), 0.0, false, true)
		await _step()
		if not saved.is_empty():
			first.append(_p.global_position)
	_check(not saved.is_empty(), "replay: a vault started to save from")
	if saved.is_empty():
		return
	_restore(saved)
	var worst: float = 0.0
	for i: int in first.size():
		_set_input(Vector2(0, -1), 0.0, false, true)
		await _step()
		worst = maxf(worst, _p.global_position.distance_to(first[i]))
	_check(worst < 0.0001, "replay: a replayed vault ends where it did (%.5f m)" % worst)
