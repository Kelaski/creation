class_name NameTags
extends Node
## Name tags over other players (docs/decisions/2026-12-03-player-colors.md). A tag shows while your
## crosshair is on that player and nothing blocks the view; in a team mode, teammates' tags show
## whenever they are in view. Each tag is a Label3D under the player's Visuals, so it hides with the
## body (dead, your own player). Render-only: read from what is drawn, never part of rollback.

const TAG_NAME: StringName = &"NameTag"

@export var max_distance: float = 80.0
@export var aim_radius: float = 0.6  ## m from the line of sight to the body's axis that counts as aimed
@export var linger: float = 0.25  ## s a tag stays up after the crosshair leaves
@export var tag_height: float = 2.25  ## m above the player's feet
@export var font_size: int = 40  ## at 100% of GameSettings.name_tag_size
@export var outline_size: int = 12

var combat: Combat
var _me: Player
var _shown: Dictionary[Player, float] = {}  ## player -> seconds left on screen
var _query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, Motor.MASK_FULL)  ## one for every look
var _hit := PhysicsIntersectRayResult3D.new()


func bind(me: Player, c: Combat) -> void:
	_me = me
	_query.exclude = [me.get_rid()]
	combat = c


func _process(delta: float) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null or not is_instance_valid(_me):
		return
	var from: Vector3 = cam.global_position
	var fwd: Vector3 = -cam.global_basis.z
	var aimed: Player = null
	var aimed_along: float = INF
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p == null or p == _me:
			continue
		var tag: Label3D = _tag_of(p)
		if not p.visuals.visible or p.visuals.opacity() < 0.99:  # dead, or Hider: never give them away
			tag.visible = false
			continue
		var feet: Vector3 = p.visuals.global_position
		var along: float = _aim_distance(from, fwd, feet)
		if along < aimed_along and _clear(from, feet + Vector3.UP * 1.0):
			aimed = p
			aimed_along = along
		elif _teammate(p) and _in_view(cam, feet) and _clear(from, feet + Vector3.UP * 1.6):
			_shown[p] = linger
	if aimed != null:
		_shown[aimed] = linger
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p == null or p == _me:
			continue
		var left: float = _shown.get(p, 0.0)
		var tag: Label3D = _tag_of(p)
		if not p.visuals.visible or p.visuals.opacity() < 0.99:
			left = 0.0
		tag.visible = left > 0.0
		tag.modulate.a = clampf(left / linger * 2.0, 0.0, 1.0)
		if left > 0.0:
			_shown[p] = left - delta
		else:
			_shown.erase(p)
		if tag.visible:
			_style(tag, p)


## How far along the line of sight `feet`'s body is when the line passes within aim_radius of its
## axis (INF when it doesn't, or is too far).
func _aim_distance(from: Vector3, fwd: Vector3, feet: Vector3) -> float:
	var best: float = INF
	for h: float in [0.3, 0.9, 1.5]:
		var c: Vector3 = feet + Vector3.UP * h
		var t: float = (c - from).dot(fwd)
		if t <= 0.0 or t > max_distance:
			continue
		if (from + fwd * t).distance_to(c) <= aim_radius:
			best = minf(best, t)
	return best


func _clear(from: Vector3, to: Vector3) -> bool:
	_query.from = from
	_query.to = to
	return not _me.get_world_3d().direct_space_state.intersect_ray_into(_query, _hit)


func _in_view(cam: Camera3D, feet: Vector3) -> bool:
	var head: Vector3 = feet + Vector3.UP * 1.6
	return not cam.is_position_behind(head) and cam.global_position.distance_to(head) <= max_distance \
			and get_viewport().get_visible_rect().has_point(cam.unproject_position(head))


func _teammate(p: Player) -> bool:
	if combat == null:
		return false
	var me_id: int = combat.id_of(_me)
	var id: int = combat.id_of(p)
	return id != me_id and combat.rules.team_of(id) == combat.rules.team_of(me_id)


func _tag_of(p: Player) -> Label3D:
	var tag := p.visuals.get_node_or_null(NodePath(TAG_NAME)) as Label3D
	if tag != null:
		return tag
	tag = Label3D.new()
	tag.name = TAG_NAME
	tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	tag.fixed_size = true
	tag.pixel_size = 0.0007
	tag.outline_modulate = GameTheme.BG
	tag.position = Vector3.UP * tag_height
	tag.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tag.visible = false
	p.visuals.add_child(tag)
	return tag


func _style(tag: Label3D, p: Player) -> void:
	var id: int = p.input.get_multiplayer_authority()
	tag.text = PlayerNames.display_name(id)
	tag.font_size = roundi(font_size * GameSettings.name_tag_size)
	tag.outline_size = roundi(outline_size * GameSettings.name_tag_size)
	var c: Color = p.body_color()
	tag.modulate = Color(c.lightened(0.35), tag.modulate.a)
