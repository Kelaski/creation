class_name LobbyRoom
extends Control
## The lobby: who is here with what loadout and your own loadout, then the match in one line, then the
## action bar (Leave, Settings, Invite | Dev Balancing, Join match, Ready, Start). The host's Match Settings
## button, left of that line, opens the match settings over it, grouped Mode,
## Map, Rules and Privacy (docs/decisions/2026-12-11-training-lobby-news.md). In Training (alone) there is
## no Ready, Invite, mode, rules or privacy. Talks to the Lobby autoload directly; Leave goes to Main.

signal leave_pressed
signal settings_pressed

const INVITE_FAILED: String = "Steam couldn't send that invite. Try again."
const MATCH_TIP: String = "Mode, map, rules and privacy."
const MATCH_TIP_HOST: String = "Only the host can change the match settings."
const MATCH_TIP_LOBBY: String = "Match settings change only in the lobby."

@onready var _players: VBoxContainer = %Players
@onready var _host_settings: VBoxContainer = %HostSettings
@onready var _ffa: Button = %Ffa
@onready var _tag: Button = %Tag
## Scrapyard (robot waves), beside Tag (made in code from it).
var _scrap: Button
@onready var _kill_row: HBoxContainer = %KillRow
@onready var _kill_target: SpinBox = %KillTarget
## Free-for-all time limit in minutes; No limit sends 0 and keeps the minutes shown for unticking.
@onready var _time_limit: SpinBox = %TimeLimit
@onready var _no_limit: CheckBox = %NoLimit
@onready var _privacy_buttons: Array[Button] = [%InviteOnly, %FriendsOnly, %Public]
@onready var _map_buttons: Dictionary[String, Button] = {"small": %Small, "medium": %Medium, "large": %Large}
@onready var _time_of_day: OptionButton = %TimeOfDay
## The Time of day menu's choices in its order: Random, then TimeOfDay.NAMES.
var _tod_choices: PackedStringArray = PackedStringArray([Lobby.TOD_RANDOM]) + TimeOfDay.NAMES
## The Day/night cycle toggle, beside Time of day (made in code, in its row).
var _tod_cycle: CheckBox
var _bot_head: Label
var _bot_row: HBoxContainer  ## "Bots: fill to [n] players  [difficulty]", built in code
var _bot_fill: SpinBox
var _bot_level: OptionButton
var _robot_level: OptionButton  ## Scrapyard's difficulty
@onready var _picker: LoadoutPicker = %LoadoutPicker
@onready var _start: Button = %Start
@onready var _join_match: Button = %JoinMatch
@onready var _invite: Button = %Invite
@onready var _leave: Button = %Leave
@onready var _settings: Button = %Settings
@onready var _invite_note: Label = %InviteNote
var _invite_ui: InviteFriends  ## the invite screen, made on first use
var _dev_button: Button  ## dev builds: opens the dev balancing pop-out
var _dev_panel: DevBalancePanel  ## made on first use
@onready var _swatches: HBoxContainer = %Swatches
@onready var _color_head: Label = $Margin/Root/Columns/LeftPanel/LeftScroll/LeftBox/ColorHead
## What the host picked, in one line, for everyone.
@onready var _match_summary: Label = %MatchSummary
@onready var _change_match: Button = %ChangeMatch
@onready var _match_panel: Control = %MatchPanel

const SWATCH_SIZE: Vector2 = Vector2(30, 30)
const CHIP_SIZE: Vector2 = Vector2(6, 34)  ## a color strip down the row's left edge
@onready var _ready_button: Button = %Ready
@onready var _ready_count: Label = %ReadyCount
@onready var _start_confirm: ConfirmationDialog = %StartConfirm

const READY_COLOR: Color = GameTheme.GREEN  ## a ready player's name
enum PlayerAction { KICK, BAN }
## The ready count while the lobby counts down to an automatic start.
const COUNTDOWN_PREFIX: String = "STARTING IN "

## Where our loadout is remembered (Loadout.save_path(); tests set their own).
var saved_path: String = Loadout.save_path()

var _row_menu: PopupMenu  ## the player menu that is open, if any
## Where our color is remembered (PlayerColors.save_path(); tests set their own).
var color_path: String = PlayerColors.save_path()
var _sent_saved: bool = false  ## the remembered loadout was asked for (or there was none)


func _ready() -> void:
	MenuFrame.attach(self, [$Backdrop as Control, _match_panel], &"size_lobby")  # its size; ultrawide: the middle 16:9
	_kill_target.min_value = Lobby.KILL_TARGET_MIN
	_kill_target.max_value = Lobby.KILL_TARGET_MAX
	_kill_target.step = 1
	_scrap = _tag.duplicate() as Button
	_scrap.name = "Scrapyard"
	_scrap.unique_name_in_owner = false
	_scrap.text = "Scrapyard"
	_scrap.tooltip_text = "Co-op: survive waves of robots on the small map."
	_tag.get_parent().add_child(_scrap)
	_tag.get_parent().move_child(_scrap, _tag.get_index() + 1)
	var mode_group := ButtonGroup.new()
	for b: Button in [_ffa, _tag, _scrap]:
		b.toggle_mode = true
		b.button_group = mode_group
	_ffa.toggled.connect(_on_mode_toggled.bind("ffa"))
	_tag.toggled.connect(_on_mode_toggled.bind("tag"))
	_scrap.toggled.connect(_on_mode_toggled.bind("scrapyard"))
	_kill_target.value_changed.connect(_on_kill_target_changed)
	_time_limit.min_value = Lobby.TIME_LIMIT_MIN
	_time_limit.max_value = Lobby.TIME_LIMIT_MAX
	_time_limit.step = 1
	_time_limit.value_changed.connect(_on_time_limit_changed)
	_no_limit.toggled.connect(_on_no_limit_toggled)
	var privacy_group := ButtonGroup.new()
	for i: int in _privacy_buttons.size():
		_privacy_buttons[i].toggle_mode = true
		_privacy_buttons[i].button_group = privacy_group
		_privacy_buttons[i].toggled.connect(_on_privacy_toggled.bind(i))
	var map_group := ButtonGroup.new()
	for size: String in _map_buttons:
		_map_buttons[size].toggle_mode = true
		_map_buttons[size].button_group = map_group
		_map_buttons[size].toggled.connect(_on_map_toggled.bind(size))
	_time_of_day.clear()
	for i: int in _tod_choices.size():
		_time_of_day.add_item(_tod_choices[i].capitalize(), i)
	_time_of_day.item_selected.connect(_on_time_of_day_selected)
	_tod_cycle = CheckBox.new()
	_tod_cycle.name = "TodCycle"
	_tod_cycle.text = "Day/night cycle"
	_tod_cycle.tooltip_text = "Time moves through day, dusk, night and dawn during the match (a full day takes 15 minutes)."
	_time_of_day.get_parent().add_child(_tod_cycle)
	_tod_cycle.toggled.connect(_on_tod_cycle_toggled)
	_build_bot_row()
	_picker.loadout_changed.connect(_on_loadout_changed)
	_start.pressed.connect(_on_start_pressed)
	_ready_button.toggled.connect(_on_ready_toggled)
	# Ready on: the button fills green. Same text and padding both ways, so its size never changes.
	_ready_button.add_theme_stylebox_override(&"pressed", GameTheme.box(READY_COLOR, READY_COLOR, 1, 0, 18, 9))
	_ready_button.add_theme_stylebox_override(&"hover_pressed", GameTheme.box(READY_COLOR.lightened(0.12), READY_COLOR, 1, 0, 18, 9))
	_start_confirm.confirmed.connect(Lobby.start_match)
	_join_match.pressed.connect(_on_join_match_pressed)
	_leave.pressed.connect(leave_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_invite.visible = NetSession.steam.in_lobby()  # a Steam lobby to invite to (none over ENet)
	_invite.pressed.connect(_on_invite_pressed)
	_invite_note.text = ""
	($Margin/Root/Bar as PanelContainer).add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.PANEL, GameTheme.LINE, 1, 10))
	(%Panel as PanelContainer).add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.BG, GameTheme.LINE, 1, 24))
	(%MatchBar as PanelContainer).add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.PANEL, GameTheme.LINE, 1, 0, 20, 10))
	_change_match.pressed.connect(_match_panel.show)
	(%MatchDone as Button).pressed.connect(_match_panel.hide)
	_build_swatches()
	if DevBalance.enabled():
		_dev_button = Button.new()
		_dev_button.name = &"DevBalancing"
		_dev_button.text = "Dev Balancing"
		_dev_button.toggle_mode = true
		_dev_button.tooltip_text = "Dev builds: change weapon, ability and movement values for balance testing."
		_invite_note.add_sibling(_dev_button)  # right of the spacer, before Join match / Ready / Start
		_dev_button.toggled.connect(_on_dev_toggled)
	Lobby.changed.connect(refresh)
	refresh()


func _exit_tree() -> void:
	Lobby.changed.disconnect(refresh)  # a screen being freed must not hear the lobby any more


## Esc closes the match settings.
func _unhandled_input(event: InputEvent) -> void:
	if _match_panel.visible and event.is_action_pressed(&"ui_cancel"):
		_match_panel.hide()
		get_viewport().set_input_as_handled()


## The host's settings in one line ("Free for all · First to 25 · 10 min · Small map · Random start time").
func match_summary() -> String:
	var st: Dictionary = Lobby.settings
	var parts: PackedStringArray = PackedStringArray()
	if st["mode"] == "ffa":
		parts.append("Free for all")
		parts.append("First to %d" % int(st["kill_target"]))
		var limit: int = int(st.get("time_limit", 0))
		parts.append("%d min" % limit if limit > 0 else "No time limit")
	elif st["mode"] == "scrapyard":
		parts.append("Scrapyard (%s)" % str(st.get("robot_level", ScrapyardLevel.DEFAULT)).capitalize())
	elif Lobby.is_training():
		parts.append("Training")
	else:
		parts.append("Tag")
	parts.append("%s map" % str(st["map"]).capitalize())
	var tod: String = str(st.get("time_of_day", Lobby.TOD_RANDOM))
	if st.get("tod_cycle", false) == true and tod != "overcast":
		parts.append(tod.capitalize() + " start time")  # the cycle moves it on from there
		parts.append("Day/night cycle")
	else:
		parts.append(tod.capitalize() + " time")
	var fill: int = int(st.get("bot_fill", 0))
	if fill > 0 and not str(st["mode"]) in Lobby.NO_BOT_MODES:
		parts.append("Bots fill to %d (%s)" % [fill, str(st.get("bot_level", Bots.DEFAULT_LEVEL)).capitalize()])
	return " · ".join(parts)


## Player rows (tag's team headers not counted).
func row_count() -> int:
	var n: int = 0
	for c: Node in _players.get_children():
		if c is PanelContainer:
			n += 1
	return n


func picker() -> LoadoutPicker:
	return _picker


func refresh() -> void:
	if not is_inside_tree():
		return  # Main took this screen away while the same changed was still being delivered
	_rebuild_rows()
	var host: bool = Lobby.has_controls()  # the host, or the owner's game of a server with no player
	var in_lobby: bool = Lobby.phase == Lobby.Phase.LOBBY
	_host_settings.visible = host
	# Everyone sees the Match Settings button; only the host in LOBBY can open the panel.
	_change_match.disabled = not (host and in_lobby)
	_change_match.tooltip_text = MATCH_TIP if not _change_match.disabled \
		else (MATCH_TIP_LOBBY if host else MATCH_TIP_HOST)
	if _change_match.disabled:
		_match_panel.hide()
	var training: bool = Lobby.is_training()
	(%Title as Label).text = "TRAINING" if training else "LOBBY"
	for group: Control in [%ModeHead, %ModeRow, %RulesHead, %PrivacyHead, %PrivacyRow]:
		group.visible = not training
	_match_summary.text = match_summary()
	_ffa.set_pressed_no_signal(Lobby.settings["mode"] == "ffa")
	_tag.set_pressed_no_signal(Lobby.settings["mode"] == "tag")
	_scrap.set_pressed_no_signal(Lobby.settings["mode"] == "scrapyard")
	_kill_row.visible = Lobby.settings["mode"] == "ffa"
	(%RulesNote as Label).visible = not training and not _kill_row.visible
	_kill_target.set_value_no_signal(Lobby.settings["kill_target"] as int)
	var limit: int = int(Lobby.settings.get("time_limit", 0))
	if limit > 0:
		_time_limit.set_value_no_signal(limit)
	_no_limit.set_pressed_no_signal(limit == 0)
	for i: int in _privacy_buttons.size():
		_privacy_buttons[i].set_pressed_no_signal(i == Lobby.settings["privacy"] as int)
	for size: String in _map_buttons:
		_map_buttons[size].set_pressed_no_signal(size == Lobby.settings["map"])
	_time_of_day.select(maxi(_tod_choices.find(str(Lobby.settings.get("time_of_day", Lobby.TOD_RANDOM))), 0))
	_time_of_day.disabled = not in_lobby
	_tod_cycle.set_pressed_no_signal(Lobby.settings.get("tod_cycle", true) == true)
	_tod_cycle.disabled = not in_lobby
	_bot_row.visible = not str(Lobby.settings["mode"]) in Lobby.NO_BOT_MODES
	_bot_head.visible = _bot_row.visible
	(_robot_level.get_parent() as Control).visible = Lobby.settings["mode"] == "scrapyard"
	_robot_level.select(maxi(ScrapyardLevel.IDS.find(str(Lobby.settings.get("robot_level", ScrapyardLevel.DEFAULT))), 0))
	_robot_level.disabled = not in_lobby
	_bot_fill.set_value_no_signal(int(Lobby.settings.get("bot_fill", 0)))
	_bot_level.select(maxi(Bots.LEVELS.find(str(Lobby.settings.get("bot_level", Bots.DEFAULT_LEVEL))), 0))
	# The host's settings only change in LOBBY (Lobby ignores them otherwise), and a loadout only
	# while we are out of the match: lock what would do nothing.
	for b: Button in [_ffa, _tag, _scrap] + _privacy_buttons + _map_buttons.values():
		b.disabled = not in_lobby
	if Lobby.settings["mode"] == "scrapyard":
		for size: String in _map_buttons:
			_map_buttons[size].disabled = _map_buttons[size].disabled or size != Lobby.SCRAPYARD_MAP
	_kill_target.editable = in_lobby
	_no_limit.disabled = not in_lobby
	_time_limit.editable = in_lobby and limit > 0
	_picker.set_locked(Lobby.in_match())
	_start.visible = host and in_lobby
	var me_ready: Dictionary = Lobby.roster.get(multiplayer.get_unique_id(), {})
	_ready_button.visible = in_lobby and not me_ready.is_empty() and not training
	_ready_button.set_pressed_no_signal(me_ready.get("lobby_ready", false))
	var count: Vector2i = Lobby.ready_count()
	_ready_count.visible = in_lobby and count.y > 0 and not training
	_ready_count.add_theme_color_override(&"font_color", READY_COLOR if count.x == count.y else GameTheme.MUTED)
	_show_ready_count()
	if not (host and in_lobby):
		_start_confirm.hide()
	_join_match.visible = not Lobby.is_host() and Lobby.phase == Lobby.Phase.IN_MATCH and not Lobby.in_match()
	var me: Dictionary = Lobby.roster.get(multiplayer.get_unique_id(), {})
	_refresh_swatches(me)
	var tag: bool = Lobby.settings["mode"] == "tag"
	_color_head.visible = not tag  # tag: everyone is their team's red or blue
	_swatches.visible = not tag
	if not me.is_empty():
		_send_saved(me)
		_picker.select(me["weapon"] as String, me["active"] as String, me["passive"] as String)


## Once, when our entry first shows up out of the match: ask for the loadout we used last time.
func _send_saved(me: Dictionary) -> void:
	if _sent_saved or Lobby.in_match():
		return
	_sent_saved = true
	var color: int = PlayerColors.load_saved(color_path)
	if color >= 0 and color != me.get("color", -1):
		Lobby.req_color.rpc_id(Lobby.HOST_ID, color)
	var saved: Dictionary = Loadout.load_saved(saved_path)
	if saved.is_empty() or (saved["weapon"] == me["weapon"] and saved["active"] == me["active"] and saved["passive"] == me["passive"]):
		return
	Lobby.req_loadout.rpc_id(Lobby.HOST_ID, saved["weapon"], saved["active"], saved["passive"])


func _rebuild_rows() -> void:
	if _row_menu != null and is_instance_valid(_row_menu) and _row_menu.visible:
		return  # its menu is open: the rows are rebuilt when it closes
	for c: Node in _players.get_children():
		_players.remove_child(c)
		c.queue_free()
	if Lobby.settings["mode"] != "tag":
		for id: int in Lobby.roster:
			_add_row(id, PlayerColors.color_of(id))
		return
	# Tag: the two teams, each under its own header; the host can shuffle them.
	var sizes: Array[int] = Lobby.team_sizes()
	for team: int in 2:
		_players.add_child(_team_header(team, sizes[team]))
		for id: int in Lobby.roster:
			if clampi(int(Lobby.roster[id].get("team", 0)), 0, 1) == team:
				_add_row(id, PlayerColors.TEAM[team])


## "RED TEAM  2" in the team's color; the red one carries the host's Shuffle button.
func _team_header(team: int, count: int) -> Control:
	var row := HBoxContainer.new()
	row.name = "TeamHeader%d" % team
	var label := Label.new()
	label.text = "%s TEAM  %d" % [PlayerColors.TEAM_NAMES[team], count]
	label.theme_type_variation = &"SectionLabel"
	label.add_theme_color_override(&"font_color", PlayerColors.TEAM[team])
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.size_flags_vertical = Control.SIZE_SHRINK_END
	row.add_child(label)
	if team == 0 and Lobby.has_controls() and Lobby.phase == Lobby.Phase.LOBBY:
		var shuffle := Button.new()
		shuffle.name = "Shuffle"
		shuffle.text = "Shuffle teams"
		shuffle.tooltip_text = "Split everyone into two random teams"
		shuffle.pressed.connect(Lobby.shuffle_teams)
		row.add_child(shuffle)
	return row


func _add_row(id: int, chip: Color) -> void:
	var host: bool = Lobby.has_controls()  # the host, or the owner's game of a server with no player
	var e: Dictionary = Lobby.roster[id]
	var card := PanelContainer.new()
	card.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.SURFACE, GameTheme.LINE, 0, 0, 0, 0))
	var row := HBoxContainer.new()
	row.add_theme_constant_override(&"separation", 10)
	card.add_child(row)
	row.add_child(_chip(chip, CHIP_SIZE))
	var text := VBoxContainer.new()
	text.add_theme_constant_override(&"separation", 0)
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var name_label := Label.new()
	var is_bot: bool = e.get("bot", false) == true
	var mark: String = "  · HOST" if id == Lobby.owner_id else ("  · BOT (%s)" % str(e.get("bot_level", "")).capitalize() if is_bot else "")
	name_label.text = (e["name"] as String) + mark
	name_label.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
	name_label.add_theme_font_size_override(&"font_size", 18)
	name_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	text.add_child(name_label)
	var loadout := Label.new()
	loadout.text = "%s · %s · %s" % [
		LoadoutPicker.weapon_label(e["weapon"] as String),
		LoadoutPicker.ability_label(Loadout.ACTIVE_DIR, e["active"] as String),
		LoadoutPicker.ability_label(Loadout.PASSIVE_DIR, e["passive"] as String),
	]
	loadout.theme_type_variation = &"MutedLabel"
	loadout.add_theme_font_size_override(&"font_size", 14)
	loadout.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	loadout.tooltip_text = loadout.text  # whole, when the row cuts it
	loadout.mouse_filter = Control.MOUSE_FILTER_PASS
	text.add_child(loadout)
	row.add_child(text)
	if Lobby.phase == Lobby.Phase.LOBBY and not Lobby.is_training():
		var is_ready: bool = e.get("lobby_ready", false)
		card.tooltip_text = "Ready" if is_ready else "Not ready"
		if is_ready:
			name_label.add_theme_color_override(&"font_color", READY_COLOR)
	if host and id != Lobby.owner_id and not is_bot:
		row.add_child(_player_menu(id, int(e.get("steam_id", 0)) > 0))
	var pad := Control.new()
	pad.custom_minimum_size.x = 2
	row.add_child(pad)
	_players.add_child(card)


## The host's little arrow at the end of a row: Kick, and Ban for a player with a Steam id (a ban is
## by that id, so none on a local test player).
func _player_menu(id: int, can_ban: bool) -> MenuButton:
	var b := MenuButton.new()
	b.icon = get_theme_icon(&"arrow", &"OptionButton")
	for state: StringName in [&"normal", &"hover", &"pressed", &"hover_pressed"]:
		var fill: Color = Color(1, 1, 1, 0.0 if state == &"normal" else 0.1)
		b.add_theme_stylebox_override(state, GameTheme.box(fill, Color(0, 0, 0, 0), 0, 0, 6, 6))
	b.tooltip_text = "Kick or ban" if can_ban else "Kick"
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var popup: PopupMenu = b.get_popup()
	popup.add_item("Kick", PlayerAction.KICK)
	if can_ban:
		popup.add_item("Ban", PlayerAction.BAN)
		popup.set_item_tooltip(1, "Remove this player and keep them out of every game you host. Undo it under Banned players in the main menu.")
	popup.id_pressed.connect(func(action: int) -> void:
		if action == PlayerAction.BAN:
			Lobby.ban(id)
		else:
			Lobby.kick(id))
	popup.about_to_popup.connect(func() -> void: _row_menu = popup)
	popup.popup_hide.connect(_on_row_menu_closed)
	return b


## The rows waited for the open menu: catch up, after its pick has been handled.
func _on_row_menu_closed() -> void:
	_row_menu = null
	refresh.call_deferred()


## A swatch button per palette color; pressing one asks the host for it.
func _build_swatches() -> void:
	for i: int in PlayerColors.PALETTE.size():
		var b := Button.new()
		b.custom_minimum_size = SWATCH_SIZE
		b.tooltip_text = PlayerColors.NAMES[i]
		b.focus_mode = Control.FOCUS_NONE
		for state: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
			b.add_theme_stylebox_override(state, _swatch_box(PlayerColors.PALETTE[i], state, false))
		b.pressed.connect(_on_swatch_pressed.bind(i))
		_swatches.add_child(b)


## Marks our color and grays out the ones others have.
func _refresh_swatches(me: Dictionary) -> void:
	var mine: Variant = me.get("color", -1)
	var my_id: int = multiplayer.get_unique_id()
	for i: int in _swatches.get_child_count():
		var b := _swatches.get_child(i) as Button
		var taken: bool = PlayerColors.free_index(Lobby.roster, i, my_id) != i
		b.disabled = taken or me.is_empty()
		b.text = "x" if taken else ""
		var selected: bool = mine is int and mine == i
		for state: StringName in [&"normal", &"hover"]:
			b.add_theme_stylebox_override(state, _swatch_box(PlayerColors.PALETTE[i], state, selected))


static func _swatch_box(c: Color, state: StringName, selected: bool) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c if state != &"disabled" else c.darkened(0.55)
	s.set_corner_radius_all(8)
	s.set_border_width_all(5 if selected else (3 if state == &"hover" else 2))
	s.border_color = GameTheme.ACCENT if selected else Color(0, 0, 0, 0.6)
	s.anti_aliasing = true
	return s


static func _chip(c: Color, chip_size: Vector2) -> Control:
	var center := CenterContainer.new()
	var r := ColorRect.new()
	r.color = c
	r.custom_minimum_size = chip_size
	center.add_child(r)
	return center


func _on_swatch_pressed(index: int) -> void:
	PlayerColors.save(index, color_path)
	Lobby.req_color.rpc_id(Lobby.HOST_ID, index)


func _on_mode_toggled(pressed: bool, mode: String) -> void:
	if pressed:
		Lobby.set_mode(mode)


func _on_kill_target_changed(value: float) -> void:
	Lobby.set_kill_target(int(value))


func _on_time_limit_changed(value: float) -> void:
	Lobby.set_time_limit(int(value))


func _on_no_limit_toggled(pressed: bool) -> void:
	Lobby.set_time_limit(0 if pressed else int(_time_limit.value))


func _on_privacy_toggled(pressed: bool, level: int) -> void:
	if pressed:
		Lobby.set_privacy(level)


func _on_map_toggled(pressed: bool, size: String) -> void:
	if pressed:
		Lobby.set_map(size)


func _on_time_of_day_selected(index: int) -> void:
	Lobby.set_time_of_day(_tod_choices[index])


## The host's bot controls, under the time-of-day row: how many players bots fill the lobby up
## to (0: none) and how good they are (docs/decisions/2026-12-10-lobby-bots.md).
func _build_bot_row() -> void:
	_bot_row = HBoxContainer.new()
	_bot_row.name = "BotRow"
	_bot_row.add_theme_constant_override(&"separation", 8)
	var label := Label.new()
	label.text = "Fill up to"
	label.custom_minimum_size.x = 100.0  # in line with the rows above
	_bot_row.add_child(label)
	_bot_fill = SpinBox.new()
	_bot_fill.name = "BotFill"
	_bot_fill.min_value = 0
	_bot_fill.max_value = Lobby.MAX_PLAYERS
	_bot_fill.step = 1
	_bot_fill.tooltip_text = "Bots take the empty slots up to this many players. A bot leaves when someone joins. 0: no bots."
	_bot_row.add_child(_bot_fill)
	var unit := Label.new()  # not the box's suffix: it hides the number
	unit.text = "players"
	_bot_row.add_child(unit)
	_bot_level = OptionButton.new()
	_bot_level.name = "BotLevel"
	for i: int in Bots.LEVELS.size():
		_bot_level.add_item(Bots.LEVELS[i].capitalize(), i)
	_bot_level.tooltip_text = "How good the bots are."
	_bot_row.add_child(_bot_level)
	_bot_head = Label.new()
	_bot_head.text = "BOTS"
	_bot_head.theme_type_variation = &"SectionLabel"
	(%RulesNote as Label).add_sibling(_bot_head)
	_bot_head.add_sibling(_bot_row)
	_build_robot_row()
	_bot_fill.value_changed.connect(func(v: float) -> void: Lobby.set_bot_fill(int(v)))
	_bot_level.item_selected.connect(func(i: int) -> void: Lobby.set_bot_level(Bots.LEVELS[i]))


## Scrapyard's difficulty, with its other rules.
func _build_robot_row() -> void:
	var row := HBoxContainer.new()
	row.name = "RobotRow"
	row.add_theme_constant_override(&"separation", 4)
	var label := Label.new()
	label.text = "Difficulty"
	label.custom_minimum_size.x = 100.0
	row.add_child(label)
	_robot_level = OptionButton.new()
	_robot_level.name = "RobotLevel"
	for i: int in ScrapyardLevel.IDS.size():
		_robot_level.add_item(ScrapyardLevel.IDS[i].capitalize(), i)
	_robot_level.tooltip_text = "How smart and tough the robots are. Best waves are kept for each level."
	row.add_child(_robot_level)
	(%RulesNote as Label).add_sibling(row)
	_robot_level.item_selected.connect(func(i: int) -> void: Lobby.set_robot_level(ScrapyardLevel.IDS[i]))


func _on_tod_cycle_toggled(on: bool) -> void:
	Lobby.set_tod_cycle(on)


func _on_loadout_changed(weapon: String, active: String, passive: String) -> void:
	Loadout.save(weapon, active, passive, saved_path)
	Lobby.req_loadout.rpc_id(Lobby.HOST_ID, weapon, active, passive)


## The countdown ticks between the host's snapshots.
func _process(_delta: float) -> void:
	if Lobby.countdown > 0.0 or _ready_count.text.begins_with(COUNTDOWN_PREFIX):
		_show_ready_count()


## "N/M READY", or while everyone is ready and the lobby counts down, "STARTING IN 3".
func _show_ready_count() -> void:
	if Lobby.countdown > 0.0 and Lobby.phase == Lobby.Phase.LOBBY:
		_ready_count.text = COUNTDOWN_PREFIX + str(ceili(Lobby.countdown))
		return
	var count: Vector2i = Lobby.ready_count()
	_ready_count.text = "%d/%d READY" % [count.x, count.y]


## Everyone ready: start. Otherwise ask first, saying who isn't.
func _on_start_pressed() -> void:
	var count: Vector2i = Lobby.ready_count()
	if count.x == count.y or Lobby.is_training():
		Lobby.start_match()
		return
	var waiting: PackedStringArray = PackedStringArray()
	for id: int in Lobby.roster:
		if not Lobby.roster[id].get("lobby_ready", false):
			waiting.append(str(Lobby.roster[id]["name"]))
	_start_confirm.dialog_text = "%d of %d ready. Not ready yet: %s." % [count.x, count.y, ", ".join(waiting)]
	_start_confirm.popup_centered()


func _on_ready_toggled(on: bool) -> void:
	Lobby.req_lobby_ready.rpc_id(Lobby.HOST_ID, on)


## Opens the game's own invite screen (our online Steam friends), filled fresh each time.
func _on_invite_pressed() -> void:
	if _invite_ui == null:
		_invite_ui = InviteFriends.new()
		_invite_ui.avatars = Avatars.for_steam(NetSession.steam)
		add_child(_invite_ui)
		_invite_ui.invite_pressed.connect(_on_friend_invited)
		_invite_ui.refresh_pressed.connect(_fill_invite_ui)
	_invite_note.text = ""
	_fill_invite_ui()
	_invite_ui.show()


func _fill_invite_ui() -> void:
	_invite_ui.show_friends(NetSession.steam.friends())


func _on_friend_invited(steam_id: int) -> void:
	if not NetSession.steam.invite(steam_id):
		_invite_note.text = INVITE_FAILED


## Dev builds: the dev balancing pop-out on the right edge, made on first use.
func _on_dev_toggled(on: bool) -> void:
	if _dev_panel == null:
		_dev_panel = DevBalancePanel.new()
		add_child(_dev_panel)
		_dev_panel.closed.connect(func() -> void: _dev_button.set_pressed_no_signal(false))
	if on:
		_dev_panel.open_panel()
	else:
		_dev_panel.close_panel()


func dev_panel() -> DevBalancePanel:
	return _dev_panel


func _on_join_match_pressed() -> void:
	Lobby.req_join_match.rpc_id(Lobby.HOST_ID)
