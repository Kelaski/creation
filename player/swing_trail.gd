class_name SwingTrail
extends Node
## The trails of a bat swing (docs/decisions/2026-12-18-motion-trails.md), from the swing the guns are
## already drawing (WorldModel.swing_age): another player's is a ribbon off the barrel and two thin ones
## off the shoulders while the swing dashes them; your own is one ribbon in your view. Fed as the frame
## is about to be drawn, once the body, the hands and the camera are all in place; nothing runs between
## swings. Made and bound by Player.

const SWING_TIME: float = 0.3  ## s of the swing that leaves a trail (the bat is back round after it)
const DASH_TIME: float = 0.5
const BAT_WIDTH: float = 0.46  ## m of the barrel, from the tip down
const BAT_LIFE: float = 0.11
const DASH_WIDTH: float = 0.14
const DASH_LIFE: float = 0.22
const SHOULDERS: Array[Vector3] = [Vector3(-0.26, 1.25, 0.0), Vector3(0.26, 1.25, 0.0)]

var _p: Player
var _bat: MotionTrail
var _dash: Array[MotionTrail] = []
var _view: MotionTrail
var _running: bool = false
var _own: bool = false  ## this swing is drawn in your view
var _color: Color = Color.WHITE
var _since: float = 0.0  ## s since the trails were last fed


func bind(p: Player) -> void:
	_p = p


func _exit_tree() -> void:
	_stop()


func _process(delta: float) -> void:
	_since += delta
	if not _running and _p != null and _p.life.alive and _p.world_model.swing_age() < SWING_TIME:
		_start()


## One frame of the trails, `delta` s after the last (the checks call it directly).
func update(delta: float) -> void:
	if not _running:
		return
	var age: float = _p.world_model.swing_age()
	var gun: Node3D = _p.view_model.gun() if _own else _p.world_model.gun()
	if not _p.life.alive or gun == null or age == INF:
		_stop()
		return
	var tip: Node3D = gun.get_node(^"Muzzle") as Node3D
	# x along the barrel, the ribbon's UV.y = 0 edge at the tip.
	var edge := Transform3D(Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), tip.position + Vector3.BACK * BAT_WIDTH * 0.5)
	var swinging: bool = age < SWING_TIME
	if _own:
		_view.feed(_p.head.camera.global_transform.affine_inverse() * gun.global_transform * edge, delta, swinging)
	else:
		_bat.feed(gun.global_transform * edge, delta, swinging)
		for i: int in _dash.size():
			_dash[i].feed(_p.visuals.global_transform * Transform3D(Basis.IDENTITY, SHOULDERS[i]), delta, age < DASH_TIME)
	if age > DASH_TIME + DASH_LIFE:
		_stop()


func busy() -> bool:
	return _running


func color() -> Color:
	return _color


func bat_length() -> float:
	return _bat.length() if _bat != null else 0.0


func dash_length() -> float:
	return _dash[0].length() if not _dash.is_empty() else 0.0


func view_length() -> float:
	return _view.length() if _view != null else 0.0


func _start() -> void:
	_running = true
	_own = _p.input.is_local()
	_color = _p.visuals.body_color()
	if _own and _view == null:
		_view = MotionTrail.create(BAT_WIDTH * WeaponModel.view_scale("bat"), BAT_LIFE, _color, true, ViewModel.trail_material())
		_view.layers = ViewModel.VIEW_LAYER
		_view.extra_cull_margin = 16384.0  # its points are near the world's origin, not near you
		add_child(_view)
	elif not _own and _bat == null:
		_bat = MotionTrail.create(BAT_WIDTH, BAT_LIFE, _color, true)
		add_child(_bat)
		for i: int in SHOULDERS.size():
			_dash.append(MotionTrail.create(DASH_WIDTH, DASH_LIFE, _color))
			add_child(_dash[i])
	for t: MotionTrail in _all():
		t.restart()
		t.set_tint(_color)
	_since = 0.0
	RenderingServer.frame_pre_draw.connect(_on_pre_draw)


func _stop() -> void:
	if not _running:
		return
	_running = false
	RenderingServer.frame_pre_draw.disconnect(_on_pre_draw)
	for t: MotionTrail in _all():
		t.restart()


func _all() -> Array[MotionTrail]:
	var out: Array[MotionTrail] = []
	if _view != null:
		out.append(_view)
	if _bat != null:
		out.append(_bat)
	out.append_array(_dash)
	return out


func _on_pre_draw() -> void:
	update(_since)
	_since = 0.0
