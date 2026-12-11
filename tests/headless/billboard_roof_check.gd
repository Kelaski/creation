extends Node
## A billboard on a roof is a rooftop billboard, not the roadside one lifted up there.
## - props/street/billboard_roof.tscn is a Billboard with no masonry Base: an open steel frame
##   that starts at the roof (lowest mesh point at y 0), a Board whose bottom edge is at most
##   2 m up, its text inside the board, a collision body and a flood light (tod_street); the
##   headline and tagline are laid out for this board: whatever the words, every line stays
##   inside the face with a margin and the tagline under the headline;
## - on the small arena every Rim Billboard standing on a roof is that scene, and no ground
##   billboard is; it sits square to its building or across a roof corner (yaw a multiple of 45
##   degrees) and at the roof's edge: 2 m in front of the face there is no roof left, or (across
##   a corner) 1 m past both ends of the face there is none.
##   tests/tools/run_headless.sh billboard_roof_check

const ROOF_SCENE: String = "res://props/street/billboard_roof.tscn"
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const EDGE_REACH: float = 2.0
const END_REACH: float = 1.0
const TEXT_PAD: float = 0.12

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
	_check(ResourceLoader.exists(ROOF_SCENE), "billboard_roof.tscn exists")
	if ResourceLoader.exists(ROOF_SCENE):
		await _check_prop()
	await _check_arena()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check_prop() -> void:
	var root: Node3D = (load(ROOF_SCENE) as PackedScene).instantiate() as Node3D
	add_child(root)
	await get_tree().process_frame
	_check(root is Billboard, "billboard_roof is a Billboard")
	_check(root.find_child("Base", true, false) == null, "billboard_roof has no masonry base")
	var board: MeshInstance3D = root.find_child("Board", true, false) as MeshInstance3D
	_check(board != null, "billboard_roof has a Board")
	var low: float = INF
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		low = minf(low, (mi.global_transform * mi.get_aabb()).position.y)
	_check(absf(low) <= 0.02, "billboard_roof's frame starts at the roof (lowest point %.3f)" % low)
	if board != null:
		var box: AABB = board.global_transform * board.get_aabb()
		_check(box.position.y <= 2.0 and box.size.y >= 3.0, "billboard_roof's board starts at most 2 m up and is >= 3 m tall (%.2f..%.2f)" % [box.position.y, box.end.y])
		_check(absf(box.size.x - (root.get("width") as float)) <= 1.0, "billboard_roof's board is as wide as its width export (%.2f)" % box.size.x)
		for n: Node in root.find_children("*", "Label3D", true, false):
			var l: Label3D = n as Label3D
			_check(l.global_position.y > box.position.y and l.global_position.y < box.end.y, "billboard_roof: label '%s' is within the board height (%.2f)" % [l.text, l.global_position.y])
			_check(l.global_position.z < box.position.z, "billboard_roof: label '%s' is in front of the board face" % l.text)
	# the text is laid out for this board: every line inside the face with a margin, big letters
	if board != null:
		for words: Array in [["BUY MORE STUFF", "Now with extra stuff"], ["ZAP! BARS", "Tastes like lightning"], ["HONEST AL'S TIRES", "Mostly honest"], ["GO", ""], ["SUPERCALIFRAGILISTIC DISCOUNT FURNITURE", "Everything must go before the roof does"]]:
			root.set("headline", words[0])
			root.set("subline", words[1])
			await get_tree().process_frame
			_check_text_fits(root, board, words[0])
	_check(not root.find_children("*", "CollisionObject3D", true, false).is_empty(), "billboard_roof has a collision body")
	var lit: bool = false
	for n: Node in root.find_children("*", "Light3D", true, false):
		lit = lit or n.is_in_group(&"tod_street")
	_check(lit, "billboard_roof has a flood light in tod_street")
	root.queue_free()


func _check_arena() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var on_roofs: int = 0
	for c: Node in arena.get_node(^"Rim").get_children():
		if not (c is Billboard):
			continue
		var b: Node3D = c as Node3D
		var roof: bool = b.global_position.y > 2.0
		_check((b.scene_file_path == ROOF_SCENE) == roof, "Rim/%s: %s uses %s" % [b.name, "a rooftop board" if roof else "a ground board", b.scene_file_path.get_file()])
		if not roof:
			continue
		on_roofs += 1
		var yaw: float = rad_to_deg(b.global_rotation.y)
		_check(absf(yaw - roundf(yaw / 45.0) * 45.0) <= 0.5, "Rim/%s sits square to its building or across a corner (yaw %.1f)" % [b.name, yaw])
		var fwd: Vector3 = -b.global_transform.basis.z
		var side: Vector3 = b.global_transform.basis.x
		var half: float = (b.get("width") as float) / 2.0
		var front_clear: bool = not _roof_at(space, b.global_position + fwd * (EDGE_REACH + 0.3))
		var ends_clear: bool = not _roof_at(space, b.global_position + fwd * 0.3 + side * (half + END_REACH)) \
				and not _roof_at(space, b.global_position + fwd * 0.3 - side * (half + END_REACH))
		_check(front_clear or ends_clear, "Rim/%s stands at the roof's edge (no roof %.1f m in front of its face, or %.1f m past both its ends)" % [b.name, EDGE_REACH, END_REACH])
	_check(on_roofs >= 2, "the small arena has its two rooftop billboards (%d)" % on_roofs)


func _roof_at(space: PhysicsDirectSpaceState3D, at: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.5, at + Vector3.DOWN * 0.5, Motor.MASK_FULL)
	return not space.intersect_ray(q).is_empty()


func _check_text_fits(root: Node3D, board: MeshInstance3D, what: String) -> void:
	var face: AABB = board.global_transform * board.get_aabb()
	var head: Label3D = root.find_child("Headline", true, false) as Label3D
	for n: Node in root.find_children("*", "Label3D", true, false):
		var l: Label3D = n as Label3D
		if not l.visible or l.text == "":
			continue
		var box: AABB = l.global_transform * l.get_aabb()
		var inside: bool = box.position.x >= face.position.x + TEXT_PAD and box.end.x <= face.end.x - TEXT_PAD \
				and box.position.y >= face.position.y + TEXT_PAD and box.end.y <= face.end.y - TEXT_PAD
		_check(inside, "'%s': %s stays inside the board with %.2f m to spare (x %.2f..%.2f of %.2f..%.2f, y %.2f..%.2f of %.2f..%.2f)" % [what, l.name, TEXT_PAD, box.position.x, box.end.x, face.position.x, face.end.x, box.position.y, box.end.y, face.position.y, face.end.y])
	var sub: Label3D = root.find_child("Subline", true, false) as Label3D
	if head != null and sub != null and sub.visible and sub.text != "":
		var hb: AABB = head.global_transform * head.get_aabb()
		var sb: AABB = sub.global_transform * sub.get_aabb()
		_check(sb.end.y <= hb.position.y, "'%s': the tagline sits under the headline (%.2f <= %.2f)" % [what, sb.end.y, hb.position.y])
	if head != null and what.length() <= 20:
		_check(head.font_size * head.pixel_size >= 0.6, "'%s': headline letters are at least 0.6 m (%.2f)" % [what, head.font_size * head.pixel_size])
