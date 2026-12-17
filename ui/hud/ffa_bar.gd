class_name FfaBar
extends VBoxContainer
## Free-for-all's top-of-screen bar (CS2 deathmatch style, docs/decisions/2026-12-03-ffa-match-flow.md):
## the clock with "First to N" beside it, the countdown or OVERTIME, then a tile per player sorted by
## kills, yours underlined and the dead dimmed. Shown only while a free-for-all match's state is
## past IDLE (so never in tag mode). Children are built in code.

## Ticks per second for the clock; 0: NetworkTime's (tests set their own).
var tickrate: int = 0
## Steam pictures for the tiles (PlayerHud gives it one). Null: every tile shows its letter.
var avatars: Avatars
## Names and Steam ids come from this lobby's roster; null: the Lobby autoload.
var lobby: Node

var clock: Label
var target: Label
var status: Label

var _match: FfaMatch
var _scores: MatchScores
var _combat: Combat
var _me: int = 0
var _count: int = 0  ## the countdown second last shown (0: no countdown): its beeps
var _phase: int = FfaRound.Phase.IDLE
var _tiles: HBoxContainer
var _stale: bool = true  ## the scores changed since the tiles were filled


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	alignment = BoxContainer.ALIGNMENT_BEGIN
	add_theme_constant_override("separation", 0)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	add_child(row)
	clock = _label(24, row)
	target = _label(15, row)
	target.add_theme_color_override(&"font_color", GameTheme.MUTED)
	status = _label(17, self)
	_tiles = HBoxContainer.new()
	_tiles.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tiles.alignment = BoxContainer.ALIGNMENT_CENTER
	_tiles.add_theme_constant_override("separation", 4)
	add_child(_tiles)
	visible = false


## Follows `m` and `scores` (either null: hidden). `me` is your peer id; `combat` says who is alive.
func bind(m: FfaMatch, scores: MatchScores, combat: Combat, me: int) -> void:
	if _match != null and _match != m:
		_match.state_changed.disconnect(refresh)
	if m != null and m != _match:
		m.state_changed.connect(refresh)
	if _scores != null and _scores != scores:
		_scores.changed.disconnect(_on_scores_changed)
	if scores != null and scores != _scores:
		scores.changed.connect(_on_scores_changed)
	if avatars != null and not avatars.loaded.is_connected(_on_avatar_loaded):
		avatars.loaded.connect(_on_avatar_loaded)
	_match = m
	_scores = scores
	_combat = combat
	_me = me
	_stale = true
	refresh()


## The tiles in kill order, up to date with the scores.
func tiles() -> Array[PlayerTile]:
	if _stale:
		_fill()
	var out: Array[PlayerTile] = []
	out.assign(_tiles.get_children())
	return out


## The clock, the target line, the countdown text and who is dead.
func refresh() -> void:
	if _match == null or _scores == null or _match.state == null or _match.state.phase == FfaRound.Phase.IDLE:
		visible = false
		return
	visible = true
	var s: FfaRound = _match.state
	var t: int = int(_match.now_tick.call())
	var rate: int = tickrate if tickrate > 0 else NetworkTime.tickrate
	clock.visible = s.end_tick > 0
	var count: int = maxi(1, ceili(float(s.freeze_until_tick - t) / float(rate))) if s.phase == FfaRound.Phase.COUNTDOWN else 0
	var cue: String = TagHud.countdown_cue(_count, count)
	if cue != "":
		Sfx.play(cue)
	_count = count
	if s.phase == FfaRound.Phase.OVER and _phase != FfaRound.Phase.OVER:
		Sfx.play("match_end")
	_phase = s.phase
	match s.phase:
		FfaRound.Phase.COUNTDOWN:
			clock.text = _clock_text(s.limit_ticks, rate)
			status.text = str(ceili(float(s.freeze_until_tick - t) / float(rate)))
		FfaRound.Phase.OVERTIME:
			clock.text = _clock_text(0, rate)
			status.text = "OVERTIME"
		_:
			clock.text = _clock_text(maxi(0, s.end_tick - t), rate)
			status.text = ""
	status.visible = status.text != ""  # an empty line would still take its height
	target.visible = s.kill_target > 0
	target.text = "First to %d" % s.kill_target
	for tile: PlayerTile in tiles():
		var p: Player = _combat.player_of(tile.peer_id) if _combat != null else null
		tile.set_dead(p == null or not _combat.is_alive(p))


func _process(_delta: float) -> void:
	if visible:
		refresh()  # the clock and the countdown move every frame


## The tiles are filled again on the next frame that shows them: several kills at once cost one fill.
func _on_scores_changed() -> void:
	_stale = true


## Fills the tiles in kill order, making or dropping only as many as players came or went.
func _fill() -> void:
	_stale = false
	var rows: Array[Dictionary] = []
	if _scores != null:
		rows = _scores.rows(func(id: int) -> int: return id, _name_of)
	while _tiles.get_child_count() > rows.size():
		var extra: Node = _tiles.get_child(-1)
		_tiles.remove_child(extra)
		extra.queue_free()
	for i: int in rows.size():
		if i >= _tiles.get_child_count():
			_tiles.add_child(PlayerTile.new())
		var id: int = rows[i]["id"]
		var tex: Texture2D = avatars.texture_for(_steam_id_of(id)) if avatars != null else null
		(_tiles.get_child(i) as PlayerTile).show_player(id, rows[i]["name"] as String, rows[i]["kills"] as int, id == _me, tex)


func _on_avatar_loaded(steam_id: int) -> void:
	for tile: PlayerTile in tiles():
		if _steam_id_of(tile.peer_id) == steam_id:
			tile.set_picture(avatars.texture_for(steam_id))


func _name_of(id: int) -> String:
	return PlayerNames.display_name(id, lobby)


func _steam_id_of(id: int) -> int:
	var l: Node = lobby if lobby != null else get_node_or_null(^"/root/Lobby")
	if l == null:
		return 0
	var roster: Dictionary[int, Dictionary] = l.get("roster")
	return int(roster.get(id, {}).get("steam_id", 0))


## M:SS of `ticks`, rounded up to the second.
func _clock_text(ticks: int, rate: int) -> String:
	var secs: int = ceili(float(ticks) / float(rate))
	return "%d:%02d" % [secs / 60, secs % 60]


func _label(font_size: int, parent: Control) -> Label:
	var l: Label = GameTheme.hud_label("", font_size)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	parent.add_child(l)
	return l
