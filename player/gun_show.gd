class_name GunShow
extends RefCounted
## A gun's show move: the draw when you spawn and the inspect (WeaponModel.SHOWS, docs/decisions/
## 2026-12-15-animation-redo.md). ViewModel and WorldModel each run one, so others see yours. Only
## drawn: it never holds up a shot, and firing, aiming or reloading ends it.

const DRAW: StringName = &"draw"
const INSPECT: StringName = &"inspect"
const TWIRL: StringName = &"twirl"  ## the bat, on Reload
const OPEN: StringName = &"open"
const CLOSE: StringName = &"close"
const OFF_RATE: float = 14.0  ## per second: a cancelled move eases out this fast

var _kind: StringName = &""
var _t: float = 0.0  ## 0..1 through it
var _time: float = 1.0  ## s it lasts
var _w: float = 0.0  ## 1 while it plays, falling to 0 once cancelled
var _off: bool = false


## Starts `kind` for gun `id`, if that gun has one.
func play(kind: StringName, id: String) -> void:
	var tracks: Dictionary = (WeaponModel.SHOWS[kind] as Dictionary).get(id, {}) as Dictionary
	stop(true)
	if tracks.is_empty():
		return
	_kind = kind
	_t = 0.0
	_time = tracks["time"]
	_w = 1.0
	_off = false


## Ends it: eased out, or `now`, before the next thing drawn.
func stop(now: bool = false) -> void:
	_off = true
	if now:
		_kind = &""
		_w = 0.0


func active() -> bool:
	return _kind != &""


func step(delta: float) -> void:
	if _kind == &"":
		return
	_t += delta / _time
	if _off:
		_w -= OFF_RATE * delta
	if _t >= 1.0 or _w <= 0.0:
		stop(true)


## The move playing now (&"" none), and how far through it is.
func kind() -> StringName:
	return _kind if not _off else &""


func progress() -> float:
	return _t


## Adds this move to the state WeaponModel.pose takes.
func add_to(s: Dictionary, key: String = "show") -> Dictionary:
	if _kind != &"":
		s[key] = _kind
		s[key + "_t"] = _t
		s[key + "_w"] = smoothstep(0.0, 1.0, _w)
	return s
