class_name MotionTrail
extends Trail3D
## A soft ribbon left behind something fast: the bat, a dash, Warp, a grenade
## (docs/decisions/2026-12-18-motion-trails.md). Whoever moves the thing calls feed() once a frame with
## where it is drawn; the points in between are put on a curve, so a fast arc stays round at any frame
## rate. Drawn only: no game state. Trail3D's own lifetime mode takes one point a frame, hence the
## length limit, kept here to what was covered in the last `life` seconds.

const SHADER: Shader = preload("res://combat/motion_trail.gdshader")
const SPACING: float = 0.08  ## m between the points put in
const MAX_POINTS: int = 24  ## put in one frame
const MAX_JUMP: float = 4.0  ## m in one frame: more is a teleport, which starts the trail over
const CORNER: float = 0.0  ## cos of the turn in one frame past which it starts over straight: bends up to 90 degrees are rounded

var life: float = 0.15  ## s a piece of it lasts

var _mat: ShaderMaterial
var _fed: bool = false
var _last: Transform3D
var _heading: Vector3 = Vector3.ZERO  ## the way it was going at _last
var _chord: Vector3 = Vector3.ZERO  ## straight from the pose before _last to _last
var _steps: PackedVector2Array = []  ## the last frames: (m covered, s taken)
var _length: float = 0.0


## `flat`: the ribbon lies along the fed pose's x axis (a blade); otherwise it faces the camera.
## `material`: instead of its own (the first-person bat's, ViewModel.trail_material).
static func create(ribbon_width: float, seconds: float, tint: Color, flat: bool = false, mat: ShaderMaterial = null) -> MotionTrail:
	var t := MotionTrail.new()
	t.life = seconds
	t.top_level = true
	t.visible = false
	t.limit_mode = LIMIT_MODE_MAX_LENGTH
	t.max_length = 0.01
	t.min_section_length = SPACING * 0.5
	t.mesh_alignment = MESH_ALIGNMENT_LOCAL if flat else MESH_ALIGNMENT_BILLBOARD
	t.tiling_mode = TILING_MODE_STRETCH
	t.width = ribbon_width
	t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = SHADER
		mat.set_shader_parameter(&"blade", 1.0 if flat else 0.0)
	t._mat = mat
	t.material_mode = MATERIAL_MODE_CUSTOM
	t.material = mat
	t.set_tint(tint)
	return t


func set_tint(c: Color) -> void:
	_mat.set_shader_parameter(&"tint", c)


## 1: as made, 0: gone (Warp's streak fades in place).
func set_strength(s: float) -> void:
	_mat.set_shader_parameter(&"strength", s)


## Its length now (m).
func length() -> float:
	return _length


## Forgets everything behind it.
func restart() -> void:
	_fed = false
	_heading = Vector3.ZERO
	_chord = Vector3.ZERO
	_steps.clear()
	_length = 0.0
	visible = false


## One frame: the thing is at `pose` now, `delta` s after the last call. Not `on`: what is drawn runs out.
func feed(pose: Transform3D, delta: float, on: bool = true) -> void:
	var gone: float = pose.origin.distance_to(_last.origin)
	if not _fed or gone > MAX_JUMP:
		restart()
		_fed = true
		_last = pose
		global_transform = pose
		clear()
		return
	var moved: float = _lay(pose, gone) if on and gone > 0.001 else 0.0
	_last = pose
	_steps.append(Vector2(moved, delta))
	var age: float = 0.0
	_length = 0.0
	for i: int in range(_steps.size() - 1, -1, -1):
		if age >= life:
			_steps = _steps.slice(i + 1)
			break
		age += _steps[i].y
		_length += _steps[i].x
	max_length = maxf(_length, 0.01)
	visible = _length > 0.02


## The whole trail at once, straight from `from` to `to`; it stays as it is.
func lay_line(from: Vector3, to: Vector3) -> void:
	restart()
	global_transform = Transform3D(Basis.IDENTITY, from)
	clear()
	force_update_transform()
	_last = global_transform
	_length = _lay(Transform3D(Basis.IDENTITY, to), from.distance_to(to))
	max_length = _length
	visible = true


## Puts the points from the last pose to `pose` in; how far that was along the curve.
func _lay(pose: Transform3D, gone: float) -> float:
	max_length = _length + gone * 2.0  # room for this frame: Trail3D trims at every point
	var n: int = clampi(ceili(gone / SPACING), 1, MAX_POINTS)
	var from: Quaternion = _last.basis.get_rotation_quaternion()
	var to: Quaternion = pose.basis.get_rotation_quaternion()
	var chord: Vector3 = (pose.origin - _last.origin).normalized()
	var after: Vector3 = heading(_chord, chord)
	var leave: Vector3 = _heading if _heading.dot(chord) > CORNER else chord
	var moved: float = 0.0
	var before: Vector3 = _last.origin
	for i: int in range(1, n + 1):
		var f: float = float(i) / float(n)
		var at: Vector3 = between(_last.origin, pose.origin, leave, after, f)
		moved += before.distance_to(at)
		before = at
		global_transform = Transform3D(Basis(from.slerp(to, f)), at)
		force_update_transform()
	_heading = after
	_chord = chord
	return moved


## `f` of the way from `a` to `b`, leaving `a` along `leave` and arriving along `arrive` (Hermite).
static func between(a: Vector3, b: Vector3, leave: Vector3, arrive: Vector3, f: float) -> Vector3:
	var d: float = a.distance_to(b)
	var f2: float = f * f
	var f3: float = f2 * f
	return a * (2.0 * f3 - 3.0 * f2 + 1.0) + leave * d * (f3 - 2.0 * f2 + f) + b * (3.0 * f2 - 2.0 * f3) + arrive * d * (f3 - f2)


## The way it is going at the end of `chord`, if it keeps turning as it did from the one `before`.
static func heading(before: Vector3, chord: Vector3) -> Vector3:
	return before.slerp(chord, 1.5).normalized() if before.dot(chord) > CORNER else chord
