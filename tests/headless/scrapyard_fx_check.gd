extends Node
## Scrapyard's feedback (render-only): a banner and a sound as a wave starts ("WAVE 3") and when it
## is cleared ("WAVE 3 CLEARED"), gone after a few seconds; a killed robot bursts into scrap that
## falls and is gone within ScrapyardFx.PIECE_LIFE; its sounds exist in Sfx with a mix group.
##   tests/tools/run_headless.sh scrapyard_fx_check
## Exits 0 on a pass.

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _run() -> void:
	for key: String in ScrapyardFx.SOUNDS_USED:
		_check(Sfx.streams.has(key) and Sfx.GROUP_OF.has(key), "sound '%s' is made and mixed" % key)
	var m: ScrapyardMatch = ScrapyardMatch.new()
	add_child(m)
	m.set_physics_process(false)  # phases are set by hand here
	var hud: ScrapyardHud = ScrapyardHud.new()
	add_child(hud)
	hud.bind(m)
	m.phase = ScrapyardMatch.Phase.WAVE
	m.wave = 3
	m.phase_changed.emit(m.phase, m.wave)
	await get_tree().process_frame
	_check(hud.banner.visible and hud.banner.text == "WAVE 3", "a wave starts: the banner (%s)" % hud.banner.text)
	_check(hud.last_sound == "wave_start", "...and its sound (%s)" % hud.last_sound)
	await get_tree().create_timer(ScrapyardHud.BANNER_S + 0.3).timeout
	_check(not hud.banner.visible, "the banner goes after %.1f s" % ScrapyardHud.BANNER_S)
	m.phase = ScrapyardMatch.Phase.BREAK
	m.phase_changed.emit(m.phase, m.wave)
	await get_tree().process_frame
	_check(hud.banner.visible and hud.banner.text == "WAVE 3 CLEARED", "a wave cleared: the banner (%s)" % hud.banner.text)
	_check(hud.last_sound == "wave_clear", "...and its sound (%s)" % hud.last_sound)

	var fx: ScrapyardFx = ScrapyardFx.new()
	add_child(fx)
	fx.bind(m.swarm)
	m.swarm.robot_died.emit(5, 2, Vector3(0, 0, 0))
	var n: int = fx.piece_count()
	_check(n >= 8, "a killed robot bursts into scrap (%d pieces)" % n)
	await get_tree().create_timer(1.0).timeout
	_check(fx.lowest_piece() < 0.3, "the scrap falls to the ground (lowest at %.2f m)" % fx.lowest_piece())
	m.swarm.robot_died.emit(6, 0, Vector3(5, 0, 0))
	_check(fx.piece_count() <= n, "robots cleared at a run's end (no killer) don't burst")
	await get_tree().create_timer(ScrapyardFx.PIECE_LIFE - 1.0 + 0.3).timeout
	_check(fx.piece_count() == 0, "the scrap is gone after %.1f s" % ScrapyardFx.PIECE_LIFE)
