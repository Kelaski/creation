extends Node
## Bots against Scrapyard's robots (docs/decisions/2026-12-12-scrapyard-training.md): three bots on
## the host see robots, shoot them, keep moving and clear wave 1; none ever targets a teammate.
##   tests/tools/run_headless.sh bot_scrapyard_check
## Exits 0 on a pass.

const SimClock := preload("res://tools/bots/sim_clock.gd")  # the checks run faster than real time
const Trainer := preload("res://tools/bots/scrapyard_run.gd")

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(240.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	add_child(SimClock.new())
	var run: Node = Trainer.new()
	run.port = 27487
	run.seconds = 75.0
	run.wave = 1
	run.bots = 3
	add_child(run)
	var got: Dictionary = await run.play()
	_check(got["ok"], "the run starts (%s)" % got)
	_check(int(got["kills"]) >= 6, "the bots shoot down wave 1's robots (%s)" % got["kills"])
	_check(int(got["wave"]) >= 2, "...and clear it (wave %s)" % got["wave"])
	_check(int(got["team_hits"]) == 0, "no bot hurts a teammate")
	_check(float(got["moved"]) > 100.0, "they keep moving (%.0f m each)" % got["moved"])
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)
