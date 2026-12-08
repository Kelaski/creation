class_name MainMenu
extends Control
## The first screen: Quick play, Host, Browse, Settings, Banned players and Quit, and the last error (or why
## Steam isn't available).
## Host and Browse need Steam; Main enables them when NetSession.steam.available().

signal host_pressed
signal quick_play_pressed(mode: String)
signal browse_pressed
signal settings_pressed

## The player's party (Main sets it; none: no party strip logic beyond its buttons).
var party: Party

@onready var _host: Button = %Host
@onready var _browse: Button = %Browse
@onready var _settings: Button = %Settings
@onready var _quit: Button = %Quit
@onready var _status: Label = %Status

var _quick: Button  ## "Quick play", above Host (made here, in Host's style)
var _quick_ui: QuickPlayPanel  ## its mode picker, made on first use
var _party_strip: PartyStrip
var _party_invites: InviteFriends  ## the friends list for party invites, made on first use
var _steam_ok: bool = false
var _bans: Button  ## "Banned players", under Settings (made here, in Settings' style)
var _bans_ui: BannedPlayers  ## the ban list, made on first use


func _ready() -> void:
	_host.pressed.connect(host_pressed.emit)
	_browse.pressed.connect(browse_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_quit.pressed.connect(_on_quit_pressed)
	_quick = _host.duplicate() as Button
	_quick.name = &"QuickPlay"
	_quick.unique_name_in_owner = false
	_quick.text = "Quick play"
	_host.add_sibling(_quick)
	_host.get_parent().move_child(_quick, _host.get_index())
	_quick.pressed.connect(show_quick_play)
	_bans = _settings.duplicate() as Button
	_bans.name = &"Bans"
	_bans.unique_name_in_owner = false
	_bans.text = "Banned players"
	_settings.add_sibling(_bans)
	_bans.pressed.connect(show_bans)
	_party_strip = PartyStrip.new()
	_party_strip.party = party
	_status.add_sibling(_party_strip)
	_party_strip.invite_pressed.connect(show_party_invites)
	if party != null:
		party.changed.connect(_refresh_access)
		party.failed.connect(show_message)
	set_steam_available(false)


## Host and Browse are only on offer when Steam is up.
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
	_host.disabled = not can
	_quick.disabled = not can
	_browse.disabled = not can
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
