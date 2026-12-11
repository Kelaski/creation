class_name LanternLight
extends OmniLight3D
## A lamp post's light, standing inside its lantern. The post's own model (cage, tray, hood) would
## shadow most of the street from there, so the model draws on LANTERN_LAYER and this light takes
## no shadows from that layer: the lantern lights the street, and everything else (players, cars,
## walls) still casts its shadow. The sun shadows the post as before. Render-only.

## Render layer 11: lamp post models. Cameras and other lights see every layer.
const LANTERN_LAYER: int = 1 << 10

## The post's model, whose pieces move to LANTERN_LAYER.
@export var model: NodePath = ^"../Model"


func _ready() -> void:
	shadow_caster_mask &= ~LANTERN_LAYER
	var m: Node = get_node_or_null(model)
	if m == null:
		return
	for n: Node in m.find_children("*", "GeometryInstance3D", true, false):
		(n as GeometryInstance3D).layers = LANTERN_LAYER
