extends Node
## Audio balance (docs/decisions/2026-12-04-audio-balance.md): every Sfx sound has a mix group,
## and each plays at its group's loudness (the loudest 50 ms of it, after its gain) within 1.5 dB,
## so a click, a step or a bell never comes out louder than it should. Groups stay in their order:
## guns and blasts loudest, then hits and the match, abilities, movement, the interface quietest.
## Others' movement carries less far than their abilities, which carry less far than guns.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/audio_mix_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.get_environment("CHECK_VERBOSE") != "":
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	for k: String in Sfx.streams:
		_check(Sfx.GROUP_OF.has(k), "%s has a mix group" % k)
		if not Sfx.GROUP_OF.has(k):
			continue
		var want: float = float(Sfx.MIX[Sfx.GROUP_OF[k]])
		var got: float = Sfx.loudness_db(k)
		_check(absf(got - want) <= 1.5, "%s plays at its group's %.0f dB (%.1f dB)" % [k, want, got])
	var order: Array = ["gun", "match", "ability", "movement", "ui"]
	for i: int in order.size() - 1:
		_check(float(Sfx.MIX[order[i]]) > float(Sfx.MIX[order[i + 1]]), "%s is louder than %s" % [order[i], order[i + 1]])
	_check(Sfx.reach("step").x < Sfx.reach("bubble_up").x and Sfx.reach("bubble_up").x < Sfx.reach("ar").x,
		"steps carry less far than abilities, abilities less than guns (%s, %s, %s)" % [Sfx.reach("step"), Sfx.reach("bubble_up"), Sfx.reach("ar")])
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)
