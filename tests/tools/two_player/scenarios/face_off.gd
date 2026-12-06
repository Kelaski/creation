extends "res://tests/tools/two_player/two_player_scenario.gd"
## Both players 8-14 m apart in the open (two spawn points in sight of each other), looking at each other: each game
## screenshots the other player. Then the friend aims down sights (ADS) and both screenshot again,
## so the owner's shot shows how the friend's aiming looks to someone else.

const CHEST: Vector3 = Vector3(0.0, 1.3, 0.0)


func run(s: Node) -> void:
	await s.sync("start")
	var spots: Array[Vector3] = s.open_pair(8.0, 14.0)  # [] on the players' games
	if not spots.is_empty():
		s.place("owner", spots[0])
		s.place("friend", spots[1])
	await s.wait(1.5)  # the games take the server's state and settle
	await s.sync("placed")
	if s.role != "server":
		s.aim_at(s.other().global_position + CHEST)
	await s.wait(1.0)
	await s.shot("face_off")
	await s.sync("seen")
	if s.role == "friend":
		await s.hold(&"ads")
	await s.wait(1.0)
	await s.shot("friend_ads")
	if s.role == "friend":
		s.hold(&"ads", false)
