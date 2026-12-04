class_name Arena
extends Node3D
## A thin marker for an arena map's root: nothing but a per-arena tuning field. Instantiating an
## arena scene returns an Arena-typed node (NetTestMap and the others built on it), and the
## Inspector shows min_zone_dist so designers can tune it per map.

## The map sizes a lobby can pick (Lobby.set_map) and NetTestMap.ARENA_SCENES's keys, in that
## order. It lives here, on a script with no preloads, so the Lobby autoload can check a size
## without loading NetTestMap (and with it the player and every arena scene).
const MAP_SIZES: PackedStringArray = ["small", "medium", "large"]

## Zones this far apart at least (m): TagMatch.min_zone_dist, set from here per map.
@export var min_zone_dist: float = 10.0


## How far the round floor reaches from the origin (m): the minimap's picture covers it.
func map_radius() -> float:
	var floor_node := get_node_or_null(^"Floor") as CSGCylinder3D
	return floor_node.radius if floor_node != null else 0.0
