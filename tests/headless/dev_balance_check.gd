extends Node
## Dev balancing (docs/decisions/2026-12-10-dev-balancing.md): the catalog of tunable values,
## cleaning untrusted values, applying and restoring them on the shared resources, presets, the
## text export, and the lobby path (owner only, lobby only, everyone gets the values).
##   godot --headless --path . res://tests/headless/dev_balance_check.tscn
## Each game gets a branch with its own SceneMultiplayer, NetSession and Lobby, as in ban_check.
## The branches share one resource cache, so they keep values without applying them
## (apply_live off); applying is checked on its own.

const PORT: int = 27371
const PORT_SERVER: int = 27372
const CFG: String = "user://dev_balance_check_lobby.cfg"
const PRESETS: String = "user://dev_balance_check_presets.cfg"
const TIMEOUT_MS: int = 5000
const TOKEN: String = "dev-balance-check-token"
const RPS: String = "weapon/ar:rps"
const REACH: String = "active/grapple:reach"
const SLIDE_HOP: String = "movement/move_tuning:slide_hop_reslide"

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(PRESETS)
	_run_catalog()
	_run_clean()
	_run_apply()
	_run_presets_and_text()
	await _run_host()
	await _run_server()
	await _run_live()
	await _run_screen()
	DirAccess.remove_absolute(PRESETS)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


# ---- Catalog

func _run_catalog() -> void:
	_check(DevBalance.enabled(), "the editor binary counts as a dev build")
	var keys: Array[String] = DevBalance.keys()
	_check(RPS in keys and REACH in keys and SLIDE_HOP in keys,
			"weapons, abilities and movement are listed (%d values)" % keys.size())
	_check("passive/double_jump:speed" in keys and "weapon/bat:max_damage" in keys, "passives and every weapon too")
	_check(not "weapon/ar:name" in keys and not "active/grapple:display_name" in keys
			and not "active/grapple:is_active" in keys, "names and is_active are left out")
	_check(not keys.any(func(k: String) -> bool: return k.ends_with(":pattern") or k.ends_with(":mantle_reach")),
			"text and lists are left out")
	_check(DevBalance.default_of(RPS) == (Weapons.of("ar") as WeaponStats).rps, "the default is the file's value")
	_check(typeof(DevBalance.default_of(SLIDE_HOP)) == TYPE_BOOL, "on/off values stay bools")
	var e: Dictionary = DevBalance.entry(REACH)
	_check(e.get("group") == "active" and e.get("id") == "grapple" and e.get("prop") == "reach"
			and e.get("file") == "res://abilities/active/grapple.tres", "an entry knows its file (%s)" % [e])
	var missing: Array[String] = []
	for k: String in keys:
		var info: Array = DevBalanceInfo.of(k)
		if info.size() != 2 or str(info[0]) == "" or str(info[1]) == "":
			missing.append(k)
	_check(missing.is_empty(), "every value has a readable name and a tooltip (missing: %s)" % [missing])
	_check(DevBalanceInfo.of("weapon/ar:rps")[0] == "Fire rate (shots/sec)", "names are looked up for every weapon")
	_check(DevBalanceInfo.of("weapon/gl:dmg")[0] == "Blast damage" and DevBalanceInfo.of("weapon/bat:dmg")[0] == "Swing damage",
			"...and per weapon where the same field means something else")
	var stale: Array[String] = []
	for k: String in DevBalanceInfo.INFO:
		if k.contains("/") and not k in keys:
			stale.append(k)
	_check(stale.is_empty(), "no name for a value that no longer exists (%s)" % [stale])
	var groups: Array[String] = DevBalance.groups()
	_check(groups.size() > 5 and groups[0] == "weapon/ar" and "movement/move_tuning" in groups,
			"groups in order, weapons first (%s...)" % [groups.slice(0, 3)])


# ---- Cleaning untrusted values

func _run_clean() -> void:
	var d: float = DevBalance.default_of(RPS)
	var got: Dictionary = DevBalance.clean({RPS: d + 1.0, REACH: 30, SLIDE_HOP: false})
	_check(got == {RPS: d + 1.0, REACH: 30.0, SLIDE_HOP: false}, "good values pass, ints become floats (%s)" % [got])
	_check(typeof(got[REACH]) == TYPE_FLOAT, "a float field gets a float")
	got = DevBalance.clean({RPS: d, "weapon/ar:nope": 3.0, "junk": 1, 5: 2.0})
	_check(got.is_empty(), "defaults and unknown keys are dropped (%s)" % [got])
	got = DevBalance.clean({RPS: NAN, REACH: INF, SLIDE_HOP: 1})
	_check(got.is_empty(), "NaN, infinity and a wrong type are dropped (%s)" % [got])
	got = DevBalance.clean({RPS: 5.0e9})
	_check(got.get(RPS) == DevBalance.LIMIT, "huge values are capped (%s)" % [got])
	_check(DevBalance.clean("nope").is_empty() and DevBalance.clean([1, 2]).is_empty(), "not a dictionary: nothing")


# ---- Applying to the shared resources, and back

func _run_apply() -> void:
	var ar: WeaponStats = Weapons.of("ar")
	var grapple: Ability = load(Loadout.ACTIVE_DIR + "grapple.tres") as Ability
	var d_rps: float = ar.rps
	var d_reach: float = grapple.get("reach")
	DevBalance.apply({RPS: d_rps * 2.0, REACH: 5.0})
	_check(is_equal_approx(ar.rps, d_rps * 2.0) and is_equal_approx(grapple.get("reach"), 5.0),
			"applied to the loaded resources (%s, %s)" % [ar.rps, grapple.get("reach")])
	_check(is_equal_approx((load("res://weapons/ar.tres") as WeaponStats).rps, d_rps * 2.0), "load() gets the edited one")
	DevBalance.apply({REACH: 6.0})
	_check(is_equal_approx(ar.rps, d_rps) and is_equal_approx(grapple.get("reach"), 6.0), "a value left out goes back to its default")
	DevBalance.apply({})
	_check(is_equal_approx(ar.rps, d_rps) and is_equal_approx(grapple.get("reach"), d_reach), "empty: all defaults again")


# ---- Presets and the text export

func _run_presets_and_text() -> void:
	_check(DevBalance.preset_names(PRESETS).is_empty(), "no presets yet")
	var a: Dictionary = {RPS: 9.0, SLIDE_HOP: false}
	DevBalance.save_preset(PRESETS, "Fast AR", a)
	DevBalance.save_preset(PRESETS, "Long grapple", {REACH: 40.0})
	_check(DevBalance.preset_names(PRESETS) == ["Fast AR", "Long grapple"], "saved (%s)" % [DevBalance.preset_names(PRESETS)])
	_check(DevBalance.load_preset(PRESETS, "Fast AR") == a, "loaded back (%s)" % [DevBalance.load_preset(PRESETS, "Fast AR")])
	DevBalance.save_preset(PRESETS, "Fast AR", {RPS: 10.0})
	_check(DevBalance.load_preset(PRESETS, "Fast AR") == {RPS: 10.0}, "saving over a name replaces it")
	DevBalance.delete_preset(PRESETS, "Fast AR")
	_check(DevBalance.preset_names(PRESETS) == ["Long grapple"] and DevBalance.load_preset(PRESETS, "Fast AR").is_empty(), "deleted")
	DevBalance.save_preset(PRESETS, "", {RPS: 1.0})
	_check(DevBalance.preset_names(PRESETS) == ["Long grapple"], "no nameless preset")
	_check(DevBalance.preset_path() == "", "headless: presets are saved nowhere by default")

	var text: String = DevBalance.to_text({REACH: 40.0, SLIDE_HOP: false})
	_check(text.contains("res://abilities/active/grapple.tres") and text.contains("reach = 40")
			and text.contains("slide_hop_reslide = false") and text.contains("res://player/motor/move_tuning.tres"),
			"text names each file and value (%s)" % text)
	_check(text.contains("default %s" % DevBalance.default_of(REACH)), "...with the default beside it")
	_check(DevBalance.to_text({}) != "", "no changes still says something")


# ---- A host that plays

func _run_host() -> void:
	var hb: Node = _branch("Host")
	var jb: Node = _branch("Joiner")
	var h: Node = hb.get_node(^"Lobby")
	var j: Node = jb.get_node(^"Lobby")
	hb.get_node(^"Session").host(PORT)
	h.host_init("Hosty")
	jb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return j.roster.size() == 2)

	h.set_balance({RPS: 7.0, "junk": 3})
	await _until(func() -> bool: return j.balance.values.has(RPS))
	_check(h.balance.values == {RPS: 7.0}, "host: the cleaned values (%s)" % [h.balance.values])
	_check(j.balance.values == {RPS: 7.0}, "joiner: gets them in the snapshot (%s)" % [j.balance.values])

	j.set_balance({REACH: 1.0})
	await _frames(20)
	_check(h.balance.values == {RPS: 7.0}, "a joiner can't change them")

	h.start_match()
	h.set_balance({})
	await _frames(10)
	_check(h.balance.values == {RPS: 7.0}, "locked once the match starts")
	j.reset()
	_check(j.balance.values.is_empty(), "leaving: the joiner is back on the defaults")
	await _close(["Host", "Joiner"])


# ---- A live release: no panel, nothing sent or taken

func _run_live() -> void:
	_check(not DevBalance.enabled_for(false, "v2026.12.10.1"), "a live release tag: off")
	_check(not DevBalance.enabled_for(false, ""), "a release export with no version.txt: off")
	_check(not DevBalance.enabled_for(false, "junk"), "a release export with a junk tag: off")
	_check(DevBalance.enabled_for(false, "dev-v2026.12.10.1"), "a dev channel export: on")
	_check(DevBalance.enabled_for(true, "v2026.12.10.1"), "a debug build (the editor): on")
	var hb: Node = _branch("LiveHost")
	var jb: Node = _branch("LiveJoiner")
	var h: Node = hb.get_node(^"Lobby")
	var j: Node = jb.get_node(^"Lobby")
	hb.get_node(^"Session").host(PORT)
	h.host_init("Hosty")
	jb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return j.roster.size() == 2)
	DevBalance.live_for_checks = true
	h.set_balance({RPS: 7.0})
	await _frames(20)
	_check(h.balance.values.is_empty() and j.balance.values.is_empty(), "live: the host takes no balance values")
	h.balance.receive({RPS: 7.0})
	j._apply_snapshot(h._snapshot().merged({"balance": {RPS: 7.0}}, true))
	_check(h.balance.values.is_empty() and j.balance.values.is_empty(),
			"live: a game ignores balance values it is sent (a modded host can't push them)")
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await _frames(2)
	_check(room.find_child("DevBalancing", true, false) == null, "live: no Dev Balancing button in the lobby")
	room.queue_free()
	var pause := (load("res://ui/main/pause_menu.tscn") as PackedScene).instantiate() as PauseMenu
	add_child(pause)
	await _frames(2)
	_check(pause.find_child("SelfKill", true, false) == null, "live: no Kill yourself in the pause menu")
	pause.queue_free()
	_check(not &"self_kill" in GameSettings.shown_actions(), "live: no Kill yourself key in the settings")
	DevBalance.live_for_checks = false
	_check(&"self_kill" in GameSettings.shown_actions(), "dev: the Kill yourself key is in the settings")
	await _close(["LiveHost", "LiveJoiner"])


# ---- A server with no player: its owner edits

func _run_server() -> void:
	var sb: Node = _branch("Server")
	var ob: Node = _branch("Owner")
	var fb: Node = _branch("Friend")
	var ss: Node = sb.get_node(^"Session")
	var os: Node = ob.get_node(^"Session")
	var s: Node = sb.get_node(^"Lobby")
	var o: Node = ob.get_node(^"Lobby")
	var f: Node = fb.get_node(^"Lobby")
	ss.set("owner_token", TOKEN)
	os.set("owner_token", TOKEN)
	ss.host(PORT_SERVER)
	s.host_init("Hosty", false)
	os.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return o.has_controls())
	o.set_balance({REACH: 33.0})
	await _until(func() -> bool: return s.balance.values.has(REACH))
	_check(s.balance.values == {REACH: 33.0}, "server: takes the owner's values (%s)" % [s.balance.values])
	await _until(func() -> bool: return o.balance.values.has(REACH))
	_check(o.balance.values == {REACH: 33.0}, "owner: gets them back")
	fb.get_node(^"Session").join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return f.balance.values.has(REACH))
	_check(f.balance.values == {REACH: 33.0}, "a friend joining later gets them")
	f._req_owner.rpc_id(1, "set_balance", {REACH: 2.0})
	await _frames(20)
	_check(s.balance.values == {REACH: 33.0}, "a friend's forged request is ignored")
	await _close(["Server", "Owner", "Friend"])


# ---- The pop-out (the Lobby autoload: offline it is its own host and owner)

func _run_screen() -> void:
	var entry: Dictionary = {"weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false}
	Lobby._apply_snapshot({"phase": 0, "settings": Lobby.settings.duplicate(), "owner": 1, "roster": {
		1: entry.merged({"name": "Hosty"})}})
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await _frames(2)
	var button := room.find_child("DevBalancing", true, false) as Button
	_check(button != null and button.text == "Dev Balancing", "lobby room: a Dev Balancing button")
	# Layout (keter, 2026-12-11): players/loadout, then the match bar, then the action bar, ordered
	# Leave, Settings, Invite, spacer, Dev Balancing, Join match, Ready, Start.
	var root_names: Array[String] = []
	for c: Node in room.get_node(^"Margin/Root").get_children():
		root_names.append(str(c.name))
	_check(root_names.find("Columns") < root_names.find("MatchBar") and root_names.find("MatchBar") < root_names.find("Bar"),
			"the match bar sits under the players and loadout, above the action bar (%s)" % [root_names])
	var bar_names: Array[String] = []
	for c: Node in room.get_node(^"Margin/Root/Bar/Buttons").get_children():
		bar_names.append(str(c.name))
	_check(bar_names == ["Leave", "Settings", "Invite", "InviteNote", "DevBalancing", "JoinMatch", "Ready", "Start"],
			"action bar order (%s)" % [bar_names])
	var match_button := room.get_node(^"%ChangeMatch") as Button
	_check(match_button.get_index() == 0 and match_button.text == "Match Settings" and not match_button.disabled,
			"the match bar starts with the host's Match Settings button")
	if button == null:
		room.queue_free()
		return
	button.button_pressed = true
	await _frames(2)
	var panel: DevBalancePanel = room.dev_panel()
	_check(panel != null and panel.visible, "the button opens the pop-out")
	_check(panel.row_count() == DevBalance.keys().size(), "a row for every value (%d)" % panel.row_count())
	var name_label: Label = panel.name_label(RPS)
	_check(name_label != null and name_label.text == "Fire rate (shots/sec)", "rows show the readable name (%s)" % [name_label.text if name_label else null])
	_check(name_label != null and name_label.tooltip_text.contains("Shots per second") and name_label.tooltip_text.contains("Default:"),
			"...and hovering explains it, with the default (%s)" % [name_label.tooltip_text if name_label else null])
	panel.preset_path = PRESETS
	var spin := panel.editor(RPS) as SpinBox
	var ar: WeaponStats = Weapons.of("ar")
	var d: float = ar.rps
	_check(spin != null and spin.editable and is_equal_approx(spin.value, d), "the owner can edit; it shows the default")
	spin.value = d + 2.0
	await _frames(2)
	_check(Lobby.balance.values == {RPS: d + 2.0} and is_equal_approx(ar.rps, d + 2.0),
			"editing changes the lobby's value and the weapon (%s)" % [Lobby.balance.values])
	var check := panel.editor(SLIDE_HOP) as CheckBox
	check.button_pressed = not check.button_pressed
	await _frames(2)
	_check(Lobby.balance.values.size() == 2, "an on/off value too (%s)" % [Lobby.balance.values])
	Lobby.owner_id = 77  # someone else's lobby
	panel.sync()
	_check(not spin.editable and check.disabled, "not the owner: read-only")
	spin.value = 1.0
	_check(Lobby.balance.values.size() == 2, "...and nothing is sent")
	Lobby.owner_id = 1
	panel.sync()
	panel._on_reset_all_pressed()
	await _frames(2)
	_check(Lobby.balance.values.is_empty() and is_equal_approx(ar.rps, d) and is_equal_approx(spin.value, d),
			"Reset all: the defaults, on the weapon and in the panel")
	room.queue_free()
	Lobby.reset()
	await _frames(2)


func _branch(branch_name: String) -> Node:
	var b := Node.new()
	b.name = branch_name
	add_child(b)
	get_tree().set_multiplayer(SceneMultiplayer.new(), b.get_path())
	var s: Node = (load("res://net/net_session.gd") as GDScript).new() as Node
	s.name = "Session"
	b.add_child(s)
	var l: Node = (load("res://net/lobby.gd") as GDScript).new() as Node
	l.name = "Lobby"
	l.set("session", s)
	l.set("config_path", CFG)
	l.set("bans_path", "")
	b.add_child(l)
	(l.get("balance") as DevBalance).apply_live = false  # one resource cache for every branch
	return b


func _close(names: Array[String]) -> void:
	for n: String in names:
		var b: Node = get_node(NodePath(n))
		var mp := b.multiplayer as SceneMultiplayer
		if mp.multiplayer_peer != null:
			mp.multiplayer_peer.close()
		b.name = n + "Closed"
		b.queue_free()
	await _frames(2)


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _until(done: Callable) -> void:
	var start: int = Time.get_ticks_msec()
	while not done.call() and Time.get_ticks_msec() - start < TIMEOUT_MS:
		await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
