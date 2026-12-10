class_name BuildingLabels
extends RefCounted
## Rooms and open windows the building generators label (docs/decisions/2026-12-09-labeled-rooms-windows.md):
## lib.py room() / detail.py window_open() export LabelRoom* / LabelWindow* empties carrying their
## box size (and a window's outward normal) as extras; building_post_import turns them into
## Area3Ds on L_INTERIOR / L_WINDOW and marks the building's collision bodies META_ROOMS / META_WINDOWS. The
## motor asks them (MotorProbe.indoors, window_vault): static geometry, so replays match.
## Areas are skipped by ray and shape queries unless asked for, so shots and movement never meet them.

## Motor.L_INTERIOR / Motor.L_WINDOW, copied: building_post_import runs at import, where
## player/motor/motor.gd does not compile (tests/headless/interior_props_check asserts they match).
const L_INTERIOR: int = 256
const L_WINDOW: int = 512
const ROOM_PREFIX: String = "LabelRoom"
const WINDOW_PREFIX: String = "LabelWindow"
## On every collision body of a building whose rooms / windows are labeled: the motor uses those
## labels there, and the old shape guesses only where a building has none.
const META_ROOMS: StringName = &"labeled_rooms"
const META_WINDOWS: StringName = &"labeled_windows"
## On a label Area3D: its box size (local, axis-aligned in the building); on a window's also its outward normal (local, along x or z).
const META_SIZE: StringName = &"label_size"
const META_OUT: StringName = &"label_out"


## The Area3D for a label: a box of `size` (centered) at xf, on `layer`. out: a window's outward
## normal in the area's local space (ZERO for a room).
static func make_area(label_name: String, xf: Transform3D, size: Vector3, layer: int, out: Vector3 = Vector3.ZERO) -> Area3D:
	var a: Area3D = Area3D.new()
	a.name = label_name
	a.transform = xf
	a.collision_layer = layer
	a.collision_mask = 0
	a.monitoring = false
	a.monitorable = true  # queryable by the motor; no area watches these layers
	a.set_meta(META_SIZE, size)
	if out != Vector3.ZERO:
		a.set_meta(META_OUT, out)
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Box"
	var box: BoxShape3D = BoxShape3D.new()
	box.size = size
	cs.shape = box
	a.add_child(cs)
	return a
