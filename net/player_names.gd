class_name PlayerNames
extends RefCounted
## How players are named on screen: their lobby name, or "Player <id>" when the lobby has none
## (the flag path, headless checks). The kill feed, tag announcements and the match's result use it.


## `lobby` defaults to the Lobby autoload.
static func display_name(id: int, lobby: Node = null) -> String:
	if lobby == null:
		var tree := Engine.get_main_loop() as SceneTree
		if tree != null:
			lobby = tree.root.get_node_or_null(^"Lobby")
	if lobby != null:
		var roster: Dictionary[int, Dictionary] = lobby.get("roster")
		var player_name: String = str(roster.get(id, {}).get("name", ""))
		if player_name != "":
			return player_name
	return Bots.name_of(id) if Bots.is_bot(id) else "Player %d" % id
