class_name AbilityModel
extends RefCounted
## The ability props (docs/decisions/2026-12-04-ability-models.md), built in Blender by
## assets/source/abilities/abilities_py/abilities.py: the grapple hook (origin at the rope eye,
## claws along -Z), the UAV drone (Rotor0..3 spun about y, a Light empty), the Magnet's horseshoe
## magnet (origin in the grip, poles along -Z) and the Rocket Jump pack (origin where it sits on
## the back, rockets out along +Z, Nozzle0/1 empties at the nozzle mouths).

const IDS: Array[String] = ["hook", "uav", "magnet", "rocket_pack"]
const DIR: String = "res://assets/models/abilities/"

static var _scenes: Dictionary = {}


## A new model for `id`, shadows off (small props: their shadows only flicker).
static func build(id: String) -> Node3D:
	if not _scenes.has(id):
		_scenes[id] = load(DIR + id + ".glb") as PackedScene
	var scene := _scenes[id] as PackedScene
	var root: Node3D = scene.instantiate() as Node3D if scene != null else Node3D.new()
	root.name = "Ability_" + id
	for n: Node in root.find_children("*", "GeometryInstance3D", true, false):
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return root
