class_name MainMenu
extends Control
## The first screen. The main list is Play, Training, Settings and Quit; Play swaps in the play list (Quick
## play, Host a game, Browse games, Back) in the same spot. Under them: the last error (or why Steam
## isn't available) and the party strip, which holds Banned players beside the party's buttons.
## Ways into a game need Steam; Main enables them when NetSession.steam.available(). Training (alone,
## on this PC) never does. The news window sits top right
## (docs/decisions/2026-12-11-training-lobby-news.md), the studio credit bottom right
## (docs/decisions/2026-12-19-studio-name.md).
## docs/decisions/2026-12-08-main-menu-play.md

const CREDIT: String = "© ESP Studios"

signal host_pressed
signal quick_play_pressed(mode: String)
signal browse_pressed
signal settings_pressed
signal training_pressed

## The player's party (Main sets it; none: no party strip logic beyond its buttons).
var party: Party

@onready var _main_list: VBoxContainer = %MainList
@onready var _play_list: VBoxContainer = %PlayList
@onready var _play: Button = %Play
@onready var _quick: Button = %QuickPlay
@onready var _host: Button = %Host
@onready var _browse: Button = %Browse
@onready var _back: Button = %Back
@onready var _training: Button = %Training
@onready var _settings: Button = %Settings
@onready var _quit: Button = %Quit
@onready var _status: Label = %Status

var _quick_ui: QuickPlayPanel  ## its mode picker, made on first use
var _party_strip: PartyStrip
var _party_invites: InviteFriends  ## the friends list for party invites, made on first use
var _steam_ok: bool = false
var _bans_ui: BannedPlayers  ## the ban list, made on first use


func _ready() -> void:
	MenuFrame.attach(self, [$Backdrop as Control], &"size_main_menu")  # its size; ultrawide: the middle 16:9
	var steel: SteelBox = GameTheme.plate(GameTheme.PANEL, 24, 15.0)
	steel.hazard = true
	($Column as PanelContainer).add_theme_stylebox_override(&"panel", steel)
	_play.pressed.connect(show_play_list)
	_back.pressed.connect(show_main_list)
	_quick.pressed.connect(show_quick_play)
	_host.pressed.connect(host_pressed.emit)
	_browse.pressed.connect(browse_pressed.emit)
	_training.pressed.connect(training_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_quit.pressed.connect(_on_quit_pressed)
	(_play_list.get_child(0) as Label).add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	# Both lists take the taller one's height, so the title and the party don't move when they swap.
	var tall: float = maxf(_main_list.get_combined_minimum_size().y, _play_list.get_combined_minimum_size().y)
	_main_list.custom_minimum_size.y = tall
	_play_list.custom_minimum_size.y = tall
	var gap := Control.new()  # the party sits at the bottom of the column
	gap.custom_minimum_size.y = 8.0
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_status.add_sibling(gap)
	_party_strip = PartyStrip.new()
	_party_strip.party = party
	_party_strip.unique_name_in_owner = true
	gap.add_sibling(_party_strip)
	_party_strip.owner = self
	_party_strip.invite_pressed.connect(show_party_invites)
	_party_strip.bans_pressed.connect(show_bans)
	add_child(NewsPanel.new())
	var credit: Label = VersionLabel.corner_text(CREDIT, Control.PRESET_BOTTOM_RIGHT)
	credit.name = &"Credit"
	$Backdrop.add_child(credit)  # the backdrop fills the screen, also on an ultrawide
	if party != null:
		party.changed.connect(_refresh_access)
		party.failed.connect(show_message)
	set_steam_available(false)


func _unhandled_input(event: InputEvent) -> void:
	if _play_list.visible and event.is_action_pressed(&"ui_cancel"):
		show_main_list()
		get_viewport().set_input_as_handled()


## Play: the play list in place of the main list.
func show_play_list() -> void:
	_main_list.hide()
	_play_list.show()
	_quick.grab_focus.call_deferred()


func show_main_list() -> void:
	_play_list.hide()
	_main_list.show()


## Ways into a game are only on offer when Steam is up.
func set_steam_available(available: bool) -> void:
	_steam_ok = available
	_refresh_access()


func _exit_tree() -> void:
	if party != null and party.changed.is_connected(_refresh_access):
		party.changed.disconnect(_refresh_access)
		party.failed.disconnect(show_message)


## Ways into a game need Steam, and in a party they are the leader's.
func _refresh_access() -> void:
	var can: bool = _steam_ok and (party == null or party.is_leader())
	_play.disabled = not can
	_host.disabled = not can
	_quick.disabled = not can
	_browse.disabled = not can
	if not can and _play_list.visible:
		show_main_list()
	_party_strip.set_can_invite(_steam_ok and party != null)


## Opens the friends list to invite to the party (the first invite starts one).
func show_party_invites() -> InviteFriends:
	if _party_invites == null:
		_party_invites = InviteFriends.new()
		_party_invites.name = &"PartyInvites"
		add_child(_party_invites)
		_party_invites.invite_pressed.connect(_on_party_invite)
		_party_invites.refresh_pressed.connect(_fill_party_invites)
	_fill_party_invites()
	_party_invites.show()
	return _party_invites


func _fill_party_invites() -> void:
	_party_invites.show_friends(NetSession.steam.friends())


func _on_party_invite(steam_id: int) -> void:
	if party != null:
		party.invite(steam_id)


func show_message(text: String) -> void:
	_status.text = text


## Opens quick play's mode picker over the menu; its Find a game emits quick_play_pressed.
func show_quick_play() -> QuickPlayPanel:
	if _quick_ui == null:
		_quick_ui = QuickPlayPanel.new()
		add_child(_quick_ui)
		_quick_ui.find_pressed.connect(quick_play_pressed.emit)
	_quick_ui.show()
	return _quick_ui


## Opens this player's ban list over the menu.
func show_bans() -> BannedPlayers:
	if _bans_ui == null:
		_bans_ui = BannedPlayers.new()
		add_child(_bans_ui)
	_bans_ui.show()
	return _bans_ui


func _on_quit_pressed() -> void:
	get_tree().quit()
