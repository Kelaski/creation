extends MoveTestBase
## Your shotgun in first person: each shell is carried to the loading port by the hand, goes in
## through the port (not through the receiver's skin), slides forward along the gun toward the tube
## under the barrel as the ammo counter ticks, and can be seen on the way; the stroke is smooth and
## unhurried, the gun stays by you and kicks as each shell seats, and the pump racks hard; carried at
## a run the gun takes little of the screen at every Weapon FOV.

## The loading port on the gun's underside (weapons.py shotgun()), gun frame, m.
const PORT_Y: float = -0.0505
const PORT_X: float = 0.015
const PORT_Z: Vector2 = Vector2(-0.08, 0.02)  ## the receiver itself: |x| < 0.03, |z| < 0.13
## The shell's outline in its own frame (weapons.py): from nose to brass, this radius.
const SHELL_Z: Array[float] = [-0.029, -0.008, 0.014, 0.037]
const SHELL_R: float = 0.011
## How far the shell keeps clear of the skin round the port, so no sliver shows through (m).
const SKIN_MARGIN: float = 0.003
## The receiver's length either side of its center (its box), m.
const RECEIVER_Z: float = 0.13
## The shell slides this far forward along the gun on its way in, at least, and this long of it
## with the shell still half out where you can see it.
const SLIDE: float = 0.07
const SLIDE_TIME: float = 0.075
## The loading hand strokes this far forward along the gun with each shell (m, and as a share of
## the half-screen's width), and stays this many of its own radii clear of the grip hand, so that
## you can tell the two apart.
const STROKE: float = 0.045
const STROKE_SEEN: float = 0.11
const APART: float = 1.0
## The full reload's six shells: when the first starts its slide, how long one slides, and from one to the next.
const FULL_FIRST: float = 0.0932
const FULL_SLIDE: float = 0.048
const FULL_SPAN: float = 0.12
## Smoothness at 60 frames a second, in pixels of a 1080p screen at the default Weapon FOV: the most the
## loading hand moves in a frame and changes its speed by, and the most the grip hand and the gun move between kicks.
const HAND_SPEED: float = 48.0  ## while it slides a shell in
const HAND_FETCH: float = 90.0  ## coming and going for the next one
const HAND_JERK: float = 16.0
const REST_SPEED: float = 12.0
## The reload brings the gun no more than this much farther from you than the hip hold (m): far enough to
## leave the screen free, short of the 34 cm keter found too far (2026-12-07).
const PUSH: float = 0.195
## Reloading, the gun and hands cover at most this much of the screen at the narrowest Weapon FOV
## and at the default one (held up in front of you since the animation redo).
const RELOAD_COVER_NARROW: float = 0.15
const RELOAD_COVER: float = 0.115
const GRID: Vector2i = Vector2i(192, 108)
const STEP: float = 1.0 / 60.0
## The screen share the gun and hands may cover carried at a run: little, but some still shows.
const RUN_COVER: Vector2 = Vector2(0.05, 0.135)

var _vm: ViewModel
var _w: PlayerWeapon


func _ready() -> void:
	await _prepare()
	_play(false)
	_play(true)
	_seen()
	_sliding()
	_stroke()
	_smooth()
	_close()
	_punch()
	_narrow()
	for fov: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT, GameSettings.WEAPON_FOV_MAX]:
		GameSettings.weapon_fov = fov
		_vm._process(0.0)
		var cover: float = _run_cover()
		_check(cover >= RUN_COVER.x and cover <= RUN_COVER.y, "carried at a run at Weapon FOV %d it covers %.1f%% of the screen (%.1f%% to %.1f%%)" % [fov, cover * 100.0, RUN_COVER.x * 100.0, RUN_COVER.y * 100.0])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_finish()


func _prepare() -> void:
	await _setup(60.0)
	await _place(Vector3(0.0, 1.0, 0.0))
	get_tree().root.size = Vector2i(1920, 1080)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_vm.set_process(false)  # stepped by hand
	_w = _p.weapon
	_w.weapon_id = "shotgun"
	_vm._process(0.0)


func _shell() -> Node3D:
	return _vm._model.get_node(^"Shell") as Node3D


## A point of the shell in the gun's frame.
func _on_shell(local: Vector3) -> Vector3:
	return _shell().transform * local


## Runs a reload as it plays, a frame at a time: two shells one after the other, or the full one.
func _play(full: bool) -> void:
	var what: String = "full reload" if full else "shell reload"
	_w.ammo = 0 if full else 1
	_w.reload_full = full
	var duration: float = _w.reload_duration()
	var rounds: int = 1 if full else 3
	var lag: float = 0.0
	var jump: float = 0.0
	var outside: Array[String] = []
	var poking: Array[String] = []
	var shells: int = 0
	var seated: int = 0
	var last_in: float = 0.0
	var was_visible: bool = false
	var deepest: float = -INF
	var last_t: float = 0.0
	var before: Vector3 = Vector3.INF
	var were_in: Array[bool] = []
	were_in.resize(SHELL_Z.size())
	var from_z: float = INF  # where the shell first met the gun
	var end_z: float = INF
	var half_out: int = 0
	var slides: Array[float] = []
	var shown: Array[float] = []
	for r: int in rounds:
		var frames: int = int(duration / STEP)
		for f: int in frames:
			var t: float = f * STEP / duration
			_w.reloading = duration * (1.0 - t)
			_vm._process(STEP)
			var hand: Vector3 = _vm._hands.position_of(&"L")
			# Out of sight, fetching the next shell, it may hurry.
			if before != Vector3.INF and (r > 0 or full and t > 0.1 and t < 0.77) and _hand_in_view():
				jump = maxf(jump, hand.distance_to(before))
			before = hand
			var shell: Node3D = _shell()
			if shell.visible:
				if not was_visible:
					shells += 1
					deepest = -INF
					were_in.fill(false)
					from_z = INF
					half_out = 0
				var settled: bool = r > 0 or t > (0.06 if full else 0.2)  # the hand reaches over first
				if settled:
					lag = maxf(lag, hand.distance_to(Geometry3D.get_closest_point_to_segment(hand, _on_shell(WeaponModel._SHELL_HOLD), _on_shell(WeaponModel._SHELL_PUSH))))
				var axis: Vector3 = _on_shell(Vector3.ZERO)
				if axis.y >= PORT_Y - SHELL_R - 0.002:  # against the gun's underside, or inside
					if from_z == INF:
						from_z = axis.z
					elif axis.y <= PORT_Y + 0.006 and axis.z < end_z - 0.0003:
						half_out += 1
					end_z = axis.z
				for i: int in SHELL_Z.size():
					var p: Vector3 = _on_shell(Vector3(0.0, 0.0, SHELL_Z[i]))
					var in_receiver: bool = p.y > PORT_Y + 0.002 and p.y < 0.05 and absf(p.x) < 0.03 and absf(p.z) < 0.13
					# Only where it crosses in: once inside it slides on, out of sight.
					if in_receiver and not were_in[i] and (absf(p.x) > PORT_X or p.z < PORT_Z.x or p.z > PORT_Z.y) and outside.size() < 1:
						outside.append("t %.2f: %s" % [t, p])
					were_in[i] = in_receiver
				var clip: String = _poke(t)
				if clip != "" and poking.size() < 1:
					poking.append(clip)
				deepest = minf(_on_shell(Vector3(0.0, 0.0, SHELL_Z[0])).y, _on_shell(Vector3(0.0, 0.0, SHELL_Z[-1])).y)
				last_t = t
			elif was_visible:
				if deepest >= PORT_Y - 0.003:
					seated += 1
				last_in = last_t
				slides.append(from_z - end_z if from_z != INF else 0.0)
				shown.append(half_out * STEP)
			was_visible = shell.visible
	_check(shells >= (5 if full else 3), "%s: shells are shown going in (%d)" % [what, shells])
	_check(lag < 0.012, "%s: the hand carries each shell all the way in (up to %.1f cm off it)" % [what, lag * 100.0])
	_check(jump < 0.045, "%s: the hand moves smoothly from shell to shell (jumps %.1f cm in a frame)" % [what, jump * 100.0])
	_check(outside.is_empty(), "%s: the shell goes in through the loading port, not the receiver's skin (%s)" % [what, outside])
	_check(poking.is_empty(), "%s: no part of the shell pokes through the gun's skin outside the port (%s)" % [what, poking])
	_check(seated >= shells - (0 if full else 1) and seated > 0, "%s: each shell ends up inside the port before it vanishes (%d of %d)" % [what, seated, shells])
	var short: float = INF
	var brief: float = INF
	for i: int in range(0 if full else 1, slides.size()):
		short = minf(short, slides[i])
		brief = minf(brief, shown[i])
	_check(short >= SLIDE and short < INF, "%s: each shell slides forward along the gun on its way in (%.1f cm, at least %.0f)" % [what, short * 100.0, SLIDE * 100.0])
	var long: float = SLIDE_TIME if full else SLIDE_TIME * 2.0  # a single shell has the time
	_check(brief >= long and brief < INF, "%s: you watch it slide, half in (%.2f s, at least %.2f)" % [what, brief, long])
	if not full:
		_check(last_in >= 0.75, "%s: the shell goes in as the counter ticks (gone at %.2f of the round)" % [what, last_in])
	_w.reloading = 0.0
	_w.reload_full = false
	for i: int in 30:
		_vm._process(STEP)


## Where the shell's skin crosses the gun's underside it must be in the port opening, and inside the
## gun it must stay in the receiver (ahead of it the tube is too narrow to hide it): "" when clean.
func _poke(t: float) -> String:
	for z: float in [SHELL_Z[0], -0.019, 0.0, 0.019, SHELL_Z[-1]]:
		var low: Vector3 = _on_shell(Vector3(0.0, -SHELL_R, z))
		var high: Vector3 = _on_shell(Vector3(0.0, SHELL_R, z))
		var bottom: float = minf(low.y, high.y)
		var top: float = maxf(low.y, high.y)
		var at: float = (low.z + high.z) * 0.5
		if absf(low.x) > 0.03 or top < PORT_Y:
			continue  # beside or below the gun
		if bottom < PORT_Y + SKIN_MARGIN and (at < PORT_Z.x + SKIN_MARGIN or at > PORT_Z.y - SKIN_MARGIN):
			return "t %.2f: straddles the skin at z %.3f" % [t, at]
		if bottom >= PORT_Y and absf(at) > RECEIVER_Z:
			return "t %.2f: inside the gun past the receiver at z %.3f" % [t, at]
	return ""


## While a shell is on its way to the port (not yet inside), you can see it, and the port too.
func _seen() -> void:
	_w.ammo = 1
	_w.reload_full = false
	var duration: float = _w.reload_duration()
	var shares: Array[float] = []
	var port: float = 1.0
	for t: float in [0.22, 0.25, 0.28, 0.32, 0.36]:
		_pose_round(t, duration)
		if _shell().visible and _on_shell(Vector3.ZERO).y < PORT_Y - SHELL_R:
			shares.append(_shell_seen())
		port = minf(port, _port_seen())
	var total: float = 0.0
	var least: float = 1.0
	for s: float in shares:
		total += s
		least = minf(least, s)
	_check(shares.size() >= 3, "shell reload: the shell is on its way for a good part of the round (%d moments)" % shares.size())
	_check(not shares.is_empty() and least >= 0.45 and total / shares.size() >= 0.55,
		"shell reload: the shell on its way in is in plain view (least %.0f%%, mean %.0f%%)" % [least * 100.0, total / maxf(shares.size(), 1.0) * 100.0])
	var cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	_pose_round(0.5, duration)
	var barrel: Vector3 = cam * _vm.muzzle().global_position - cam * _vm._model.global_position
	var pitch: float = rad_to_deg(atan2(barrel.y, Vector2(barrel.x, barrel.z).length()))
	_check(pitch > 8.0 and pitch < 25.0, "shell reload: the gun is held up across you, muzzle high (%.0f degrees)" % pitch)
	var cover: float = _cover()
	_check(cover <= RELOAD_COVER, "shell reload: the gun and hands cover %.1f%% of the screen (at most %.1f%%)" % [cover * 100.0, RELOAD_COVER * 100.0])
	_check(port >= 0.7, "shell reload: you can see the loading port (%.0f%% of it)" % (port * 100.0))
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## Half in and sliding forward (still poking out of the port), the shell is there to see, at the default
## Weapon FOV or the narrowest; once it is all the way in, the receiver hides it.
func _sliding() -> void:
	for fov: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT]:
		GameSettings.weapon_fov = fov
		_vm._process(0.0)
		_w.ammo = 1
		_w.reload_full = false
		var duration: float = _w.reload_duration()
		var least: float = 1.0
		var half_in: int = 0
		for t: float in [0.36, 0.4, 0.44, 0.48, 0.52, 0.56, 0.6, 0.64]:
			_pose_round(t, duration)
			if _shell().visible and _on_shell(Vector3.ZERO).y <= PORT_Y + 0.006 and _on_shell(Vector3.ZERO).y >= PORT_Y - SHELL_R - 0.002:
				half_in += 1
				least = minf(least, _shell_seen())
		_check(half_in >= 2 and least >= 0.25, "Weapon FOV %d: the sliding shell stays in sight while half in (%d moments, least %.0f%%)" % [fov, half_in, least * 100.0])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## You see the hand do it: it strokes forward along the gun, apart from the hand on the grip.
func _stroke() -> void:
	for fov: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT]:
		GameSettings.weapon_fov = fov
		_vm._process(0.0)
		_w.ammo = 1
		_w.reload_full = false
		var duration: float = _w.reload_duration()
		var nearest: float = INF
		var along: Array[float] = []
		var across: Array[Vector2] = []
		for t: float in [0.44, 0.5, 0.56, 0.62, 0.68, 0.74]:  # once the hand is behind the shell
			_pose_round(t, duration)
			var balls: Array = _balls()
			var half: Vector2 = Vector2(_p.head.camera.get_viewport().get_visible_rect().size) * 0.5
			var left: Vector3 = balls[0][0]
			var at: Vector2 = _screen(left) * half
			var radius: float = at.distance_to(_screen(left + Vector3(0.0, float(balls[0][1]), 0.0)) * half)
			nearest = minf(nearest, at.distance_to(_screen(balls[1][0]) * half) / radius)
			along.append(_vm._hands.position_of(&"L").z)
			across.append(_screen(left))
		var forward: bool = true
		for i: int in range(1, along.size()):
			forward = forward and along[i] < along[i - 1] + 0.002
		_check(forward and along[0] - along[-1] >= STROKE and across[0].distance_to(across[-1]) >= STROKE_SEEN,
			"Weapon FOV %d: the hand strokes forward along the gun (%.1f cm, %.2f of the half-screen)" % [fov, (along[0] - along[-1]) * 100.0, across[0].distance_to(across[-1])])
		_check(nearest >= APART, "Weapon FOV %d: the loading hand stays clear of the grip hand (%.2f radii apart)" % [fov, nearest])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	# The full reload's quicker shells get the same stroke.
	_w.reload_full = true
	var least: float = INF
	for k: int in 6:
		_kick_at(FULL_FIRST + FULL_SPAN * k, true)
		var from: float = _shell().position.z
		_kick_at(FULL_FIRST + FULL_SPAN * k + FULL_SLIDE, true)
		least = minf(least, from - _shell().position.z)
	_check(least >= SLIDE - 0.001, "full reload: the hand strokes forward with each shell (%.1f cm)" % (least * 100.0))
	_w.reload_full = false
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## Frame by frame through two shells in a row, the hands and gun move without lurching (at the
## default Weapon FOV: a narrower one magnifies the same motion, mostly below the screen edge).
func _smooth() -> void:
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_vm._process(0.0)
	_w.ammo = 1
	_w.reload_full = false
	var duration: float = _w.reload_duration()
	var was: Array[Vector2] = []
	var moved := Vector2.ZERO
	var speed: float = 0.0
	var fetch: float = 0.0
	var jerk: float = 0.0
	var rest: float = 0.0
	var half: Vector2 = Vector2(960.0, 540.0)
	for r: int in 3:
		for f: int in int(duration / STEP):
			_w.reloading = duration * (1.0 - f * STEP / duration)
			_vm._process(STEP)
			var cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
			var balls: Array = _balls()
			var now: Array[Vector2] = [_screen(balls[0][0]) * half, _screen(balls[1][0]) * half, _screen(cam * _vm._model.global_position) * half]
			if r > 0 and not was.is_empty():
				var step: Vector2 = now[0] - was[0]
				var seen: bool = _hand_in_view()
				var at: float = f * STEP / duration
				if seen and at > 0.4 and at < 0.74:
					speed = maxf(speed, step.length())
				elif seen:
					fetch = maxf(fetch, step.length())
				var kicking: bool = f * STEP / duration > 0.72 and f * STEP / duration < 0.92
				if seen and not kicking:
					jerk = maxf(jerk, (step - moved).length())
				moved = step
				if not kicking and f > 1:  # the kick (and its settle) is meant to move them
					rest = maxf(rest, maxf(now[1].distance_to(was[1]), now[2].distance_to(was[2])))
			elif not was.is_empty():
				moved = now[0] - was[0]
			was = now
	_check(speed <= HAND_SPEED, "shell reload: the loading hand never rushes (%.0f px in a frame, at most %.0f)" % [speed, HAND_SPEED])
	_check(fetch <= HAND_FETCH, "shell reload: nor when it fetches the next shell (%.0f px in a frame, at most %.0f)" % [fetch, HAND_FETCH])
	_check(jerk <= HAND_JERK, "shell reload: the loading hand never lurches (%.0f px a frame of change, at most %.0f)" % [jerk, HAND_JERK])
	_check(rest <= REST_SPEED, "shell reload: the grip hand and gun stay steady (%.0f px in a frame, at most %.0f)" % [rest, REST_SPEED])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## The reload keeps the gun by you, and (at a narrow Weapon FOV too) it doesn't fill the screen.
func _close() -> void:
	for fov: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT]:
		GameSettings.weapon_fov = fov
		_w.reloading = 0.0
		_w.ammo = 1
		for i: int in 60:
			_vm._process(STEP)
		var cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
		var hip: float = (cam * _vm._model.global_position).z
		_pose_round(0.5, _w.reload_duration())
		cam = _p.head.camera.global_transform.affine_inverse()
		var out: float = hip - (cam * _vm._model.global_position).z
		var cover: float = _cover()
		_check(out <= PUSH, "Weapon FOV %d: the reload doesn't push the gun away (%.0f cm farther than the hip, at most %.0f)" % [fov, out * 100.0, PUSH * 100.0])
		var most: float = RELOAD_COVER_NARROW if fov < GameSettings.WEAPON_FOV_DEFAULT else RELOAD_COVER
		_check(cover <= most, "Weapon FOV %d: reloading, the gun and hands cover %.1f%% of the screen (at most %.1f%%)" % [fov, cover * 100.0, most * 100.0])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## Poses `t` into a round, the reload's hold and the hand's reach already settled.
func _pose_round(t: float, duration: float) -> void:
	_w.reloading = duration * (1.0 - t)
	_vm._reloading = true
	_vm._hold = 1.0
	_vm._reload_w = 1.0
	_vm._away_w = 1.0
	_vm._aside_now = _vm._aside
	for i: int in 8:
		_vm._hands.update(_vm._animate(0.0)[2] as Dictionary, 0.05)
	_vm._process(0.0)


## Gun triangles in the camera's frame ("Shell" left out unless asked for).
func _triangles(with_shell: bool) -> PackedVector3Array:
	var to_cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	var out := PackedVector3Array()
	var hands: Array[Node] = [_vm._hands.node(&"L"), _vm._hands.node(&"R")]
	for n: Node in _vm._model.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi in hands or mi.mesh == null or not mi.is_visible_in_tree():
			continue
		if not with_shell and (mi.name == &"Shell" or mi.get_parent().name == &"Shell"):
			continue
		var x: Transform3D = to_cam * mi.global_transform
		for v: Vector3 in mi.mesh.get_faces():
			out.append(x * v)
	return out


## A glove's own triangles as it is held now (its blend shapes applied), in the camera's frame.
func _glove(hand: StringName) -> PackedVector3Array:
	var out := PackedVector3Array()
	var to_cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	var node: Node3D = _vm._hands.node(hand)
	var gloves: Array[Node] = node.find_children("*", "MeshInstance3D", true, false)
	if node is MeshInstance3D:
		gloves.append(node)
	for n: Node in gloves:
		var glove := n as MeshInstance3D
		if glove.mesh == null or not glove.is_visible_in_tree():
			continue
		var x: Transform3D = to_cam * glove.global_transform
		for surface: int in glove.mesh.get_surface_count():
			var a: Array = glove.mesh.surface_get_arrays(surface)
			var rest: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var at: PackedVector3Array = rest.duplicate()
			var shapes: Array = glove.mesh.surface_get_blend_shape_arrays(surface)
			var relative: bool = (glove.mesh as ArrayMesh).blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE
			for s: int in shapes.size():
				var w: float = glove.get_blend_shape_value(s)
				if w > 0.0:
					for i: int in rest.size():
						at[i] += (shapes[s][Mesh.ARRAY_VERTEX][i] - (Vector3.ZERO if relative else rest[i])) * w
			for i: int in a[Mesh.ARRAY_INDEX] as PackedInt32Array:
				out.append(x * at[i])
	return out


## Whether the middle of the loading hand is on screen.
func _hand_in_view() -> bool:
	var at: Vector3 = _balls()[0][0]
	var s: Vector2 = _screen(at)
	return at.z < -0.02 and absf(s.x) < 1.0 and absf(s.y) < 1.0


## The hand balls in the camera's frame: [center, radius].
func _balls() -> Array:
	var to_cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	var out: Array = []
	for h: StringName in [&"L", &"R"]:
		out.append([to_cam * _vm._hands.node(h).global_position, ViewHands.RADIUS])
	return out


## Where a camera-frame point shows, as shares of the half-screen (1 is the edge).
func _screen(p: Vector3) -> Vector2:
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var d: float = maxf(-p.z, 0.02)
	var shift: Vector2 = ViewModel.view_shift()
	var size: Vector2 = _p.head.camera.get_viewport().get_visible_rect().size
	return Vector2((p.x / d + shift.x) / (half_v * size.x / size.y), (p.y / d + shift.y) / half_v)


## Whether nothing in `tris` stands between the eye and camera-frame point `p`.
func _clear(p: Vector3, tris: PackedVector3Array) -> bool:
	var s: Vector2 = _screen(p)
	if p.z > -0.02 or absf(s.x) > 0.97 or absf(s.y) > 0.97:
		return false
	var far: float = p.length()
	var dir: Vector3 = p / far
	var end: Vector3 = dir * (far - 0.003)
	for i: int in range(0, tris.size(), 3):
		if Geometry3D.segment_intersects_triangle(Vector3.ZERO, end, tris[i], tris[i + 1], tris[i + 2]) != null:
			return false
	return true


## Share of the shell's side facing you that is not hidden by the gun or a hand.
func _shell_seen() -> float:
	var to_cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	var x: Transform3D = to_cam * _vm._model.global_transform * _shell().transform
	var tris: PackedVector3Array = _triangles(false)
	tris.append_array(_glove(&"L"))
	tris.append_array(_glove(&"R"))
	var seen: int = 0
	var count: int = 0
	for z: float in SHELL_Z:
		var axis: Vector3 = x * Vector3(0.0, 0.0, z)
		var side: Vector3 = (x.basis * Vector3.BACK).cross(axis).normalized()
		var front: Vector3 = -axis.normalized()
		for k: int in [-1, 0, 1]:
			var p: Vector3 = axis + (front * (1.0 - 0.3 * absi(k)) + side * 0.8 * k).normalized() * SHELL_R * x.basis.get_scale().x
			count += 1
			seen += 1 if _clear(p, tris) else 0
	return float(seen) / count


## Share of the loading port that neither the gun nor the hand on the grip hides from you.
func _port_seen() -> float:
	var x: Transform3D = _p.head.camera.global_transform.affine_inverse() * _vm._model.global_transform
	var tris: PackedVector3Array = _triangles(false)
	tris.append_array(_glove(&"R"))
	var seen: int = 0
	var count: int = 0
	for px: float in [-0.01, 0.0, 0.01]:
		for pz: float in [-0.07, -0.05, -0.03, -0.01, 0.01]:
			count += 1
			seen += 1 if _clear(x * Vector3(px, PORT_Y - 0.004, pz), tris) else 0
	return float(seen) / count


## Share of the screen the gun and hands cover.
func _cover() -> float:
	var hit := PackedByteArray()
	hit.resize(GRID.x * GRID.y)
	var tris: PackedVector3Array = _triangles(true)
	tris.append_array(_glove(&"L"))
	tris.append_array(_glove(&"R"))
	for i: int in range(0, tris.size(), 3):
		if tris[i].z > -0.02 and tris[i + 1].z > -0.02 and tris[i + 2].z > -0.02:
			continue
		var a: Vector2 = _cell(tris[i])
		var b: Vector2 = _cell(tris[i + 1])
		var c: Vector2 = _cell(tris[i + 2])
		var lo: Vector2 = a.min(b).min(c).floor().max(Vector2.ZERO)
		var hi: Vector2 = a.max(b).max(c).ceil().min(Vector2(GRID) - Vector2.ONE)
		for y: int in range(int(lo.y), int(hi.y) + 1):
			for x: int in range(int(lo.x), int(hi.x) + 1):
				if hit[y * GRID.x + x] == 0 and Geometry2D.point_is_inside_triangle(Vector2(x + 0.5, y + 0.5), a, b, c):
					hit[y * GRID.x + x] = 1
	return float(hit.count(1)) / hit.size()


func _cell(p: Vector3) -> Vector2:
	var s: Vector2 = _screen(p)
	return Vector2((s.x + 1.0) * 0.5 * GRID.x, (1.0 - s.y) * 0.5 * GRID.y)


## The most of the screen covered while actually running (steps and tilt too), carried at the chest.
func _run_cover() -> float:
	var m: Motor = _p.motor
	_w.reloading = 0.0
	_w.ads_t = 0.0
	_vm._since_fire = 10.0
	m._on_floor = true
	m.sliding = false
	m.sprinting = true
	_p.velocity = Vector3(0.0, 0.0, -_vm.bob_full_speed)
	for i: int in 150:
		_vm._process(STEP)
	var most: float = 0.0
	for i: int in 60:
		_vm._process(STEP)
		if i % 6 == 0:
			most = maxf(most, _cover())
	m.sprinting = false
	_p.velocity = Vector3.ZERO
	for i: int in 30:
		_vm._process(STEP)
	return most


## At a narrow Weapon FOV (drawn bigger) the shell's way in stays up in view, clear of the ammo box.
func _narrow() -> void:
	for fov: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT]:
		GameSettings.weapon_fov = fov
		_vm._process(0.0)
		_w.ammo = 1
		_w.reload_full = false
		var duration: float = _w.reload_duration()
		var lowest: float = INF
		var boxed: int = 0
		var port: float = 1.0
		for t: float in [0.3, 0.4, 0.5, 0.6, 0.7]:
			_pose_round(t, duration)
			var cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
			var at: Vector2 = _screen(cam * _shell().global_position)
			lowest = minf(lowest, at.y)
			boxed += 1 if at.x > 0.62 and at.y < -0.66 else 0  # the HUD's ammo box
			if t < 0.7:
				port = minf(port, _port_seen())
		_check(lowest > -0.84 and boxed == 0, "Weapon FOV %d: the shell goes in up in view (lowest %.2f of the half-screen, %d moments under the ammo box)" % [fov, lowest, boxed])
		_check(port >= 0.7, "Weapon FOV %d: you can see the loading port (%.0f%%)" % [fov, port * 100.0])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_w.reloading = 0.0
	for i: int in 30:
		_vm._process(STEP)


## The gun's own animation offset `t` into a reload: [position, rotation (degrees)].
func _kick_at(t: float, full: bool) -> Array:
	var off: Array = WeaponModel.pose(_vm._model, "shotgun", {"reload": t, "full": full, "hold": 0.0})
	return [off[0], (off[1] as Vector3) * (180.0 / PI)]


## The beats: the gun kicks as each shell seats; the pump racks fast.
func _punch() -> void:
	for full: bool in [false, true]:
		_w.reload_full = full
		_w.ammo = 0 if full else 1
		var what: String = "full reload" if full else "shell reload"
		var duration: float = _w.reload_duration()
		var kicks: int = 0
		var seen: bool = false
		var fastest: float = 0.0
		var t: float = 0.0
		var end: float = 0.8 if full else 1.0
		while t < end:
			_kick_at(t, full)
			var shell: Node3D = _shell()
			if shell.visible:
				seen = true
			elif seen:
				seen = false
				var most: float = 0.0
				var still: float = (_kick_at(t - 5.0 * STEP / duration, full)[1] as Vector3).x
				for k: int in 12:
					var rot: Vector3 = _kick_at(t - STEP / duration + k * STEP / duration, full)[1]
					most = maxf(most, rot.x - still)
				kicks += 1 if most >= 2.0 and most <= 6.0 else 0
				_kick_at(t, full)
			t += STEP / duration
		var shells: int = 6 if full else 1
		_check(kicks == shells, "%s: the gun kicks as each shell seats (%d of %d)" % [what, kicks, shells])
	_w.reload_full = true
	_w.ammo = 0
	var full_time: float = _w.reload_duration()
	var start: float = -1.0
	var back: float = -1.0
	var bump: float = 0.0
	var f: float = 0.8
	while f < 1.0:
		var rot: Vector3 = _kick_at(f, true)[1]
		bump = maxf(bump, Vector2(rot.x, rot.z).length())
		var pump := _vm._model.get_node(^"Pump") as Node3D
		var travel: float = pump.position.z - (pump.get_meta(&"rest") as Vector3).z
		if start < 0.0 and travel > 0.005:
			start = f
		if back < 0.0 and travel > 0.085:
			back = f
		f += STEP / full_time
	_check(start > 0.0 and back > 0.0 and (back - start) * full_time <= 0.12, "full reload: the pump snaps back (%.2f s)" % ((back - start) * full_time))
	_check(bump >= 7.0, "full reload: the rack bumps the gun (%.0f degrees)" % bump)
	_w.reload_full = false
	_w.ammo = 1
