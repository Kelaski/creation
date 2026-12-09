extends Node
## Parties (docs/decisions/2026-12-08-bans-quickplay-parties.md): Party's rules against a stand-in
## for Steam's lobbies (one Hub shared by every player's FakeApi), and the menu's party strip.
##   godot --headless --path . res://tests/headless/party_check.tscn

const ANN: int = 101
const BOB: int = 102
const CAT: int = 103
const DAN: int = 104
const EVE: int = 105


## Steam's side: lobbies with members in join order (the first is the owner) and data.
class Hub:
	extends RefCounted
	var lobbies: Dictionary[int, Dictionary] = {}  ## id -> {"members": Array[int], "max": int, "data": Dictionary}
	var apis: Dictionary[int, FakeApi] = {}
	var invites: Array[Array] = []  ## [from, to, lobby]
	var next_id: int = 9000
	var fail_create: bool = false

	func notify(lobby: int, what: StringName) -> void:
		for id: int in (lobbies[lobby]["members"] as Array).duplicate():
			apis[id].emit_signal(what, lobby)


class FakeApi:
	extends RefCounted
	signal created(ok: bool, lobby: int)
	signal entered(ok: bool, lobby: int)
	signal members_changed(lobby: int)
	signal data_changed(lobby: int)
	var hub: Hub
	var id: int

	func _init(h: Hub, my_id: int) -> void:
		hub = h
		id = my_id
		hub.apis[id] = self

	func me() -> int:
		return id

	func create(max_members: int) -> void:
		if hub.fail_create:
			created.emit(false, 0)
			return
		hub.next_id += 1
		hub.lobbies[hub.next_id] = {"members": [id], "max": max_members, "data": {}}
		created.emit(true, hub.next_id)

	func join(lobby: int) -> void:
		var l: Dictionary = hub.lobbies.get(lobby, {})
		if l.is_empty() or (l["members"] as Array).size() >= (l["max"] as int):
			entered.emit(false, lobby)
			return
		(l["members"] as Array).append(id)
		entered.emit(true, lobby)
		hub.notify(lobby, &"members_changed")

	func leave(lobby: int) -> void:
		if not hub.lobbies.has(lobby):
			return
		var m: Array = hub.lobbies[lobby]["members"]
		m.erase(id)
		if m.is_empty():
			hub.lobbies.erase(lobby)
		else:
			hub.notify(lobby, &"members_changed")

	func invite(lobby: int, friend: int) -> bool:
		hub.invites.append([id, friend, lobby])
		return true

	func member_ids(lobby: int) -> PackedInt64Array:
		return PackedInt64Array(hub.lobbies[lobby]["members"] as Array) if hub.lobbies.has(lobby) else PackedInt64Array()

	func owner(lobby: int) -> int:
		return int((hub.lobbies[lobby]["members"] as Array)[0]) if hub.lobbies.has(lobby) else 0

	func name_of(steam_id: int) -> String:
		return "P%d" % steam_id

	func set_data(lobby: int, key: String, value: String) -> void:
		if hub.lobbies.has(lobby) and owner(lobby) == id:
			(hub.lobbies[lobby]["data"] as Dictionary)[key] = value
			hub.notify(lobby, &"data_changed")

	func get_data(lobby: int, key: String) -> String:
		return str((hub.lobbies[lobby]["data"] as Dictionary).get(key, "")) if hub.lobbies.has(lobby) else ""


var _failed: int = 0
var _hub := Hub.new()
var _follows: Dictionary[int, Array] = {}
var _fails: Dictionary[int, Array] = {}


func _ready() -> void:
	_run_rules()
	await _run_menu()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _party(id: int) -> Party:
	var p := Party.new()
	p.name = "Party%d" % id
	add_child(p)
	p.setup(FakeApi.new(_hub, id))
	_follows[id] = []
	_fails[id] = []
	p.follow.connect(func(lobby: int) -> void: _follows[id].append(lobby))
	p.failed.connect(func(why: String) -> void: _fails[id].append(why))
	return p


func _run_rules() -> void:
	var ann: Party = _party(ANN)
	var bob: Party = _party(BOB)
	var cat: Party = _party(CAT)
	var dan: Party = _party(DAN)
	var eve: Party = _party(EVE)

	# Alone
	_check(not ann.active() and ann.is_leader() and ann.size() == 1 and ann.members().is_empty(), "no party: you pick your own games, a party of one")
	ann.set_game_lobby(500)
	ann.set_game_lobby(0)
	_check(_follows[ANN].is_empty(), "no party: nothing to follow")

	# The first invite starts the party
	_check(ann.invite(BOB) and ann.active(), "inviting a friend starts a party")
	_check(_hub.invites == [[ANN, BOB, ann.lobby_id()]], "...and the invite goes out once it exists (%s)" % [_hub.invites])
	_check(_hub.lobbies[ann.lobby_id()]["max"] == Party.MAX_MEMBERS, "a party holds %d" % Party.MAX_MEMBERS)
	_check(ann.is_leader() and ann.size() == 1, "its maker leads it")
	bob.accept(ann.lobby_id())
	_check(bob.active() and not bob.is_leader() and ann.size() == 2 and bob.size() == 2, "Bob accepts: a party of two, Ann leading")
	var names: Array = ann.members().map(func(m: Dictionary) -> String: return "%s%s" % [m["name"], "*" if m["leader"] else ""])
	_check(names == ["P101*", "P102"] and ann.members()[0]["me"] == true and bob.members()[1]["me"] == true, "members: the leader first (%s)" % [names])

	# Following the leader
	ann.set_game_lobby(700)
	_check(_follows[BOB] == [700] and _follows[ANN].is_empty(), "the leader enters a game lobby: Bob is asked to follow (%s)" % [_follows[BOB]])
	bob.set_game_lobby(700)
	_check(_follows[BOB] == [700], "...once")
	bob.set_game_lobby(0)  # couldn't get in, or left by himself
	_check(_follows[BOB] == [700], "a member who drops out is not dragged back into the same lobby")
	ann.set_game_lobby(0)
	_check(_follows[BOB] == [700], "the leader leaving to the menu moves nobody")
	ann.set_game_lobby(700)
	_check(_follows[BOB] == [700, 700], "the leader going back in asks again")
	bob.set_game_lobby(700)
	bob.set_game_lobby(900)  # a member wanders off; nobody else moves
	_check(_follows[ANN].is_empty(), "a member's own lobby moves nobody")

	# Joining a party whose leader is already in a game
	cat.accept(ann.lobby_id())
	_check(_follows[CAT] == [700] and ann.size() == 3, "joining a party in a game: straight after the leader")
	cat.set_game_lobby(700)
	bob.set_game_lobby(700)

	# Full
	dan.accept(ann.lobby_id())
	_check(ann.size() == 4, "four fit")
	eve.accept(ann.lobby_id())
	_check(not eve.active() and _fails[EVE] == [Party.JOIN_FAILED], "a fifth does not (%s)" % [_fails[EVE]])
	_check(not ann.invite(EVE) and _fails[ANN] == [Party.FULL], "...and a full party sends no more invites")
	dan.leave()
	_check(not dan.active() and ann.size() == 3 and dan.size() == 1, "Dan leaves: three")

	# The leader leaves: the next member leads, and the party follows them
	ann.leave()
	_check(bob.is_leader() and not cat.is_leader() and bob.size() == 2, "the leader leaves: the next member leads")
	_check(not ann.active() and ann.is_leader(), "...and the old leader is on their own")
	bob.set_game_lobby(800)
	_check(_follows[CAT] == [700, 800], "the party follows its new leader (%s)" % [_follows[CAT]])
	ann.set_game_lobby(999)
	_check(_follows[CAT] == [700, 800] and _follows[BOB] == [700, 700], "...not the old one")

	# A new leader already in a game: the party hears where
	cat.set_game_lobby(800)
	dan.accept(bob.lobby_id())
	dan.set_game_lobby(800)
	cat.set_game_lobby(850)
	bob.leave()
	_check(cat.is_leader() and _follows[DAN].back() == 850, "a member in another lobby becomes leader: the rest follow there (%s)" % [_follows[DAN]])

	# Accepting another party leaves ours
	var old: int = cat.lobby_id()
	ann.invite(CAT)
	cat.accept(ann.lobby_id())
	_check(cat.lobby_id() == ann.lobby_id() and not cat.is_leader() and dan.is_leader() and dan.lobby_id() == old, "accepting another party leaves the old one")

	# Steam says no
	_hub.fail_create = true
	_check(eve.invite(ANN) and not eve.active() and _fails[EVE].back() == Party.CREATE_FAILED, "Steam can't make the party: said so")
	_hub.fail_create = false
	var none := Party.new()
	add_child(none)
	_check(not none.invite(BOB) and not none.active() and none.is_leader() and none.size() == 1, "no Steam at all: no party, nothing breaks")
	none.accept(5)
	none.leave()
	none.set_game_lobby(3)

	for p: Party in [ann, bob, cat, dan, eve, none]:
		p.queue_free()


# ---- The menu's party strip

func _run_menu() -> void:
	_hub = Hub.new()
	var mine := Party.new()
	add_child(mine)
	mine.setup(FakeApi.new(_hub, ANN))
	var other := Party.new()
	add_child(other)
	other.setup(FakeApi.new(_hub, BOB))
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	menu.party = mine
	add_child(menu)
	await get_tree().process_frame
	menu.set_steam_available(true)
	var strip := menu.get_node_or_null(^"%PartyStrip") as PartyStrip
	_check(strip != null, "main menu: a party strip")
	if strip == null:
		return
	_check(strip.member_count() == 0 and strip.invite_button().visible and not strip.leave_button().visible, "no party: Invite to party only")
	var host := menu.get_node(^"%Host") as Button
	var quick := menu.get_node(^"%QuickPlay") as Button
	var play := menu.get_node(^"%Play") as Button
	var browse := menu.get_node(^"%Browse") as Button
	_check(not host.disabled and not quick.disabled and not browse.disabled, "no party: every way into a game is open")

	mine.invite(BOB)
	other.accept(mine.lobby_id())
	_check(strip.member_count() == 2 and strip.leave_button().visible, "a party of two shows both, and Leave party (%d)" % strip.member_count())
	_check(strip.member_text(0).contains("P101") and strip.member_text(0).contains("LEADER") and not strip.member_text(1).contains("LEADER"), "the leader is marked (%s / %s)" % [strip.member_text(0), strip.member_text(1)])
	_check(not host.disabled and not quick.disabled and not browse.disabled, "the leader picks the game")

	# As a member: the leader picks
	mine.leave()
	other.invite(ANN)
	mine.accept(other.lobby_id())
	_check(not mine.is_leader() and play.disabled and host.disabled and quick.disabled and browse.disabled, "a member can't pick a game")
	_check(strip.note() == PartyStrip.MEMBER_NOTE and not strip.invite_button().visible, "...and is told the leader does (%s)" % strip.note())
	strip.leave_button().pressed.emit()
	_check(not mine.active() and not host.disabled and strip.member_count() == 0, "Leave party: on your own again")

	# The invite card
	var notice := InviteNotice.new()
	add_child(notice)
	var to_party: Array[int] = []
	var to_lobby: Array[int] = []
	notice.party_accepted.connect(func(id: int) -> void: to_party.append(id))
	notice.accepted.connect(func(id: int) -> void: to_lobby.append(id))
	notice.show_invite(77, "Bob", true)
	_check(notice.text() == "Bob invited you to their party.", "a party invite says so (%s)" % notice.text())
	notice.accept()
	notice.show_invite(78, "Bob")
	_check(notice.text() == "Bob invited you to their lobby.", "a lobby invite still says lobby")
	notice.accept()
	_check(to_party == [77] and to_lobby == [78], "Join goes to the party or to the lobby (%s, %s)" % [to_party, to_lobby])
	notice.queue_free()

	menu.set_steam_available(false)
	_check(not strip.invite_button().visible or strip.invite_button().disabled, "no Steam: no party invites")
	menu.queue_free()
	mine.queue_free()
	other.queue_free()
	await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
