class_name DoorSystem
extends Node
## The map's working doors (decision 2026-12-01). On ready it builds a Door at every DoorSlot marker
## under the map (the buildings' models carry them: detail.py doorway, state "working"), in tree
## order, so every peer numbers them alike. Each door's state is two numbers, saved and rewound by
## netfox like a player's: door_target (-1 / 0 / +1: open onto the -Z side, closed, open onto +Z)
## and door_frac (where the leaf is, -1..1). The host is the authority; joiners predict (netfox
## enable_prediction): a joiner's own Interact or slam opens the door at once in its game and the
## host's state, from the same input, confirms it; other players' doors arrive with the host's
## state. A change marks the system mutated (NetworkRollback.mutate), so a replay from an earlier
## tick (a late input on the host, a correction on a joiner) swings the leaves again from there.
## All doors start closed. Once the match ends (Lobby ENDING) the host stops sending door state: a
## peer acks each full state, and an ack still on its way when the host frees its map at back-to-
## lobby fails there ("Node not found ... Doors/RollbackSynchronizer/Node").
## A leaf swings SWING_TIME from shut to open and never shoves anyone or pins them. Shutting onto a
## player (within PLAYER_MARGIN) it swings back open; opening onto one it waits until they step
## back. It opens away from whoever opens it, unless that side has no full swing (FULL_SWING of
## max_open, measured once from the static world with the whole leaf: stairs, furniture, walls)
## and the other side has more: then it always opens that other way.

const GROUP: StringName = &"door_system"
const SLOT_PREFIX: String = "DoorSlot"
const L_PLAYER: int = 4  ## Motor.L_PLAYER
const MASK_SWING: int = 1 | 2 | 16  ## Motor.L_FLOOR | L_WALL | L_SOLID: what a leaf can't swing through
const MASK_REACH: int = 1 | 2 | 8 | 16  ## ...and L_DOOR: what an interact ray stops at
const SWING_STEPS: int = 90  ## 1-degree steps when measuring max_open
const FULL_SWING: float = 0.95  ## a side opening less than this is used only when the other is worse
const HINGE_CLEAR: float = 0.06  ## swing tests leave this off the leaf's hinge end (the jamb)
const FLOOR_CLEAR: float = 0.03  ## ...and lift it this much off the sill (the floor it stands on)
const PLAYER_MARGIN: float = 0.06  ## a player this close to a moving leaf's face is in its way

@export var swing_time: float = 0.12  ## shut to fully open (was 0.3; keter 2026-12-05: a lot faster)
@export var interact_reach: float = 2.0  ## from the eye, meters

var doors: Array[Door] = []
var door_frac: PackedFloat32Array = PackedFloat32Array():
	set(v):
		door_frac = v
		_apply()
var door_target: PackedInt32Array = PackedInt32Array()
var rollback: RollbackSynchronizer


## Takes the doors out of a map not yet in the tree (checks that walk through doorways: a working
## door is opened by players, door_check covers it).
static func strip(map: Node) -> void:
	for c: Node in map.get_children():
		if c is DoorSystem:
			map.remove_child(c)
			c.free()


static func find(tree: SceneTree) -> DoorSystem:
	return tree.get_first_node_in_group(GROUP) as DoorSystem if tree != null else null


func _ready() -> void:
	add_to_group(GROUP)
	var slots: Array[Marker3D] = []
	_find_slots(get_parent(), slots)
	for m: Marker3D in slots:
		var ex: Dictionary = m.get_meta(&"extras", {}) as Dictionary
		var d := Door.new()
		d.name = "Door%d" % doors.size()
		d.index = doors.size()
		add_child(d)
		d.global_transform = m.global_transform
		d.build(float(ex.get("w", 1.0)), float(ex.get("h", 2.1)), String(ex.get("paint", "paintwood")))
		doors.append(d)
	var f := PackedFloat32Array()
	f.resize(doors.size())
	var t := PackedInt32Array()
	t.resize(doors.size())
	door_target = t
	door_frac = f
	rollback = RollbackSynchronizer.new()
	rollback.name = "RollbackSynchronizer"
	add_child(rollback)
	rollback.root = self
	rollback.state_properties = [":door_frac", ":door_target"] as Array[String]
	rollback.enable_prediction = true
	rollback.process_settings()
	Lobby.changed.connect(_on_lobby_changed)
	await get_tree().physics_frame
	measure_swing()


## Host: no more door state once the match is over (the results screen; nobody plays then).
func _on_lobby_changed() -> void:
	if Lobby.phase != Lobby.Phase.ENDING or not multiplayer.is_server():
		return
	var f: PeerVisibilityFilter = rollback.visibility_filter
	if f.default_visibility:
		f.default_visibility = false
		f.update_visibility()


func _find_slots(n: Node, out: Array[Marker3D]) -> void:
	for c: Node in n.get_children():
		if c == self:
			continue
		if c is Marker3D and String(c.name).begins_with(SLOT_PREFIX):
			out.append(c as Marker3D)
		_find_slots(c, out)


## How far each door can open each way before its leaf meets a wall, a floor or furniture.
func measure_swing() -> void:
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	for d: Door in doors:
		var q := PhysicsShapeQueryParameters3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(maxf(0.1, d.width - HINGE_CLEAR), maxf(0.1, d.height - FLOOR_CLEAR * 2.0), Door.THICK)
		q.shape = box
		q.collision_mask = MASK_SWING
		var m := PackedFloat32Array([1.0, 1.0])
		for k: int in 2:
			var side: float = -1.0 if k == 0 else 1.0
			for step: int in range(1, SWING_STEPS + 1):
				q.transform = d.box_transform_at(side * float(step) / SWING_STEPS) * Transform3D(Basis.IDENTITY, Vector3(HINGE_CLEAR * 0.5, 0.0, 0.0))
				if not space.intersect_shape(q, 1).is_empty():
					m[k] = float(step - 1) / SWING_STEPS
					break
		d.max_open = m


func _rollback_tick(delta: float, _tick: int, _is_fresh: bool) -> void:
	if doors.is_empty():
		return
	var f: PackedFloat32Array = door_frac.duplicate()
	var step: float = delta / swing_time
	for i: int in doors.size():
		var t: int = door_target[i]
		var goal: float = 0.0
		if t != 0:
			goal = float(t) * doors[i].max_open[0 if t < 0 else 1]
		var nf: float = move_toward(f[i], goal, step)
		if not is_equal_approx(nf, f[i]) and _player_in_way(doors[i], nf):
			if t == 0 and not is_zero_approx(f[i]):
				# Shutting onto someone: swing back open, so nobody is ever shut in a corner.
				var back: PackedInt32Array = door_target.duplicate()
				back[i] = 1 if f[i] > 0.0 else -1
				door_target = back
			continue  # opening onto someone: the leaf waits for them to step back
		f[i] = nf
	door_frac = f


func _player_in_way(d: Door, frac: float) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = d.shape.size + Vector3(PLAYER_MARGIN, 0.0, PLAYER_MARGIN * 2.0)
	q.shape = box
	q.transform = d.box_transform_at(frac)
	q.collision_mask = L_PLAYER
	return not get_viewport().world_3d.direct_space_state.intersect_shape(q, 1).is_empty()


func _apply() -> void:
	for i: int in mini(doors.size(), door_frac.size()):
		doors[i].set_frac(door_frac[i])


# ------------------------------------------------------------------ requests (from players' ticks)

## A player pressed Interact: the door they look at within reach opens away from them, or shuts
## if it is open (with its partner, for double doors). Called from that player's rollback tick.
func interact(eye: Vector3, dir: Vector3, from: Vector3, exclude: Array[RID] = []) -> bool:
	var q := PhysicsRayQueryParameters3D.create(eye, eye + dir.normalized() * interact_reach, MASK_REACH, exclude)
	var hit: Dictionary = get_viewport().world_3d.direct_space_state.intersect_ray(q)
	if hit.is_empty() or not (hit.collider as Object).has_meta(&"door"):
		return false
	var d: Door = (hit.collider as Object).get_meta(&"door") as Door
	var open: bool = door_target[d.index] == 0
	for i: int in _with_partner(d.index):
		_set_target(i, _away(i, from) if open else 0)
	return true


## Running into a shut door fast enough slams it open, away from you.
func slam(d: Door, from: Vector3) -> void:
	if door_target[d.index] != 0:
		return
	for i: int in _with_partner(d.index):
		_set_target(i, _away(i, from))


## Opens every door fully (tests that walk through buildings).
func open_all() -> void:
	var t := PackedInt32Array()
	var f := PackedFloat32Array()
	for d: Door in doors:
		var side: int = 1 if d.max_open[1] >= d.max_open[0] else -1
		t.append(side)
		f.append(float(side) * d.max_open[0 if side < 0 else 1])
	door_target = t
	door_frac = f


func _set_target(i: int, v: int) -> void:
	var t: PackedInt32Array = door_target.duplicate()
	t[i] = v
	door_target = t
	NetworkRollback.mutate(self)


## The side door i opens onto, away from `from`, unless that side has no full swing and the other has more (FULL_SWING).
func _away(i: int, from: Vector3) -> int:
	var d: Door = doors[i]
	var side: int = -d.side_of(from)
	var here: float = d.max_open[0 if side < 0 else 1]
	var there: float = d.max_open[1 if side < 0 else 0]
	if here < FULL_SWING and there > here:
		side = -side
	return side


## Door i and the other leaf of its doorway, if it is a double door: the two hinges a leaf width
## apart and facing each other along the same wall.
func _with_partner(i: int) -> Array[int]:
	var out: Array[int] = [i]
	var a: Door = doors[i]
	for j: int in doors.size():
		if j == i:
			continue
		var b: Door = doors[j]
		var gap: float = a.global_position.distance_to(b.global_position)
		var along: float = a.global_basis.x.dot(b.global_basis.x)
		if along < -0.99 and absf(gap - (a.width + b.width + (Door.HINGE_GAP + Door.LATCH_GAP) * 2.0)) < 0.15 and absf(a.global_position.y - b.global_position.y) < 0.05:
			out.append(j)
	return out
