extends Node
## dual_peer_check: what one game (server or joiner) heard over RPC.

var heard: Array[String] = []  ## "<what> from <sender id>"


@rpc("any_peer", "call_remote", "reliable")
func say(what: String) -> void:
	heard.append("%s from %d" % [what, multiplayer.get_remote_sender_id()])


@rpc("any_peer", "call_remote", "unreliable")
func say_fast(what: String) -> void:
	heard.append("%s from %d" % [what, multiplayer.get_remote_sender_id()])
