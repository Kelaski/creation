class_name EndScreen
extends Control
## The end of a match: the winner's text, the final scoreboard and a countdown to the lobby.

@onready var _winner: Label = %Winner
@onready var _countdown: Label = %Countdown

var _left: float = 0.0
var _board: Scoreboard


func _ready() -> void:
	_board = Scoreboard.new()
	_board.visible = false
	_board.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var box: Node = get_node(^"Center/Box")
	box.add_child(_board)
	box.move_child(_board, _countdown.get_index())
	_refresh_countdown()


func _process(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	_refresh_countdown()


## The result text, the final rows (Lobby.result_rows; none: no scoreboard), tag's team round
## scores, and the seconds until everyone goes back to the lobby.
func show_result(text: String, seconds: float, rows: Array[Dictionary] = [], team_scores: Array[int] = []) -> void:
	_winner.text = text
	_board.show_rows(rows, team_scores, multiplayer.get_unique_id())
	_board.visible = not rows.is_empty()
	_left = seconds
	_refresh_countdown()


func board() -> Scoreboard:
	return _board


func text() -> String:
	return _winner.text


func _refresh_countdown() -> void:
	_countdown.text = "Back to lobby in %d" % ceili(_left)
