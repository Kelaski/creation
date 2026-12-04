extends MoveTestBase
## Placeholder sounds (docs/decisions/2026-12-04-hud-sounds-minimap.md): every sound PlayerSounds
## can play exists in Sfx; you never hear your own steps, slides, jumps or landings, but you hear
## other players' (at their place), and your own ability uses. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/sounds_check.tscn

var _heard: Array[String] = []


func _ready() -> void:
	await _setup(60.0)
	await _place(Vector3(50, 0.05, 80))
	_p.set_physics_process(false)
	var s: PlayerSounds = _p.sounds
	_check(s != null, "the player has its sounds")
	for k: String in PlayerSounds.ALL:
		_check(Sfx.streams.has(k), "Sfx has %s" % k)
	s.played.connect(func(key: String, _own: bool) -> void: _heard.append(key))
	# Your own player: no movement sounds, but your ability does.
	_movement(s)
	_check(_heard.is_empty(), "your own steps, jumps, landings and slides are silent (heard %s)" % [_heard])
	_heard.clear()
	_p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, load("res://abilities/active/bubble.tres") as Ability)
	_check(_heard == ["bubble_up"], "your own ability use is heard (%s)" % [_heard])
	# Someone else: all of it.
	_p.input.set_multiplayer_authority(2)
	_p.refresh_owner()
	_heard.clear()
	_movement(s)
	for k: String in ["jump", "land", "slide", "step"]:
		_check(k in _heard, "another player's %s is heard (%s)" % [k, _heard])
	_p.input.set_multiplayer_authority(1)
	_p.refresh_owner()
	_finish()


## A jump, a landing, a slide and a few metres of running on the ground.
func _movement(s: PlayerSounds) -> void:
	_p.events.jumped.emit(Motor.JumpKind.GROUND)
	_p.events.landed.emit(8.0)
	_p.events.slide_started.emit()
	_p.motor.contact_floor = true
	_p.motor.sliding = false
	for i: int in 90:
		_p.global_position += Vector3(0.0, 0.0, 7.0 * DT)
		s.update(DT)
