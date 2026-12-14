@tool
class_name CityStreetSpec
extends Resource
## One arena's street grid, read by CityStreets. Positions are XZ meters from the arena center.
## Every setter emits `changed`, so an edited spec rebuilds its streets in the editor.

## Radius (m) of the ring road at every four-way crossing: the crossing becomes a roundabout, its
## sidewalk corners cut back to this circle with the curb following it. 0 keeps plain crossings.
@export var roundabout_radius: float = 0.0:
	set(v):
		roundabout_radius = v
		emit_changed()
## Radius (m) of a roundabout's center island (the map places what stands on it): the ring's inner
## edge line is painted just outside it.
@export var roundabout_island_radius: float = 0.0:
	set(v):
		roundabout_island_radius = v
		emit_changed()

## Center-line x of each north-south road (runs along z).
@export var x_roads: PackedFloat32Array = PackedFloat32Array():
	set(v):
		x_roads = v
		emit_changed()
## Center-line z of each east-west road (runs along x).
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
## Paved lots off the street, each an XZ rect (x, z, width, depth) laid flat at road height with
## collision: forecourts and alleys in the road's asphalt...
@export var asphalt_pads: Array[Rect2] = []:
	set(v):
		asphalt_pads = v
		emit_changed()
## ...and aprons, walks and plazas in the sidewalk's paving. No pad may overlap a road, a sidewalk
## or another pad (street_pads_check).
@export var concrete_pads: Array[Rect2] = []:
	set(v):
		concrete_pads = v
		emit_changed()
## How far past the border a rim road runs on (visual only, no collision), measured from the
## center outward along the road's center line.
@export var outer_length: float = 60.0:
	set(v):
		outer_length = v
		emit_changed()
