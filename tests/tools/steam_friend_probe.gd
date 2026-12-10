extends Node
## What Steam on this PC knows about one friend, printed every few seconds: for looking into a
## friends-only lobby that does not show in the browser (it is found only through the friend's
## "game played" data). Changes nothing: no lobby is created or joined, nothing is sent.
##   godot --headless --path . res://tests/tools/steam_friend_probe.tscn -- --friend=<steam id> [--lobby=<id>] [--s=120]

const EVERY_S: float = 5.0

var _friend: int = 0
var _lobby: int = 0
var _seconds: float = 120.0


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--friend="):
			_friend = a.trim_prefix("--friend=").to_int()
		elif a.begins_with("--lobby="):
			_lobby = a.trim_prefix("--lobby=").to_int()
		elif a.begins_with("--s="):
			_seconds = minf(a.trim_prefix("--s=").to_float(), 300.0)
	print("PROBE init: %s" % [Steam.steamInitEx(480, true)])
	print("PROBE me: %s (%d), persona state %d, logged on %s" % [
			Steam.getPersonaName(), Steam.getSteamID(), Steam.getPersonaState(), Steam.loggedOn()])
	Steam.lobby_data_update.connect(func(ok: int, lobby: int, _member: int) -> void:
		print("PROBE lobby data arrived: ok %d, lobby %d, game '%s', host '%s', members %d" % [
				ok, lobby, Steam.getLobbyData(lobby, "game"), Steam.getLobbyData(lobby, "host"),
				Steam.getNumLobbyMembers(lobby)]))
	Steam.persona_state_change.connect(func(id: int, flags: int) -> void:
		if id == _friend:
			print("PROBE friend changed (flags %d): game %s" % [flags, Steam.getFriendGamePlayed(_friend)]))
	var left: float = _seconds
	while left > 0.0:
		print("PROBE t=%3.0f friend %s: relationship %d, persona state %d, game played %s" % [
				_seconds - left, Steam.getFriendPersonaName(_friend), Steam.getFriendRelationship(_friend),
				Steam.getFriendPersonaState(_friend), Steam.getFriendGamePlayed(_friend)])
		if _lobby != 0:
			print("PROBE   asked for lobby %d's data: %s" % [_lobby, Steam.requestLobbyData(_lobby)])
		await get_tree().create_timer(EVERY_S).timeout
		left -= EVERY_S
	print("PROBE done")
	get_tree().quit(0)
