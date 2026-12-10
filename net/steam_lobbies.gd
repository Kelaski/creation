class_name SteamLobbies
extends RefCounted
## Every GodotSteam call the game makes: init, persona names, lobby create / join / list,
## privacy, friends' lobbies, invites (sent and received), Steam's "Join Game" and the `+connect_lobby <id>` launch argument (ported
## from TagRush net.gd). NetSession owns one. Nothing outside this file calls the Steam singleton,
## and nothing here calls it unless init() succeeded, so headless and ENet runs never touch Steam.
##
## Steam callbacks: init() asks steamInitEx for embedded callbacks (its second argument), so
## GodotSteam runs Steam.run_callbacks() itself every frame; nobody else calls it.
##
## Lobby data is written by whoever made the lobby: everything read back is sanitized.

## Host: our lobby exists (we are its owner). NetSession starts the Steam peer from here.
signal created(lobby_id: int)
## The open lobbies list() asked for: [{id, name, version, mode, status, players, max}].
signal listed(lobbies: Array[Dictionary])
## Joiner: we are in the lobby; `owner` is the host's Steam id.
signal joined(lobby_id: int, owner: int)
## Creating or joining a lobby went wrong.
signal failed(reason: String)
## Steam's "Join Game" (friends list, an accepted invite) while the game runs.
signal join_requested(lobby_id: int)
## A friend invited us to their lobby of this game while the game runs (`from_name` may be "").
signal invited(lobby_id: int, from_id: int, from_name: String)

## A friend invited us to their party (a party lobby: Party) while the game runs.
signal party_invited(lobby_id: int, from_id: int, from_name: String)
## Steam asked us to join a lobby that turned out to be a party's.
signal party_join_requested(lobby_id: int)
## create_party_lobby()'s answer.
signal party_lobby_created(ok: bool, lobby_id: int)

const APP_ID: int = 480  ## Spacewar, Valve's shared test app, until the game has its own
const LOBBY_GAME: String = "creation"  ## lobby tag: app 480 is shared, so lobbies are filtered by it
const PARTY_GAME: String = "creation-party"  ## a party lobby's tag: never in the browser, never a game to join
const NOT_RUNNING: String = "Couldn't connect to Steam. Start Steam and sign in, then restart to play online."
const MAX_NAME: int = 24
const MAX_VERSION: int = 32  ## fits every release tag whole: dev ones (dev-v2026.12.09.2) are 17+ characters
const MAX_MODE: int = 16
const MAX_STATUS: int = 24
const LIST_COUNT: int = 50
const FRIENDS_TAG: String = "friends"  ## lobby data "privacy" of a friends-only lobby
const VOUCH_KEY: String = "inv"  ## lobby member data: the Steam ids this member invited, comma separated
const MAX_VOUCHES: int = 32
const FRIEND_RELATIONSHIP: int = 3  ## Steam's k_EFriendRelationshipFriend
const FRIENDS_ONLY_LOBBY: String = "That lobby is for the host's friends."
const FRIEND_DATA_WAIT_S: float = 3.0  ## list() waits this long at most for friends' lobby data

var lobby_id: int = 0  ## the Steam lobby we are in (0: none)

var _ok: bool = false
var _error: String = NOT_RUNNING
var _hosting: bool = false  ## waiting for Steam to create our lobby
var _joining: int = 0  ## the lobby we asked Steam to enter
var _data: Dictionary[String, String] = {}  ## host: lobby data already set (skips repeats)
var _type: int = -1  ## host: lobby type already set
var _privacy: int = 2  ## host: Lobby's privacy setting (0 invite only, 1 friends only, 2 public)
var _vouched: PackedInt64Array = []  ## who we invited to the lobby we are in (our member data, VOUCH_KEY)
var _welcome: Dictionary[int, bool] = {}  ## lobbies we were invited or asked into
var _invites: Dictionary[int, int] = {}  ## invites whose lobby data is on its way: lobby -> who invited us
var _creates: Array[bool] = []  ## createLobby calls Steam has not answered, in order (true: a party's)
var _party_lobbies: Dictionary[int, bool] = {}  ## party lobbies we are in or entering: not the game lobby's callbacks
var _requests: Dictionary[int, bool] = {}  ## join requests whose lobby data is on its way
var _list_run: int = 0  ## counts list() calls: answers to an older one are dropped
var _list_public: Array[Dictionary] = []  ## list(): Steam's lobby list, once it answered
var _list_public_done: bool = false
var _list_friends: PackedInt64Array = []  ## list(): the lobbies our friends are in
var _list_waiting: Dictionary[int, bool] = {}  ## list(): friends' lobbies whose data is still on its way


## Connects to Steam. False (with error()) when Steam isn't running, or headless, where Steam
## is never touched unless `headless_too` (a server process the host's game started, which takes
## its friends' Steam connections: docs/decisions/2026-12-02-local-server.md).
func init(headless_too: bool = false) -> bool:
	if _ok:
		return true
	if (DisplayServer.get_name() == "headless" and not headless_too) or not Engine.has_singleton("Steam"):
		_error = NOT_RUNNING
		return false
	var r: Dictionary = Steam.steamInitEx(APP_ID, true)  # true: embedded callbacks
	if int(r.get("status", -1)) != 0:  # 0 = OK
		_error = NOT_RUNNING
		push_warning("Steam init failed: %s" % r)
		return false
	_ok = true
	_error = ""
	Steam.lobby_created.connect(_on_lobby_created)
	Steam.lobby_joined.connect(_on_lobby_joined)
	Steam.join_requested.connect(_on_join_requested)
	Steam.lobby_match_list.connect(_on_lobby_match_list)
	Steam.lobby_data_update.connect(_on_lobby_data_update)
	Steam.lobby_invite.connect(_on_lobby_invite)
	return true


func available() -> bool:
	return _ok


## Why Steam isn't available ("" when it is).
func error() -> String:
	return _error


## Our own Steam name, sanitized ("" without Steam).
func persona_name() -> String:
	return sanitize(Steam.getPersonaName()) if _ok else ""


## Someone's Steam name, sanitized; "" without Steam or while Steam doesn't know it yet (it gives
## the id meanwhile).
func name_of(steam_id: int) -> String:
	if not _ok or steam_id == 0:
		return ""
	return known_name(Steam.getFriendPersonaName(steam_id), steam_id)


## Our lobby's members' Steam ids (empty without Steam or a lobby).
func member_ids() -> PackedInt64Array:
	var out: PackedInt64Array = []
	if not _ok or lobby_id == 0:
		return out
	for i: int in Steam.getNumLobbyMembers(lobby_id):
		out.append(Steam.getLobbyMemberByIndex(lobby_id, i))
	return out


## Host: whether this Steam account is in our lobby and may play (only such members may: the
## lobby enforces Invite only and the player cap, playing_member_ids() Friends only; a bare Steam
## connection enforces nothing).
func is_member(steam_id: int) -> bool:
	if not _ok or lobby_id == 0 or steam_id == 0:
		return false
	return playing_member_ids().has(steam_id)


## Host: our lobby's members who may play. All of them, except in a friends-only lobby: Steam lists
## that one like a public lobby (so the host's Steam privacy can't hide it from friends), and the
## game lets in the host's Steam friends and whoever a player in it invited.
func playing_member_ids() -> PackedInt64Array:
	var members: PackedInt64Array = member_ids()
	if _privacy != 1 or members.is_empty():
		return members
	var vouches: Dictionary[int, PackedInt64Array] = {}
	for m: int in members:
		vouches[m] = parse_vouches(Steam.getLobbyMemberData(lobby_id, m, VOUCH_KEY))
	return allowed_members(members, Steam.getSteamID(), _friend_ids(), vouches, true)


## Host: creates a lobby; created or failed follows.
func create(privacy: int, max_players: int = 10) -> void:
	leave()
	if not _ok:
		failed.emit.call_deferred(_error)
		return
	_hosting = true
	_type = lobby_type(privacy)  # the lobby is made with it: the first mirror needn't set it again
	_privacy = privacy
	_creates.append(false)
	Steam.createLobby(_type, max_players)


## Party: makes a party lobby (invisible: Steam lets a player be in one beside their game lobby);
## party_lobby_created follows.
func create_party_lobby(max_members: int) -> void:
	if not _ok:
		party_lobby_created.emit.call_deferred(false, 0)
		return
	_creates.append(true)
	Steam.createLobby(Steam.LOBBY_TYPE_INVISIBLE, max_members)


## Party: enters a party lobby (Steam's lobby_joined answers; SteamPartyApi takes it).
func party_enter(lobby: int) -> void:
	if not _ok or lobby <= 0:
		return
	_party_lobbies[lobby] = true
	Steam.joinLobby(lobby)


func party_exit(lobby: int) -> void:
	if _party_lobbies.erase(lobby) and _ok:
		Steam.leaveLobby(lobby)


## Steam asked us into a lobby (its "Join Game", an accepted Steam invite, a `+connect_lobby`
## launch). Its data says whether it is a game's or a party's: join_requested or
## party_join_requested follows.
func request_join(lobby: int) -> void:
	if not _ok or lobby <= 0:
		return
	_welcome[lobby] = true
	_requests[lobby] = true
	if not Steam.requestLobbyData(lobby):
		_requests.erase(lobby)
		join_requested.emit(lobby)


## Host: who can find and join the lobby (Lobby's privacy: 0 invite only, 1 friends, 2 public).
func set_privacy(p: int) -> void:
	var t: int = lobby_type(p)
	if not _ok or lobby_id == 0:
		return
	_privacy = p
	set_lobby_data("privacy", privacy_tag(p))
	if t == _type:
		return
	_type = t
	Steam.setLobbyType(lobby_id, t)


## Host: one lobby data field (what the browser shows).
func set_lobby_data(key: String, value: String) -> void:
	if not _ok or lobby_id == 0 or (_data.has(key) and _data[key] == value):
		return
	_data[key] = value
	Steam.setLobbyData(lobby_id, key, value)


## Asks Steam for this game's lobbies we could join; listed follows. Two sources: Steam's lobby
## list (public and friends-only lobbies: the game makes both as listed lobbies and hides a friends-only
## one from everyone but the host's friends, for_viewer) and the lobbies our friends are in.
func list() -> void:
	if not _ok:
		var none: Array[Dictionary] = []
		listed.emit.call_deferred(none)
		return
	_list_run += 1
	_list_public.clear()
	_list_public_done = false
	_list_waiting.clear()
	var playing: Array[Dictionary] = []
	for i: int in Steam.getFriendCount(Steam.FRIEND_FLAG_IMMEDIATE):
		playing.append(Steam.getFriendGamePlayed(Steam.getFriendByIndex(i, Steam.FRIEND_FLAG_IMMEDIATE)))
	_list_friends = friend_lobby_ids(playing)
	for id: int in _list_friends:
		if id != lobby_id and Steam.requestLobbyData(id):
			_list_waiting[id] = true
	if not _list_waiting.is_empty():
		var tree := Engine.get_main_loop() as SceneTree
		if tree != null:
			tree.create_timer(FRIEND_DATA_WAIT_S).timeout.connect(_on_friend_data_timeout.bind(_list_run))
		else:
			_list_waiting.clear()
	Steam.addRequestLobbyListStringFilter("game", LOBBY_GAME, Steam.LOBBY_COMPARISON_EQUAL)
	Steam.addRequestLobbyListDistanceFilter(Steam.LOBBY_DISTANCE_FILTER_WORLDWIDE)
	Steam.addRequestLobbyListResultCountFilter(LIST_COUNT)
	Steam.requestLobbyList()


## Joiner: enters a lobby; joined or failed follows.
func join(id: int) -> void:
	leave()
	if not _ok:
		failed.emit.call_deferred(_error)
		return
	if id <= 0:
		failed.emit.call_deferred("That lobby doesn't exist any more.")
		return
	_joining = id
	Steam.joinLobby(id)


## Leaves the lobby we are in, and cancels a create or join still waiting on Steam.
func leave() -> void:
	_hosting = false
	_joining = 0
	_data.clear()
	_type = -1
	_vouched.clear()
	if _ok and lobby_id != 0:
		Steam.leaveLobby(lobby_id)
	lobby_id = 0


## Whether we are in a Steam lobby (ours or a friend's): there is something to invite to.
func in_lobby() -> bool:
	return _ok and lobby_id != 0


## Our Steam friends to invite, as invite_list gives them (empty without Steam).
func friends() -> Array[Dictionary]:
	var raw: Array[Dictionary] = []
	if not _ok:
		return raw
	for i: int in Steam.getFriendCount(Steam.FRIEND_FLAG_IMMEDIATE):
		var id: int = Steam.getFriendByIndex(i, Steam.FRIEND_FLAG_IMMEDIATE)
		raw.append({
			"id": id,
			"name": Steam.getFriendPersonaName(id),
			"state": Steam.getFriendPersonaState(id),
			"app": int(Steam.getFriendGamePlayed(id).get("id", 0)),
		})
	return invite_list(raw)


## Invites a friend to the lobby we are in. With the game open they get the invite in the game
## (invited); otherwise Steam shows it and launches the game into the lobby (`+connect_lobby`).
## False when it can't be sent (no Steam, no lobby). Steam doesn't say whether it arrived.
func invite(steam_id: int) -> bool:
	if not _ok or lobby_id == 0 or steam_id <= 0:
		return false
	# A friends-only lobby lets in whoever a player in it invited: the host reads this.
	if not _vouched.has(steam_id):
		_vouched.append(steam_id)
		if _vouched.size() > MAX_VOUCHES:
			_vouched = _vouched.slice(_vouched.size() - MAX_VOUCHES)
		var ids: PackedStringArray = []
		for v: int in _vouched:
			ids.append(str(v))
		Steam.setLobbyMemberData(lobby_id, VOUCH_KEY, ",".join(ids))
	return Steam.inviteUserToLobby(lobby_id, steam_id)


## Raw friends ({id, name, state: Steam's persona state, app: the app they are in or 0}) to the
## invite screen's list [{id, name, in_game}]: online friends only (state 0 is offline), names
## sanitized (unknown ones dropped), those already in this game first, then by name.
static func invite_list(raw: Array[Dictionary]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for f: Dictionary in raw:
		var id: int = int(f.get("id", 0))
		var friend_name: String = known_name(str(f.get("name", "")), id)
		if id <= 0 or int(f.get("state", 0)) == 0 or friend_name == "":
			continue
		out.append({"id": id, "name": friend_name, "in_game": int(f.get("app", 0)) == APP_ID})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a["in_game"] != b["in_game"]:
			return a["in_game"] as bool
		return (a["name"] as String).naturalnocasecmp_to(b["name"] as String) < 0)
	return out


## A persona name as Steam gave it, sanitized; "" when Steam doesn't know it yet (empty,
## "[unknown]", or the account id itself). Other numeric names are real names.
static func known_name(persona: String, steam_id: int) -> String:
	if persona == "" or persona == "[unknown]" or persona == str(steam_id):
		return ""
	return sanitize(persona)


## The lobby Steam launched us to join (`+connect_lobby <id>`, from an invite or the friends
## list), or 0.
static func launch_lobby(args: PackedStringArray) -> int:
	var i: int = args.find("+connect_lobby")
	if i >= 0 and i + 1 < args.size() and args[i + 1].is_valid_int():
		return maxi(args[i + 1].to_int(), 0)
	return 0


## Steam's lobby type for Lobby's privacy setting. Friends only is a listed (public) lobby too:
## Steam shows its own friends-only type only to friends who can see what the host is playing,
## which a host's Steam privacy settings can turn off. The game does the hiding (for_viewer) and
## the letting in (allowed_members) itself.
static func lobby_type(privacy: int) -> int:
	if privacy == 0:
		return Steam.LOBBY_TYPE_PRIVATE
	return Steam.LOBBY_TYPE_PUBLIC


## The lobby data "privacy" for Lobby's privacy setting: FRIENDS_TAG for friends only.
static func privacy_tag(privacy: int) -> String:
	return FRIENDS_TAG if privacy == 1 else ""


## The browser's list (merge_lobbies' output) for a player with these Steam friends: a
## friends-only lobby stays only if its host is one of them; lobbies hosted by a friend are marked
## `friend` and come first.
static func for_viewer(lobbies: Array[Dictionary], friends: PackedInt64Array) -> Array[Dictionary]:
	var first: Array[Dictionary] = []
	var rest: Array[Dictionary] = []
	for l: Dictionary in lobbies:
		var host: int = int(l.get("host", 0))
		var hosted_by_friend: bool = host != 0 and friends.has(host)
		if l.get("friends_only", false) as bool and not hosted_by_friend:
			continue
		var e: Dictionary = l.duplicate()
		if hosted_by_friend:
			e["friend"] = true
		if e.get("friend", false) as bool:
			first.append(e)
		else:
			rest.append(e)
	return first + rest


## Host: who of a lobby's `members` may play. Everyone unless `friends_only`; then the host, the
## host's Steam `friends`, and whoever was invited by someone who may play (`vouches`: member ->
## the ids they say they invited; a member's word counts only once they may play themselves).
static func allowed_members(members: PackedInt64Array, host: int, friends: PackedInt64Array,
		vouches: Dictionary[int, PackedInt64Array], friends_only: bool) -> PackedInt64Array:
	if not friends_only:
		return members
	var ok: Dictionary[int, bool] = {}
	for m: int in members:
		if m == host or friends.has(m):
			ok[m] = true
	var grew: bool = true
	while grew:
		grew = false
		for m: int in members:
			if not ok.has(m):
				continue
			var said: PackedInt64Array = vouches.get(m, PackedInt64Array())
			for v: int in said:
				if not ok.has(v) and members.has(v):
					ok[v] = true
					grew = true
	var out: PackedInt64Array = []
	for m: int in members:
		if ok.has(m):
			out.append(m)
	return out


## A member's VOUCH_KEY data to Steam ids: untrusted text, so junk is dropped and the list capped.
static func parse_vouches(text: String) -> PackedInt64Array:
	var out: PackedInt64Array = []
	for part: String in text.split(",", false):
		var t: String = part.strip_edges()
		if t.is_valid_int() and t.to_int() > 0 and not out.has(t.to_int()):
			out.append(t.to_int())
			if out.size() >= MAX_VOUCHES:
				break
	return out


## The lobbies our friends are in, from what Steam says each friend is playing
## (Steam.getFriendGamePlayed: {id: the app, lobby, ...}, empty when not in a game): this app's
## only, each once, in the friends' order.
static func friend_lobby_ids(playing: Array[Dictionary]) -> PackedInt64Array:
	var out: PackedInt64Array = []
	for g: Dictionary in playing:
		var lobby: int = int(g.get("lobby", 0))
		if int(g.get("id", 0)) == APP_ID and lobby > 0 and not out.has(lobby):
			out.append(lobby)
	return out


## The browser's list from both sources (each as parse_lobbies gives it): friends' lobbies first,
## then the rest of Steam's list, every entry with `friend` (a friend of ours is in it).
static func merge_lobbies(from_list: Array[Dictionary], from_friends: Array[Dictionary]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var seen: Dictionary[int, bool] = {}
	for e: Dictionary in from_friends:
		var id: int = int(e.get("id", 0))
		if seen.has(id):
			continue
		seen[id] = true
		var f: Dictionary = e.duplicate()
		f["friend"] = true
		out.append(f)
	for e: Dictionary in from_list:
		var id: int = int(e.get("id", 0))
		if seen.has(id):
			continue
		seen[id] = true
		var p: Dictionary = e.duplicate()
		p["friend"] = false
		out.append(p)
	return out


## Raw lobby entries ({id, game, name, version, mode, status, players, max}) to what the browser
## shows: other games' lobbies dropped, the untrusted text sanitized and capped.
static func parse_lobbies(raw: Array[Dictionary]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for e: Dictionary in raw:
		if str(e.get("game", "")) != LOBBY_GAME:
			continue
		out.append({
			"id": int(e.get("id", 0)),
			"name": sanitize(str(e.get("name", ""))),
			"version": sanitize(str(e.get("version", "")), MAX_VERSION),
			"mode": sanitize(str(e.get("mode", "")), MAX_MODE),
			"status": sanitize(str(e.get("status", "")), MAX_STATUS),
			"players": int(e.get("players", 0)),
			"max": int(e.get("max", 0)),
			"host": _host_id(e.get("host", 0)),
			"friends_only": str(e.get("privacy", "")) == FRIENDS_TAG,
		})
	return out


## A lobby's host as its lobby data says it (a decimal Steam id); 0 when missing or not a number.
static func _host_id(value: Variant) -> int:
	if value is int:
		return maxi(value as int, 0)
	var text: String = str(value)
	return maxi(text.to_int(), 0) if text.is_valid_int() else 0


## Quick play's pick from the browser's list (in its order: friends' lobbies, then Steam's nearest
## first): the first lobby on our version with someone in it and `places` free, playing `mode`
## ("": any), not hosted by one of `banned_hosts` and not in `tried`. Its id, or 0.
static func pick_quick(lobbies: Array[Dictionary], version: String, mode: String, places: int,
		banned_hosts: PackedInt64Array, tried: PackedInt64Array) -> int:
	for l: Dictionary in lobbies:
		var id: int = int(l.get("id", 0))
		var players: int = int(l.get("players", 0))
		if id == 0 or tried.has(id) or str(l.get("version", "")) != version:
			continue
		if players <= 0 or players + maxi(places, 1) > int(l.get("max", 0)):
			continue
		if mode != "" and str(l.get("mode", "")) != mode:
			continue
		if l.get("friends_only", false) as bool:
			continue  # quick play is for public lobbies
		var host: int = int(l.get("host", 0))
		if host != 0 and banned_hosts.has(host):
			continue
		return id
	return 0


## `lobbies` (parse_lobbies' output) without those hosted by one of `hosts` (Steam ids): a player's
## ban list also hides the banned players' own lobbies.
static func without_hosts(lobbies: Array[Dictionary], hosts: PackedInt64Array) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for l: Dictionary in lobbies:
		var host: int = int(l.get("host", 0))
		if host == 0 or not hosts.has(host):
			out.append(l)
	return out


## Text from other players (names, lobby data) made safe to show: control, C1, zero-width and
## bidi-override characters and stray surrogates removed, tabs and newlines turned into spaces,
## runs of spaces collapsed, trimmed, at most max_len characters (TagRush's Sanitize).
static func sanitize(s: String, max_len: int = MAX_NAME) -> String:
	s = s.left(max_len * 4)
	var out := PackedStringArray()
	for i: int in s.length():
		var c: int = s.unicode_at(i)
		if c == 9 or c == 10 or c == 13:
			c = 32
		if c < 32 or c == 127 or (c >= 0x80 and c <= 0x9F):
			continue
		if (c >= 0x200B and c <= 0x200F) or (c >= 0x202A and c <= 0x202E) or (c >= 0x2060 and c <= 0x2069) or c == 0xFEFF:
			continue
		if c >= 0xD800 and c <= 0xDFFF:
			continue
		out.append(String.chr(c))
	return " ".join("".join(out).split(" ", false)).left(max_len).strip_edges()


func _on_lobby_created(result: int, id: int) -> void:
	var for_party: bool = not _creates.is_empty() and _creates.pop_front() as bool
	if for_party:
		var ok: bool = result == Steam.RESULT_OK
		if ok:
			_party_lobbies[id] = true
			Steam.setLobbyJoinable(id, true)
			Steam.setLobbyData(id, "game", PARTY_GAME)
		party_lobby_created.emit(ok, id)
		return
	if not _hosting:
		if result == Steam.RESULT_OK:
			Steam.leaveLobby(id)  # canceled before Steam answered
		return
	_hosting = false
	if result != Steam.RESULT_OK:
		failed.emit("Steam couldn't create a lobby (error %d). Try again." % result)
		return
	lobby_id = id
	Steam.setLobbyJoinable(id, true)
	set_lobby_data("game", LOBBY_GAME)
	set_lobby_data("version", GameVersion.current())
	set_lobby_data("name", persona_name())
	set_lobby_data("host", str(Steam.getSteamID()))
	set_lobby_data("mode", "ffa")
	set_lobby_data("status", "In lobby")
	set_lobby_data("privacy", privacy_tag(_privacy))
	created.emit(id)


func _on_lobby_joined(lobby: int, _permissions: int, _locked: bool, response: int) -> void:
	if _party_lobbies.has(lobby) or (_creates.has(true) and lobby != _joining):
		return  # a party's lobby (SteamPartyApi's), or one being made
	if lobby != _joining:
		# Canceled before Steam answered (or our own new lobby): don't stay in it as a ghost.
		if response == Steam.CHAT_ROOM_ENTER_RESPONSE_SUCCESS and not _hosting and lobby != lobby_id:
			Steam.leaveLobby(lobby)
		return
	_joining = 0
	if response != Steam.CHAT_ROOM_ENTER_RESPONSE_SUCCESS:
		failed.emit(_enter_error(response))
		return
	var fail: String = ""
	var owner: int = Steam.getLobbyOwner(lobby)
	if Steam.getLobbyData(lobby, "game") != LOBBY_GAME:
		fail = "That isn't a lobby for this game."
	elif owner == Steam.getSteamID():
		fail = "That's your own lobby."
	elif Steam.getLobbyData(lobby, "privacy") == FRIENDS_TAG and not _welcome.has(lobby) \
			and Steam.getFriendRelationship(owner) != FRIEND_RELATIONSHIP:
		fail = FRIENDS_ONLY_LOBBY
	if fail != "":
		Steam.leaveLobby(lobby)
		failed.emit(fail)
		return
	lobby_id = lobby
	_vouched.clear()
	joined.emit(lobby, owner)


func _on_join_requested(lobby: int, _friend: int) -> void:
	request_join(lobby)


func _on_lobby_match_list(lobbies: Array) -> void:
	var raw: Array[Dictionary] = []
	for v: Variant in lobbies:
		raw.append(_raw_lobby(int(v)))
	_list_public = parse_lobbies(raw)
	_list_public_done = true
	_finish_list()


## Steam has (or couldn't get) a lobby's data: one of the friends' lobbies list() asked about.
func _on_lobby_data_update(_success: int, lobby: int, _member: int) -> void:
	if _invites.has(lobby):
		var from: int = _invites[lobby]
		_invites.erase(lobby)
		# App 480 is shared: only a lobby of this game (and not the one we are in) is shown.
		var tag: String = Steam.getLobbyData(lobby, "game")
		if lobby != lobby_id and tag == LOBBY_GAME:
			invited.emit(lobby, from, name_of(from))
		elif tag == PARTY_GAME and not _party_lobbies.has(lobby):
			party_invited.emit(lobby, from, name_of(from))
	if _requests.erase(lobby):
		if Steam.getLobbyData(lobby, "game") == PARTY_GAME:
			party_join_requested.emit(lobby)
		else:
			join_requested.emit(lobby)
	if _list_waiting.erase(lobby):
		_finish_list()


## A friend invited us to a lobby while the game runs. Its data (is it this game's?) is asked
## for first; invited follows from _on_lobby_data_update.
func _on_lobby_invite(inviter: int, lobby: int, _game: int) -> void:
	if lobby == 0 or lobby == lobby_id or _party_lobbies.has(lobby):
		return
	_invites[lobby] = inviter
	_welcome[lobby] = true
	if not Steam.requestLobbyData(lobby):
		_invites.erase(lobby)


func _on_friend_data_timeout(run: int) -> void:
	if run == _list_run and not _list_waiting.is_empty():
		_list_waiting.clear()
		_finish_list()


## list(): both sources answered (or the friends' side ran out of time), so the list goes out.
func _finish_list() -> void:
	if not _list_public_done or not _list_waiting.is_empty():
		return
	_list_public_done = false
	var raw: Array[Dictionary] = []
	for id: int in _list_friends:
		raw.append(_raw_lobby(id))
	listed.emit(for_viewer(merge_lobbies(_list_public, parse_lobbies(raw)), _friend_ids()))


## Our Steam friends' ids.
func _friend_ids() -> PackedInt64Array:
	var out: PackedInt64Array = []
	if not _ok:
		return out
	for i: int in Steam.getFriendCount(Steam.FRIEND_FLAG_IMMEDIATE):
		out.append(Steam.getFriendByIndex(i, Steam.FRIEND_FLAG_IMMEDIATE))
	return out


## What Steam knows of a lobby, as parse_lobbies takes it.
func _raw_lobby(id: int) -> Dictionary:
	return {
		"id": id,
		"game": Steam.getLobbyData(id, "game"),
		"name": Steam.getLobbyData(id, "name"),
		"version": Steam.getLobbyData(id, "version"),
		"mode": Steam.getLobbyData(id, "mode"),
		"status": Steam.getLobbyData(id, "status"),
		"host": Steam.getLobbyData(id, "host"),
		"privacy": Steam.getLobbyData(id, "privacy"),
		"players": Steam.getNumLobbyMembers(id),
		"max": Steam.getLobbyMemberLimit(id),
	}


static func _enter_error(response: int) -> String:
	match response:
		Steam.CHAT_ROOM_ENTER_RESPONSE_DOESNT_EXIST:
			return "That lobby doesn't exist any more."
		Steam.CHAT_ROOM_ENTER_RESPONSE_NOT_ALLOWED:
			return "You're not allowed into that lobby (it may be friends or invite only)."
		Steam.CHAT_ROOM_ENTER_RESPONSE_FULL:
			return "The lobby is full."
		Steam.CHAT_ROOM_ENTER_RESPONSE_BANNED:
			return "You're banned from that lobby."
	return "Couldn't join the lobby (Steam error %d)." % response
