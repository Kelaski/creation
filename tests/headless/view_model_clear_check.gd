extends MoveTestBase
## The first-person gun (ViewModel): its own depth range means the near plane never cuts it, so what
## is left to hold is checked here.
## - Clear of the eye: for every weapon, at the hip and aimed, through every reload, pump, bolt, drum,
##   kick, swing and twirl moment, no triangle comes within 1.5 cm of the eye.
## - Steady: its place relative to the camera does not change with sprinting, sliding, the field of
##   view (100, 106, the widest setting plus sprint) or the screen shape (16:9, 21:9).
## - Framing: at the hip a medium hold (docs/decisions/2026-12-14-view-model-hold.md): the grip far
##   enough out that the gun keeps its proportions, the muzzle just right of and under the crosshair,
##   HIP_COVER of the screen covered; aimed (as CoD), its stock out of view.
## - Bob: a small step bob that grows with speed, is a fifth or less aimed, settles within 0.3 s of
##   stopping and does not move the gun's average place.
## - Lowered while sprinting on the ground, muzzle down and across; not walking, sliding, wall running
##   or in the air. Firing or aiming brings it straight back up; back within 0.3 s of stopping.
## - Aimed close: the rifle, shotgun and launcher come right up to the eye (rear sight at most 4 cm
##   away), the sniper stays at 6-9 cm; the bat cannot aim.
## - Never culled: at every pairing of world FOV and Weapon FOV (and aimed, zoomed in), at the hip,
##   aimed and at the chest, no part of the gun or hands is left out by the camera's frustum culling
##   (the gun is drawn at the Weapon FOV, but Godot culls it against the camera's own).
##   tests/tools/run_headless.sh view_model_clear_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const STEPS: int = 12
const EYE_CLEAR: float = 0.015
const FOVS: Array[float] = [100.0, 106.0, 126.0]  ## vertical, sprint widening included; the last is past anything the setting gives
const ASPECTS: Array[Vector2i] = [Vector2i(1920, 1080), Vector2i(2560, 1080)]

var _vm: ViewModel
## Where a gun's top edge may sit on screen while carried at the chest, as shares of the half-height
## above center: high enough that some of it shows, low enough that it stays in the lower half.
const CHEST_TOP_BAND: Vector2 = Vector2(-0.9, 0.05)
## The same for the rifle's top edge at the hip, at most.
const HIP_TOP: float = -0.02
## The screen share each gun and its hands cover at the hip at the default Weapon FOV, by its parts'
## outlines (a gun split into more parts measures a little smaller: shotgun and sniper). The rebuilt rifle (open stock, 15 parts) measures 8.1% in the
## hold it kept through the animation redo.
const HIP_COVER: Dictionary[String, Vector2] = {
	"ar": Vector2(0.08, 0.135), "shotgun": Vector2(0.072, 0.11), "sniper": Vector2(0.092, 0.13),
	"gl": Vector2(0.08, 0.11), "bat": Vector2(0.035, 0.055),
}
const GRID: Vector2i = Vector2i(128, 72)

var _w: PlayerWeapon
var _cam: Camera3D
var _nearest: float = INF
var _where: String = ""


func _ready() -> void:
	await _setup(170.0)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_cam = _p.head.camera
	_vm.fov_ease = 0.0  # hold the camera at the field of view under test
	get_tree().root.size = ASPECTS[0]
	await get_tree().process_frame
	for id: String in IDS:
		_equip(id)
		_hip_hold(id)
		_kick_low(id)
		_aimed_stock(id)
		_steady(id)
		if id == "ar":
			_hip_low(id)
			_punch(id)
		_chest_low_fov(id)
		_never_culled(id)
		if id == "shotgun":
			_reload_shell_in_view(id)
		_nearest = INF
		_sweep(id)
		_check(_nearest > EYE_CLEAR, "%s: no triangle within %.1f cm of the eye in any pose (nearest %.1f cm, %s)" % [id, EYE_CLEAR * 100.0, _nearest * 100.0, _where])
	await _bob()
	_finish()


## The shell going in shows: while a shell is drawn during a reload (shell by shell, and the full one
## from empty), it sits on screen for most of that time, not below the bottom edge.
func _reload_shell_in_view(id: String) -> void:
	for empty: bool in [false, true]:
		var shown: int = 0
		var seen: int = 0
		var worst: Vector2 = Vector2.ZERO
		for k: int in 101:
			_pose_state(0.0, k / 100.0, empty, 1.0, 10.0, 0.0)
			var shell := _vm._model.get_node_or_null(^"Shell") as Node3D
			if shell == null or not shell.visible:
				continue
			shown += 1
			var c: Vector3 = _to_cam(shell.global_position)
			var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
			var at: Vector2 = Vector2(c.x / (-c.z * half_v * _aspect()), c.y / (-c.z * half_v))
			if c.z < 0.0 and absf(at.x) < 0.95 and absf(at.y) < 0.95:
				seen += 1
			elif absf(at.y) > absf(worst.y):
				worst = at
		_check(shown > 0 and seen * 10 >= shown * 7, "%s: %s reload, the shell going in is on screen (%d of %d moments, worst %s)" % [id, "full" if empty else "shell by shell", seen, shown, worst])
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)


func _equip(id: String) -> void:
	_w.weapon_id = id
	_w.ads_t = 0.0
	_vm._process(0.0)  # rebuilds for the weapon
	_cam.fov = 100.0


## At the hip: held out far enough to keep its proportions, the muzzle just right of and under the
## crosshair, and only so much of the screen covered.
func _hip_hold(id: String) -> void:
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var half_h: float = half_v * _aspect()
	var grip: Vector3 = _to_cam(_vm.global_position)
	_check(-grip.z > 0.24 and grip.x > 0.05 and grip.y < -0.08, "%s: at the hip the grip is held out, low right (%.2f m out, %.2f right, %.2f down)" % [id, -grip.z, grip.x, -grip.y])
	var cover: float = _hip_cover(id)
	var band: Vector2 = HIP_COVER[id]
	_check(cover >= band.x and cover <= band.y, "%s: at the hip it covers %.1f%% of the screen (%.1f%% to %.1f%%)" % [id, cover * 100.0, band.x * 100.0, band.y * 100.0])
	var m: Vector3 = _to_cam(_vm.muzzle().global_position)
	if id == "bat":
		_check(m.y > grip.y + 0.25, "bat: held raised, its end well above the grip (%.2f m up)" % (m.y - grip.y))
		return
	var at := Vector2(m.x / (-m.z * half_h), m.y / (-m.z * half_v))
	_check(at.x > 0.06 and at.x < 0.28 and at.y > -0.45 and at.y < -0.12, "%s: the muzzle sits just right of and under the crosshair (%.2f across, %.2f down)" % [id, at.x, -at.y])
	_check(m.z / grip.z < 3.5, "%s: near and far ends in proportion (the muzzle %.1f times as far as the grip)" % [id, m.z / grip.z])


## The screen share the gun and hands cover now: grid points inside any part's outline.
func _hip_cover(id: String) -> float:
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var shift: Vector2 = ViewModel.view_shift()
	var hulls: Array[PackedVector2Array] = []
	for n: Node in _vm.get_node(NodePath("Model_%s" % id)).find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		var to_cam: Transform3D = _cam.global_transform.affine_inverse() * mi.global_transform
		var pts := PackedVector2Array()
		for v: Vector3 in _verts(mi.mesh):
			var q: Vector3 = to_cam * v
			if q.z < -0.01:
				pts.append(Vector2((q.x / -q.z + shift.x) / (half_v * _aspect()), (q.y / -q.z + shift.y) / half_v))
		if pts.size() > 2:
			hulls.append(Geometry2D.convex_hull(pts))
	var hit: int = 0
	for y: int in GRID.y:
		for x: int in GRID.x:
			var at := Vector2((x + 0.5) / GRID.x * 2.0 - 1.0, (y + 0.5) / GRID.y * 2.0 - 1.0)
			for h: PackedVector2Array in hulls:
				if Geometry2D.is_point_in_polygon(at, h):
					hit += 1
					break
	return float(hit) / (GRID.x * GRID.y)


## At the hip the rifle points ahead, not up: all of it (its tall front sight too) stays below the
## crosshair at every Weapon FOV, also where a low one slides the drawing up (ViewModel._update_shift).
func _hip_low(id: String) -> void:
	var was: float = GameSettings.weapon_fov
	for fov: float in [GameSettings.WEAPON_FOV_MAX, GameSettings.WEAPON_FOV_DEFAULT, GameSettings.WEAPON_FOV_MIN]:
		GameSettings.weapon_fov = fov
		_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
		var top: float = _top_edge(id)
		_check(top < HIP_TOP, "%s: at the hip at Weapon FOV %d it stays below the crosshair (top edge %.2f of the half-height)" % [id, int(fov), top])
	GameSettings.weapon_fov = was
	_vm._process(0.0)


## A shot from the hip throws the gun back and up, but its barrel stays off the crosshair.
func _kick_low(id: String) -> void:
	if id == "bat":
		return
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var rest: float = _to_cam(_vm.muzzle().global_position).y
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 1.0)
	var m: Vector3 = _to_cam(_vm.muzzle().global_position)
	var up: float = m.y / (-m.z * half_v)
	_check(up < 0.05, "%s: kicked by a hip shot its barrel stays off the crosshair (%.2f of the half-height)" % [id, up])
	if id != "ar":  # no visual recoil
		_check(m.y - rest > 0.03, "%s: and you see it kick (%.1f cm up)" % [id, (m.y - rest) * 100.0])
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)


## A rifle shot doesn't move the gun on screen at all, at the hip or aimed: no visual recoil (keter,
## 2026-12-10). The aim's recoil pattern is checked in recoil_check.
func _punch(id: String) -> void:
	for ads: float in [0.0, 1.0]:
		var how: String = "aimed" if ads > 0.0 else "at the hip"
		for hz: float in [60.0, 144.0]:
			_pose_state(ads, -1.0, true, 0.0, 10.0, 0.0)
			var rest: Transform3D = _vm.transform
			var moved: float = 0.0
			var turned: float = 0.0
			_vm.on_fired()
			var t: float = 0.0
			while t + 1.0 / hz < _interval():
				_vm._process(1.0 / hz)
				t += 1.0 / hz
				moved = maxf(moved, _vm.position.distance_to(rest.origin))
				turned = maxf(turned, rad_to_deg(_vm.basis.get_rotation_quaternion().angle_to(rest.basis.get_rotation_quaternion())))
			_check(moved < 0.001 and turned < 0.15, "%s: %s a shot leaves the gun still (%.1f mm, %.2f degrees, %d Hz)" % [id, how, moved * 1000.0, turned, int(hz)])
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)


## Aimed (as CoD): the sights close to the eye and the stock out of view.
func _aimed_stock(id: String) -> void:
	if id == "bat":
		_w.ads_t = 0.0
		_w.fire_cd = 0.0
		_w.reloading = 0.0
		_check(_w.ads_blocked(), "bat: aiming is blocked")
		return
	_pose_state(1.0, -1.0, true, 0.0, 10.0, 0.0)
	_cam.fov = _vm.target_fov()
	var rear := _vm.get_node(NodePath("Model_%s/SightRear" % id)) as Node3D
	var relief: float = -_to_cam(rear.global_position).z
	if id == "sniper":
		_check(relief > 0.06 and relief < 0.09, "sniper: aimed, its eyepiece 6-9 cm from the eye (%.1f cm)" % (relief * 100.0))
	else:
		_check(relief > 0.02 and relief < 0.041, "%s: aimed, brought right up to the eye (rear sight %.1f cm away)" % [id, relief * 100.0])
	var model := _vm.get_node(NodePath("Model_" + id)) as Node3D
	var share: float = _stock_share(id) if model.visible else 0.0
	_check(share < 0.05, "%s: aimed, the rear sight %.1f cm from the eye and the stock out of view (%.1f%% in view%s)" % [id, relief * 100.0, share * 100.0, "" if model.visible else ", scoped"])
	_cam.fov = 100.0


## The share of the stock (the fixed parts behind the rear sight, or the grip without one) inside the view now.
func _stock_share(id: String) -> float:
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)  # the gun's own projection
	var half_h: float = half_v * _aspect()
	var rear := _vm.get_node_or_null(NodePath("Model_%s/SightRear" % id)) as Node3D
	var from: float = rear.position.z + 0.02 if rear != null else 0.04
	var behind: int = 0
	var seen: int = 0
	for part: Node in _vm.get_node(NodePath("Model_%s" % id)).get_children():
		var body := part as MeshInstance3D
		if body == null or not (body.name == "Body" or body.name.begins_with("Fixed_")):
			continue
		var to_cam: Transform3D = _cam.global_transform.affine_inverse() * body.global_transform
		for v: Vector3 in _verts(body.mesh):
			if v.z < from:
				continue
			behind += 1
			var p: Vector3 = to_cam * v
			if p.z < -_cam.near and absf(p.x) <= -p.z * half_h and absf(p.y) <= -p.z * half_v:
				seen += 1
	return float(seen) / maxf(behind, 1)


## Carried at the chest, at every Weapon FOV, each gun shows a bit and stays in the lower half of
## the screen (CHEST_TOP_BAND). A narrow FOV draws the gun bigger, so a high gun (the sniper's
## scope) would fill the screen and a low one (the launcher) drop out of it without its own lift.
func _chest_low_fov(id: String) -> void:
	if id == "bat":
		return  # not carried at the chest
	var was: float = GameSettings.weapon_fov
	for fov: float in [GameSettings.WEAPON_FOV_MAX, GameSettings.WEAPON_FOV_DEFAULT, GameSettings.WEAPON_FOV_MIN]:
		GameSettings.weapon_fov = fov
		_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
		_vm._chest_w = 1.0
		_vm._process(0.0)
		var top: float = _top_edge(id)
		_check(top > CHEST_TOP_BAND.x and top < CHEST_TOP_BAND.y,
			"%s: at the chest at Weapon FOV %d some of it shows and it stays low (top edge %.2f of the half-height)" % [id, int(fov), top])
	_vm._chest_w = 0.0
	GameSettings.weapon_fov = was
	_vm._process(0.0)


## How high the gun's top edge is on screen now, as a share of the half-height above center (-1:
## the bottom edge), in the gun's own projection.
func _top_edge(id: String) -> float:
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var shift: Vector2 = ViewModel.view_shift()  # the drawing's slide on screen
	var top: float = -INF
	for n: Node in _vm.get_node(NodePath("Model_%s" % id)).find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		var to_cam: Transform3D = _cam.global_transform.affine_inverse() * mi.global_transform
		for v: Vector3 in _verts(mi.mesh):
			var q: Vector3 = to_cam * v
			var x: float = (q.x / -q.z + shift.x) / (half_v * _aspect())
			var y: float = (q.y / -q.z + shift.y) / half_v
			if q.z < -_cam.near and absf(x) <= 1.0 and y >= -1.0:  # only what is on screen
				top = maxf(top, minf(y, 1.0))
	return top


## Sprinting, sliding, the field of view and the screen shape do not move the gun.
func _steady(id: String) -> void:
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var at: Vector3 = _vm.position
	var worst: float = 0.0
	for size: Vector2i in ASPECTS:
		get_tree().root.size = size
		for fov: float in FOVS:
			for state: int in 3:
				_p.motor.sprinting = state == 1
				_p.motor.sliding = state == 2
				_cam.fov = fov
				_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
				worst = maxf(worst, _vm.position.distance_to(at))
	_p.motor.sprinting = false
	_p.motor.sliding = false
	for i: int in 120:
		_vm._process(1.0 / 60.0)  # the jolt of starting that slide dies down
	get_tree().root.size = ASPECTS[0]
	_check(worst < 0.0005, "%s: the gun stays put sprinting, sliding, at every FOV and screen shape (moved %.1f mm)" % [id, worst * 1000.0])


## Every part of the shown gun (and hands) survives the camera's frustum culling at every pairing of
## world FOV and Weapon FOV, on both screen shapes, at the hip, aimed (zoomed in) and at the chest.
func _never_culled(id: String) -> void:
	var culled: Array[String] = []
	var poses: Array[String] = ["hip", "chest"]
	if id != "bat" and id != "sniper":  # the bat cannot aim; the aimed sniper hides behind its scope
		poses.append("aimed")
	for size: Vector2i in ASPECTS:
		get_tree().root.size = size
		for world: float in [GameSettings.FOV_MIN, 110.0, GameSettings.FOV_MAX]:
			for gun: float in [GameSettings.WEAPON_FOV_MIN, GameSettings.WEAPON_FOV_DEFAULT, GameSettings.WEAPON_FOV_MAX]:
				_vm.base_fov = GameSettings.vertical_fov(world)  # the FOV setting itself is not loaded here
				GameSettings.weapon_fov = gun
				ViewModel.set_view_fov(gun)
				for pose: String in poses:
					_vm._chest_w = 1.0 if pose == "chest" else 0.0
					_pose_state(1.0 if pose == "aimed" else 0.0, -1.0, true, 0.0, 10.0, 0.0)
					_cam.fov = _vm.target_fov()
					var part: String = _culled_part(id)
					if part != "":
						culled.append("%s at world %d / weapon %d, %dx%d: %s" % [pose, world, gun, size.x, size.y, part])
	_vm._chest_w = 0.0
	_vm.base_fov = 100.0
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	ViewModel.set_view_fov(GameSettings.WEAPON_FOV_DEFAULT)
	_cam.fov = 100.0
	get_tree().root.size = ASPECTS[0]
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	_check(culled.is_empty(), "%s: never culled at any world / Weapon FOV pairing (%d culled: %s)" % [id, culled.size(), ", ".join(culled.slice(0, 3))])


## The first shown part of the gun the camera's frustum would cull now ("" none): its box (grown by
## its extra cull margin) lies wholly outside one of the frustum's planes.
func _culled_part(id: String) -> String:
	var model := _vm.get_node_or_null(NodePath("Model_" + id)) as Node3D
	if model == null or not model.visible:
		return ""
	var planes: Array[Plane] = _cam.get_frustum()
	for n: Node in model.find_children("*", "GeometryInstance3D", true, false):
		var gi := n as GeometryInstance3D
		if not gi.is_visible_in_tree():
			continue
		var box: AABB = gi.global_transform * gi.get_aabb().grow(gi.extra_cull_margin)
		for pl: Plane in planes:
			var out: bool = true
			for i: int in 8:
				if not pl.is_point_over(box.get_endpoint(i)):
					out = false
					break
			if out:
				return String(gi.name)
	return ""


## Every pose this weapon can take, hip and aimed.
func _sweep(id: String) -> void:
	_sweep_poses(id, "")
	# At the chest (running): only carried, half-way, and the moment a reload starts (firing, aiming
	# and reloading drop it straight back, so it never meets a kick or a reload part-way through).
	for chest: float in [0.5, 1.0]:
		_vm._chest_w = chest  # held there: no time passes in these frames
		_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
		_measure("at the chest %.1f" % chest)
		if id != "bat":
			_pose_state(0.0, 0.0, true, 1.0, 10.0, 0.0)
			_measure("at the chest %.1f, reload starting" % chest)
	_vm._chest_w = 0.0
	_w.reloading = 0.0


func _sweep_poses(id: String, tag: String) -> void:
	for ads: float in [0.0, 0.5, 1.0]:
		var rel: String = "ads %.1f%s" % [ads, tag]
		for k: int in STEPS + 1:  # between shots: pump, bolt, drum turn, kick
			var f: float = float(k) / STEPS
			_pose_state(ads, -1.0, true, 0.0, f * _interval(), 1.0 - f)
			_measure("%s cycle %.2f" % [rel, f])
		if id == "bat":
			for kind: StringName in [GunShow.TWIRL, GunShow.DRAW, GunShow.INSPECT]:
				for k: int in STEPS * 2:
					_pose_state(ads, -1.0, true, 0.0, 10.0, 0.0)
					_vm._show.play(kind, id)
					_vm._show._t = float(k) / (STEPS * 2)
					_vm._process(0.0)
					_measure("%s %s %.2f" % [rel, kind, float(k) / (STEPS * 2)])
			_vm._show.stop(true)
			continue
		for empty: bool in [true, false]:
			for k: int in STEPS + 1:
				var f: float = float(k) / STEPS
				_pose_state(ads, f, empty, 1.0, 10.0, 0.0)
				_measure("%s reload %.2f%s" % [rel, f, " empty" if empty else ""])
				_pose_state(ads, f, empty, 1.0, 10.0, 1.0)
				_measure("%s reload %.2f kicked" % [rel, f])
	_w.reloading = 0.0
	_w.reload_full = false


## Sets the weapon's state and runs one ViewModel frame (no time passes). An empty shotgun reload is
## the full one.
func _pose_state(ads: float, reload_frac: float, empty: bool, hold: float, since_fire: float, kick: float) -> void:
	_w.ads_t = ads
	_w.reload_full = reload_frac >= 0.0 and empty and _w.stats().empty_reload_rounds > 0.0 and _w.stats().reload_per_round > 0.0
	var rt: float = _w.reload_duration()
	_w.reloading = maxf(rt * (1.0 - reload_frac), 0.0001) if reload_frac >= 0.0 else 0.0
	_vm._reloading = reload_frac >= 0.0
	_vm._empty = empty
	_vm._last_frac = reload_frac
	_vm._hold = hold if reload_frac >= 0.0 else 0.0
	_vm._reload_w = 1.0 if reload_frac >= 0.0 else 0.0
	_vm._since_fire = since_fire
	_vm._kick = kick
	_vm._process(0.0)


func _interval() -> float:
	return _w.shot_interval() if _w.stats() != null else 1.0


func _aspect() -> float:
	var size: Vector2 = _cam.get_viewport().get_visible_rect().size
	return size.x / maxf(size.y, 1.0)


func _to_cam(p: Vector3) -> Vector3:
	return _cam.global_transform.affine_inverse() * p


## The nearest any triangle of the shown gun comes to the eye this frame.
func _measure(what: String) -> void:
	var model := _vm.get_node_or_null(NodePath("Model_" + _w.weapon_id)) as Node3D
	if model == null or not model.visible:
		return
	var to_cam: Transform3D = _cam.global_transform.affine_inverse()
	for part: Node in model.get_children():
		var mi := part as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.visible:
			continue
		var tris: PackedVector3Array = (to_cam * mi.global_transform) * _tris(mi.mesh)
		var r: float = minf(_nearest, 0.05)
		for i: int in range(0, tris.size(), 3):
			var a: Vector3 = tris[i]
			var b: Vector3 = tris[i + 1]
			var c: Vector3 = tris[i + 2]
			# Quick out: the whole triangle on one side of the eye by more than r on some axis.
			if (a.x > r and b.x > r and c.x > r) or (a.x < -r and b.x < -r and c.x < -r) \
					or (a.y > r and b.y > r and c.y > r) or (a.y < -r and b.y < -r and c.y < -r) \
					or (a.z > r and b.z > r and c.z > r) or (a.z < -r and b.z < -r and c.z < -r):
				continue
			var d: float = _closest_on_tri(Vector3.ZERO, a, b, c).length()
			if d < _nearest:
				_nearest = d
				_where = "%s, %s" % [what, mi.name]
				r = minf(_nearest, 0.05)


## The point of triangle a, b, c closest to p (Ericson, Real-Time Collision Detection 5.1.5).
static func _closest_on_tri(p: Vector3, a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	var ab: Vector3 = b - a
	var ac: Vector3 = c - a
	var ap: Vector3 = p - a
	var d1: float = ab.dot(ap)
	var d2: float = ac.dot(ap)
	if d1 <= 0.0 and d2 <= 0.0:
		return a
	var bp: Vector3 = p - b
	var d3: float = ab.dot(bp)
	var d4: float = ac.dot(bp)
	if d3 >= 0.0 and d4 <= d3:
		return b
	var vc: float = d1 * d4 - d3 * d2
	if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
		return a + ab * (d1 / (d1 - d3))
	var cp: Vector3 = p - c
	var d5: float = ab.dot(cp)
	var d6: float = ac.dot(cp)
	if d6 >= 0.0 and d5 <= d6:
		return c
	var vb: float = d5 * d2 - d1 * d6
	if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
		return a + ac * (d2 / (d2 - d6))
	var va: float = d3 * d6 - d5 * d4
	if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
		return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))
	var denom: float = 1.0 / (va + vb + vc)
	return a + ab * (vb * denom) + ac * (vc * denom)


## The step bob: grows with speed, a fifth or less aimed, gone within 0.3 s of stopping, centered.
func _bob() -> void:
	await _place(Vector3(0, 0.05, 60))
	for n: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.motor.on_floor_now(), "standing on the floor for the bob runs")
	_equip("ar")
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var walk: Array = _run_bob(5.0, 0.0)
	var run: Array = _run_bob(7.4, 0.0)
	var aimed: Array = _run_bob(7.4, 1.0)
	_check(float(run[0]) > float(walk[0]) and float(walk[0]) > 0.001, "the step bob grows with speed (walk %.1f mm, run %.1f mm)" % [float(walk[0]) * 1000.0, float(run[0]) * 1000.0])
	_check(float(run[0]) < 0.012, "and stays small (%.1f mm at run speed)" % (float(run[0]) * 1000.0))
	_check(float(aimed[0]) <= float(run[0]) * 0.2 + 0.0001, "aimed it is a fifth or less (%.2f mm)" % (float(aimed[0]) * 1000.0))
	_check((run[1] as Vector3).length() < 0.001, "it leaves the gun's average place alone (mean %.2f mm)" % ((run[1] as Vector3).length() * 1000.0))
	_check(float(run[2]) > 0.95, "sprinting lowers the gun (%.2f)" % float(run[2]))
	_check(float(walk[2]) < 0.01, "walking does not (%.2f)" % float(walk[2]))
	var m: Motor = _p.motor
	for how: String in ["sliding", "wall running", "in the air"]:
		_run_bob(7.4, 0.0)
		m.sprinting = true
		m.sliding = how == "sliding"
		m.wallrunning = how == "wall running"
		m._on_floor = how == "sliding"
		for n: int in 24:  # 0.4 s
			_vm._process(1.0 / 60.0)
		_check(_vm.chest_weight() < 0.01, "%s the gun comes back up within 0.4 s and stays up (%.2f)" % [how, _vm.chest_weight()])
		m.sliding = false
		m.wallrunning = false
		m._on_floor = true
	_run_bob(7.4, 0.0)
	m.sprinting = true
	m._on_floor = false
	for n: int in 4:  # a bump or a stair's edge
		_vm._process(1.0 / 60.0)
	_check(_vm.chest_weight() > 0.95, "a bump in the ground does not bob it (%.2f)" % _vm.chest_weight())
	m._on_floor = true
	_run_bob(7.4, 0.0)
	var muzzle: Vector3 = _to_cam(_vm.muzzle().global_position)
	var grip: Vector3 = _to_cam(_vm.global_position)
	_check(muzzle.x < grip.x - 0.2 and muzzle.y / -muzzle.z < -0.15, "lowered: the muzzle across to the left, well under the crosshair (%.1f cm left of the grip)" % ((grip.x - muzzle.x) * 100.0))
	_check(float(aimed[2]) < 0.01, "but not when aimed (%.2f)" % float(aimed[2]))
	_run_bob(7.4, 0.0)
	m.sprinting = true
	_vm._since_fire = 0.0  # a shot while running
	for n: int in 2:  # two frames
		_vm._process(1.0 / 60.0)
		_vm._since_fire = 0.0
	_check(_vm.chest_weight() < 0.05, "a shot snaps it back up (%.2f after two frames)" % _vm.chest_weight())
	_vm._since_fire = 10.0
	_run_bob(7.4, 0.0)
	m.sprinting = true
	_p.input.fire_held = true  # the trigger pressed, before any shot lands
	for n: int in 2:
		_vm._process(1.0 / 60.0)
	_check(_vm.chest_weight() < 0.05, "pressing fire snaps it back at once (%.2f after two frames)" % _vm.chest_weight())
	_p.input.fire_held = false
	_run_bob(7.4, 0.0)
	m.sprinting = false
	_p.velocity = Vector3.ZERO
	for n: int in 18:  # 0.3 s
		_vm._process(1.0 / 60.0)
	_check(_vm.bob_offset().length() < 0.0005, "stopped: settled within 0.3 s (%.2f mm left)" % (_vm.bob_offset().length() * 1000.0))
	_check(_vm.chest_weight() < 0.02, "and the gun is back at the hip within 0.3 s (%.2f)" % _vm.chest_weight())


## Runs 3 s at `speed` (m/s, on the floor) aimed `ads`: [largest bob offset (m), mean offset,
## chest carry at the end (0..1)].
func _run_bob(speed: float, ads: float) -> Array:
	_w.ads_t = ads
	_p.velocity = Vector3(0.0, 0.0, -speed)
	_p.motor.sprinting = speed > 7.0
	var biggest: float = 0.0
	var sum := Vector3.ZERO
	var n: int = 0
	for f: int in 180:
		_vm._process(1.0 / 60.0)
		if f >= 60:  # once eased in
			var o: Vector3 = _vm.bob_offset()
			biggest = maxf(biggest, o.length())
			sum += o
			n += 1
	var chest: float = _vm.chest_weight()
	_w.ads_t = 0.0
	_p.motor.sprinting = false
	return [biggest, sum / n, chest]


var _tri_cache: Dictionary = {}


func _tris(mesh: Mesh) -> PackedVector3Array:
	if _tri_cache.has(mesh):
		return _tri_cache[mesh] as PackedVector3Array
	var out := PackedVector3Array()
	for s: int in mesh.get_surface_count():
		var arr: Array = mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if idx.is_empty():
			out.append_array(v)
		else:
			for i: int in idx:
				out.append(v[i])
	_tri_cache[mesh] = out
	return out


func _verts(mesh: Mesh) -> PackedVector3Array:
	var out := PackedVector3Array()
	for s: int in mesh.get_surface_count():
		out.append_array(mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	return out
