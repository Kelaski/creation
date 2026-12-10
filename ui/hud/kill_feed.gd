class_name KillFeed
extends VBoxContainer
## "Killer [weapon] Victim" rows, newest at the bottom, at most MAX_ROWS, each fading after a while.
## Names are the lobby's (PlayerNames), "Player <id>" without one.

const MAX_ROWS: int = 5
const ROW_LIFE: float = 6.0
const FADE_TIME: float = 0.6

@export var font_size: int = 18
@export var head_color: Color = Color(1, 0.85, 0.2)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func add_kill(killer: int, victim: int, weapon: String, head: bool) -> void:
	var row := Label.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_font_size_override("font_size", font_size)
	row.add_theme_constant_override("outline_size", 6)
	row.add_theme_color_override("font_outline_color", Color.BLACK)
	row.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var victim_name: String = PlayerNames.display_name(victim)
	var robot: String = ScrapyardMatch.robot_name(weapon)
	if robot != "":
		row.text = "%s  >  %s" % [robot.left(1).to_upper() + robot.substr(1), victim_name]
	elif killer == victim or killer <= 0:
		row.text = "%s  [%s]" % [victim_name, Weapons.display_name(weapon)]
	else:
		row.text = "%s  [%s]%s  %s" % [PlayerNames.display_name(killer), Weapons.display_name(weapon), " (HS)" if head else "", victim_name]
	if head:
		row.modulate = head_color
	row.set_meta(&"life", ROW_LIFE)
	add_child(row)
	while get_child_count() > MAX_ROWS:
		var old: Node = get_child(0)
		remove_child(old)
		old.queue_free()


func row_count() -> int:
	return get_child_count()


func row_text(i: int) -> String:
	return (get_child(i) as Label).text


func _process(delta: float) -> void:
	for c: Node in get_children():
		var row := c as Label
		var life: float = (row.get_meta(&"life") as float) - delta
		if life <= 0.0:
			remove_child(row)
			row.queue_free()
			continue
		row.set_meta(&"life", life)
		row.self_modulate.a = clampf(life / FADE_TIME, 0.0, 1.0)
