extends Node
## The Building contract on the test block: collision layers by name prefix, stair route, roof
## exit, footprint, roof height, sign label, and the open vs boarded window; then every building
## scene's sign carrier (_sign_carriers); then the frame check on every detailed building of the
## small arena (_proud_frames: no frame, sill, lintel or architrave sunk into its wall).
##   tests/tools/run_headless.sh building_contract_check

const BLOCK_SCENE: String = "res://props/buildings/test_block.tscn"
const TOL: float = 0.1
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const PROUD_MIN: float = 0.01  ## a frame, sill, lintel or architrave front stands at least this proud
const PROUD_STEP: float = 0.05  ## ray spacing over each recorded front
const PROUD_INSET: float = 0.012  ## rays kept this far inside the front's edges
const PROUD_RAY_FROM: float = 0.4  ## rays start this far out from the wall face

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var scene: PackedScene = load(BLOCK_SCENE) as PackedScene
	_check(scene != null, "test_block.tscn loads")
	if scene == null:
		_finish()
		return
	var b: Building = scene.instantiate() as Building
	_check(b != null, "root is a Building")
	if b == null:
		_finish()
		return
	b.position = Vector3(20.0, 0.0, -30.0)  # off the origin: the answers are world-space
	add_child(b)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_layers(b)
	_stairs(b)
	_footprint(b)
	_sign(b)
	_windows(b)
	b.queue_free()
	await get_tree().physics_frame
	await _sign_carriers()
	await _proud_frames()
	await _clutter_bodies()
	_placeholder_negative()
	_finish()


## Solid clutter (task CC): every roster building's roof and yard pieces that are 0.5 m or more in
## their largest dimension, or that a player expects to block, carry one convex collision body
## each, named ClutterCol_<piece>_<n> (L_WALL) or FloorClutterCol_<piece>_<n> (a rubble mound's
## walkable top, L_FLOOR), mask 0, flagged no_wallrun by the street props' size rule (under
## WALLRUN_MIN_HEIGHT tall or under WALLRUN_MIN_WIDTH wide). The set per building is exactly
## CLUTTER_BODIES: a piece that loses or gains collision fails.
const BUILDING_IMPORT: String = "res://assets/models/buildings/building_post_import.gd"
## The clutter hung overhead (bottom 2.2 m or more over the surface under it): out of the footprint.
const CLUTTER_OVERHEAD: Dictionary[String, Array] = {
	"school": ["ClutterCol_WindowAC_1", "ClutterCol_WindowAC_2", "ClutterCol_Chimney_1",
		"ClutterCol_Condenser_1", "ClutterCol_RoofAC_1", "ClutterCol_Dish_1"],
	"library": ["ClutterCol_RoofAC_1"],
	"arcade": ["ClutterCol_WallAC_1", "ClutterCol_WallAC_2"],
	"corner_store": [], "house_north": [], "bungalow": [], "fire_station": [], "motel": [], "gas_station": ["ClutterCol_WindowAC_1"], "laundromat": ["ClutterCol_WindowAC_1", "ClutterCol_WindowAC_2"], "diner": ["ClutterCol_WindowAC_1"],
	"dome_depot": ["ClutterCol_Canopy_1", "ClutterCol_Canopy_2", "ClutterCol_Canopy_3"],
	"planetarium_dome": ["ClutterCol_Hood_1", "ClutterCol_Hood_2"], "round_bun": ["ClutterCol_DoorHood_1"],
}
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0
const CLUTTER_BODIES: Dictionary[String, Array] = {
	"school": ["ClutterCol_WindowAC_1", "ClutterCol_WindowAC_2", "ClutterCol_Chimney_1",
		"ClutterCol_Condenser_1", "ClutterCol_RoofAC_1", "ClutterCol_Dish_1", "ClutterCol_WaterTank_1",
		"FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3", "FloorClutterCol_Rubble_4",
		"FloorClutterCol_Rubble_5", "ClutterCol_DecoDoor_1", "ClutterCol_DecoDoor_2", "ClutterCol_DecoDoor_3"],  # the hanging door and the two leaning leaves
	"library": ["ClutterCol_Urn_1", "ClutterCol_Urn_2", "ClutterCol_RoofAC_1", "FloorClutterCol_Rubble_1"],
	"arcade": ["ClutterCol_TrashBags_1", "ClutterCol_WallAC_1", "ClutterCol_WallAC_2", "ClutterCol_RoofAC_1",
		"ClutterCol_RoofDuct_1", "ClutterCol_RoofVent_1", "ClutterCol_RoofVent_2", "ClutterCol_RoofVent_3",
		"FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "ClutterCol_GlassDoor_1", "ClutterCol_BackDoor_1"],
	# The wrecked engine in the east bay; heaps at the blown bay (1, 2), the back hole (3, 4), the
	# torn corner (5 on floor 3, 6 in the alley) and under the caved floor (7).
	# Wall AC units on the back and east walls; heaps at the blown walls, the torn corner and the cave-in.
	"motel": ["FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3", "FloorClutterCol_Rubble_4", "FloorClutterCol_Rubble_5", "FloorClutterCol_Rubble_6", "FloorClutterCol_Rubble_7", "FloorClutterCol_Rubble_8"],
	# Booths, the counter with its stools, the back bar, the range and prep table, the fallen roof
	# slab, a wall AC unit; heaps at the blown end wall and under the caved roof.
	"diner": ["ClutterCol_BackBar_1", "ClutterCol_Booth_1", "ClutterCol_Booth_2", "ClutterCol_Counter_1", "ClutterCol_FallenRoof_1", "ClutterCol_HoodStack_1", "ClutterCol_PrepTable_1", "ClutterCol_Range_1", "ClutterCol_WindowAC_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3"],
	# Pumps and the price pylon out front; the wrecked car, bench and tire stack in the bays; a wall
	# AC unit; heaps at the blown back wall and under the caved roof.
	"gas_station": ["ClutterCol_Car_1", "ClutterCol_Pump_1", "ClutterCol_Pump_2", "ClutterCol_Pylon_1", "ClutterCol_TireStack_1", "ClutterCol_WindowAC_1", "ClutterCol_Workbench_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3"],
	# Washers, dryers, the folding table, a cart and the fallen bathtub in the wash hall; wall AC
	# units; heaps at the blown walls, the torn corner and under the caved floor.
	"laundromat": ["ClutterCol_Cart_1", "ClutterCol_Dryers_1", "ClutterCol_FoldTable_1", "ClutterCol_KitchenTable_1", "ClutterCol_Tub_1", "ClutterCol_Washers_1", "ClutterCol_Washers_2", "ClutterCol_WindowAC_1", "ClutterCol_WindowAC_2", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3", "FloorClutterCol_Rubble_4", "FloorClutterCol_Rubble_5", "FloorClutterCol_Rubble_6"],
	# The torn screen, the fallen roof over the middle seats, the box office; heaps at the blown wall.
	"cinema": ["ClutterCol_BoothBench_1", "ClutterCol_BoxOffice_1", "ClutterCol_FallenRoof_1", "ClutterCol_Projector_1", "ClutterCol_Screen_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3"],
	"fire_station": ["ClutterCol_Engine_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3",
		"FloorClutterCol_Rubble_4", "FloorClutterCol_Rubble_5", "FloorClutterCol_Rubble_6", "FloorClutterCol_Rubble_7"],
	# Q3 damage: the wreck of the fallen corner by the till (Rubble_2) and under the caved stockroom
	# roof (Rubble_3).
	"corner_store": ["FloorClutterCol_RubbleLot_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3",
		"ClutterCol_RoofAC_1", "ClutterCol_RoofDish_1", "ClutterCol_DoorHanging_1"],
	# Q1 solid_look: doors standing open or hanging, and the furniture built in the generators
	# (wall cabinets, beds, TVs, the rocker, the kitchen table) are solid. Q3: the fallen north-east
	# corner's wreck on floor 2 (Rubble_1) and in the yard (Rubble_2); the garage heap is Rubble_3.
	"house_north": ["ClutterCol_Chimney_1", "ClutterCol_VentStack_1", "ClutterCol_Antenna_1", "ClutterCol_YardTire_1",
		"ClutterCol_YardCan_1", "FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "FloorClutterCol_Rubble_3",
		"ClutterCol_Rocker_1", "ClutterCol_WallCab_1", "ClutterCol_TV_1", "ClutterCol_Bed_1"],
	# Q3: the heap under the caved roof chunk (Rubble_1; the back wall's is Rubble_2 now).
	"bungalow": ["ClutterCol_Chimney_1", "ClutterCol_RoofDish_1", "ClutterCol_VentStack_1", "FloorClutterCol_RubbleYard_1",
		"FloorClutterCol_Rubble_1", "FloorClutterCol_Rubble_2", "ClutterCol_HoseReel_1", "ClutterCol_TV_1", "ClutterCol_Bed_1",
		"ClutterCol_WallCab_1", "ClutterCol_KTable_1"],
	# Q3 (ruling R29): the rim overhangs are solid, one thin hull per canopy bay or hood half.
	"dome_depot": ["ClutterCol_Canopy_1", "ClutterCol_Canopy_2", "ClutterCol_Canopy_3"],
	"planetarium_dome": ["ClutterCol_Hood_1", "ClutterCol_Hood_2"],
	"round_bun": ["ClutterCol_DoorHood_1"],
}


func _clutter_bodies() -> void:
	var total: int = 0
	for nm: String in CLUTTER_BODIES:
		var b: Building = (load("res://props/buildings/%s.tscn" % nm) as PackedScene).instantiate() as Building
		add_child(b)
		await get_tree().physics_frame
		var found: Dictionary[String, StaticBody3D] = {}
		for n: Node in b.find_children("*ClutterCol_*", "StaticBody3D", true, false):
			found[String(n.name).replace("_OPEN", "")] = n as StaticBody3D
		# Fix round 1 (I1): only the overhead pieces (Building.is_overhead_clutter) leave the
		# footprint; every ground-level piece is one of footprint_parts()' outlines.
		var overhead: Array[String] = []
		var counted: int = 0
		for n: Node in b.find_children("*", "StaticBody3D", true, false):
			var sb: StaticBody3D = n as StaticBody3D
			if sb.collision_layer & (Motor.L_SOLID | Motor.L_SHOT) != 0 or n.find_children("*", "CollisionShape3D", false, false).is_empty():
				continue
			if b.is_overhead_clutter(sb):
				overhead.append(String(n.name).replace("_OPEN", ""))
			elif not b._in_carrier(n.get_child(0)) and (b.heaps_in_footprint or not String(n.name).begins_with(Building.FLOOR_CLUTTER_COL)):
				counted += 1
		overhead.sort()
		var want_over: Array = (CLUTTER_OVERHEAD.get(nm, []) as Array).duplicate()
		want_over.sort()
		_check(overhead == want_over, "%s: the overhead clutter (out of the footprint) is exactly %s (%s)" % [nm, want_over, overhead])
		_check(b.footprint_parts().size() == counted, "%s: footprint_parts() has one outline per body but the overhead clutter, ground clutter included (%d of %d)" % [nm, b.footprint_parts().size(), counted])
		var want: Array = CLUTTER_BODIES[nm]
		var missing: Array[String] = []
		for w: Variant in want:
			if not found.has(String(w)):
				missing.append(String(w))
		var extra: Array[String] = []
		for f: String in found:
			if not want.has(f):
				extra.append(f)
		_check(missing.is_empty() and extra.is_empty(), "%s: its solid clutter bodies are exactly the %d listed (missing %s, unlisted %s)" % [nm, want.size(), missing, extra])
		# No surface keeps a Blender city_* placeholder: building_post_import swaps every one for the
		# shared res://assets/materials/city/<name>.tres (a reimport that misses it leaves it here).
		var left: Array[String] = []
		var surfaces: int = _placeholders(b, left)
		_check(surfaces > 0 and left.is_empty(), "%s: no surface keeps a city_* placeholder material (%d surfaces; left %s)" % [nm, surfaces, left])
		for f: String in found:
			var body: StaticBody3D = found[f]
			var open: bool = String(body.name).contains("_OPEN")
			var layer: int = Motor.L_FLOOR if f.begins_with("Floor") else Motor.L_WALL
			if open:
				layer = Motor.L_OPEN_FLOOR if f.begins_with("Floor") else Motor.L_OPEN
			var box: AABB = _bodies_aabb(body)
			var shapes: Array[Node] = body.find_children("*", "CollisionShape3D", false, false)
			var convex: bool = not shapes.is_empty() and shapes.all(func(n: Node) -> bool: return (n as CollisionShape3D).shape is ConvexPolygonShape3D)
			var expect_nwr: bool = box.size.y < WALLRUN_MIN_HEIGHT or maxf(box.size.x, box.size.z) < WALLRUN_MIN_WIDTH
			_check(convex and body.collision_layer == layer and body.collision_mask == 0 and body.has_meta(NO_WALLRUN_META) == expect_nwr,
				"%s: %s is made of convex shapes on layer %d, mask 0, no_wallrun == %s (layer %d, mask %d, no_wallrun %s, %.2f x %.2f x %.2f m)" % [nm, f, layer, expect_nwr, body.collision_layer, body.collision_mask, body.has_meta(NO_WALLRUN_META), box.size.x, box.size.y, box.size.z])
			total += 1
		b.queue_free()
		await get_tree().physics_frame
	_check(total >= 40, "solid clutter bodies checked on the six roster buildings (%d)" % total)
	# Every piece above is short or narrow, so the importer's rule is also checked both ways, and
	# the building's own walls and floors must keep wall runs (the rule is for clutter only).
	var imp: Script = load(BUILDING_IMPORT) as Script
	for c: Array in [[Vector3(0.7, 8.3, 1.5), true], [Vector3(2.5, 3.2, 0.6), false], [Vector3(1.9, 4.0, 1.9), true], [Vector3(3.0, 2.99, 3.0), true], [Vector3(0.5, 3.0, 2.0), false]]:
		var got: bool = imp.call("needs_no_wallrun", AABB(Vector3.ZERO, c[0] as Vector3))
		_check(got == bool(c[1]), "building_post_import no_wallrun rule: %s -> %s (got %s)" % [c[0], c[1], got])
	var school: Building = (load("res://props/buildings/school.tscn") as PackedScene).instantiate() as Building
	add_child(school)
	await get_tree().physics_frame
	var flagged: Array[String] = []
	for n: Node in school.find_children("*", "StaticBody3D", true, false):
		# The glb's own bodies (owned by the imported scene), not the furniture kit or the sign.
		var from_glb: bool = n.owner != null and n.owner.scene_file_path == "res://assets/models/buildings/school.glb"
		if from_glb and not String(n.name).contains("ClutterCol_") and n.has_meta(NO_WALLRUN_META):
			flagged.append(String(n.name))
	_check(flagged.is_empty(), "school: no building wall or floor body is flagged no_wallrun (%s)" % [flagged])
	school.queue_free()
	await get_tree().physics_frame


## Counts root's mesh surfaces; appends to `left` each one whose material is a Blender city_*
## placeholder (named city_..., not one of the shared res://assets/materials/ files).
func _placeholders(root: Node, left: Array[String]) -> int:
	var surfaces: int = 0
	for mn: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (mn as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i: int in mesh.get_surface_count():
			surfaces += 1
			var m: Material = mesh.surface_get_material(i)
			if m != null and m.resource_name.begins_with("city_") and not m.resource_path.begins_with("res://assets/materials/"):
				left.append("%s#%d %s" % [mn.name, i, m.resource_name])
	return surfaces


## The placeholder test's negative: a mesh wearing an unswapped city_brick must be reported.
func _placeholder_negative() -> void:
	var holder: Node3D = Node3D.new()
	var mi: MeshInstance3D = MeshInstance3D.new()
	var box: BoxMesh = BoxMesh.new()
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.resource_name = "city_brick"
	box.material = m
	mi.mesh = box
	holder.add_child(mi)
	var left: Array[String] = []
	_placeholders(holder, left)
	_check(left.size() == 1, "an unswapped city_brick placeholder is reported (the negative: %s)" % [left])
	holder.free()


## A body's collision shapes' bounds in its parent's space (building_post_import's rule).
func _bodies_aabb(body: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var bb: AABB = body.transform * cs.transform * cs.shape.get_debug_mesh().get_aabb()
		out = bb if first else out.merge(bb)
		first = false
	return out


func _finish() -> void:
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _layers(b: Building) -> void:
	var bodies: Array[Node] = b.find_children("*", "StaticBody3D", true, false)
	_check(bodies.size() >= 8, "collision bodies imported (%d)" % bodies.size())
	var seen: Dictionary = {}
	for n: Node in bodies:
		var body: StaticBody3D = n as StaticBody3D
		var bn: String = String(body.name)
		var want: int = Motor.L_WALL
		if bn.begins_with("Shot"):
			want = Motor.L_SHOT
		elif bn.begins_with("Floor") or bn.begins_with("Roof"):
			want = Motor.L_OPEN_FLOOR if bn.contains("_OPEN") else Motor.L_FLOOR
		elif bn.contains("_OPEN"):
			want = Motor.L_OPEN
		elif bn.begins_with("Ground"):
			want = Motor.L_SOLID
		seen[want] = true
		_check(body.collision_layer == want and body.collision_mask == 0,
			"%s on layer %d, mask 0 (got %d / %d)" % [bn, want, body.collision_layer, body.collision_mask])
	_check(seen.has(Motor.L_FLOOR) and seen.has(Motor.L_SOLID) and seen.has(Motor.L_WALL), "floor, ground and wall bodies all present")
	_check(absf(b.roof_height() - (b.global_position.y + 8.0)) <= TOL,
		"roof_height ~ 8.0 (got %.2f)" % b.roof_height())


func _stairs(b: Building) -> void:
	var route: PackedVector3Array = b.stair_route()
	_check(route.size() == 5, "stair_route has 5 points (%d)" % route.size())
	if route.size() != 5:
		return
	var ascending: bool = true
	for i: int in range(1, route.size()):
		if route[i].y < route[i - 1].y - 0.01:
			ascending = false
	_check(ascending, "stair_route climbs in order")
	_check(route[0].is_equal_approx(b.global_position + Vector3(0, 0, -7)), "Stair0 is in the street, world-space (%s)" % route[0])
	_check(absf(route[3].y - (b.global_position.y + 4.0)) <= TOL, "Stair3 is on the upper floor (y %.2f)" % route[3].y)
	_check(absf(route[4].y - (b.global_position.y + 4.0)) <= TOL, "Stair4 is at the foot of the roof flight (y %.2f)" % route[4].y)
	var exit: Vector3 = b.roof_exit()
	_check(exit != Vector3.INF and absf(exit.y - b.roof_height()) <= TOL, "roof_exit at the roof (%s)" % exit)
	_check(b.roof_access == (b.roof_exit() != Vector3.INF), "roof_access == (roof_exit() != INF) (%s)" % b.roof_access)
	var names: Array[String] = ["Stair0", "Stair1", "Stair2", "Stair3", "Stair4", "RoofAccess", "Sign"]
	for n: String in names:
		var m: Node = b.find_child(n, true, false)
		_check(m is Marker3D, "%s imports as a Marker3D (%s)" % [n, m.get_class() if m != null else "missing"])


func _footprint(b: Building) -> void:
	var fp: PackedVector2Array = b.footprint()
	_check(fp.size() >= 4, "footprint has a polygon (%d points)" % fp.size())
	var lo: Vector2 = Vector2(INF, INF)
	var hi: Vector2 = Vector2(-INF, -INF)
	for p: Vector2 in fp:
		lo = lo.min(p)
		hi = hi.max(p)
	_check(absf((hi.x - lo.x) - 10.0) <= TOL and absf((hi.y - lo.y) - 10.0) <= TOL,
		"footprint ~ 10 x 10 (got %.2f x %.2f)" % [hi.x - lo.x, hi.y - lo.y])
	var c: Vector2 = (lo + hi) * 0.5
	_check(absf(c.x - b.global_position.x) <= TOL and absf(c.y - b.global_position.z) <= TOL, "footprint centered on the building in world XZ")
	# A wider footing (a Ground body) must not widen the footprint.
	var footing: StaticBody3D = StaticBody3D.new()
	footing.name = "GroundWide"
	footing.collision_layer = Motor.L_SOLID
	var cs: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(30, 1, 30)
	cs.shape = box
	footing.add_child(cs)
	b.add_child(footing)
	var wider: PackedVector2Array = b.footprint()
	var lo2: Vector2 = Vector2(INF, INF)
	var hi2: Vector2 = Vector2(-INF, -INF)
	for p: Vector2 in wider:
		lo2 = lo2.min(p)
		hi2 = hi2.max(p)
	_check(absf((hi2.x - lo2.x) - 10.0) <= TOL and absf((hi2.y - lo2.y) - 10.0) <= TOL, "a wide Ground footing leaves the footprint 10 x 10 (%.2f x %.2f)" % [hi2.x - lo2.x, hi2.y - lo2.y])
	footing.queue_free()


func _sign(b: Building) -> void:
	b.sign_text = "TEST BLOCK"
	var l: Label3D = b.sign_label()
	_check(l != null, "sign_label exists")
	if l == null:
		return
	_check(l.text == b.sign_text, "sign_label text follows sign_text (%s)" % l.text)
	var marker: Node3D = b.find_child("Sign", true, false) as Node3D
	_check(marker != null, "Sign marker found")
	if marker == null:
		return
	# Label3D's readable side is its local +Z; it must face the marker's -Z.
	_check(l.global_basis.z.dot(-marker.global_basis.z) > 0.99, "sign faces the Sign marker's -Z")
	_check(l.global_position.distance_to(marker.global_position) < 0.5, "sign sits at the Sign marker")


func _windows(b: Building) -> void:
	var space: PhysicsDirectSpaceState3D = b.get_world_3d().direct_space_state
	var o: Vector3 = b.global_position
	# Rays from outside the west wall to just inside it, at window height.
	var open_hit: Dictionary = _ray(space, o + Vector3(-8, 1.75, 0), o + Vector3(-3, 1.75, 0))
	var board_hit: Dictionary = _ray(space, o + Vector3(-8, 1.75, 3), o + Vector3(-3, 1.75, 3))
	_check(open_hit.is_empty(), "the open window passes a ray")
	_check(not board_hit.is_empty(), "the boarded window blocks a ray")
	var door_hit: Dictionary = _ray(space, o + Vector3(0, 1.2, -8), o + Vector3(0, 1.2, -3))
	_check(door_hit.is_empty(), "the door opening passes a ray")


func _ray(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Dictionary:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, Motor.MASK_FULL)
	return space.intersect_ray(q)


## Every building scene's sign carrier (ruling R15): its sign_style is the one in SIGN_STYLES, the
## carrier scene for that style (Building.SIGN_DIR/<style>.tscn) sits under the Sign marker, the
## Label3D (still saying sign_text) fits on the carrier's face within FACE_TOL and fills it, yard
## and mailbox carriers stand on the ground outside the footprint, monument and pole carriers are
## solid (L_WALL, mask 0, no_wallrun) and every other carrier has no collision.
const SIGN_STYLES: Dictionary[String, StringName] = {
	"school": &"monument",
	"arcade": &"blade",
	"house_north": &"mailbox",
	"bungalow": &"yard",
	"corner_store": &"awning",
	"library": &"wall",
	"fire_station": &"firehouse",
	"motel": &"vacancy",
	"diner": &"coffee",
	"gas_station": &"wrench",
	"laundromat": &"bubbles",
	"cinema": &"rialto",
	"planetarium_dome": &"pole",
	"dome_depot": &"roof_letters",
	"round_bun": &"pole",
	"test_block": &"wall",
	# One facade carrier per medium / large building (2026-12-10-small-map-redesign.md, Q2).
	"mall": &"fin", "theater": &"marquee", "bank": &"brass", "parking_garage": &"enamel",
	"office_tower": &"channel", "housing_slab": &"cast", "stepped_block": &"tile",
	"school_brutal": &"letterboard", "nightclub_bunker": &"hatch", "casino": &"arch",
	"courthouse": &"frieze", "library_grand": &"pediment", "museum": &"banner",
	"sports_hall": &"scoreboard", "arcade_tilt": &"pixel",
}
## Maps where no two buildings may carry the same sign shape (the small one is being rebuilt).
const UNIQUE_SIGN_MAPS: PackedStringArray = ["res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const FACE_TOL: float = 0.05
## The label spans at least this share of the face's width or height (sized to it, not a speck).
const FACE_FILL_MIN: float = 0.6
const GROUND_TOL: float = 0.05
const GROUNDED_STYLES: Array[StringName] = [&"yard", &"mailbox"]
const SOLID_STYLES: Array[StringName] = [&"monument", &"pole", &"rialto"]   # the rialto's blade stands off its wall on brackets
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META


func _sign_carriers() -> void:
	# Every style Building knows has its carrier scene, with a printable face.
	for style: StringName in Building.SIGN_STYLES:
		var ps: PackedScene = load(Building.SIGN_DIR + String(style) + ".tscn") as PackedScene
		var c: SignCarrier = ps.instantiate() as SignCarrier if ps != null else null
		_check(c != null and c.face() != null and c.face_size().x > 0.0 and c.face_size().y > 0.0, "style %s: its carrier scene is a SignCarrier with a face (%s)" % [style, c.face_size() if c != null else "missing"])
		if c != null:
			add_child(c)
			# Every lamp marker in the model carries a real light, in the sign's time-of-day group.
			var marks: Array[Node] = c.find_children(SignCarrier.LAMP_PREFIX + "*", "Node3D", true, false)
			var lit: Array[Light3D] = c.lamps()
			var grouped: int = 0
			for l: Light3D in lit:
				if l.is_in_group(SignCarrier.LAMP_GROUP) and l.position.is_zero_approx():
					grouped += 1
			_check(lit.size() == marks.size() and grouped == lit.size(), "style %s: each of its %d lamps holds a light in %s, at the lamp (%d lights, %d right)" % [style, marks.size(), SignCarrier.LAMP_GROUP, lit.size(), grouped])
			remove_child(c)
			c.free()
	_unique_signs()
	for scene_name: String in SIGN_STYLES:
		var b: Building = (load("res://props/buildings/%s.tscn" % scene_name) as PackedScene).instantiate() as Building
		b.position = Vector3(-40.0, 0.0, 40.0)
		add_child(b)
		await get_tree().physics_frame
		await get_tree().physics_frame
		_sign_carrier(b, scene_name)
		b.queue_free()
		await get_tree().physics_frame


## Frame check (Task 6 fix round 1): on every detailed building in the small arena (its .glb has an
## SM_<name> mesh), each window frame, sill, lintel and door architrave front the generator
## recorded (assets/source/buildings/proud/<name>.json) must still stand PROUD_MIN proud of its
## wall face: a grid of rays shot straight at it must all stop that far out (on the piece, or on
## something prouder in front of it). A piece the z-fight pass sank into the wall fails here.
func _proud_frames() -> void:
	var arena: Node = (load(SMALL_ARENA) as PackedScene).instantiate()
	var names: Array[String] = []
	for n: Node in arena.find_children("*", "Building", true, false):
		var nm: String = n.scene_file_path.get_file().get_basename()
		if nm != "" and not names.has(nm):
			names.append(nm)
	arena.free()
	var detailed: int = 0
	for nm: String in names:
		var b: Building = (load("res://props/buildings/%s.tscn" % nm) as PackedScene).instantiate() as Building
		add_child(b)
		await get_tree().physics_frame
		var sm: MeshInstance3D = b.find_child("SM_" + nm, true, false) as MeshInstance3D
		if sm != null:
			detailed += 1
			_proud_building(b, nm, sm)
		b.queue_free()
		await get_tree().physics_frame
	_check(detailed >= 6, "frame check ran on %d detailed buildings of the small arena (%s)" % [detailed, ", ".join(names)])


func _proud_building(b: Building, nm: String, sm: MeshInstance3D) -> void:
	var path: String = PROUD_DIR + nm + ".json"
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	_check(data is Dictionary, "%s: %s reads" % [nm, path])
	if not data is Dictionary:
		return
	var faces: Array = (data as Dictionary).get("faces", []) as Array
	var o: Array = (data as Dictionary).get("origin", [0.0, 0.0, 0.0]) as Array
	var origin: Vector3 = Vector3(float(o[0]), float(o[1]), float(o[2]))
	_check(faces.size() > 0, "%s: frame records present (%d)" % [nm, faces.size()])
	# Every mesh of the building's model (SM_<name> and its Clutter_* pieces), in world space.
	var glb: Node3D = sm.get_parent() as Node3D
	var tris: PackedVector3Array = PackedVector3Array()
	for n: Node in glb.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		var xf: Transform3D = mi.global_transform
		for v: Vector3 in mi.mesh.get_faces():
			tris.append(xf * v)
	var tm: TriangleMesh = TriangleMesh.new()
	if not tm.create_from_faces(tris):
		_check(false, "%s: triangle mesh builds" % nm)
		return
	var to_world: Transform3D = glb.global_transform
	var bad: int = 0
	var samples: int = 0
	var worst: float = INF
	var worst_what: String = ""
	for e: Variant in faces:
		var r: Array = e as Array
		var kind: String = String(r[0])
		var axis: String = String(r[1])
		var plane: float = float(r[2])
		var out: float = float(r[3])
		var a0: float = float(r[4])
		var a1: float = float(r[5])
		var y0: float = float(r[6])
		var y1: float = float(r[7])
		var na: int = maxi(2, ceili((a1 - a0) / PROUD_STEP))
		var ny: int = maxi(2, ceili((y1 - y0) / PROUD_STEP))
		var nrm: Vector3 = (Vector3(0.0, 0.0, out) if axis == "x" else Vector3(out, 0.0, 0.0))
		# A chord record (Task 7, the round rim pieces): [kind, "c", plane distance from the drum's
		# axis, the chord normal's angle (radians, x/z), a0, a1, y0, y1, d, axis x, axis z]; a runs
		# along the chord towards the higher angle.
		var chord: bool = axis == "c"
		var tan_c: Vector3 = Vector3.ZERO
		var axis_c: Vector3 = Vector3.ZERO
		if chord:
			var ang: float = float(r[3])
			nrm = Vector3(cos(ang), 0.0, sin(ang))
			tan_c = Vector3(-sin(ang), 0.0, cos(ang))
			axis_c = Vector3(float(r[9]), 0.0, float(r[10]))
			a0 = float(r[4])
			a1 = float(r[5])
			y0 = float(r[6])
			y1 = float(r[7])
			na = maxi(2, ceili((a1 - a0) / PROUD_STEP))
			ny = maxi(2, ceili((y1 - y0) / PROUD_STEP))
		var dir: Vector3 = to_world.basis * -nrm
		var low: float = INF
		for i: int in na:
			for j: int in ny:
				var a: float = lerpf(a0 + PROUD_INSET, a1 - PROUD_INSET, float(i) / float(na - 1))
				var y: float = lerpf(y0 + PROUD_INSET, y1 - PROUD_INSET, float(j) / float(ny - 1))
				var p: Vector3 = (Vector3(a, y, plane) if axis == "x" else Vector3(plane, y, a)) - origin
				if chord:
					p = axis_c + nrm * plane + tan_c * a + Vector3(0.0, y, 0.0) - origin
				var start: Vector3 = to_world * (p + nrm * PROUD_RAY_FROM)
				var hit: Dictionary = tm.intersect_ray(start, dir)
				samples += 1
				var depth: float = -1.0
				if not hit.is_empty():
					depth = (to_world.affine_inverse() * (hit["position"] as Vector3) - p).dot(nrm)
				low = minf(low, depth)
				if depth < PROUD_MIN:
					bad += 1
		if low < worst:
			worst = low
			worst_what = "%s %s %.2f..%.2f y %.2f..%.2f on %s = %.2f" % [kind, "x" if axis == "x" else "z", a0, a1, y0, y1, "z" if axis == "x" else "x", plane]
			if chord:
				worst_what = "%s on the chord at %.1f deg, a %.2f..%.2f y %.2f..%.2f" % [kind, rad_to_deg(float(r[3])), a0, a1, y0, y1]
	_check(bad == 0, "%s: every frame, sill, lintel and architrave stands %.0f cm proud of its wall (%d records, %d rays, %d short; lowest %.3f m: %s)" % [nm, PROUD_MIN * 100.0, faces.size(), samples, bad, worst, worst_what])


## On the medium and large maps every building has its own sign shape.
func _unique_signs() -> void:
	var scene_re: RegEx = RegEx.create_from_string("res://props/buildings/([a-z_0-9]+)[.]tscn")
	var style_re: RegEx = RegEx.create_from_string("(?m)^sign_style = &\"([a-z_]+)\"")
	for map: String in UNIQUE_SIGN_MAPS:
		var seen: Dictionary[String, String] = {}
		var clashes: PackedStringArray = []
		var done: Dictionary[String, bool] = {}
		for m: RegExMatch in scene_re.search_all(FileAccess.get_file_as_string(map)):
			var scene_name: String = m.get_string(1)
			if done.has(scene_name):
				continue
			done[scene_name] = true
			var sm: RegExMatch = style_re.search(FileAccess.get_file_as_string("res://props/buildings/%s.tscn" % scene_name))
			var style: String = sm.get_string(1) if sm != null else "wall"
			if seen.has(style):
				clashes.append("%s and %s (%s)" % [seen[style], scene_name, style])
			seen[style] = scene_name
		_check(clashes.is_empty() and done.size() > 0, "%s: every building has its own sign shape (%d buildings; clashes: %s)" % [map.get_file(), done.size(), ", ".join(clashes)])


func _sign_carrier(b: Building, scene_name: String) -> void:
	var want: StringName = SIGN_STYLES[scene_name]
	# As loaded (the saved value, not a later fix-up): a known style. The scene file itself must not
	# carry a null or empty override either (an editor hot-reload once saved sign_style = null).
	_check(b.sign_style in Building.SIGN_STYLES, "%s: the loaded sign_style is one of Building.SIGN_STYLES (%s)" % [scene_name, b.sign_style])
	var src: String = FileAccess.get_file_as_string("res://props/buildings/%s.tscn" % scene_name)
	_check(not src.contains("sign_style = null") and not src.contains("sign_style = &\"\""), "%s.tscn saves no null or empty sign_style" % scene_name)
	_check(b.sign_style == want, "%s: sign_style is %s (%s)" % [scene_name, want, b.sign_style])
	var marker: Node3D = b.find_child("Sign", true, false) as Node3D
	var carrier: SignCarrier = marker.get_node_or_null(^"SignCarrier") as SignCarrier if marker != null else null
	var carrier_path: String = Building.SIGN_DIR + String(want) + ".tscn"
	_check(carrier != null and carrier.scene_file_path == carrier_path, "%s: the %s carrier sits under the Sign marker (%s)" % [scene_name, carrier_path, carrier.scene_file_path if carrier != null else "none"])
	if carrier == null:
		return
	var l: Label3D = b.sign_label()
	_check(l != null and l.text == b.sign_text, "%s: sign_label().text == sign_text (%s)" % [scene_name, l.text if l != null else "no label"])
	var face: Node3D = carrier.face()
	var size: Vector2 = carrier.face_size()
	_check(face != null and size.x > 0.0 and size.y > 0.0, "%s: the carrier has a Face with a size (%s)" % [scene_name, size])
	if carrier.letter_tiles and face != null:
		_letter_tiles(b, carrier, l, scene_name)
	elif l != null and face != null:
		var box: AABB = l.get_aabb()
		var inv: Transform3D = face.global_transform.affine_inverse()
		var lo: Vector3 = Vector3(INF, INF, INF)
		var hi: Vector3 = -lo
		for i: int in 8:
			var p: Vector3 = inv * (l.global_transform * box.get_endpoint(i))
			lo = lo.min(p)
			hi = hi.max(p)
		var h: Vector2 = size * 0.5
		var fits: bool = box.size.x > 0.0 and lo.x >= -h.x - FACE_TOL and hi.x <= h.x + FACE_TOL and lo.y >= -h.y - FACE_TOL and hi.y <= h.y + FACE_TOL and lo.z >= -FACE_TOL and hi.z <= FACE_TOL
		_check(fits, "%s: the label fits the %.2f x %.2f face (face space %s .. %s)" % [scene_name, size.x, size.y, lo, hi])
		var fill: float = maxf((hi.x - lo.x) / size.x, (hi.y - lo.y) / size.y)
		_check(fill >= FACE_FILL_MIN, "%s: the label is sized to the face (fills %.0f%% >= %.0f%%)" % [scene_name, fill * 100.0, FACE_FILL_MIN * 100.0])
	if want in GROUNDED_STYLES:
		var mb: AABB = _mesh_aabb(carrier)
		_check(absf(mb.position.y - b.global_position.y) <= GROUND_TOL, "%s: the %s stands on the ground (base y %.2f)" % [scene_name, want, mb.position.y - b.global_position.y])
		var foot: PackedVector2Array = PackedVector2Array([Vector2(mb.position.x, mb.position.z), Vector2(mb.end.x, mb.position.z), Vector2(mb.end.x, mb.end.z), Vector2(mb.position.x, mb.end.z)])
		var clear: bool = true
		for part: PackedVector2Array in b.footprint_parts():
			if not Geometry2D.intersect_polygons(foot, part).is_empty():
				clear = false
		_check(clear, "%s: the %s stands outside the building footprint" % [scene_name, want])
	var bodies: Array[Node] = carrier.find_children("*", "StaticBody3D", true, false)
	bodies = bodies.filter(func(n: Node) -> bool: return (n as StaticBody3D).collision_layer != Motor.L_SHOT)
	if want in SOLID_STYLES:
		var ok: bool = not bodies.is_empty()
		for n: Node in bodies:
			var body: StaticBody3D = n as StaticBody3D
			ok = ok and body.collision_layer & Motor.WALLS != 0 and body.collision_mask == 0 and body.has_meta(NO_WALLRUN_META)
		_check(ok, "%s: the %s is solid, L_WALL / mask 0, no wall runs (%d bodies)" % [scene_name, want, bodies.size()])
	else:
		_check(bodies.is_empty(), "%s: the %s has no collision (%d bodies)" % [scene_name, want, bodies.size()])


## Roof letters (ruling R18): the name as one tile per glyph, the Label3D kept (still saying
## sign_text) but hidden. Every glyph but a missing one has its tile, the tiles stand on the face
## (an upright one within FACE_TOL of its rect, a tilted one within LETTER_TILT_TOL), between the
## face plane and the tile depth, span at least FACE_FILL_MIN of its width, and each tile's glyph is
## its character standing proud of the tile towards the reader. Nothing of the carrier model sits
## in front of the face over its rect: the frame and lamps are behind or around the letters.
const LETTER_TILT_TOL: float = 0.25
const GLYPH_LUMA_MIN: float = 0.8
const GLYPH_CONTRAST_MIN: float = 0.3


func _letter_tiles(b: Building, carrier: SignCarrier, l: Label3D, scene_name: String) -> void:
	_check(l != null and not l.visible, "%s: the letter tiles replace the label (hidden)" % scene_name)
	var face: Node3D = carrier.face()
	var size: Vector2 = carrier.face_size()
	var h: Vector2 = size * 0.5
	var inv: Transform3D = face.global_transform.affine_inverse()
	var tiles: Array[Node3D] = carrier.letters()
	var want: int = 0
	for i: int in b.sign_text.length():
		if b.sign_text[i] != " " and not carrier.missing_letters.has(i):
			want += 1
	_check(tiles.size() == want, "%s: one tile per glyph, less the missing (%d == %d)" % [scene_name, tiles.size(), want])
	var lo_x: float = INF
	var hi_x: float = -INF
	# Read from the face's -Z its local +X is the reader's left: the text runs +X to -X.
	var prev_x: float = INF
	var in_order: bool = true
	for t: Node3D in tiles:
		var i: int = String(t.name).trim_prefix("Letter").to_int()
		var tile: MeshInstance3D = t.get_node_or_null(^"Tile") as MeshInstance3D
		var glyph: MeshInstance3D = t.get_node_or_null(^"Glyph") as MeshInstance3D
		if tile == null or glyph == null:
			_check(false, "%s: %s has a Tile and a Glyph" % [scene_name, t.name])
			continue
		var tb: AABB = _face_box(inv, tile)
		var gb: AABB = _face_box(inv, glyph)
		var tol: float = LETTER_TILT_TOL if carrier.tilted_letters.has(i) else FACE_TOL
		var fits: bool = tb.position.x >= -h.x - tol and tb.end.x <= h.x + tol and tb.position.y >= -h.y - tol and tb.end.y <= h.y + tol and tb.position.z >= -FACE_TOL and tb.end.z <= carrier.tile_depth + FACE_TOL
		_check(fits, "%s: tile %s stands on the %.2f x %.2f face (face space %s)" % [scene_name, t.name, size.x, size.y, tb])
		var tm: TextMesh = glyph.mesh as TextMesh
		_check(tm != null and i < b.sign_text.length() and tm.text == b.sign_text[i], "%s: tile %s carries its glyph (%s)" % [scene_name, t.name, tm.text if tm != null else "none"])
		_check(gb.position.z < tb.position.z - 0.01 and gb.end.z > tb.position.z, "%s: glyph %s stands proud of its tile towards the reader, its back in the tile" % [scene_name, t.name])
		in_order = in_order and tb.get_center().x < prev_x
		prev_x = tb.get_center().x
		# Ruling R19: light glyph faces, lit a little, so the word reads from the street.
		var gm: StandardMaterial3D = glyph.material_override as StandardMaterial3D
		var tmat: StandardMaterial3D = tile.material_override as StandardMaterial3D
		var lit: bool = gm != null and tmat != null and gm.albedo_color.get_luminance() >= GLYPH_LUMA_MIN and gm.emission_enabled and gm.albedo_color.get_luminance() - tmat.albedo_color.get_luminance() >= GLYPH_CONTRAST_MIN
		_check(lit, "%s: glyph %s is light and lit against its tile (luma %.2f vs tile %.2f)" % [scene_name, t.name, gm.albedo_color.get_luminance() if gm != null else -1.0, tmat.albedo_color.get_luminance() if tmat != null else -1.0])
		lo_x = minf(lo_x, tb.position.x)
		hi_x = maxf(hi_x, tb.end.x)
	_check(not tiles.is_empty() and (hi_x - lo_x) / size.x >= FACE_FILL_MIN, "%s: the tiles span the face (%.0f%% >= %.0f%%)" % [scene_name, (hi_x - lo_x) / size.x * 100.0, FACE_FILL_MIN * 100.0])
	_check(in_order, "%s: the tiles read left to right from the street (local +X to -X)" % scene_name)
	var model: Node = carrier.get_node_or_null(^"Model")
	var blocking: PackedStringArray = PackedStringArray()
	for n: Node in model.find_children("*", "MeshInstance3D", true, false) if model != null else []:
		if face.is_ancestor_of(n) and String(n.get_path()).contains("/" + String(SignCarrier.LETTERS_NAME) + "/"):
			continue  # the tiles themselves
		var mb: AABB = _face_box(inv, n as MeshInstance3D)
		var over: bool = mb.end.x > -h.x + FACE_TOL and mb.position.x < h.x - FACE_TOL and mb.end.y > -h.y + FACE_TOL and mb.position.y < h.y - FACE_TOL
		if over and mb.position.z < -FACE_TOL:
			blocking.append(n.name)
	_check(blocking.is_empty(), "%s: no frame, lamp or brace in front of the letters (%s)" % [scene_name, ", ".join(blocking)])


## n's mesh bounds in the space of the transform whose inverse is inv.
func _face_box(inv: Transform3D, n: MeshInstance3D) -> AABB:
	var box: AABB = n.get_aabb()
	var lo: Vector3 = Vector3(INF, INF, INF)
	var hi: Vector3 = -lo
	for k: int in 8:
		var p: Vector3 = inv * (n.global_transform * box.get_endpoint(k))
		lo = lo.min(p)
		hi = hi.max(p)
	return AABB(lo, hi - lo)


## World bounds of every mesh under n.
func _mesh_aabb(n: Node) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = c as MeshInstance3D
		var bb: AABB = mi.global_transform * mi.get_aabb()
		out = bb if first else out.merge(bb)
		first = false
	return out
