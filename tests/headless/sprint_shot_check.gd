extends MoveTestBase
## Firing while your gun is lowered for a sprint: the shot is drawn leaving the barrel where the gun
## is held up at the hip, not from the lowered barrel at the bottom left of the screen
## (docs/decisions/2026-12-14-view-model-hold.md). Every gun: the grenade's model where it spawns,
## the others' tracers in their first frame.
##   tests/tools/run_headless.sh sprint_shot_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl"]
const OFF_MAX: float = 0.03  ## the most the start may sit off the raised barrel (share of the screen's height)

var _vm: ViewModel
var _cam: Camera3D
var _proj: Projectiles
var _fx: Effects


func _ready() -> void:
	await _setup()
	var combat := Combat.new()
	combat.name = "Combat"
	add_child(combat)
	_proj = Projectiles.new()
	_proj.name = "Projectiles"
	_proj.combat = combat
	_proj.now_tick = func() -> int: return 0
	add_child(_proj)
	_p.input.set_multiplayer_authority(1)
	combat.register(_p)
	_fx = Effects.new()
	_fx.name = "Effects"
	_fx.combat = combat
	add_child(_fx)
	_fx.set_process(false)
	_p.head.setup(_p, true)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_cam = _p.head.camera
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	for i: int in IDS.size():
		_shoot(IDS[i], i + 1)
	_finish()


func _shoot(id: String, gid: int) -> void:
	_p.weapon.weapon_id = id
	_run(false)
	var up: Vector2 = _on_screen(_p.shot_from())
	_run(true)
	_check(_vm.chest_weight() > 0.99, "%s: lowered by the sprint" % id)
	var low: Vector2 = _on_screen(_p.shot_from())
	_check(low.distance_to(up) > OFF_MAX * 2.0, "%s: the lowered barrel shows elsewhere (%.2f)" % [id, low.distance_to(up)])
	_p.input.fire_held = true
	var from: Vector3
	if id == "gl":
		_proj.spawn_grenade(gid, 1, _p.motor.eye_position(), _p.motor.aim_dir() * 25.0)
		from = (_proj.get_node("Grenade%d" % gid) as Grenade).model_position()
	else:
		_p.events.fired.emit(id)
		_fx._fly_tracers(0.0)
		from = _fx._tracers.back().anchor
		_fx._fly_tracers(10.0)  # landed
		_fx._fly_tracers(10.0)  # gone
	var off: float = _on_screen(from).distance_to(up)
	_check(off <= OFF_MAX, "%s: a shot out of a sprint starts at the raised barrel (%.3f of the screen's height off)" % [id, off])
	_p.input.fire_held = false
	_run(false)


## A second and a half standing or sprinting.
func _run(sprint: bool) -> void:
	_p.velocity = Vector3(0, 0, -7.4) if sprint else Vector3.ZERO
	_p.motor.sprinting = sprint
	_p.motor._on_floor = true
	for f: int in 90:
		_vm._process(DT)


## Where a world point shows, in shares of the screen's height.
func _on_screen(at: Vector3) -> Vector2:
	return _cam.unproject_position(at) / _cam.get_viewport().get_visible_rect().size.y
