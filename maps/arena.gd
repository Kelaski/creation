class_name Arena
extends Node3D
## A thin marker for an arena map's root: nothing but a per-arena tuning field. Instantiating an
## arena scene returns an Arena-typed node (NetTestMap and the others built on it), and the
## Inspector shows min_zone_dist so designers can tune it per map.

## Zones this far apart at least (m): TagMatch.min_zone_dist, set from here per map.
@export var min_zone_dist: float = 10.0
