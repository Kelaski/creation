extends Node
## Procedurally generated placeholder sounds (no audio asset files). A port of TagRush's Sfx
## synth (scripts/autoload/sfx.gd), plus placeholders for every other sound the game makes
## (movement, abilities, the interface, the match). Music is left out. Streams are built once at startup
## into AudioStreamWAV buffers. Real sounds replace these later. Autoload name: Sfx.

const RATE: int = 22050
const GUN_DRIVE: float = 2.2

## The mix (docs/decisions/2026-12-04-audio-balance.md). Each sound is in a group; at startup it is
## leveled so its loudest 50 ms (LOUD_WINDOW) plays at its group's loudness, in dB below full
## scale, measured as the ear hears it (K-weighting, as loudness meters: highs count for more,
## rumble for less). So a sharp click and a long bell of the same group sound as loud as each other, and the
## groups set what stands out: guns and blasts, then hits and the match, abilities, gun handling,
## movement and quiet cues, the interface quietest.
const MIX: Dictionary = {
	"gun": -4.0, "hit": -9.0, "match": -11.0, "ability": -16.0, "handling": -17.0, "handling_soft": -22.0,
	"movement": -19.0, "step": -23.0, "cue": -25.0, "ui": -26.0, "ui_soft": -34.0, "heartbeat": -15.0,
}
## How far each group's sounds carry from another player: x = meters heard at full loudness
## (unit size), y = meters before silence. Others' steps die out well before their abilities,
## their abilities before their guns.
const REACH: Dictionary = {
	"gun": Vector2(8.0, 120.0), "hit": Vector2(6.0, 60.0), "match": Vector2(6.0, 80.0),
	"ability": Vector2(4.0, 70.0), "handling": Vector2(2.5, 35.0), "handling_soft": Vector2(2.0, 22.0), "movement": Vector2(2.5, 40.0),
	"cue": Vector2(3.0, 30.0), "step": Vector2(2.0, 28.0), "heartbeat": Vector2(4.0, 45.0), "ui": Vector2(3.0, 30.0), "ui_soft": Vector2(3.0, 30.0),
}
const GROUP_OF: Dictionary = {
	"ar": "gun", "gl": "gun", "shotgun": "gun", "sniper": "gun", "explosion": "gun", "rocket_jump": "gun",
	"bat": "handling", "bat_hit": "hit", "thrown": "handling", "reload": "handling", "spray": "handling",
	"bat_swing": "handling", "melee_swing": "handling", "bat_smack": "handling_soft", "bat_grip": "handling_soft", "bat_draw": "handling_soft", "bat_twirl": "handling_soft", "bat_saw": "handling_soft",
	"ar_rip": "handling", "ar_fling": "handling", "ar_seat": "handling", "ar_slap": "handling", "ar_rack": "handling", "ar_bolt": "handling",
	"ar_grab": "handling_soft", "ar_draw": "handling_soft",
	"sg_flip": "handling_soft", "sg_shell": "handling_soft", "sg_grab": "handling_soft", "sg_draw": "handling_soft",
	"sg_seat": "handling", "sg_pump_back": "handling", "sg_pump_home": "handling", "sg_rack": "handling",
	"sn_flip": "handling_soft", "sn_round": "handling_soft", "sn_grab": "handling_soft", "sn_draw": "handling_soft", "sn_slide": "handling_soft",
	"sn_lift": "handling", "sn_back": "handling", "sn_press": "handling", "sn_home": "handling", "sn_lock": "handling",
	"gl_open": "handling", "gl_dump": "handling", "gl_thump": "handling", "gl_shove": "handling", "gl_close": "handling",
	"gl_rattle": "handling_soft", "gl_click": "handling_soft", "gl_draw": "handling_soft", "gl_spin": "handling_soft",
	"hit": "hit", "head": "hit", "kill": "hit", "hurt": "hit", "gore": "hit",
	"warp": "ability", "grapple_throw": "ability", "grapple_hit": "ability", "grapple_release": "cue",
	"bubble_up": "ability", "bubble_hit": "ability", "bubble_down": "ability", "hider_on": "ability",
	"hider_off": "ability", "uav_launch": "ability", "uav_ping": "ability", "magnet": "ability",
	"phantom_on": "ability", "phantom_off": "ability", "interlink": "ability", "unlink": "ability",
	"blink": "ability", "phantom_stuck": "ability", "link_made": "ability",
	"rocket_arm": "cue", "ability_ready": "cue", "denied": "cue",
	"reloader": "cue", "cooldown_kill": "cue", "killstreak": "cue",
	"step": "step", "land": "movement", "jump": "movement", "wall_jump": "movement",
	"double_jump": "movement", "slide": "movement", "mantle": "movement", "bounce": "movement",
	"ui_click": "ui", "ui_hover": "ui_soft",
	"beep": "match", "go": "match", "match_end": "match", "tag_pickup": "match", "tag_drop": "match",
	"round_won": "match", "heartbeat": "heartbeat",
	"wave_start": "match", "wave_clear": "match", "robot_down": "hit", "robot_rev": "hit",
}
const LOUD_WINDOW: float = 0.05  ## s: the window a sound's loudness is measured over
const MAX_BOOST: float = 12.0  ## dB: the most a quiet synth is raised
const LIMIT_CEILING: float = -1.0  ## dB: the effects bus's limiter, for many sounds at once

var streams: Dictionary = {}
var _gain: Dictionary = {}  ## key -> dB that levels it to its group (MIX)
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
	streams["explosion"] = _boom(rng)
	streams["shotgun"] = _gunshot(rng, 0.34, 0.35, 90.0, 1.0, GUN_DRIVE)
	streams["sniper"] = _gunshot(rng, 1.1, 0.4, 62.0, 1.0, GUN_DRIVE)  # a sharp crack and a long tail
	streams["bat"] = _whoosh(rng, 0.18)
	streams["bat_hit"] = _thud(rng, 0.12, 180.0)
	streams["thrown"] = _whoosh(rng, 0.3)
	streams["reload"] = _clicks(rng)
	_launcher(rng)
	_shotgun(rng)
	var wood := RandomNumberGenerator.new()
	wood.seed = 73
	_bat(wood)
	var own := RandomNumberGenerator.new()  # its own dice, so no other sound changes
	own.seed = 47
	_rifle(own)
	var dice := RandomNumberGenerator.new()
	dice.seed = 61
	_sniper(dice)
	var fist := RandomNumberGenerator.new()
	fist.seed = 83
	streams["melee_swing"] = _layer(_whoosh(fist, 0.17), _thud(fist, 0.06, 240.0), 0.09)
	var wet := RandomNumberGenerator.new()  # its own dice, so no other sound changes
	wet.seed = 29
	streams["gore"] = _splatter(wet)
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
	# The effects pass (docs/decisions/2026-12-05-ability-effects.md).
	streams["blink"] = _layer(_whoosh(rng, 0.2), _chirp(2200.0, 300.0, 0.18, 0.4))  # Warp: a zap (respawning keeps "warp")
	streams["phantom_stuck"] = _buzz(70.0, 0.45, 0.5)  # stuck in a wall: a low warning buzz
	streams["link_made"] = _layer(_bell(660.0, 0.6, 0.35), _bell(990.0, 0.6, 0.25), 0.08)  # the host made the link
	# Passives that do something you can't otherwise tell (your own only).
	streams["reloader"] = _layer(_clicks(rng), _bell(1760.0, 0.3, 0.2), 0.05)  # a kill refilled the gun
	streams["cooldown_kill"] = _chirp(700.0, 1800.0, 0.18, 0.35)  # a kill cut your cooldown
	streams["killstreak"] = _bell(990.0, 0.3, 0.3)  # a stack (pitched up per stack)
	# Interface and match.
	streams["ui_click"] = _tap(rng, 1800.0, 0.03, 0.3)
	streams["ui_hover"] = _tap(rng, 2600.0, 0.02, 0.12)
	streams["beep"] = _bell(880.0, 0.25, 0.35)
	streams["go"] = _bell(1320.0, 0.6, 0.45)
	streams["match_end"] = _bell(523.0, 1.4, 0.5)
	streams["tag_pickup"] = _chirp(600.0, 1400.0, 0.25, 0.4)
	streams["tag_drop"] = _chirp(1400.0, 500.0, 0.3, 0.4)
	streams["round_won"] = _bell(660.0, 1.0, 0.45)
	streams["heartbeat"] = _heartbeat()  # the runner's (TagHeartbeat)
	streams["spray"] = _whoosh(rng, 0.35)
	# Scrapyard (ScrapyardFx, ScrapyardHud): a two-whoop siren as a wave comes, a rising pair of
	# bells when it's cleared, and a metal crash as a robot goes down.
	streams["wave_start"] = _layer(_chirp(320.0, 880.0, 0.45, 0.45), _chirp(320.0, 880.0, 0.45, 0.45), 0.5)
	streams["wave_clear"] = _layer(_bell(660.0, 0.7, 0.4), _bell(990.0, 0.9, 0.35), 0.14)
	streams["robot_down"] = _layer(_thud(rng, 0.2, 85.0), _clicks(rng), 0.03)
	streams["robot_rev"] = _layer(_chirp(70.0, 420.0, 0.8, 0.5), _chirp(105.0, 630.0, 0.7, 0.35), 0.1)  # a sneaking runner winds up
	for k: String in streams:
		_gain[k] = clampf(float(MIX.get(GROUP_OF.get(k, "ability"), -21.0)) - _raw_loudness(streams[k]), -60.0, MAX_BOOST)
	_add_limiter()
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


## How loud `sound` plays: its loudest LOUD_WINDOW, in dB below full scale, after its gain.
func loudness_db(sound: String) -> float:
	return _raw_loudness(streams[sound]) + float(_gain.get(sound, 0.0))


## `sound`'s group distances: x = unit size, y = max distance (REACH).
func reach(sound: String) -> Vector2:
	return REACH.get(GROUP_OF.get(sound, "ability"), Vector2(4.0, 70.0)) as Vector2


## The loudest LOUD_WINDOW of `w` as heard: K-weighted (a +4 dB shelf above 1.5 kHz and a cut
## below 38 Hz, ITU-R BS.1770's pre-filter), then the window's RMS, in dB.
func _raw_loudness(w: AudioStreamWAV) -> float:
	var data: PackedByteArray = w.data
	var n: int = data.size() / 2
	var x := PackedFloat32Array()
	x.resize(n)
	for i: int in n:
		x[i] = float(data.decode_s16(i * 2)) / 32767.0
	x = _biquad(x, _shelf(1500.0, 4.0))
	x = _biquad(x, _highpass(38.0))
	var win: int = maxi(1, int(LOUD_WINDOW * RATE))
	var best: float = 0.0
	var sum: float = 0.0
	for i: int in n:
		sum += x[i] * x[i]
		if i >= win:
			sum -= x[i - win] * x[i - win]
		best = maxf(best, sum / float(mini(i + 1, win)))
	return linear_to_db(sqrt(maxf(best, 1e-12)))


## RBJ cookbook high shelf (Q 0.707): [b0, b1, b2, a1, a2], normalized.
func _shelf(f0: float, gain_db: float) -> PackedFloat32Array:
	var a: float = pow(10.0, gain_db / 40.0)
	var w0: float = TAU * f0 / RATE
	var alpha: float = sin(w0) / 2.0 * sqrt(2.0)
	var c: float = cos(w0)
	var sa: float = 2.0 * sqrt(a) * alpha
	var a0: float = (a + 1.0) - (a - 1.0) * c + sa
	return PackedFloat32Array([
		a * ((a + 1.0) + (a - 1.0) * c + sa) / a0, -2.0 * a * ((a - 1.0) + (a + 1.0) * c) / a0,
		a * ((a + 1.0) + (a - 1.0) * c - sa) / a0, 2.0 * ((a - 1.0) - (a + 1.0) * c) / a0,
		((a + 1.0) - (a - 1.0) * c - sa) / a0])


## RBJ cookbook high-pass (Q 0.5).
func _highpass(f0: float) -> PackedFloat32Array:
	var w0: float = TAU * f0 / RATE
	var alpha: float = sin(w0) / (2.0 * 0.5)
	var c: float = cos(w0)
	var a0: float = 1.0 + alpha
	return PackedFloat32Array([(1.0 + c) / 2.0 / a0, -(1.0 + c) / a0, (1.0 + c) / 2.0 / a0, -2.0 * c / a0, (1.0 - alpha) / a0])


func _biquad(x: PackedFloat32Array, k: PackedFloat32Array) -> PackedFloat32Array:
	var y := PackedFloat32Array()
	y.resize(x.size())
	var x1: float = 0.0
	var x2: float = 0.0
	var y1: float = 0.0
	var y2: float = 0.0
	for i: int in x.size():
		var v: float = k[0] * x[i] + k[1] * x1 + k[2] * x2 - k[3] * y1 - k[4] * y2
		x2 = x1
		x1 = x[i]
		y2 = y1
		y1 = v
		y[i] = v
	return y


## A hard limiter on the effects bus, so a pile of sounds at once never clips.
func _add_limiter() -> void:
	var bus: int = AudioServer.get_bus_index(bus_name())
	for i: int in AudioServer.get_bus_effect_count(bus):
		if AudioServer.get_bus_effect(bus, i) is AudioEffectHardLimiter:
			return
	var lim := AudioEffectHardLimiter.new()
	lim.ceiling_db = LIMIT_CEILING
	AudioServer.add_bus_effect(bus, lim)


## A sound heard as if inside your head (your own gun, hit markers).
func play(sound: String, vol_db: float = 0.0, pitch: float = 1.0) -> void:
	if not streams.has(sound):
		return
	var p: AudioStreamPlayer = _players[_i2]
	_i2 = (_i2 + 1) % _players.size()
	p.stream = streams[sound]
	p.volume_db = vol_db + float(_gain.get(sound, 0.0))
	p.pitch_scale = pitch
	p.play()


## A sound from a place in the world (other players' guns, blasts), carrying its group's REACH
## (max_dist > 0 overrides how far).
func play_at(sound: String, pos: Vector3, vol_db: float = 0.0, max_dist: float = -1.0, pitch: float = 1.0) -> void:
	if not streams.has(sound):
		return
	var p: AudioStreamPlayer3D = _players3d[_i3]
	_i3 = (_i3 + 1) % _players3d.size()
	p.stream = streams[sound]
	p.volume_db = vol_db + float(_gain.get(sound, 0.0))
	var r: Vector2 = reach(sound)
	p.unit_size = r.x
	p.max_distance = max_dist if max_dist > 0.0 else r.y
	p.pitch_scale = pitch
	p.global_position = pos
	p.play()


## Every button anywhere clicks when pressed and ticks softly under the mouse.
func _on_node_added(n: Node) -> void:
	var b := n as BaseButton
	if b == null:
		return
	b.pressed.connect(play.bind("ui_click", 0.0, 1.0))
	b.mouse_entered.connect(func() -> void:
		if not b.disabled:
			play("ui_hover"))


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


## A grenade's blast: a sharp crack, a deep punch falling in pitch, then a rumble with tin raining down.
func _boom(rng: RandomNumberGenerator) -> AudioStreamWAV:
	var n: int = int(1.5 * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var low: float = 0.0
	var mid: float = 0.0
	var turn: float = 0.0
	for i: int in n:
		var t: float = float(i) / RATE
		var noise: float = rng.randf_range(-1.0, 1.0)
		low = lerpf(low, noise, 0.05)
		mid = lerpf(mid, noise, 0.35)
		turn += TAU * (38.0 + 95.0 * exp(-t * 16.0)) / RATE
		var crack: float = mid * exp(-t * 32.0) * 1.1
		var punch: float = sin(turn) * exp(-t * 7.0) * 1.1
		var rumble: float = low * (1.0 - exp(-t * 60.0)) * exp(-t * 3.6) * 2.2
		s[i] = tanh((crack + punch + rumble) * GUN_DRIVE) * (1.0 - smoothstep(1.2, 1.5, t))
	var out: AudioStreamWAV = _wav(s)
	for at: float in [0.34, 0.47, 0.55, 0.71]:
		out = _layer(out, _clank(rng, rng.randf_range(1500.0, 3200.0), 0.12, 0.05, 0.4), at)
	return out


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


## The bat handled (WeaponModel.BEATS): air, a wooden handle in a leather palm, the saw blade.
func _bat(rng: RandomNumberGenerator) -> void:
	streams["bat_swing"] = _layer(_whoosh(rng, 0.3), _clank(rng, 1900.0, 0.3, 0.25, 0.5), 0.04)
	streams["bat_smack"] = _layer(_thud(rng, 0.09, 160.0), _thud(rng, 0.05, 420.0), 0.0)
	streams["bat_grip"] = _thud(rng, 0.08, 210.0)
	streams["bat_draw"] = _whoosh(rng, 0.28)
	streams["bat_twirl"] = _layer(_whoosh(rng, 0.2), _whoosh(rng, 0.24), 0.16)
	streams["bat_saw"] = _layer(_layer(_thud(rng, 0.06, 260.0), _clank(rng, 2300.0, 0.5, 0.5, 0.8), 0.0), _clank(rng, 3100.0, 0.7, 0.3, 0.6), 0.03)


## The rifle being worked (WeaponModel.BEATS): stamped tin and a spring, lighter than the launcher.
func _rifle(rng: RandomNumberGenerator) -> void:
	streams["ar_grab"] = _layer(_thud(rng, 0.07, 150.0), _clank(rng, 1400.0, 0.05, 0.3, 0.3))
	# The catch, then the magazine scraping out of its well.
	streams["ar_rip"] = _layer(_clank(rng, 2300.0, 0.05, 0.55, 0.6), _layer(_clank(rng, 820.0, 0.13, 0.6, 0.8), _whoosh(rng, 0.16)), 0.03)
	streams["ar_fling"] = _layer(_clank(rng, 2000.0, 0.05, 0.5, 0.6), _layer(_whoosh(rng, 0.26), _clank(rng, 1050.0, 0.16, 0.35, 0.2), 0.04), 0.02)
	streams["ar_seat"] = _layer(_clank(rng, 980.0, 0.09, 0.6, 0.8), _layer(_thud(rng, 0.1, 120.0), _clank(rng, 2200.0, 0.05, 0.5, 0.6)), 0.04)
	streams["ar_slap"] = _layer(_layer(_thud(rng, 0.15, 90.0), _clank(rng, 640.0, 0.12, 0.6, 0.7)), _clank(rng, 2500.0, 0.05, 0.45, 0.6), 0.025)
	streams["ar_rack"] = _layer(_clank(rng, 1300.0, 0.08, 0.45, 0.9), _clank(rng, 1750.0, 0.07, 0.6, 0.6), 0.05)
	streams["ar_bolt"] = _layer(_layer(_clank(rng, 760.0, 0.16, 0.8, 0.7), _thud(rng, 0.09, 105.0)), _clank(rng, 2700.0, 0.05, 0.4, 0.5), 0.03)
	streams["ar_draw"] = _layer(_whoosh(rng, 0.18), _clank(rng, 1200.0, 0.07, 0.3, 0.3), 0.1)


## The shotgun being worked (WeaponModel.BEATS): a heavy steel slide on two bars, plastic shells with brass ends.
func _shotgun(rng: RandomNumberGenerator) -> void:
	streams["sg_flip"] = _layer(_whoosh(rng, 0.2), _layer(_thud(rng, 0.08, 130.0), _clank(rng, 900.0, 0.07, 0.3, 0.3)), 0.12)
	streams["sg_grab"] = _layer(_thud(rng, 0.09, 140.0), _clank(rng, 760.0, 0.06, 0.35, 0.4))
	# Brass ticking on the port's rim.
	streams["sg_shell"] = _layer(_clank(rng, 2900.0, 0.04, 0.4, 0.4), _thud(rng, 0.05, 260.0), 0.015)
	# The shell shoved up the tube, then caught: a dull knock and a sharp click.
	streams["sg_seat"] = _layer(_layer(_thud(rng, 0.12, 105.0), _clank(rng, 560.0, 0.08, 0.45, 0.7)), _clank(rng, 2300.0, 0.05, 0.6, 0.7), 0.035)
	# "Shuck": the slide scraping back into its stop.
	var back: AudioStreamWAV = _layer(_whoosh(rng, 0.09), _clank(rng, 820.0, 0.09, 0.6, 1.0), 0.03)
	streams["sg_pump_back"] = _layer(back, _layer(_clank(rng, 470.0, 0.13, 0.7, 0.8), _thud(rng, 0.09, 115.0)), 0.055)
	streams["sg_rack"] = _layer(_whoosh(rng, 0.1), _layer(_clank(rng, 760.0, 0.1, 0.6, 0.9), _clank(rng, 520.0, 0.1, 0.5, 0.6), 0.035), 0.03)
	# "Shick": home, and the bolt locking.
	streams["sg_pump_home"] = _layer(_layer(_clank(rng, 620.0, 0.15, 0.8, 0.9), _thud(rng, 0.13, 92.0)), _clank(rng, 2100.0, 0.05, 0.5, 0.7), 0.025)
	streams["sg_draw"] = _layer(_whoosh(rng, 0.2), _clank(rng, 950.0, 0.08, 0.3, 0.3), 0.11)


## The sniper being worked (WeaponModel.BEATS): one long, heavy steel bolt in a machined tube, and big brass rounds.
func _sniper(rng: RandomNumberGenerator) -> void:
	streams["sn_flip"] = _layer(_whoosh(rng, 0.24), _layer(_thud(rng, 0.09, 115.0), _clank(rng, 780.0, 0.07, 0.3, 0.3)), 0.14)
	# The handle snapping up out of its notch.
	streams["sn_lift"] = _layer(_clank(rng, 1750.0, 0.06, 0.6, 0.7), _thud(rng, 0.06, 180.0), 0.012)
	# The bolt ripped back into its stop, then the case ringing as it leaves.
	var back: AudioStreamWAV = _layer(_whoosh(rng, 0.1), _clank(rng, 980.0, 0.08, 0.5, 0.9), 0.02)
	back = _layer(back, _layer(_clank(rng, 430.0, 0.15, 0.8, 0.9), _thud(rng, 0.11, 100.0)), 0.05)
	streams["sn_back"] = _layer(back, _clank(rng, 3300.0, 0.12, 0.3, 0.2), 0.09)
	streams["sn_slide"] = _layer(_whoosh(rng, 0.2), _clank(rng, 900.0, 0.08, 0.35, 0.8), 0.1)
	# Brass touching the port's lip, then snapped down onto steel.
	streams["sn_round"] = _clank(rng, 2700.0, 0.06, 0.4, 0.3)
	streams["sn_press"] = _layer(_layer(_thud(rng, 0.1, 125.0), _clank(rng, 1500.0, 0.08, 0.55, 0.6)), _clank(rng, 2600.0, 0.05, 0.4, 0.4), 0.02)
	# Home: the heaviest hit of them all, then the handle slapped down.
	streams["sn_home"] = _layer(_layer(_whoosh(rng, 0.06), _clank(rng, 840.0, 0.07, 0.5, 0.9)), _layer(_clank(rng, 380.0, 0.18, 0.9, 0.9), _thud(rng, 0.16, 78.0)), 0.035)
	streams["sn_lock"] = _layer(_layer(_clank(rng, 620.0, 0.12, 0.8, 0.8), _thud(rng, 0.11, 95.0)), _clank(rng, 2000.0, 0.05, 0.5, 0.6), 0.015)
	streams["sn_grab"] = _layer(_thud(rng, 0.1, 125.0), _clank(rng, 680.0, 0.07, 0.35, 0.4))
	streams["sn_draw"] = _layer(_whoosh(rng, 0.26), _clank(rng, 760.0, 0.08, 0.3, 0.3), 0.14)


## The launcher being worked (WeaponModel.BEATS): scrap iron, tin cans and a heavy drum.
func _launcher(rng: RandomNumberGenerator) -> void:
	# The latch, then the drum thrown out against its stop.
	streams["gl_open"] = _layer(_clank(rng, 2100.0, 0.07, 0.5, 0.5), _layer(_clank(rng, 430.0, 0.3, 0.75, 0.5), _thud(rng, 0.14, 95.0)), 0.05)
	var cans: AudioStreamWAV = _clank(rng, 1250.0, 0.16, 0.5, 0.2)
	for i: int in 7:  # empties knocking together as they pour out
		cans = _layer(cans, _clank(rng, rng.randf_range(1050.0, 1900.0), rng.randf_range(0.1, 0.2), rng.randf_range(0.25, 0.5), 0.15), 0.05 + 0.055 * i + rng.randf_range(0.0, 0.03))
	streams["gl_dump"] = cans
	streams["gl_thump"] = _layer(_thud(rng, 0.16, 80.0), _clank(rng, 620.0, 0.09, 0.25, 0.3))
	streams["gl_rattle"] = _layer(_clank(rng, 900.0, 0.08, 0.5, 0.5), _clank(rng, 1200.0, 0.07, 0.4, 0.4), 0.045)
	streams["gl_shove"] = _layer(_layer(_thud(rng, 0.2, 72.0), _clank(rng, 520.0, 0.16, 0.6, 0.6)), _clank(rng, 1500.0, 0.05, 0.3, 0.6), 0.03)
	streams["gl_click"] = _layer(_clank(rng, 2400.0, 0.04, 0.5, 0.6), _clank(rng, 1700.0, 0.05, 0.5, 0.5), 0.035)
	streams["gl_close"] = _layer(_layer(_clank(rng, 340.0, 0.34, 0.8, 0.8), _thud(rng, 0.2, 62.0)), _clank(rng, 2000.0, 0.06, 0.45, 0.6), 0.055)
	streams["gl_draw"] = _layer(_whoosh(rng, 0.2), _clank(rng, 700.0, 0.1, 0.3, 0.3), 0.1)
	var spin: AudioStreamWAV = _clank(rng, 2300.0, 0.03, 0.5, 0.5)
	var at: float = 0.0
	for i: int in 12:  # the ratchet, slowing down
		at += 0.028 + 0.0045 * i
		spin = _layer(spin, _clank(rng, 2300.0 - 30.0 * i, 0.03, 0.5 - 0.02 * i, 0.5), at)
	streams["gl_spin"] = spin


## Metal struck: a few partials that don't line up (a plate's, not a bell's), the high ones dying
## first, under a burst of `hit` noise.
func _clank(rng: RandomNumberGenerator, hz: float, length: float, vol: float, hit: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	var partials: PackedFloat32Array = [1.0, 1.58, 2.24, 2.92, 4.17]
	var lp: float = 0.0
	for i: int in n:
		var t: float = float(i) / RATE
		var v: float = 0.0
		for k: int in partials.size():
			var f: float = hz * partials[k]
			if f < RATE * 0.45:
				v += sin(TAU * f * t + float(k)) * exp(-t * (4.5 + 2.2 * k) / length) / (1.0 + 0.6 * k)
		lp = lerpf(lp, rng.randf_range(-1.0, 1.0), 0.6)
		s[i] = (v * 0.4 + lp * hit * exp(-t * 160.0)) * vol * minf(1.0, t * 1500.0) * minf(1.0, (length - t) * 200.0)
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


## A body blowing up: a low burst, then wet slaps of it landing.
func _splatter(rng: RandomNumberGenerator) -> AudioStreamWAV:
	var n: int = int(RATE * 1.1)
	var out := PackedFloat32Array()
	out.resize(n)
	var slaps: Array[Vector3] = [Vector3(0.0, 1.0, 0.10)]  # when (s), how loud, how long
	for i: int in 9:
		slaps.append(Vector3(rng.randf_range(0.10, 0.95), rng.randf_range(0.18, 0.5), rng.randf_range(0.02, 0.05)))
	for s: Vector3 in slaps:
		var low: float = 0.0
		var from: int = int(s.x * RATE)
		for i: int in range(from, mini(from + int(s.z * 6.0 * RATE), n)):
			var t: float = float(i - from) / RATE
			var open: float = lerpf(0.05, 0.4, exp(-t / (s.z * 0.5)))  # the hiss closes: wet, not dry
			low += (rng.randf_range(-1.0, 1.0) - low) * open
			out[i] += low * exp(-t / s.z) * s.y * 1.4
			if s.x == 0.0:
				out[i] += sin(TAU * (48.0 * t + 1.6 * (1.0 - exp(-t * 22.0)))) * exp(-t / 0.11) * 0.7
	for i: int in n:
		out[i] = clampf(out[i], -1.0, 1.0)
	return _wav(out)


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
## A heartbeat's "lub-dub": two low, soft thumps, the second a little higher and quieter. A
## second harmonic keeps it audible on small speakers.
func _heartbeat() -> AudioStreamWAV:
	var beats: Array[Vector3] = [Vector3(0.0, 58.0, 1.0), Vector3(0.16, 66.0, 0.7)]  # start s, hz, volume
	var length: float = 0.42
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	for i: int in n:
		var t: float = float(i) / RATE
		var v: float = 0.0
		for b: Vector3 in beats:
			var bt: float = t - b.x
			if bt < 0.0:
				continue
			var env: float = minf(1.0, bt * 250.0) * exp(-bt * 28.0)
			v += (sin(TAU * b.y * bt) + 0.35 * sin(TAU * b.y * 2.0 * bt)) * b.z * env
		s[i] = v * 0.6
	return _wav(s)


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


## Two sounds at once, `b` starting `delay` s after `a`.
func _layer(a: AudioStreamWAV, b: AudioStreamWAV, delay: float = 0.0) -> AudioStreamWAV:
	var off: int = int(delay * RATE)
	var na: int = a.data.size() / 2
	var nb: int = b.data.size() / 2
	var s := PackedFloat32Array()
	s.resize(maxi(na, nb + off))
	for i: int in na:
		s[i] += a.data.decode_s16(i * 2) / 32767.0
	for i: int in nb:
		s[i + off] += b.data.decode_s16(i * 2) / 32767.0
	return _wav(s)


## A low, rough buzz throbbing a few times: a warning.
func _buzz(hz: float, length: float, vol: float) -> AudioStreamWAV:
	var n: int = int(length * RATE)
	var s := PackedFloat32Array()
	s.resize(n)
	for i: int in n:
		var t: float = float(i) / RATE
		var saw: float = fmod(hz * t, 1.0) * 2.0 - 1.0
		var throb: float = 0.6 + 0.4 * sin(TAU * 9.0 * t)
		var env: float = minf(1.0, t * 80.0) * minf(1.0, (length - t) * 20.0)
		s[i] = saw * throb * env * vol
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
