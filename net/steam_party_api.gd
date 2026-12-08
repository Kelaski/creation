class_name SteamPartyApi
extends RefCounted
## Party's way to Steam: the party is a second, invisible Steam lobby beside the game's (Steam
## allows one regular lobby plus invisible ones). Creating and entering go through SteamLobbies,
## which otherwise takes every lobby callback for the game lobby's.
## docs/decisions/2026-12-08-bans-quickplay-parties.md

signal created(ok: bool, lobby: int)
signal entered(ok: bool, lobby: int)
signal members_changed(lobby: int)
signal data_changed(lobby: int)

var _lobbies: SteamLobbies
var _entering: int = 0


func _init(lobbies: SteamLobbies) -> void:
	_lobbies = lobbies
	_lobbies.party_lobby_created.connect(func(ok: bool, lobby: int) -> void: created.emit(ok, lobby))
	Steam.lobby_joined.connect(_on_lobby_joined)
	Steam.lobby_chat_update.connect(_on_chat_update)
	Steam.lobby_data_update.connect(_on_data_update)


func me() -> int:
	return int(Steam.getSteamID())


func create(max_members: int) -> void:
	_lobbies.create_party_lobby(max_members)


func join(lobby: int) -> void:
	_entering = lobby
	_lobbies.party_enter(lobby)


func leave(lobby: int) -> void:
	_lobbies.party_exit(lobby)


func invite(lobby: int, steam_id: int) -> bool:
	return Steam.inviteUserToLobby(lobby, steam_id)


func member_ids(lobby: int) -> PackedInt64Array:
	var out: PackedInt64Array = []
	for i: int in Steam.getNumLobbyMembers(lobby):
		out.append(Steam.getLobbyMemberByIndex(lobby, i))
	return out


func owner(lobby: int) -> int:
	return int(Steam.getLobbyOwner(lobby))


func name_of(steam_id: int) -> String:
	return _lobbies.persona_name() if steam_id == me() else _lobbies.name_of(steam_id)


func set_data(lobby: int, key: String, value: String) -> void:
	Steam.setLobbyData(lobby, key, value)


func get_data(lobby: int, key: String) -> String:
	return Steam.getLobbyData(lobby, key)


func _on_lobby_joined(lobby: int, _permissions: int, _locked: bool, response: int) -> void:
	if lobby != _entering:
		return
	_entering = 0
	var ok: bool = response == Steam.CHAT_ROOM_ENTER_RESPONSE_SUCCESS
	if ok and Steam.getLobbyData(lobby, "game") != SteamLobbies.PARTY_GAME:
		ok = false
		_lobbies.party_exit(lobby)  # not a party of this game
	elif not ok:
		_lobbies.party_exit(lobby)
	entered.emit(ok, lobby)


func _on_chat_update(lobby: int, _changed_id: int, _making_change_id: int, _chat_state: int) -> void:
	members_changed.emit(lobby)


func _on_data_update(_success: int, lobby: int, _member: int) -> void:
	data_changed.emit(lobby)
