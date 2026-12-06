extends RefCounted
## A two-player visual check scenario (tests/tools/two_player/README.md). All three games (server,
## owner, friend) run the same run(); branch on s.role where they differ, and meet at s.sync(label)
## before anything that needs the others ready. s.place() acts only on the server, s.aim_at(),
## s.hold() and s.shot() only on the players' games.


func run(_s: Node) -> void:
	pass
