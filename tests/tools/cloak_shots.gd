extends MoveTestBase
## Screenshots of Hider's cloak (docs/decisions/2026-12-06-hider-cloak.md): another player seen
## from outside, plain, hidden standing still and hidden moving, then your own first-person view the
## same three ways. One PNG per shot into --out=<dir> (default user://cloak_shots). Needs a window
## and the real renderer (the blur uses screen-texture mipmaps):
##   <godot> --path . res://tests/tools/cloak_shots.tscn -- --out=<dir>

const HIDER: String = "res://abilities/active/hider.tres"

var _out: String = "user://cloak_shots"
var _cam: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1600, 900)
	await _place(Vector3(50, 0.05, 80))
	var p: Player = _p
	var s: AbilitySlots = p.slots
	p.set_physics_process(false)
	s.active = load(HIDER) as Ability
	p.weapon.weapon_id = "ar"
	# Seen from outside: another player's copy.
	p.input.set_multiplayer_authority(2)
	p.refresh_owner()
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	var at: Vector3 = p.global_position + Vector3(0, 1.0, 0)
	for view: Array in [["side", Vector3(2.6, 0.4, 2.6)], ["close", Vector3(1.1, 0.3, 1.3)]]:
		_look(at + (view[1] as Vector3), at)
		await _three_ways(p, "out_%s" % view[0])
	# First person: your own gun and hands.
	p.input.set_multiplayer_authority(1)
	p.refresh_owner()
	_cam.current = false
	p.view_model.fov_ease = 0.0
	p.view_model._process(0.0)
	await _three_ways(p, "fp")
	s.invis_t = 0.0
	_finish()


## Shots of `p` plain, hidden standing still and hidden moving (velocity only: physics is off).
func _three_ways(p: Player, label: String) -> void:
	p.slots.invis_t = 0.0
	p.velocity = Vector3.ZERO
	await _settle(p)
	await _shot(label + "_plain")
	p.slots.invis_t = 10.0
	await _settle(p)
	await _shot(label + "_hidden_still")
	p.velocity = Vector3(6, 0, 0)
	await _settle(p)
	await _shot(label + "_hidden_moving")


func _settle(p: Player) -> void:
	for i: int in 4:
		p.ability_visuals.update(DT)
		p.view_model._process(DT)
		await get_tree().process_frame


func _look(from: Vector3, to: Vector3) -> void:
	_cam.global_position = from
	_cam.look_at(to)


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
