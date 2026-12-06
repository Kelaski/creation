class_name Cloak
extends RefCounted
## Hider's cloak (docs/decisions/2026-12-06-hider-cloak.md): every mesh of a hidden player, and of
## the gun they hold, drawn with a cloak material (cloak.gdshader, or view_cloak.gdshader for your
## own gun) instead of its own, so it shows only a bent, blurred copy of what is behind it.
## Render-only: it swaps materials and remembers each mesh's own, nothing rewound.

const SHADER: Shader = preload("res://player/cloak.gdshader")
const VIEW_SHADER: Shader = preload("res://player/view_cloak.gdshader")
const _OWN: StringName = &"cloak_own_material"  ## meta: the mesh's own material_override while cloaked


## A new cloak material: for another player's body (view false), or your own gun and hands.
static func material(view: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = VIEW_SHADER if view else SHADER
	return m


## Draws every mesh under `root` (but those in `skip`) with `mat`. Call every frame while cloaked:
## a mesh added since (a rebuilt gun, an ability prop) is covered too.
static func cover(root: Node, mat: Material, skip: Array[Node] = []) -> void:
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if g in skip or g.material_override == mat:
			continue
		g.set_meta(_OWN, g.material_override)
		g.material_override = mat


## Gives every mesh under `root` its own material back.
static func uncover(root: Node) -> void:
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if g.has_meta(_OWN):
			g.material_override = g.get_meta(_OWN) as Material
			g.remove_meta(_OWN)


## `g`'s own material_override, cloaked or not.
static func own_material(g: GeometryInstance3D) -> Material:
	return g.get_meta(_OWN) as Material if g.has_meta(_OWN) else g.material_override


## Sets `g`'s own material_override: kept aside while it is cloaked, put on now otherwise.
static func set_own_material(g: GeometryInstance3D, m: Material) -> void:
	if g.has_meta(_OWN):
		g.set_meta(_OWN, m)
	else:
		g.material_override = m
