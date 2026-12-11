extends Node
## The small arena's ground is not one lawn: named zones (gravel lots, cracked hardpan, meadow)
## lie where the map gives them a reason, baked into a zone mask the ground shader reads.
## - the arena has a GroundZones holder with at least two zones of each kind (Gravel*, Hardpan*,
##   Meadow*), every one centered inside the fence and none on a road or a sidewalk's flat top;
## - the ground material carries the zone mask, its layers, a zone_rect equal to the wear_rect
##   and a zone_strength above 0; the mask has each kind painted (R gravel, G hardpan, B meadow)
##   and is empty on the roundabout;
## - the mask is painted at each zone's center in that zone's channel;
## - the medium and large arenas keep the plain lawn (zone_strength 0).
## - the dressing: the streets carry broken-road pieces and the alley its yard pieces.
##   tests/tools/run_headless.sh ground_zones_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const KINDS: PackedStringArray = ["Gravel", "Hardpan", "Meadow"]
const OTHER_GROUNDS: PackedStringArray = ["res://maps/ground/arena_medium_01_ground.tres", "res://maps/ground/arena_large_01_ground.tres"]
const ROAD_SCENES: PackedStringArray = ["road_blowout", "road_blowout_small", "road_cracks", "tar_patch", "manhole", "storm_drain"]
const YARD_SCENES: PackedStringArray = ["trash_bags", "pallet_stack", "crate_pile", "barrel_group", "cardboard_pile"]

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _scene_name(n: Node) -> String:
	return n.scene_file_path.get_file().get_basename()


func _ready() -> void:
	get_tree().create_timer(100.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var streets: CityStreets = arena.get_node(^"Streets") as CityStreets
	var floor_cyl: CSGCylinder3D = arena.get_node(^"Floor") as CSGCylinder3D
	var holder: Node = arena.get_node_or_null(^"GroundZones")
	_check(holder != null, "the arena has a GroundZones holder")
	var mat: ShaderMaterial = floor_cyl.material as ShaderMaterial
	var mask: Texture2D = mat.get_shader_parameter(&"zone_mask") as Texture2D
	var rect: Vector4 = Vector4.ZERO
	if mat.get_shader_parameter(&"zone_rect") != null:
		rect = mat.get_shader_parameter(&"zone_rect") as Vector4
	var strength: float = 0.0
	if mat.get_shader_parameter(&"zone_strength") != null:
		strength = mat.get_shader_parameter(&"zone_strength") as float
	_check(mask != null and mat.get_shader_parameter(&"zone_layers") != null, "the ground material carries a zone mask and zone layers")
	_check(strength > 0.0, "zone_strength is above 0 on the small arena (%.2f)" % strength)
	_check(rect == (mat.get_shader_parameter(&"wear_rect") as Vector4), "zone_rect equals the wear_rect")
	if holder == null or mask == null or rect.z <= 0.0:
		print("TEST FAIL (%d)" % _failed)
		get_tree().quit(1)
		return
	var img: Image = mask.get_image()
	if img.is_compressed():
		img.decompress()
	var counts: Dictionary[String, int] = {}
	for z: Node in holder.get_children():
		var zone: Node3D = z as Node3D
		var kind: int = -1
		for k: int in KINDS.size():
			if String(zone.name).begins_with(KINDS[k]):
				kind = k
		_check(kind >= 0, "%s is a Gravel, Hardpan or Meadow zone" % zone.name)
		if kind < 0:
			continue
		counts[KINDS[kind]] = (counts.get(KINDS[kind], 0) as int) + 1
		var p: Vector2 = Vector2(zone.global_position.x, zone.global_position.z)
		var reach: float = maxf(zone.scale.x, zone.scale.z)
		_check(p.length() < floor_cyl.radius - 2.0 and reach < 12.0, "%s is centered inside the fence" % zone.name)
		_check(not streets.is_on_road(p) and not streets.is_on_sidewalk(p), "%s is centered on open ground, not a street" % zone.name)
		var px: Vector2i = Vector2i(int((p.x - rect.x) / rect.z * img.get_width()), int((p.y - rect.y) / rect.w * img.get_height()))
		var c: Color = img.get_pixelv(px)
		_check(c[kind] > 0.6, "the mask is painted %s at %s (%.2f)" % [KINDS[kind], zone.name, c[kind]])
	for kind_name: String in KINDS:
		_check((counts.get(kind_name, 0) as int) >= 2, "at least two %s zones (%d)" % [kind_name, counts.get(kind_name, 0) as int])
	var ring: Vector2 = Vector2(-2.5, 0.0)
	var rp: Color = img.get_pixelv(Vector2i(int((ring.x - rect.x) / rect.z * img.get_width()), int((ring.y - rect.y) / rect.w * img.get_height())))
	_check(rp.r + rp.g + rp.b < 0.05, "the mask is empty on the roundabout")
	for other: String in OTHER_GROUNDS:
		var om: ShaderMaterial = load(other) as ShaderMaterial
		var s: Variant = om.get_shader_parameter(&"zone_strength")
		_check(s == null or (s as float) == 0.0, "%s keeps the plain lawn" % other.get_file())
	# the dressing
	var road_pieces: int = 0
	var yard_kinds: Dictionary[String, bool] = {}
	var walk_breaks: int = 0
	for prop: Node in arena.get_node(^"Props").get_children():
		var sn: String = _scene_name(prop)
		var at: Vector2 = Vector2((prop as Node3D).global_position.x, (prop as Node3D).global_position.z)
		if sn in ROAD_SCENES:
			road_pieces += 1
			var paved: bool = streets.is_on_road(at)
			for r: Rect2 in streets.pad_rects():
				paved = paved or r.has_point(at)
			_check(paved, "%s (%s) lies on a road or a paved lot" % [prop.name, sn])
		elif sn == "walk_break":
			walk_breaks += 1
			_check(streets.is_on_sidewalk(at), "%s lies on a sidewalk" % prop.name)
		elif sn in YARD_SCENES:
			yard_kinds[sn] = true
			_check(not streets.is_on_road(at) and not streets.is_on_sidewalk(at), "%s (%s) is off the street" % [prop.name, sn])
	_check(road_pieces >= 12, "the streets carry at least 12 broken-road pieces (%d)" % road_pieces)
	_check(walk_breaks >= 4, "the sidewalks carry at least 4 broken stretches (%d)" % walk_breaks)
	_check(yard_kinds.size() == YARD_SCENES.size(), "every yard piece is used (%d of %d)" % [yard_kinds.size(), YARD_SCENES.size()])
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)
