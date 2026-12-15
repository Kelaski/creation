class_name PartyStrip
extends VBoxContainer
## The party on the main menu: its members (the leader marked), Invite to party, Leave party, and
## Banned players beside them (a side button, not a way into a game).
## Built in code; shows whatever `party` holds. docs/decisions/2026-12-08-bans-quickplay-parties.md

signal invite_pressed
signal bans_pressed

const MEMBER_NOTE: String = "Your party leader picks the game. You'll follow them in."
const LEADER_NOTE: String = "Your party follows you into any game you host, join or quick play."
const ALONE_NOTE: String = "Play together: your party follows its leader from game to game."

var party: Party

var _members: VBoxContainer
var _note: Label
var _invite: Button
var _leave: Button
var _bans: Button
var _can_invite: bool = false


func _init() -> void:
	name = &"PartyStrip"
	add_theme_constant_override(&"separation", 6)
	var title := Label.new()
	title.text = "PARTY"
	title.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	title.add_theme_font_size_override(&"font_size", 13)
	title.theme_type_variation = &"MutedLabel"
	add_child(title)
	_members = VBoxContainer.new()
	_members.add_theme_constant_override(&"separation", 2)
	add_child(_members)
	_note = Label.new()
	_note.theme_type_variation = &"MutedLabel"
	_note.add_theme_font_size_override(&"font_size", 13)
	_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_note)
	var buttons := HFlowContainer.new()  # with Leave party they take two rows
	buttons.add_theme_constant_override(&"h_separation", 8)
	buttons.add_theme_constant_override(&"v_separation", 6)
	add_child(buttons)
	_invite = Button.new()
	_invite.text = "Invite to party"
	_invite.pressed.connect(invite_pressed.emit)
	buttons.add_child(_invite)
	_leave = Button.new()
	_leave.text = "Leave party"
	_leave.pressed.connect(_on_leave)
	buttons.add_child(_leave)
	_bans = Button.new()
	_bans.text = "Banned players"
	_bans.pressed.connect(bans_pressed.emit)
	buttons.add_child(_bans)


func _ready() -> void:
	if party != null:
		party.changed.connect(refresh)
	refresh()


func _exit_tree() -> void:
	if party != null and party.changed.is_connected(refresh):
		party.changed.disconnect(refresh)


## Invites need Steam.
func set_can_invite(on: bool) -> void:
	_can_invite = on
	refresh()


func member_count() -> int:
	return _members.get_child_count()


func member_text(i: int) -> String:
	return (_members.get_child(i) as Label).text


func note() -> String:
	return _note.text


func invite_button() -> Button:
	return _invite


func leave_button() -> Button:
	return _leave


func bans_button() -> Button:
	return _bans


func refresh() -> void:
	for c: Node in _members.get_children():
		_members.remove_child(c)
		c.queue_free()
	var active: bool = party != null and party.active()
	var leader: bool = party == null or party.is_leader()
	if active:
		for m: Dictionary in party.members():
			var l := Label.new()
			var who: String = m["name"] as String if m["name"] != "" else "Player"
			l.text = who + ("  · LEADER" if m["leader"] else "") + ("  (you)" if m["me"] else "")
			l.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
			l.clip_text = true
			_members.add_child(l)
	_note.text = ALONE_NOTE if not active else (LEADER_NOTE if leader else MEMBER_NOTE)
	_invite.visible = leader
	_invite.disabled = not _can_invite or (active and party.size() >= Party.MAX_MEMBERS)
	_leave.visible = active


func _on_leave() -> void:
	if party != null:
		party.leave()
