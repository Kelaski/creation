extends Node
## One training run of Scrapyard (docs/decisions/2026-12-12-scrapyard-training.md), headless, as
## fast as it goes: plays scrapyard_run.gd by the given tactics and writes its numbers as JSON.
##   --level=easy|normal|hard|nightmare   its health, damage and (without --robots) tactics
##   --level-set=<json>   values to try in place of the level's own, such as {"damage": 1.5}
## Run by tools/bots/train_scrapyard.py with --fixed-fps 60, after `--`:
##   --port=<n> --seconds=<game seconds> --wave=<n> --bots=<n> --seed=<n> --out=<json>
##   --robots=<json> --bot-tactics=<json>   files of {tactic name: value} (missing: the game's)

const Run := preload("res://tools/bots/scrapyard_run.gd")
const SimClock := preload("res://tools/bots/sim_clock.gd")


func _ready() -> void:
	add_child(SimClock.new())
	var run: Node = Run.new()
	var out: String = ""
	for arg: String in OS.get_cmdline_user_args():
		var value: String = arg.get_slice("=", 1)
		if arg.begins_with("--port="):
			run.port = value.to_int()
		elif arg.begins_with("--seconds="):
			run.seconds = value.to_float()
		elif arg.begins_with("--wave="):
			run.wave = value.to_int()
		elif arg.begins_with("--bots="):
			run.bots = value.to_int()
		elif arg.begins_with("--seed="):
			run.seed_value = value.to_int()
		elif arg.begins_with("--level="):
			run.level = value
		elif arg.begins_with("--level-set="):
			run.level_set = _read(value)
		elif arg.begins_with("--robots="):
			run.robot_tactics = RobotTactics.new().with_values(_read(value))
		elif arg.begins_with("--bot-tactics="):
			run.bot_tactics = BotRobotTactics.new().with_values(_read(value))
		elif arg.begins_with("--out="):
			out = value
	add_child(run)
	var t0: int = Time.get_ticks_msec()
	var got: Dictionary = await run.play()
	got["real"] = (Time.get_ticks_msec() - t0) / 1000.0
	print(got)
	if out != "":
		var f: FileAccess = FileAccess.open(out, FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify(got))
			f.close()
	get_tree().quit(0 if got["ok"] else 1)


func _read(path: String) -> Dictionary:
	if path == "" or not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}
