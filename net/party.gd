class_name Party
extends Node
## A party (docs/decisions/2026-12-08-bans-quickplay-parties.md): up to MAX_MEMBERS players who
## stay together across lobbies. It lives in a second Steam lobby beside the game's; its owner is
## the leader. When the leader is in a game lobby, the party lobby says which, and every member
## follows (`follow`). When the leader leaves the party, Steam hands the lobby to the next member.
## Steam is reached through `api` (SteamPartyApi; checks use a stand-in), so nothing here needs it.

## Members or the leader changed, or the party began or ended.
signal changed
## Member: the leader is in this game lobby and we are not.
signal follow(game_lobby: int)
signal failed(reason: String)

const MAX_MEMBERS: int = 4
const GO_KEY: String = "go"  ## party lobby data: the game lobby the leader is in ("0": none)
const CREATE_FAILED: String = "Steam couldn't start a party. Try again."
const JOIN_FAILED: String = "Couldn't join that party. It may be full or gone."
const FULL: String = "Your party is full (%d players)." % MAX_MEMBERS

## SteamPartyApi or a stand-in: me(), create(max), join(lobby), leave(lobby), invite(lobby, id),
## member_ids(lobby), owner(lobby), name_of(id), set_data(lobby, key, value), get_data(lobby, key),
## and the signals created(ok, lobby), entered(ok, lobby), members_changed(lobby), data_changed(lobby).
var api: Object

var _lobby: int = 0  ## the party lobby (0: no party)
var _creating: bool = false
var _joining: int = 0
var _waiting_invites: PackedInt64Array = []  ## friends to invite once the party lobby exists
var _game_lobby: int = 0  ## the game lobby this game is in (0: none)
var _followed: int = 0  ## the last game lobby `follow` asked for (not asked twice)
var _was_leader: bool = false


func setup(party_api: Object) -> void:
	api = party_api
	api.connect("created", _on_created)
	api.connect("entered", _on_entered)
	api.connect("members_changed", _on_members_changed)
	api.connect("data_changed", _on_data_changed)


## In a party (alone in it counts: invites are out).
func active() -> bool:
	return _lobby != 0


func lobby_id() -> int:
	return _lobby


## How many places the party needs in a game lobby (1 without a party).
func size() -> int:
	return maxi(api.call("member_ids", _lobby).size(), 1) if active() else 1


## Whether this player picks the game: the party's leader, or anyone without a party.
func is_leader() -> bool:
	return not active() or int(api.call("owner", _lobby)) == int(api.call("me"))


## [{id, name, leader, me}], the leader first, then as Steam lists them.
func members() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not active():
		return out
	var owner: int = int(api.call("owner", _lobby))
	var me: int = int(api.call("me"))
	for id: int in api.call("member_ids", _lobby) as PackedInt64Array:
		var e: Dictionary = {"id": id, "name": str(api.call("name_of", id)), "leader": id == owner, "me": id == me}
		if id == owner:
			out.push_front(e)
		else:
			out.append(e)
	return out


## Invites a friend to the party, starting one first when there is none. False: it can't be sent
## (no Steam, or the party is full).
func invite(steam_id: int) -> bool:
	if api == null or steam_id <= 0:
		return false
	if active():
		if size() >= MAX_MEMBERS:
			failed.emit(FULL)
			return false
		return api.call("invite", _lobby, steam_id) as bool
	if not _waiting_invites.has(steam_id):
		_waiting_invites.append(steam_id)
	if not _creating:
		_creating = true
		api.call("create", MAX_MEMBERS)
	return true


## Joins a party we were invited to, leaving our own.
func accept(party_lobby: int) -> void:
	if api == null or party_lobby <= 0 or party_lobby == _lobby:
		return
	leave()
	_joining = party_lobby
	api.call("join", party_lobby)


func leave() -> void:
	_creating = false
	_joining = 0
	_waiting_invites.clear()
	_followed = 0
	if _lobby == 0:
		return
	var old: int = _lobby
	_lobby = 0
	_was_leader = false
	api.call("leave", old)
	changed.emit()


## The game lobby this game is in now (0: none). The leader's is what the party follows.
func set_game_lobby(game_lobby: int) -> void:
	if game_lobby == _game_lobby:
		return
	_game_lobby = game_lobby
	_publish()
	_check_follow()


func _publish() -> void:
	if active() and is_leader() and str(api.call("get_data", _lobby, GO_KEY)) != str(_game_lobby):
		api.call("set_data", _lobby, GO_KEY, str(_game_lobby))


## Member: asks (once per game lobby) to follow the leader into theirs.
func _check_follow() -> void:
	if not active() or is_leader():
		return
	var text: String = str(api.call("get_data", _lobby, GO_KEY))
	var go: int = text.to_int() if text.is_valid_int() else 0
	if go <= 0:
		_followed = 0
		return
	if go == _game_lobby or go == _followed:
		return
	_followed = go
	follow.emit(go)


func _on_created(ok: bool, lobby: int) -> void:
	if not _creating:
		if ok:
			api.call("leave", lobby)  # canceled meanwhile
		return
	_creating = false
	if not ok:
		_waiting_invites.clear()
		failed.emit(CREATE_FAILED)
		return
	_lobby = lobby
	_was_leader = true
	_publish()
	for id: int in _waiting_invites:
		api.call("invite", lobby, id)
	_waiting_invites.clear()
	changed.emit()


func _on_entered(ok: bool, lobby: int) -> void:
	if lobby != _joining:
		return
	_joining = 0
	if not ok:
		failed.emit(JOIN_FAILED)
		return
	_lobby = lobby
	_was_leader = false
	changed.emit()
	_check_follow()


func _on_members_changed(lobby: int) -> void:
	if lobby != _lobby:
		return
	# The leader left and Steam made us the owner: the party follows us now
	var leader: bool = is_leader()
	if leader and not _was_leader:
		_publish()
	_was_leader = leader
	changed.emit()


func _on_data_changed(lobby: int) -> void:
	if lobby == _lobby:
		_check_follow()
