extends Node
## Two-account Steam check of friends-only lobbies and invites (docs/decisions/2026-12-08-lobby-invites.md).
## Needs two PCs, each signed in to Steam with its own account, the two being Steam friends. Runs
## headless (no window), through the game's own SteamLobbies:
##   PC B first:  godot --headless --path . res://tests/tools/steam_pair.tscn -- --role=friend
##   then PC A:   godot --headless --path . res://tests/tools/steam_pair.tscn -- --role=host --friend=<id>
## host: makes a friends-only lobby and invites the friend given as --friend=<steam id> once they
## are in the game, until they join. (Without --friend it invites every friend in app 480, which
## is shared with other games: always pass it on a real account.)
## friend: refreshes the browser list until a friend's lobby shows, waits for the invite, joins.
## Both print STEP lines and end with RESULT: PASS or RESULT: FAIL; --wait=<seconds> is the limit
## (host 360, friend 1200). Never run two on one PC with one account.

const POLL_S: float = 5.0

var _steam := SteamLobbies.new()
var _role: String = ""
var _friend: int = 0  ## host: the only friend to invite (0: any friend in the game)
var _left: float = 0.0
var _poll: float = 0.0
var _listed_friend: bool = false
var _invited_to: int = 0
var _joining: bool = false
var _done: bool = false
var _invites_sent: Dictionary[int, int] = {}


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
	if _left <= 0.0:
		_left = 360.0 if _role == "host" else 1200.0
	if not _steam.init(true):
		_end(false, "Steam init failed: %s" % _steam.error())
		return
	print("STEP %s signed in as %s (%d), %d friends" % [_role, _steam.persona_name(), Steam.getSteamID(), Steam.getFriendCount(Steam.FRIEND_FLAG_IMMEDIATE)])
	_steam.failed.connect(func(why: String) -> void: _end(false, why))
	if _role == "host":
		_steam.created.connect(func(id: int) -> void: print("STEP host made friends-only lobby %d" % id))
		Steam.lobby_chat_update.connect(_on_chat_update)
		_steam.create(1)
	else:
		_steam.listed.connect(_on_listed)
		_steam.invited.connect(_on_invited)
		_steam.joined.connect(_on_joined)


func _process(delta: float) -> void:
	if _done:
		return
	_left -= delta
	if _left <= 0.0:
		_end(false, "timed out (listed friend's lobby: %s, invite received: %s, invites sent: %s)" % [_listed_friend, _invited_to != 0, _invites_sent])
		return
	_poll -= delta
	if _poll > 0.0:
		return
	_poll = POLL_S
	if _role == "host" and _steam.in_lobby():
		var in_game: int = 0
		for f: Dictionary in _steam.friends():
			var id: int = f["id"] as int
			if not (f["in_game"] as bool) or (_friend != 0 and id != _friend):
				continue
			in_game += 1
			if _steam.invite(id):
				if not _invites_sent.has(id):
					print("STEP host invited %s (%d)" % [f["name"], id])
				_invites_sent[id] = int(_invites_sent.get(id, 0)) + 1
		if in_game == 0 and _invites_sent.is_empty():
			print("STEP host waiting: no friend is in the game yet (%d online)" % _steam.friends().size())
	elif _role == "friend" and not _joining:
		_steam.list()


func _on_listed(lobbies: Array[Dictionary]) -> void:
	for e: Dictionary in lobbies:
		if e.get("friend", false) as bool and not _listed_friend:
			_listed_friend = true
			print("STEP friend sees the friend's lobby in the browser list: %s" % [e])
	_maybe_join()


func _on_invited(lobby_id: int, from_id: int, from_name: String) -> void:
	if _invited_to == 0:
		print("STEP friend got an in-game invite to lobby %d from %s (%d)" % [lobby_id, from_name, from_id])
	_invited_to = lobby_id
	_maybe_join()


func _maybe_join() -> void:
	if _listed_friend and _invited_to != 0 and not _joining:
		_joining = true
		_steam.join(_invited_to)


func _on_joined(lobby_id: int, lobby_owner: int) -> void:
	print("STEP friend joined lobby %d (owner %d)" % [lobby_id, lobby_owner])
	await get_tree().create_timer(4.0).timeout
	_end(true, "friends-only lobby listed, invite received in game, joined")


func _on_chat_update(lobby_id: int, changed_id: int, _making_change_id: int, chat_state: int) -> void:
	if lobby_id != _steam.lobby_id or chat_state != Steam.CHAT_MEMBER_STATE_CHANGE_ENTERED:
		return
	print("STEP host: %s (%d) joined the lobby" % [_steam.name_of(changed_id), changed_id])
	await get_tree().create_timer(4.0).timeout
	_end(true, "a friend joined the friends-only lobby")


func _end(ok: bool, why: String) -> void:
	if _done:
		return
	_done = true
	_steam.leave()
	print("RESULT: %s (%s) %s" % ["PASS" if ok else "FAIL", _role, why])
	get_tree().quit(0 if ok else 1)
