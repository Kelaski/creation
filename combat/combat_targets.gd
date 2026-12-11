class_name CombatTargets
extends RefCounted
## Things other than players that the host's shots and blasts can hurt (Scrapyard's robots). Combat
## asks its `targets` (null: none) after it has tested the players; a mode supplies its own.
## Host only.


## What a ray hits from `from` along unit `dir` up to `max_dist` (walls already cut it there), as
## the shooter saw them `rewind_s` seconds ago: [{"target": int id, "dist": float, "point":
## Vector3, "head": bool, "low": bool}], nearest first; only the nearest without `pierce`.
func ray(_from: Vector3, _dir: Vector3, _max_dist: float, _rewind_s: float, _pierce: bool) -> Array[Dictionary]:
	return []


## Targets a box touches (the bat's swing): [{"target": int id, "point": Vector3}]. The box is
## centered on `center`, turned by `basis`, with half sizes `half`.
func box(_center: Vector3, _basis: Basis, _half: Vector3) -> Array[Dictionary]:
	return []


## Where targets stand that nobody should spawn on.
func points() -> Array[Vector3]:
	return []


## Target `id` takes `amount` from peer `attacker` with `weapon`. `lethal`: it dies whatever its
## health (a sniper headshot).
func hurt(_id: int, _attacker: int, _amount: float, _head: bool, _weapon: String, _lethal: bool) -> void:
	pass


## A grenade from `shooter` went off at `pos`: hurt what it reaches (walls in between stop it).
func blast(_shooter: int, _pos: Vector3, _space: PhysicsDirectSpaceState3D) -> void:
	pass


## A target alive within `radius` of `pos` (sets a grenade off).
func near(_pos: Vector3, _radius: float) -> bool:
	return false
