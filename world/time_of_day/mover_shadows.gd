class_name MoverShadows
extends RefCounted
## Who of the moving things (bodies, ragdolls, blood in the air) casts a shadow now. Each one that moves
## near a lamp makes it draw the shadows of every wall and prop around it again, the biggest cost of a
## frame at night. So with Shadow quality on Low they cast none while the street lamps are lit; walls and
## props always keep theirs, so Low never lights up a dark corner
## (docs/decisions/2026-12-17-low-night-shadows.md). Render-only.

const GROUP: StringName = &"mover_shadow"
const _WANTED: StringName = &"casts"

static var lamps_lit: bool = false  ## set by ArenaTimeOfDay


static func allowed() -> bool:
	return GameSettings.shadows > 0 or not lamps_lit


## `g` is a mover that casts a shadow (or not: a cloaked body) whenever movers may.
static func want(g: GeometryInstance3D, on: bool) -> void:
	g.set_meta(_WANTED, on)
	g.add_to_group(GROUP)
	_apply(g)


## After lamps_lit or the shadow quality changed.
static func refresh(tree: SceneTree) -> void:
	for n: Node in tree.get_nodes_in_group(GROUP):
		_apply(n as GeometryInstance3D)


static func _apply(g: GeometryInstance3D) -> void:
	var to: GeometryInstance3D.ShadowCastingSetting = GeometryInstance3D.SHADOW_CASTING_SETTING_ON \
			if bool(g.get_meta(_WANTED)) and allowed() else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if g.cast_shadow != to:
		g.cast_shadow = to
