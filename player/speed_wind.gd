class_name SpeedWind
extends AudioStreamPlayer
## Wind in your own ears at high speed (docs/decisions/2026-12-14-fov-horizontal.md): silent up to
## `FROM` m/s, louder and a little higher the faster you go, scaled by the Camera motion setting.
## Sound only: it reads the displayed player every frame, outside netfox rollback. PlayerCamera adds
## it for your own player.

const FROM: float = 11.0  ## m/s: above a sprint, so it takes a slide, a boost or a fall
const FULL: float = 22.0  ## m/s: the speed cap (MoveTuning.speed_cap)
const EASE: float = 2.5  ## share of full volume per second
const PITCH: Vector2 = Vector2(0.85, 1.25)  ## at FROM and at FULL

var strength: float = 0.0  ## 0 silent .. 1 full
var _player: Player


func setup(player: Player) -> void:
	_player = player
	stream = Sfx.streams["wind"]
	bus = Sfx.bus_name()


func _process(delta: float) -> void:
	step(delta)


## How strong the wind is at `speed` m/s (falling counts), 0..1.
static func level(speed: float) -> float:
	return clampf((speed - FROM) / (FULL - FROM), 0.0, 1.0)


func step(delta: float) -> void:
	if _player == null:
		return
	var want: float = level(_player.velocity.length()) * GameSettings.camera_motion if _player.life.alive else 0.0
	strength = move_toward(strength, want, EASE * delta)
	if strength <= 0.0:
		if playing:
			stop()
		return
	volume_db = Sfx.gain_db("wind") + linear_to_db(strength)
	pitch_scale = lerpf(PITCH.x, PITCH.y, strength)
	if not playing:
		play()
