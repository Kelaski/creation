class_name FlickerLight
extends Light3D
## A failing lamp (security light, dying tube): steady at its editor energy, then every
## calm_min..calm_max seconds a stutter of burst_min..burst_max seconds where the energy jumps
## between dim_floor and full every step_time. Purely visual: runs in _process, never in a tick,
## and each lamp's seed keeps its rhythm its own.

@export var calm_min: float = 1.5
@export var calm_max: float = 5.0
@export var burst_min: float = 0.2
@export var burst_max: float = 0.7
@export var step_time: float = 0.05
@export_range(0.0, 1.0) var dim_floor: float = 0.05
@export var flicker_seed: int = 1

var _full: float = 1.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _calm_left: float = 0.0
var _burst_left: float = 0.0
var _step_left: float = 0.0


func _ready() -> void:
	_full = light_energy
	_rng.seed = flicker_seed
	_calm_left = _rng.randf_range(calm_min, calm_max)


func _process(delta: float) -> void:
	if _burst_left > 0.0:
		_burst_left -= delta
		_step_left -= delta
		if _step_left <= 0.0:
			_step_left = step_time
			light_energy = _full * (1.0 if _rng.randf() < 0.45 else dim_floor)
		if _burst_left <= 0.0:
			light_energy = _full
			_calm_left = _rng.randf_range(calm_min, calm_max)
		return
	_calm_left -= delta
	if _calm_left <= 0.0:
		_burst_left = _rng.randf_range(burst_min, burst_max)
		_step_left = 0.0
