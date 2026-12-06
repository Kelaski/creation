extends "res://tests/tools/two_player/two_player_scenario.gd"
## The friend holds the sniper and aims down sights at the owner: the owner's shot shows the glint
## (or its absence) as another player sees it, the friend's shot shows the scope from inside.

const CHEST: Vector3 = Vector3(0.0, 1.3, 0.0)
const SNIPER: Dictionary = {"weapon": "sniper", "active": "grapple", "passive": "double_jump"}


func run(s: Node) -> void:
	await s.sync("start")
	var spots: Array[Vector3] = s.open_pair(8.0, 14.0)  # [] on the players' games
	if not spots.is_empty():
		s.place("owner", spots[0])
		s.place("friend", spots[1], SNIPER)
	await s.wait(1.5)
	await s.sync("placed")
	if s.role != "server":
		s.aim_at(s.other().global_position + CHEST)
	await s.wait(0.5)
	await s.shot("hip")
	await s.sync("hip")
	if s.role == "friend":
		await s.hold(&"ads")
	await s.wait(1.0)
	await s.shot("scoped")
	if s.role == "friend":
		s.hold(&"ads", false)
