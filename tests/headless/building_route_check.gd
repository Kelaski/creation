extends MoveTestBase
## Route walk: a real player (sprint, mantle, no abilities) steered waypoint to waypoint along a
## Building's stair route, then to its roof exit where it has one. Run on the test block, plus a
## sabotaged copy (its upper floor removed) that the walk must fail on.
##   tests/tools/run_headless.sh building_route_check

const BLOCK_SCENE: PackedScene = preload("res://props/buildings/test_block.tscn")
const LEG_SECONDS: float = 6.0
## A waypoint counts as reached within this horizontal distance and this height difference.
const REACH_XZ: float = 1.2
const REACH_Y: float = 1.0
## Jump when the next waypoint is this much higher than the player.
const JUMP_IF_HIGHER: float = 0.6
const JUMP_EVERY_TICKS: int = 20
## The walk starts this far in front of Stair0.
const START_BACK: float = 3.0
## Rotated copies of the block (degrees about Y) that must walk too: small's buildings turn by 90.
const YAWS: Array[float] = [90.0, 180.0, 270.0]


func _ready() -> void:
	await _setup()
	var b: Building = BLOCK_SCENE.instantiate() as Building
	b.position = Vector3(60.0, 0.0, 60.0)
	var group: Node3D = Node3D.new()
	group.name = "Buildings"
	add_child(group)
	group.add_child(b)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var result: String = await walk_arena(self)
	_check(result == "", "test_block: the whole route walks (%s)" % result)
	for i: int in YAWS.size():
		var turned: Building = BLOCK_SCENE.instantiate() as Building
		turned.position = Vector3(60.0, 0.0, -60.0 + 25.0 * i)
		turned.rotation_degrees.y = YAWS[i]
		group.add_child(turned)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var r: String = await walk_building(turned)
		_check(r == "", "test_block turned %d deg: the whole route walks (%s)" % [int(YAWS[i]), r])
		turned.queue_free()
		await get_tree().physics_frame
	# The negative: take away the upper floor, and the walk must report a leg it could not make.
	var broken: Building = BLOCK_SCENE.instantiate() as Building
	broken.position = Vector3(-60.0, 0.0, 60.0)
	add_child(broken)
	await get_tree().physics_frame
	for n: Node in broken.find_children("Floor*", "StaticBody3D", true, false):
		(n as StaticBody3D).collision_layer = 0
	for n: Node in broken.find_children("Roof*", "StaticBody3D", true, false):
		(n as StaticBody3D).collision_layer = 0
	await get_tree().physics_frame
	var bad: String = await walk_building(broken)
	_check(bad != "", "a block with no upper floor fails its walk (%s)" % bad)
	_finish()


## Walks every Building under root's Buildings node; "" when all walk, otherwise the first failure.
func walk_arena(root: Node) -> String:
	var group: Node = root.get_node_or_null(^"Buildings")
	if group == null:
		return "no Buildings node"
	var walked: int = 0
	for c: Node in group.get_children():
		if c is Building:
			var r: String = await walk_building(c as Building)
			if r != "":
				return "%s: %s" % [c.name, r]
			walked += 1
	return "" if walked > 0 else "no Building nodes"


## Walks b's stair route in order, then its roof exit. "" when every leg is reached within
## LEG_SECONDS, otherwise a description of the first leg that was not.
func walk_building(b: Building) -> String:
	var route: PackedVector3Array = b.stair_route()
	if route.is_empty():
		return "no stair route"
	var legs: Array[Vector3] = []
	legs.append_array(route)
	var exit: Vector3 = b.roof_exit()
	if exit != Vector3.INF:
		legs.append(exit)
	# Start in the street, START_BACK short of Stair0 on the side away from Stair1 (the building's
	# own front, whatever its yaw), facing it.
	var back: Vector3 = route[0] - route[1] if route.size() > 1 else -b.global_basis.z
	back.y = 0.0
	back = back.normalized()
	await _place(route[0] + back * START_BACK + Vector3(0.0, 0.05, 0.0))
	for i: int in legs.size():
		var target: Vector3 = legs[i]
		var reached: bool = false
		var ticks: int = int(LEG_SECONDS / DT)
		for t: int in ticks:
			var here: Vector3 = _p.global_position
			var to: Vector2 = Vector2(target.x - here.x, target.z - here.z)
			if to.length() <= REACH_XZ and absf(here.y - target.y) <= REACH_Y:
				reached = true
				break
			var yaw: float = atan2(-to.x, -to.y)
			var want_jump: bool = target.y > here.y + JUMP_IF_HIGHER and t % JUMP_EVERY_TICKS == 0
			_set_input(Vector2(0, -1), yaw, want_jump, want_jump)
			await _step()
		if not reached:
			var label: String = "Stair%d" % i if i < route.size() else "roof exit"
			return "leg to %s %s not reached in %.0f s (player at %s)" % [label, target, LEG_SECONDS, _p.global_position]
	return ""
