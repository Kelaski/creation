extends Node
## BackgroundRun: test copies started with CREATION_BACKGROUND=1 (or the --background user arg)
## never capture the mouse and stay silent, while normal runs are unchanged. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/background_run_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	test_normal_run()
	test_background_run()
	OS.unset_environment(BackgroundRun.ENV)
	BackgroundRun.refresh()
	GameSettings.apply_audio()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func test_normal_run() -> void:
	OS.unset_environment(BackgroundRun.ENV)
	BackgroundRun.refresh()
	_check(not BackgroundRun.active(), "a normal run is not a background run")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_check(not BackgroundRun.mouse_live(), "normal run: a free mouse does not fire")
	GameSettings.volume_master = 1.0
	GameSettings.apply_audio()
	_check(not AudioServer.is_bus_mute(0), "normal run: full master volume is heard")


func test_background_run() -> void:
	OS.set_environment(BackgroundRun.ENV, "1")
	BackgroundRun.refresh()
	_check(BackgroundRun.active(), "CREATION_BACKGROUND=1 makes a background run")
	BackgroundRun.capture_mouse()
	_check(Input.mouse_mode != Input.MOUSE_MODE_CAPTURED, "background run: the mouse is never captured")
	_check(BackgroundRun.mouse_live(), "background run: scripted fire and ADS still count without a captured mouse")
	BackgroundRun.setup(get_window())
	_check(AudioServer.is_bus_mute(0), "background run: the master bus is muted")
	GameSettings.volume_master = 1.0
	GameSettings.apply_audio()
	_check(AudioServer.is_bus_mute(0), "background run: applying settings keeps it muted")
	OS.set_environment(BackgroundRun.ENV, "0")
	BackgroundRun.refresh()
	_check(not BackgroundRun.active(), "CREATION_BACKGROUND=0 is a normal run")
