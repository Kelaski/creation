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
## A leaf swings swing_time from shut to open and never shoves anyone or pins them. Shutting onto a
## player (within PLAYER_MARGIN) it swings back open; opening onto one it waits until they step
## back. It opens away from whoever opens it, unless that side has no full swing (FULL_SWING of
## max_open, measured once from the static world with the whole leaf: stairs, furniture, walls)
## and the other side has more: then it always opens that other way.

const GROUP: StringName = &"door_system"
const SLOT_PREFIX: String = "DoorSlot"
const L_PLAYER: int = 4  ## Motor.L_PLAYER
const MASK_SWING: int = 1 | 2 | 16 | 4096 | 8192  ## Motor.FLOORS | WALLS | L_SOLID: what a leaf can't swing through
const MASK_REACH: int = 1 | 2 | 8 | 16  ## ...and L_DOOR: what an interact ray stops at
## Bodies in this group never stop a leaf: the streets' sidewalks and curbs (keter 2026-12-11: a
## door beside a sidewalk stuck part open; the leaf clips through the curb instead).
const PASS_GROUP: StringName = &"door_passes"
const SWING_STEPS: int = 90  ## 1-degree steps when measuring max_open
const FULL_SWING: float = 0.95  ## a side opening less than this is used only when the other is worse
const HINGE_CLEAR: float = 0.06  ## swing tests leave this off the leaf's hinge end (the jamb)
const FLOOR_CLEAR: float = 0.03  ## ...and lift it this much off the sill (the floor it stands on)
const PLAYER_MARGIN: float = 0.06  ## a player this close to a moving leaf's face is in its way
## Running straight at the doorway flings a leaf only while it stands within this of square to the
## run (a part-open leaf on your side), never one swung flat against the wall beside you (run_at).
const FACE_LOOSE_COS: float = 0.5  ## cos 60 degrees
const PARTIAL_STEPS: Array[float] = [0.75, 0.5, 0.25]  ## a blocked opening step tries these shares of itself
const FLING_PROBE: float = 0.05  ## fraction a leaf is nudged each way to see which way is away from you

## Shut to fully open (was 0.3, then 0.12; keter 2026-12-10): fast enough that a leaf flung
## MoveTuning.door_fling_ahead before you reach it is clear of you at every speed up to the cap.
@export var swing_time: float = 0.06
@export var interact_reach: float = 2.0  ## from the eye, meters

var doors: Array[Door] = []
var door_frac: PackedFloat32Array = PackedFloat32Array():
	set(v):
		door_frac = v
		_apply()
var door_target: PackedInt32Array = PackedInt32Array()
var rollback: RollbackSynchronizer
## Host: doors run into by things outside the rollback loop (bump): door index -> from where, for the
## next tick; and the ticks they landed on, so a replay of one opens the same doors again.
var _bumped: Dictionary[int, Vector3] = {}
var _bumps: Dictionary[int, Dictionary] = {}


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
		d.build(float(ex.get("w", 1.0)), float(ex.get("h", 2.1)), String(ex.get("paint", "paintwood")), int(ex.get("style", 0)))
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


## How far each door can open each way before its leaf meets a wall, a floor or furniture
## (sidewalks and curbs, PASS_GROUP, do not count).
func measure_swing() -> void:
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var passed: Array[RID] = []
	for n: Node in get_tree().get_nodes_in_group(PASS_GROUP):
		if n is CollisionObject3D:
			passed.append((n as CollisionObject3D).get_rid())
	for d: Door in doors:
		var q := PhysicsShapeQueryParameters3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(maxf(0.1, d.width - HINGE_CLEAR), maxf(0.1, d.height - FLOOR_CLEAR * 2.0), Door.THICK)
		q.shape = box
		q.collision_mask = MASK_SWING
		q.exclude = passed
		var m := PackedFloat32Array([1.0, 1.0])
		for k: int in 2:
			var side: float = -1.0 if k == 0 else 1.0
			for step: int in range(1, SWING_STEPS + 1):
				q.transform = d.box_transform_at(side * float(step) / SWING_STEPS) * Transform3D(Basis.IDENTITY, Vector3(HINGE_CLEAR * 0.5, 0.0, 0.0))
				if not space.intersect_shape(q, 1).is_empty():
					m[k] = float(step - 1) / SWING_STEPS
					break
		d.max_open = m


func _rollback_tick(delta: float, tick: int, is_fresh: bool) -> void:
	if doors.is_empty():
		return
	if is_fresh:
		_bumps.erase(tick)
		_bumps.erase(tick - NetworkRollback.history_limit)
		if not _bumped.is_empty():
			_bumps[tick] = _bumped
			_bumped = {}
	var bumps: Dictionary = _bumps.get(tick, {})
	for i: int in bumps:
		slam(doors[i], bumps[i] as Vector3)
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
			else:
				# Opening onto someone: the leaf comes up to them (the largest free part of this
				# step, since a fast swing moves far in one tick) and waits for them to step back.
				for part: float in PARTIAL_STEPS:
					var pf: float = move_toward(f[i], goal, step * part)
					if not _player_in_way(doors[i], pf):
						f[i] = pf
						break
			continue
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


## Running into a door fast enough flings it away from you (keter 2026-12-05, 2026-12-10): a shut one
## opens away (or onto the side with a full swing, _away); an open or moving one swings away from
## you, through shut and open onto the far side if you hit the face on its open side. With its
## partner, for double doors. Only from inside a rollback tick (players, who gate it with run_at):
## anything else uses bump.
func slam(d: Door, from: Vector3) -> void:
	for i: int in _with_partner(d.index):
		var shut: bool = door_target[i] == 0 and is_zero_approx(door_frac[i])
		var side: int = _away(i, from) if shut else _fling_side(i, from)
		if side != door_target[i]:
			_set_target(i, side)


## Door d stands open and still: pushing it on does nothing more.
func wide_open(d: Door) -> bool:
	var t: int = door_target[d.index]
	return t != 0 and is_equal_approx(door_frac[d.index], float(t) * d.max_open[0 if t < 0 else 1])


## Host: slam for what moves outside the rollback loop (Scrapyard's robots, on contact). A door
## changed between ticks is put back by the next one, which starts from the doors' saved state: so
## the push waits for that tick.
func bump(d: Door, from: Vector3) -> void:
	_bumped[d.index] = from


## A run along `run` (flat, unit) is directly at door d: within `cone` (a cosine) of square to the
## leaf's face as it stands, or of square to the doorway while the leaf is no flatter to the run
## than FACE_LOOSE_COS (a part-open leaf on your side). Not a glancing bump.
func run_at(d: Door, run: Vector3, cone: float) -> bool:
	var face: Vector3 = d.box_transform_at(door_frac[d.index]).basis.z
	face = Vector3(face.x, 0.0, face.z).normalized()
	var square: float = absf(run.dot(face))
	if square >= cone:
		return true
	var wall: Vector3 = d.global_basis.z
	wall = Vector3(wall.x, 0.0, wall.z).normalized()
	return absf(run.dot(wall)) >= cone and square >= FACE_LOOSE_COS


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


## The side open or moving door i swings onto to move away from `from`: whichever way its leaf's
## middle ends up farther from that point.
func _fling_side(i: int, from: Vector3) -> int:
	var d: Door = doors[i]
	var f: float = door_frac[i]
	var flat: Vector3 = Vector3(1.0, 0.0, 1.0)
	var up: float = ((d.box_transform_at(f + FLING_PROBE).origin - from) * flat).length()
	var down: float = ((d.box_transform_at(f - FLING_PROBE).origin - from) * flat).length()
	return 1 if up > down else -1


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
