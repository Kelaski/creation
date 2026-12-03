class_name Scoreboard
extends PanelContainer
## The scoreboard: name, kills, deaths and ping per player. Free-for-all lists everyone by kills
## (then fewer deaths); tag groups them under a header per team with its round score. Your own row
## is highlighted. Held open with Tab in a match (PlayerHud) and shown under the winner on the end
## screen. Built in code; ignores the mouse.

const COLUMNS: Array[String] = ["Name", "Kills", "Deaths", "Ping"]
const NAME_WIDTH: float = 220.0
const NUM_WIDTH: float = 70.0
const ME_COLOR: Color = Color(1.0, 0.85, 0.35)

var _list: VBoxContainer
var _ids: Array[int] = []
var _headers: Array[String] = []
var _cells: Dictionary[int, Array] = {}
var _me: int = 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0, 0, 0, 0.6)
	bg.set_content_margin_all(12)
	bg.set_corner_radius_all(6)
	add_theme_stylebox_override("panel", bg)
	_list = VBoxContainer.new()
	_list.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_list)


## Shows `rows` ({id, name, team, kills, deaths, ping}). `team_scores` [red, blue]: grouped by team
## (tag); empty: one list (free-for-all). `me`: the row to highlight.
func show_rows(rows: Array[Dictionary], team_scores: Array[int], me: int) -> void:
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_ids.clear()
	_headers.clear()
	_cells.clear()
	_me = me
	var sorted: Array[Dictionary] = rows.duplicate()
	sorted.sort_custom(_before)
	_add_line(COLUMNS, Color(0.8, 0.8, 0.8))
	if team_scores.is_empty():
		for r: Dictionary in sorted:
			_add_row(r)
		return
	for team: int in team_scores.size():
		var header: String = "%s %d" % [TagMatch.team_name(team), team_scores[team]]
		_headers.append(header)
		_add_line([header], TagHud.TEAM_COLORS[team] if team < TagHud.TEAM_COLORS.size() else Color.WHITE)
		for r: Dictionary in sorted:
			if int(r["team"]) == team:
				_add_row(r)


## Row ids in the order shown.
func shown_ids() -> Array[int]:
	return _ids.duplicate()


## Team headers ("Red 2") in order; empty in free-for-all.
func headers() -> Array[String]:
	return _headers.duplicate()


## The highlighted row's id (0: none shown).
func highlighted() -> int:
	return _me if _me in _ids else 0


## A row's texts: name, kills, deaths, ping.
func cells(id: int) -> Array:
	return _cells.get(id, [])


func _add_row(r: Dictionary) -> void:
	var id: int = int(r["id"])
	var texts: Array = [str(r["name"]), str(r["kills"]), str(r["deaths"]), str(r["ping"])]
	_ids.append(id)
	_cells[id] = texts
	_add_line(texts, ME_COLOR if id == _me else Color.WHITE)


func _add_line(texts: Array, color: Color) -> void:
	var line := HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i: int in texts.size():
		var l := Label.new()
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.text = str(texts[i])
		l.custom_minimum_size.x = NAME_WIDTH if i == 0 else NUM_WIDTH
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if i == 0 else HORIZONTAL_ALIGNMENT_RIGHT
		l.add_theme_color_override("font_color", color)
		l.add_theme_constant_override("outline_size", 4)
		line.add_child(l)
	_list.add_child(line)


## Most kills first, then fewer deaths, then id (MatchScores.rows' order).
static func _before(a: Dictionary, b: Dictionary) -> bool:
	if a["kills"] != b["kills"]:
		return a["kills"] > b["kills"]
	if a["deaths"] != b["deaths"]:
		return a["deaths"] < b["deaths"]
	return a["id"] < b["id"]
