extends Node
## Two-account Steam check of parties and of what bans and quick play read from a lobby
## (docs/decisions/2026-12-08-bans-quickplay-parties.md). Needs two PCs, each signed in to Steam
## with its own account, the two being Steam friends. Runs headless, through the game's own
## SteamLobbies, SteamPartyApi and Party:
##   PC B first:  godot --headless --path . res://tests/tools/steam_party_pair.tscn -- --role=friend
##   then PC A:   godot --headless --path . res://tests/tools/steam_party_pair.tscn -- --role=host --friend=<id>
## host: opens a public game lobby, invites the friend to a party (a second lobby), and once they
##   are in it says which game lobby it is in; when the friend arrives there it leaves the party.
## friend: gets the party invite in the game, enters the party, is told to follow, finds the game
##   lobby in the browser list with its host's Steam id (what a ban hides and quick play picks),
##   joins it while staying in the party, and becomes the party's leader when the host leaves it.
## Both print STEP lines and end with RESULT: PASS or RESULT: FAIL; --wait=<seconds> is the limit
## (host 360, friend 1200). Never run two on one PC with one account.

const POLL_S: float = 5.0

var _steam := SteamLobbies.new()
var _party := Party.new()
var _role: String = ""
var _friend: int = 0  ## host: the friend to invite
var _left: float = 0.0
var _poll: float = 0.0
var _done: bool = false
var _stage: String = "start"
var _follow_to: int = 0
var _host_id: int = 0
var _joining: bool = false


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--role="):
			_role = a.trim_prefix("--role=")
		elif a.begins_with("--friend="):
			_friend = a.trim_prefix("--friend=").to_int()
		elif a.begins_with("--wait="):
			_left = a.trim_prefix("--wait=").to_float()
	if _role != "host" and _role != "friend":
		_end(false, "pass --role=host or --role=friend")
		return
	if _role == "host" and _friend == 0:
		_end(false, "pass --friend=<steam id>")
		return
	if _left <= 0.0:
		_left = 360.0 if _role == "host" else 1200.0
	if not _steam.init(true):
		_end(false, "Steam init failed: %s" % _steam.error())
		return
	add_child(_party)
	_party.setup(SteamPartyApi.new(_steam))
	print("STEP %s signed in as %s (%d)" % [_role, _steam.persona_name(), Steam.getSteamID()])
	_steam.failed.connect(func(why: String) -> void: _end(false, "game lobby: " + why))
	_party.failed.connect(func(why: String) -> void: _end(false, "party: " + why))
	_party.changed.connect(_on_party_changed)
	if _role == "host":
		_steam.created.connect(_on_game_lobby_created)
		Steam.lobby_chat_update.connect(_on_chat_update)
		_steam.create(2)
	else:
		_steam.party_invited.connect(_on_party_invited)
		_steam.invited.connect(func(lobby: int, _from: int, _name: String) -> void:
			print("STEP friend got a LOBBY invite to %d (not expected: the party invite is tagged a party's)" % lobby))
		_party.follow.connect(_on_follow)
		_steam.listed.connect(_on_listed)
		_steam.joined.connect(_on_game_joined)
		_stage = "waiting for the party invite"


func _process(delta: float) -> void:
	if _done:
		return
	_left -= delta
	if _left <= 0.0:
		_end(false, "timed out at: %s" % _stage)
		return
	_poll -= delta
	if _poll > 0.0:
		return
	_poll = POLL_S
	if _role == "host" and _stage == "inviting":
		for f: Dictionary in _steam.friends():
			if f["id"] == _friend and f["in_game"] as bool:
				if _party.invite(_friend):
					print("STEP host invited %s to the party (party lobby %d)" % [f["name"], _party.lobby_id()])
	elif _role == "friend" and _stage == "finding the game lobby in the list":
		_steam.list()


# ---- Host

func _on_game_lobby_created(id: int) -> void:
	print("STEP host made public game lobby %d (host data: %s)" % [id, Steam.getLobbyData(id, "host")])
	_stage = "inviting"


func _on_party_changed() -> void:
	var names: Array = _party.members().map(func(m: Dictionary) -> String: return "%s%s" % [m["name"], "*" if m["leader"] else ""])
	print("STEP %s party: active %s, lobby %d, members %s, leader %s" % [_role, _party.active(), _party.lobby_id(), names, _party.is_leader()])
	if _role == "host" and _stage == "inviting" and _party.size() == 2:
		print("STEP host is in two lobbies at once: game %d (%d members), party %d (%d members)" % [
				_steam.lobby_id, Steam.getNumLobbyMembers(_steam.lobby_id), _party.lobby_id(), Steam.getNumLobbyMembers(_party.lobby_id())])
		_stage = "waiting for the friend in the game lobby"
		_party.set_game_lobby(_steam.lobby_id)
	elif _role == "friend" and _stage == "waiting to lead the party" and _party.active() and _party.is_leader():
		_end(true, "party invite in game, entered, followed into the game lobby, listed with its host, leads after the host left")


func _on_chat_update(lobby_id: int, changed_id: int, _making_change_id: int, chat_state: int) -> void:
	if _role != "host" or lobby_id != _steam.lobby_id or changed_id != _friend or chat_state != Steam.CHAT_MEMBER_STATE_CHANGE_ENTERED:
		return
	print("STEP host: the friend followed into the game lobby")
	_stage = "leaving the party"
	await get_tree().create_timer(4.0).timeout
	_party.leave()
	await get_tree().create_timer(6.0).timeout
	_end(true, "two lobbies at once, the friend joined the party and followed into the game lobby")


# ---- Friend

func _on_party_invited(lobby: int, from: int, from_name: String) -> void:
	if _stage != "waiting for the party invite":
		return
	print("STEP friend got a party invite to %d from %s (%d)" % [lobby, from_name, from])
	_host_id = from
	_stage = "entering the party"
	_party.accept(lobby)


func _on_follow(game_lobby: int) -> void:
	print("STEP friend is told to follow into game lobby %d" % game_lobby)
	_follow_to = game_lobby
	_stage = "finding the game lobby in the list"
	_poll = 0.0


func _on_listed(lobbies: Array[Dictionary]) -> void:
	if _stage != "finding the game lobby in the list" or _joining:
		return
	for e: Dictionary in lobbies:
		if e["id"] != _follow_to:
			continue
		var hidden: bool = SteamLobbies.without_hosts(lobbies, PackedInt64Array([_host_id])).all(func(l: Dictionary) -> bool: return l["id"] != _follow_to)
		var picked: int = SteamLobbies.pick_quick(lobbies, GameVersion.current(), "", _party.size(), PackedInt64Array(), PackedInt64Array())
		print("STEP friend sees it in the list: %s; a ban on its host hides it: %s; quick play would pick %d" % [e, hidden, picked])
		if e["host"] != _host_id or not hidden:
			_end(false, "the listed lobby's host is %s, expected %d" % [e["host"], _host_id])
			return
		_joining = true
		_stage = "joining the game lobby"
		_steam.join(_follow_to)
		return
	print("STEP friend: game lobby %d not in the list yet (%d listed)" % [_follow_to, lobbies.size()])


func _on_game_joined(lobby: int, lobby_owner: int) -> void:
	print("STEP friend joined game lobby %d (owner %d) and is still in the party: %s (%d members)" % [
			lobby, lobby_owner, _party.active(), Steam.getNumLobbyMembers(_party.lobby_id())])
	if not _party.active():
		_end(false, "joining the game lobby dropped the party")
		return
	_party.set_game_lobby(lobby)
	_stage = "waiting to lead the party"


func _end(ok: bool, why: String) -> void:
	if _done:
		return
	_done = true
	_party.leave()
	_steam.leave()
	print("RESULT: %s (%s) %s" % ["PASS" if ok else "FAIL", _role, why])
	get_tree().quit(0 if ok else 1)
