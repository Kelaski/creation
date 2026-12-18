extends Node
## Paved lots off the street (CityStreetSpec.asphalt_pads / concrete_pads): the forecourts, aprons,
## walks and alleys that tie a building to its street, so none stands on bare lawn behind a curb.
## - CityStreets builds one flat quad per pad at road height and a collision box for it on the
##   Pads body (Motor.L_SOLID), and reports them through pad_rects();
## - no pad overlaps a road, a sidewalk or another pad, and every pad lies inside the border;
## - on the small arena every building in FRONTED has paving against its footprint, and a pad that
##   meets no road, sidewalk, building or other pad (an island of paving in the grass) fails.
## - street furniture (Props children over a sidewalk) stands on the sidewalk's flat top.
## The negative: a spec with a pad laid across a road is caught.
##   tests/tools/run_headless.sh street_pads_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
## The diner's front is the sidewalk's edge: it needs no pad.
const FRONTED: PackedStringArray = ["FireStation", "GasStation", "Laundromat", "Cinema", "Motel"]
const TOUCH: float = 0.12
const FURNITURE: PackedStringArray = ["bench", "bench_b", "news_box", "hydrant", "hydrant_b", "trash_can", "bus_stop", "street_lamp", "yield_sign"]

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(100.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var streets: CityStreets = arena.get_node(^"Streets") as CityStreets
	var pads: Array[Rect2] = streets.pad_rects()
	_check(pads.size() >= 5, "the small arena has paved lots (%d)" % pads.size())
	var body: StaticBody3D = streets.get_node_or_null(^"Generated/Pads") as StaticBody3D
	_check(body != null and body.collision_layer == Motor.L_SOLID and body.collision_mask == 0, "the pads have one solid body (Motor.L_SOLID, mask 0)")
	_check(body != null and body.get_child_count() == pads.size(), "one collision box per pad (%d of %d)" % [body.get_child_count() if body != null else 0, pads.size()])
	var tris: int = 0
	for n: Node in streets.get_node(^"Generated").get_children():
		if n is MeshInstance3D and String(n.name).begins_with("Pads"):
			var mi: MeshInstance3D = n as MeshInstance3D
			tris += mi.mesh.get_faces().size() / 3
			var box: AABB = mi.global_transform * mi.get_aabb()
			_check(absf(box.end.y - StreetMeshes.ROAD_TOP) < 0.001 and box.size.y < 0.001, "%s lies flat at road height (%.3f)" % [n.name, box.end.y])
	_check(tris == pads.size() * 2, "one flat quad per pad (%d triangles for %d pads)" % [tris, pads.size()])
	var roads: Array[Rect2] = streets.road_rects()
	var walks: Array[Rect2] = streets.sidewalk_rects()
	var border: float = streets.spec.border_radius
	var feet: Array[Rect2] = []
	for name_: String in FRONTED:
		var b: Building = arena.get_node(NodePath("Buildings/" + name_)) as Building
		var foot: Rect2 = _bounds(b.footprint())
		feet.append(foot)
		var fronted: bool = false
		for p: Rect2 in pads:
			fronted = fronted or p.grow(TOUCH).intersects(foot)
		_check(fronted, "%s has paving against it" % name_)
	for i: int in pads.size():
		var p: Rect2 = pads[i]
		var tag: String = "pad %d (%.1f, %.1f, %.1f x %.1f)" % [i, p.position.x, p.position.y, p.size.x, p.size.y]
		_check(_clear_of(p, roads) and _clear_of(p, walks), "%s overlaps no road or sidewalk" % tag)
		var alone: bool = true
		for j: int in pads.size():
			if j != i:
				alone = alone and not p.grow(-0.005).intersects(pads[j])
		_check(alone, "%s overlaps no other pad" % tag)
		var far: float = 0.0
		for c: Vector2 in [p.position, p.end, Vector2(p.end.x, p.position.y), Vector2(p.position.x, p.end.y)]:
			far = maxf(far, c.length())
		_check(far < border, "%s lies inside the border (%.1f of %.1f m)" % [tag, far, border])
		var tied: bool = false
		for r: Rect2 in roads + walks + feet:
			tied = tied or p.grow(TOUCH).intersects(r)
		for j: int in pads.size():
			tied = tied or (j != i and p.grow(TOUCH).intersects(pads[j]))
		_check(tied, "%s meets a road, sidewalk, building or pad" % tag)
	# Street furniture stands on its pavement: a prop whose origin is over a sidewalk sits at the
	# sidewalk's top (not sunk to the Floor), and on its flat part, not on a curb bevel.
	var flat_top: float = streets.spec.curb_height
	var on_walk: int = 0
	for n: Node in arena.get_node(^"Props").get_children():
		var pos: Vector3 = (n as Node3D).global_position
		var q: Vector2 = Vector2(pos.x, pos.z)
		if not streets.is_on_sidewalk(q) or not FURNITURE.has((n.scene_file_path as String).get_file().get_basename()):
			continue  # the wrecks lie across roads and curbs on purpose
		on_walk += 1
		var h: float = streets.surface_height(q)
		_check(absf(h - flat_top) < 0.005, "%s stands on the flat of the sidewalk, not its bevel (surface %.3f)" % [n.name, h])
		_check(absf(pos.y - h) < 0.011, "%s stands on the sidewalk (y %.3f, surface %.3f)" % [n.name, pos.y, h])
	_check(on_walk >= 10, "street furniture stands on the sidewalks (%d props)" % on_walk)
	# The negative: a pad across Main Street is caught by the overlap rule.
	var bad: Rect2 = Rect2(10.0, -2.0, 4.0, 4.0)
	_check(not _clear_of(bad, roads), "negative: a pad laid across the road is caught")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _clear_of(p: Rect2, others: Array[Rect2]) -> bool:
	for r: Rect2 in others:
		if p.grow(-0.005).intersects(r):
			return false
	return true


func _bounds(poly: PackedVector2Array) -> Rect2:
	var r: Rect2 = Rect2(poly[0], Vector2.ZERO)
	for v: Vector2 in poly:
		r = r.expand(v)
	return r
