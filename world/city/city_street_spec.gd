@tool
class_name CityStreetSpec
extends Resource
## One arena's street grid, read by CityStreets. Positions are XZ metres from the arena centre.
## Every setter emits `changed`, so an edited spec rebuilds its streets in the editor.

## Centre-line x of each north-south road (runs along z).
@export var x_roads: PackedFloat32Array = PackedFloat32Array():
	set(v):
		x_roads = v
		emit_changed()
## Centre-line z of each east-west road (runs along x).
@export var z_roads: PackedFloat32Array = PackedFloat32Array():
	set(v):
		z_roads = v
		emit_changed()
@export var road_width: float = 6.0:
	set(v):
		road_width = v
		emit_changed()
## Each side of a road, bevels included.
@export var sidewalk_width: float = 3.0:
	set(v):
		sidewalk_width = v
		emit_changed()
@export var curb_height: float = 0.15:
	set(v):
		curb_height = v
		emit_changed()
## Horizontal run of every curb bevel: atan(curb_height / bevel_run) must stay under 20 degrees.
@export var bevel_run: float = 0.45:
	set(v):
		bevel_run = v
		emit_changed()
## Roads, sidewalks and their end caps stay inside this circle; the band from here to the Floor
## radius is the rim (at least 10 m deep).
@export var street_radius: float = 0.0:
	set(v):
		street_radius = v
		emit_changed()
## (column, row) of the park block, as CityStreets.block_rect() indexes blocks.
@export var park_block: Vector2i = Vector2i.ZERO:
	set(v):
		park_block = v
		emit_changed()
@export var lamp_spacing: float = 28.0:
	set(v):
		lamp_spacing = v
		emit_changed()
## The arena border (the Floor radius, where ArenaBorder's ring stands). 0 = no border: rim ends
## keep their sidewalk caps at street_radius. Above 0, every rim end runs on with no cap through
## the rim band to the border (playable, with collision) and outer_length past it (visual only).
@export var border_radius: float = 0.0:
	set(v):
		border_radius = v
		emit_changed()
## How far past the border a rim road runs on (visual only, no collision), measured from the
## centre outward along the road's centre line.
@export var outer_length: float = 60.0:
	set(v):
		outer_length = v
		emit_changed()
