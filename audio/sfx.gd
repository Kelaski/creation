extends Node
## Procedurally generated placeholder sounds (no audio asset files). A port of TagRush's Sfx
## synth (scripts/autoload/sfx.gd), plus placeholders for every other sound the game makes
## (movement, abilities, the interface, the match). Music is left out. Streams are built once at startup
## into AudioStreamWAV buffers. Real sounds replace these later. Autoload name: Sfx.

const RATE: int = 22050
## Per-sound volume boosts. The guns get their loudness from GUN_DRIVE in the synthesis.
const GAIN_DB: Dictionary = {}
const GUN_DRIVE: float = 2.2

var streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _players3d: Array[AudioStreamPlayer3D] = []
var _i2: int = 0
var _i3: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var rng := RandomNumberGenerator.new()
	rng.seed = 99
	# Drive 2.2: about +4.3 dB of loudness (35% louder to the ear) with no clipping.
	streams["ar"] = _gunshot(rng, 0.16, 0.55, 140.0, 1.0, GUN_DRIVE)
	streams["gl"] = _gunshot(rng, 0.22, 0.22, 120.0, 0.9)
	streams["explosion"] = _gunshot(rng, 0.9, 0.2, 55.0, 1.0, GUN_DRIVE)
	streams["shotgun"] = _gunshot(rng, 0.34, 0.35, 90.0, 1.0, GUN_DRIVE)
	streams["sniper"] = _gunshot(rng, 1.1, 0.4, 62.0, 1.0, GUN_DRIVE)  # a sharp crack and a long tail
	streams["bat"] = _whoosh(rng, 0.18)
	streams["bat_hit"] = _thud(rng, 0.12, 180.0)
	streams["thrown"] = _whoosh(rng, 0.3)
	streams["reload"] = _clicks(rng)
	streams["hit"] = _tap(rng, 1100.0, 0.05, 0.45)
	streams["head"] = _tap(rng, 1700.0, 0.06, 0.5)
	streams["kill"] = _bell(1250.0, 1.1, 0.5)
	streams["hurt"] = _thud(rng, 0.15, 60.0)
	streams["warp"] = _chirp(1600.0, 260.0, 0.22, 0.45)  # TagRush's Warp sound: used for respawning
	# Movement (others only: you never hear your own steps, slides or jumps; PlayerSounds).
	streams["step"] = _thud(rng, 0.07, 110.0)
	streams["land"] = _thud(rng, 0.14, 70.0)
	streams["jump"] = _whoosh(rng, 0.14)
	streams["wall_jump"] = _thud(rng, 0.09, 150.0)
	streams["double_jump"] = _chirp(400.0, 900.0, 0.14, 0.35)
	streams["slide"] = _whoosh(rng, 0.45)
	streams["mantle"] = _whoosh(rng, 0.2)
	streams["bounce"] = _chirp(200.0, 700.0, 0.25, 0.5)
	# Abilities.
	streams["grapple_throw"] = _whoosh(rng, 0.2)
	streams["grapple_hit"] = _tap(rng, 2200.0, 0.08, 0.5)
	streams["grapple_release"] = _tap(rng, 900.0, 0.06, 0.4)
	streams["bubble_up"] = _chirp(300.0, 1200.0, 0.3, 0.4)
	streams["bubble_hit"] = _tap(rng, 1500.0, 0.06, 0.4)
	streams["bubble_down"] = _chirp(1200.0, 300.0, 0.25, 0.4)
	streams["hider_on"] = _chirp(900.0, 200.0, 0.35, 0.3)
	streams["hider_off"] = _chirp(200.0, 900.0, 0.25, 0.3)
	streams["uav_launch"] = _chirp(500.0, 1500.0, 0.3, 0.3)
	streams["uav_ping"] = _bell(880.0, 0.6, 0.35)
	streams["magnet"] = _chirp(150.0, 450.0, 0.4, 0.45)
	streams["phantom_on"] = _chirp(600.0, 150.0, 0.4, 0.35)
	streams["phantom_off"] = _chirp(150.0, 600.0, 0.3, 0.3)
	streams["interlink"] = _bell(660.0, 0.5, 0.35)
	streams["unlink"] = _chirp(660.0, 330.0, 0.2, 0.3)
	streams["rocket_arm"] = _tap(rng, 700.0, 0.06, 0.5)
	streams["rocket_jump"] = _gunshot(rng, 0.5, 0.25, 70.0, 0.9, GUN_DRIVE)
	streams["ability_ready"] = _bell(1500.0, 0.35, 0.25)
	streams["denied"] = _tap(rng, 250.0, 0.08, 0.4)
	# Interface and match.
	streams["ui_click"] = _tap(rng, 1800.0, 0.03, 0.3)
	streams["ui_hover"] = _tap(rng, 2600.0, 0.02, 0.12)
	streams["beep"] = _bell(880.0, 0.25, 0.35)
	streams["go"] = _bell(1320.0, 0.6, 0.45)
	streams["match_end"] = _bell(523.0, 1.4, 0.5)
	streams["tag_pickup"] = _chirp(600.0, 1400.0, 0.25, 0.4)
	streams["tag_drop"] = _chirp(1400.0, 500.0, 0.3, 0.4)
	streams["round_won"] = _bell(660.0, 1.0, 0.45)
	streams["spray"] = _whoosh(rng, 0.35)
	get_tree().node_added.connect(_on_node_added)
	for i: int in 8:
		var p := AudioStreamPlayer.new()
		p.bus = bus_name()
		add_child(p)
		_players.append(p)
	for i: int in 24:
		var p3 := AudioStreamPlayer3D.new()
		p3.bus = bus_name()
		p3.unit_size = 8.0
		p3.max_distance = 120.0
		p3.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		add_child(p3)
		_players3d.append(p3)


## The bus every sound plays on (made here if the settings have not made it yet): the effects
## volume slider.
func bus_name() -> StringName:
	GameSettings.ensure_buses()
	return &"SFX"


## A sound heard as if inside your head (your own gun, hit markers).
func play(sound: String, vol_db: float = 0.0, pitch: float = 1.0) -> void:
	if not streams.has(sound):
		return
	var p: AudioStreamPlayer = _players[_i2]
	_i2 = (_i2 + 1) % _players.size()
	p.stream = streams[sound]
	p.volume_db = vol_db + float(GAIN_DB.get(sound, 0.0))
	p.pitch_scale = pitch
	p.play()


## A sound from a place in the world (other players' guns, blasts).
func play_at(sound: String, pos: Vector3, vol_db: float = 0.0, max_dist: float = 120.0, pitch: float = 1.0) -> void:
	if not streams.has(sound):
		return
	var p: AudioStreamPlayer3D = _players3d[_i3]
	_i3 = (_i3 + 1) % _players3d.size()
	p.stream = streams[sound]
	p.volume_db = vol_db + float(GAIN_DB.get(sound, 0.0))
	p.max_distance = max_dist
	p.pitch_scale = pitch
	p.global_position = pos
	p.play()


## Every button anywhere clicks when pressed and ticks softly under the mouse.
func _on_node_added(n: Node) -> void:
	var b := n as BaseButton
	if b == null:
		return
	b.pressed.connect(play.bind("ui_click", -4.0, 1.0))
	b.mouse_entered.connect(func() -> void:
		if not b.disabled:
			play("ui_hover", -10.0))


# --------------------------------------------------------------- synthesis

func _wav(samples: PackedFloat32Array) -> AudioStreamWAV:
	var data := PackedByteArray()
	data.resize(samples.size() * 2)
	for i: int in samples.size():
		data.encode_s16(i * 2, int(clampf(samples[i], -1.0, 1.0) * 32767.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.stereo = false
	w.data = data
	return w


## drive > 0 soft-clips the shot (tanh): the quieter body of the bang comes up while
## the peak stays under full scale, so it sounds louder without clipping.
## drive 0 keeps the plain hard clip (the sniper's original sound).
func _gunshot(rng: RandomNumberGenerator, length: float, brightness: float, thump_hz: float, vol: float, drive: float = 0.0) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var lp: float = 0.0
	for i: int in n:
		var t: float = float(i) / RATE
		var env: float = exp(-t * (9.0 / length))
		var noise: float = rng.randf_range(-1.0, 1.0)
		lp = lerpf(lp, noise, brightness)
		var thump: float = sin(TAU * thump_hz * t * (1.0 - t)) * exp(-t * 30.0)
		var raw: float = (lp * 0.8 + thump * 0.7) * env * vol
		s[i] = tanh(raw * drive) if drive > 0.0 else raw
	return _wav(s)


func _whoosh(rng: RandomNumberGenerator, length: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var lp: float = 0.0
	for i: int in n:
		var t: float = float(i) / n
		var env: float = sin(PI * t)
		lp = lerpf(lp, rng.randf_range(-1.0, 1.0), 0.08 + 0.2 * t)
		s[i] = lp * env * 1.6
	return _wav(s)


func _thud(rng: RandomNumberGenerator, length: float, hz: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	for i: int in n:
		var t: float = float(i) / RATE
		var env: float = exp(-t * (7.0 / length))
		s[i] = (sin(TAU * hz * t) * 0.8 + rng.randf_range(-0.3, 0.3)) * env
	return _wav(s)


func _chirp(f0: float, f1: float, length: float, vol: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var phase: float = 0.0
	for i: int in n:
		var t: float = float(i) / n
		phase += TAU * lerpf(f0, f1, t) / RATE
		s[i] = sin(phase) * vol * sin(PI * t)
	return _wav(s)


## Soft "tap": a very short, damped knock with a little noise.
func _tap(rng: RandomNumberGenerator, hz: float, length: float, vol: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var lp: float = 0.0
	for i: int in n:
		var t: float = float(i) / RATE
		var env: float = exp(-t * 90.0)
		lp = lerpf(lp, rng.randf_range(-1.0, 1.0), 0.25)
		s[i] = (sin(TAU * hz * t) * 0.7 + lp * 0.5) * env * vol
	return _wav(s)


## Bell ping: inharmonic partials with a long ring-out.
func _bell(hz: float, length: float, vol: float) -> AudioStreamWAV:
	var partials: Array = [[1.0, 1.0, 3.0], [2.0, 0.6, 4.0], [2.76, 0.45, 5.0], [5.4, 0.25, 8.0], [8.93, 0.12, 11.0]]
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	for i: int in n:
		var t: float = float(i) / RATE
		var v: float = 0.0
		for p: Array in partials:
			v += sin(TAU * hz * float(p[0]) * t) * float(p[1]) * exp(-t * float(p[2]))
		var attack: float = minf(1.0, t * 400.0)
		s[i] = v * vol * 0.45 * attack
	return _wav(s)


func _clicks(rng: RandomNumberGenerator) -> AudioStreamWAV:
	var n: int = int(0.35 * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	for i: int in n:
		var t: float = float(i) / RATE
		var c1: float = exp(-maxf(t - 0.0, 0.0) * 120.0) if t >= 0.0 else 0.0
		var c2: float = exp(-maxf(t - 0.22, 0.0) * 120.0) if t >= 0.22 else 0.0
		s[i] = rng.randf_range(-1.0, 1.0) * (c1 + c2) * 0.6
	return _wav(s)
