class_name ScopeGlint
extends MeshInstance3D
## The flash at the front of a scoped gun (the sniper) that OTHER players see while its owner is
## scoped in: a star that faces the camera, brightest when you look down the scope's line (you are
## the one being aimed at), gone from the side or behind (scope_glint.gdshader). Built by
## WorldModel, which your own player never shows. Render-only: reads the weapon's view state
## (ads_t, reloading) and Life, writes nothing back.

const SHADER: Shader = preload("res://player/scope_glint.gdshader")
const FACE_MIN: float = 0.82  ## cos of the widest angle off the scope's axis that still glints (the shader's face_min)

var _weapon: PlayerWeapon
var _life: Life
var _aim: Callable  ## () -> Vector3: where the player looks


## How bright the glint is (0..1) for a viewer in direction `to_viewer` from the scope, which
## points along `forward` (the shader works it out the same way).
static func facing_strength(forward: Vector3, to_viewer: Vector3) -> float:
	return smoothstep(FACE_MIN, 1.0, forward.normalized().dot(to_viewer.normalized()))


func _init() -> void:
	name = "ScopeGlint"
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	mesh = q
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter(&"face_min", FACE_MIN)
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 4.0  # the shader grows the quad with distance
	visible = false


func setup(weapon: PlayerWeapon, life: Life, aim: Callable) -> void:
	_weapon = weapon
	_life = life
	_aim = aim


## Scoped in: alive, aimed past the share where the scope comes up, not reloading.
func should_show() -> bool:
	return _weapon != null and (_life == null or _life.alive) and _weapon.reloading <= 0.0 		and _weapon.ads_t > ViewModel.SCOPE_ON


func _process(_delta: float) -> void:
	visible = should_show()
	if visible and _aim.is_valid():
		var dir: Vector3 = (_aim.call() as Vector3).normalized()
		var up: Vector3 = Vector3.BACK if absf(dir.y) > 0.999 else Vector3.UP
		global_basis = Basis.looking_at(dir, up)
