class_name TrafficSignal
extends Node3D
## Cosmetic traffic light: a local Timer steps green -> amber -> red on three emissive lamp meshes
## (LampGreen / LampAmber / LampRed). No collision logic and no RPC; every peer runs its own copy.

enum Phase { GREEN, AMBER, RED }

## Seconds for one full green -> amber -> red loop.
@export var cycle_s: float = 6.0
## Seconds into the loop this signal starts at, so neighbouring signals can be out of step.
@export var phase_offset: float = 0.0

## Share of the loop each phase lasts (green, amber, red); sums to 1.
const SHARES: Array[float] = [0.5, 0.15, 0.35]
const LAMP_NAMES: Array[String] = ["LampGreen", "LampAmber", "LampRed"]
const LAMP_COLORS: Array[Color] = [Color(0.2, 0.9, 0.3), Color(1.0, 0.75, 0.1), Color(0.95, 0.15, 0.1)]
const ON_ENERGY: float = 3.0

var _phase: int = Phase.GREEN
var _timer: Timer
var _lamps: Array[MeshInstance3D] = []
var _mats: Array[StandardMaterial3D] = []


func _ready() -> void:
	for i: int in LAMP_NAMES.size():
		var mi: MeshInstance3D = find_child(LAMP_NAMES[i], true, false) as MeshInstance3D
		_lamps.append(mi)
		var mat: StandardMaterial3D = StandardMaterial3D.new()
		mat.albedo_color = LAMP_COLORS[i].darkened(0.6)
		mat.emission = LAMP_COLORS[i]
		if mi != null:
			mi.material_override = mat
		_mats.append(mat)
	_timer = Timer.new()
	_timer.one_shot = true
	add_child(_timer)
	_timer.timeout.connect(_on_timer_timeout)
	var t: float = fposmod(phase_offset, cycle_s)
	var left: float = 0.0
	_phase = Phase.GREEN
	for i: int in SHARES.size():
		var span: float = SHARES[i] * cycle_s
		if t < span:
			_phase = i
			left = span - t
			break
		t -= span
	_apply()
	_timer.start(maxf(left, 0.01))


func current_phase() -> int:
	return _phase


func _on_timer_timeout() -> void:
	_phase = (_phase + 1) % SHARES.size()
	_apply()
	_timer.start(maxf(SHARES[_phase] * cycle_s, 0.01))


func _apply() -> void:
	for i: int in _mats.size():
		var on: bool = i == _phase
		_mats[i].emission_enabled = on
		_mats[i].emission_energy_multiplier = ON_ENERGY if on else 0.0
