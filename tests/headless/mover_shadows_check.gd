extends MoveTestBase
## Shadow quality Low at night: bodies, ragdolls and blood cast no shadow while the street lamps are lit
## (MoverShadows), everything that stands still keeps its own, and by day or on Medium nothing changes.
##   tests/tools/run_headless.sh mover_shadows_check

const ON := GeometryInstance3D.SHADOW_CASTING_SETTING_ON
const OFF := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

var _tod: ArenaTimeOfDay


func _ready() -> void:
	await _setup()
	add_child((load("res://maps/arena_small_01.tscn") as PackedScene).instantiate())  # its lamps and its time of day
	var combat := Combat.new()
	combat.name = "Combat"
	add_child(combat)
	var victim := PLAYER_SCENE.instantiate() as Player
	victim.name = "2"
	add_child(victim)
	victim.input.set_multiplayer_authority(2)
	_p.input.set_multiplayer_authority(1)
	combat.register(_p)
	combat.register(victim)
	victim.global_position = Vector3(50, 0.05, 74)
	for i: int in 5:
		await get_tree().physics_frame
	_tod = find_children("*", "ArenaTimeOfDay", true, false)[0] as ArenaTimeOfDay
	GameSettings.reset()
	var still: Dictionary[Node, int] = {}
	for g: Node in _tod.get_parent().find_children("*", "GeometryInstance3D", true, false):
		still[g] = (g as GeometryInstance3D).cast_shadow
	var lamps: int = _lamps()
	var body: MeshInstance3D = victim.visuals.body_mesh()
	var blood := combat.ragdolls.gore.get_node(^"Drops") as GeometryInstance3D
	_light("night", 1)
	_check(body.cast_shadow == ON and blood.cast_shadow == ON, "Medium at night: bodies and blood cast shadows")
	_light("night", 0)
	_check(body.cast_shadow == OFF and blood.cast_shadow == OFF, "Low at night: neither does")
	_check(still.keys().all(func(g: Node) -> bool: return (g as GeometryInstance3D).cast_shadow == still[g]), "walls and props cast what they did")
	_check(lamps > 0 and _lamps() == lamps, "and every lamp still casts them (%d)" % _lamps())
	combat._kill(combat.id_of(victim), combat.id_of(_p), "ar", false)
	await get_tree().physics_frame
	var fallen: Ragdoll = combat.ragdolls.body_of(combat.id_of(victim))
	_check(fallen != null and fallen.body_mesh.cast_shadow == OFF, "nor does a body that falls then")
	_light("day", 0)
	_check(body.cast_shadow == ON and blood.cast_shadow == ON and fallen.body_mesh.cast_shadow == ON, "Low by day: they all do")
	victim.visuals._set_shadow(false)
	_light("night", 0)
	_light("day", 0)
	_check(body.cast_shadow == OFF, "a cloaked body never gets its shadow back from this")
	victim.visuals._set_shadow(true)
	_check(body.cast_shadow == ON, "only from losing its cloak")
	GameSettings.reset()
	_finish()


func _light(preset: String, shadows: int) -> void:
	_tod.use_preset(preset)
	GameSettings.shadows = shadows
	GameSettings.apply_video()


func _lamps() -> int:
	return _tod.get_parent().find_children("*", "OmniLight3D", true, false).filter(func(l: Light3D) -> bool: return l.shadow_enabled).size()
