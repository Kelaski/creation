class_name LinkBeams
extends Node3D
## Interlink's tether (docs/decisions/2026-12-05-ability-effects.md): a glowing gold cord from each
## Interlink user's chest to their partner's, seen by everyone, with beads of light running along
## it while the two are close enough to share damage and healing (the Interlink's reach) and dim and
## slow past it. A gold ring bursts round both as the link is made. The pairs come from the host
## (Combat.link_view, render-only); a cord shows only while its user's own rewound state still has
## the link on and both are alive, so it goes the moment the link breaks. The link being made also
## chimes ("link_made"). Made by Effects.

const COLOR: Color = Color(1.0, 0.78, 0.3)
const SHADER: Shader = preload("res://combat/link_beam.gdshader")
const RADIUS: float = 0.035
const CHEST: Vector3 = Vector3(0.0, 1.1, 0.0)
const FADE: float = 0.2  ## s a cord takes to come and go
const SHARE_FADE: float = 0.3  ## s it takes to brighten or dim as you cross the reach
const RING_TIME: float = 0.4
const G_RING: StringName = &"fx_link_ring"

var combat: Combat
## user id -> {"node": Node3D, "mat": ShaderMaterial, "strength": float, "sharing": float, "mate": int}
var _beams: Dictionary[int, Dictionary] = {}


func _init() -> void:
	# After every player is placed for the frame (RemoteView 50, TickInterpolator): read earlier, a
	# player is still where netfox's newest state has them on frames that ran a tick, and where
	# they were last drawn on frames that didn't, so the cord's ends jumped back and forth.
	process_priority = 100


func attach(c: Combat) -> void:
	combat = c
	if not c.link_view_changed.is_connected(_on_link_view_changed):
		c.link_view_changed.connect(_on_link_view_changed)


func _process(delta: float) -> void:
	if combat != null:
		update(delta)


## One frame of every cord (the checks call it directly).
func update(delta: float) -> void:
	for user: int in combat.link_view:
		if not _beams.has(user):
			_beams[user] = _make(user)
		_beams[user]["mate"] = combat.link_view[user]
	for user: int in _beams.keys():
		var b: Dictionary = _beams[user]
		var a: Player = combat.player_of(user)
		var m: Player = combat.player_of(int(b["mate"]))
		var on: bool = combat.link_view.get(user, 0) == int(b["mate"]) and a != null and m != null \
			and a.slots.link_on and a.life.alive and m.life.alive
		b["strength"] = move_toward(float(b["strength"]), 1.0 if on else 0.0, delta / FADE)
		var node: Node3D = b["node"]
		if float(b["strength"]) <= 0.0 and not on:
			if not combat.link_view.has(user):
				node.queue_free()
				_beams.erase(user)
			else:
				node.visible = false
			continue
		if a == null or m == null:
			node.visible = false
			continue
		var from: Vector3 = a.global_position + CHEST
		var to: Vector3 = m.global_position + CHEST
		var il := a.slots.active as InterlinkAbility
		var sharing: bool = il != null and a.global_position.distance_to(m.global_position) <= il.reach
		b["sharing"] = move_toward(float(b["sharing"]), 1.0 if sharing else 0.0, delta / SHARE_FADE)
		_place(node, from, to)
		var mat: ShaderMaterial = b["mat"]
		mat.set_shader_parameter(&"strength", b["strength"])
		mat.set_shader_parameter(&"sharing", b["sharing"])
		mat.set_shader_parameter(&"length_m", from.distance_to(to))


## The cord drawn for `user`'s link, or null.
func beam_of(user: int) -> Node3D:
	var b: Dictionary = _beams.get(user, {})
	return b.get("node") as Node3D


## How bright `user`'s cord is (0 gone .. 1 full) and how much it shows sharing (0 .. 1).
func strength_of(user: int) -> float:
	return float(_beams.get(user, {}).get("strength", 0.0))


func sharing_of(user: int) -> float:
	return float(_beams.get(user, {}).get("sharing", 0.0))


func _on_link_view_changed(user: int, mate: int) -> void:
	if mate == 0:
		return
	var own: bool = false
	for id: int in [user, mate]:
		var p: Player = combat.player_of(id)
		if p != null:
			_ring(p.global_position + CHEST)
			own = own or p.input.is_multiplayer_authority()
	var u: Player = combat.player_of(user)
	if own:
		Sfx.play("link_made")  # you, or your partner: in your head
	elif u != null:
		Sfx.play_at("link_made", u.global_position + Vector3.UP)


func _make(user: int) -> Dictionary:
	var root := Node3D.new()
	root.name = "Link%d" % user
	root.top_level = true
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = RADIUS
	c.bottom_radius = RADIUS
	c.height = 1.0
	c.radial_segments = 8
	c.rings = 1
	mi.mesh = c
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter(&"tint", COLOR)
	mat.set_shader_parameter(&"strength", 0.0)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The cylinder's +y (its UV.y = 1 end) toward the partner, along the root's -z.
	mi.rotation_degrees = Vector3(-90.0, 0.0, 0.0)
	mi.position = Vector3(0.0, 0.0, -0.5)
	root.add_child(mi)
	add_child(root)
	return {"node": root, "mat": mat, "strength": 0.0, "sharing": 1.0, "mate": 0}


func _place(node: Node3D, from: Vector3, to: Vector3) -> void:
	var d: Vector3 = to - from
	var dist: float = d.length()
	node.visible = dist > 0.05
	if not node.visible:
		return
	var dir: Vector3 = d / dist
	var up: Vector3 = Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT
	node.global_transform = Transform3D(Basis.looking_at(dir, up) * Basis.from_scale(Vector3(1.0, 1.0, dist)), from)


## A gold ring bursting round a player as the link is made.
func _ring(at: Vector3) -> void:
	var mi := MeshInstance3D.new()
	mi.name = "LinkRing"
	mi.add_to_group(G_RING)
	mi.top_level = true
	var torus := TorusMesh.new()
	torus.inner_radius = 0.44
	torus.outer_radius = 0.5
	torus.rings = 24
	torus.ring_segments = 6
	mi.mesh = torus
	var mat := StandardMaterial3D.new()  # its own: it fades
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = COLOR
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.global_position = at
	var t: Tween = mi.create_tween().set_parallel()
	t.tween_property(mi, "scale", Vector3.ONE * 2.4, RING_TIME).from(Vector3.ONE * 0.5).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.tween_property(mat, "albedo_color:a", 0.0, RING_TIME).set_ease(Tween.EASE_IN)
	t.chain().tween_callback(mi.queue_free)
