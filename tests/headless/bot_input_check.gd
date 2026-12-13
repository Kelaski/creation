extends Node
## Bots drive a normal PlayerInput (docs/decisions/2026-12-10-lobby-bots.md): ids, who is local,
## and the driver that fills a tick's input in place of the keyboard.
##   godot --headless --path . res://tests/headless/bot_input_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	_check(Bots.is_bot(Bots.FIRST_ID) and Bots.is_bot(Bots.FIRST_ID + Bots.MAX_BOTS - 1), "the bot id range is bots")
	_check(not Bots.is_bot(1) and not Bots.is_bot(Bots.FIRST_ID + Bots.MAX_BOTS) and not Bots.is_bot(1234567), "the host and peers are not bots")
	_check(Bots.name_of(Bots.FIRST_ID) != "" and Bots.name_of(1) == "", "bots have names")

	var human := PlayerInput.new()
	add_child(human)
	_check(human.is_local() and human.player_id() == 1, "a player's own input is local, id from its authority")

	var bot := PlayerInput.new()
	bot.bot_id = Bots.FIRST_ID
	add_child(bot)
	_check(not bot.is_local(), "a bot's input is never local (no camera, no keyboard)")
	_check(bot.player_id() == Bots.FIRST_ID, "a bot's player id is its bot id, not the host's")

	# The keyboard never reaches a bot: a latched press is not gathered.
	bot._latch(true, false, false, false, Vector2(1, 0), true)
	bot.gather(40)
	_check(not bot.jump_pressed and not bot.fire_pressed and bot.move == Vector2.ZERO, "keyboard state is not gathered for a bot")

	# The driver fills the tick.
	var calls: Array[int] = []
	bot.driver = func(tick: int) -> void:
		calls.append(tick)
		bot.move = Vector2(0, -1)
		bot.yaw = 1.25
		bot.fire_held = true
		bot.fire_pressed = true
	bot.gather(41)
	_check(calls == [41], "the driver runs once for the tick")
	_check(bot.move == Vector2(0, -1) and is_equal_approx(bot.yaw, 1.25) and bot.fire_pressed, "the driver's input is the tick's input")
	_check(bot.view_tick == 41, "a bot aims at the world as it is: view tick is the tick itself")
	bot._on_after_tick_loop()
	_check(bot.fire_held and bot.move == Vector2(0, -1), "held input stays after the tick loop")

	# The packed input carries a bot's input like anyone's (the host records and replays it).
	var copy := PlayerInput.new()
	add_child(copy)
	copy.net_input = bot.net_input
	_check(copy.move == Vector2(0, -1) and copy.fire_held and copy.view_tick == 41, "a bot's input packs and unpacks")

	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)
