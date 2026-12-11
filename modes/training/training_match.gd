class_name TrainingMatch
extends Node3D
## Training (docs/decisions/2026-12-11-training-lobby-news.md): standing dummies spread over the map,
## and the loadout changes whenever the player picks one. Only ever runs in the player's own offline
## session, so nothing here is sent.

## How many dummies stand on the map.
@export var dummy_count: int = 10
@export var dummy_hp: float = 100.0
## Seconds a knocked-down dummy stays down.
@export var down_seconds: float = 2.0

const KIT_STEP_S: float = 0.25  ## how often picked loadouts are looked for

var combat: Combat
var scores: MatchScores

var _dummies: Array[TrainingDummy] = []
var _down: Dictionary[TrainingDummy, float] = {}  ## dummy -> seconds until it gets up
var _kit := KitResupply.new()
var _kit_t: float = 0.0


## Hooks into Combat and puts the dummies out. Call once the arena's collision is in.
func start(c: Combat, s: MatchScores) -> void:
	combat = c
	scores = s
	combat.targets = TrainingTargets.new(self)
	var at: Array[Vector3] = spread(_floor_points(), dummy_count)
	for i: int in at.size():
		var d := TrainingDummy.make(i + 1, dummy_hp)
		add_child(d)
		d.global_position = at[i]
		_dummies.append(d)
		d.rotation.y = atan2(at[i].x, at[i].z)  # facing the middle of the map


func dummies() -> Array[TrainingDummy]:
	return _dummies


## The dummies on their feet: the ones that can be hit.
func standing() -> Array[TrainingDummy]:
	var out: Array[TrainingDummy] = []
	for d: TrainingDummy in _dummies:
		if d.up():
			out.append(d)
	return out


## A hit on dummy `id`: a hit marker for the shooter; knocked down, it counts as a kill.
func dummy_hit(id: int, attacker: int, amount: float, head: bool, lethal: bool) -> void:
	for d: TrainingDummy in standing():
		if d.id != id or amount <= 0.0:
			continue
		var dead: bool = d.take(d.hp if lethal else amount)
		if attacker == 0:
			return
		combat.hit_confirmed.emit(-id, amount, head, dead)
		if dead:
			_down[d] = down_seconds
			combat.credit_kill(attacker, "dummy%d" % id)
			scores.note_kill(attacker, 0)
		return


func _physics_process(delta: float) -> void:
	if combat == null:
		return
	for d: TrainingDummy in _down.keys():
		_down[d] -= delta
		if _down[d] <= 0.0:
			_down.erase(d)
			d.stand_up()
	_kit_t -= delta
	if _kit_t <= 0.0:
		_kit_t = KIT_STEP_S
		_kit.step(combat)


## The map's spawn field (open floor all over it), else its spawn points.
func _floor_points() -> Array[Vector3]:
	var field: Array[Vector3] = combat.field_points()
	return field if not field.is_empty() else combat.spawn_points


## `count` of `points`, as far apart as they come: the first nearest the middle, then each time the
## one farthest from those picked.
static func spread(points: Array[Vector3], count: int) -> Array[Vector3]:
	var out: Array[Vector3] = []
	if points.is_empty():
		return out
	var first: Vector3 = points[0]
	for p: Vector3 in points:
		if p.length_squared() < first.length_squared():
			first = p
	out.append(first)
	var gap: PackedFloat32Array = PackedFloat32Array()
	for p: Vector3 in points:
		gap.append(p.distance_squared_to(first))
	while out.size() < mini(count, points.size()):
		var best: int = 0
		for i: int in points.size():
			if gap[i] > gap[best]:
				best = i
		out.append(points[best])
		for i: int in points.size():
			gap[i] = minf(gap[i], points[i].distance_squared_to(points[best]))
	return out
