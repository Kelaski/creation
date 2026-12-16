class_name GunAct
extends RefCounted
## What a gun's reload does beyond the round being loaded: throwing it open as a round-by-round reload
## starts, flinging it shut as that ends (WeaponModel.SHOWS "open" / "close"), and the beats (BEATS:
## a sound and a bump of the view) of every reload and show move. ViewModel and WorldModel each run one
## beside their GunShow, so both play the same. Only drawn: it reads the weapon and never holds it up.

signal beat(sound: String, bump: Vector2)

var spent: int = 0  ## fired cans still in the launcher's drum
var empty: bool = false  ## the magazine reload began on an empty gun
var first: bool = false  ## the reload is in its first round, which opens the gun
var junk: Vector2i = pick(0)  ## the finds in the launcher's two spare chambers (WeaponModel.JUNK)
var next_junk: Vector2i = junk  ## and the two a whole new drum is bringing

var _cycling: bool = false  ## the last shot still has its action to work: a reload does it instead
var _fall: float = -1.0  ## s since the empties began to fall (-1: not yet)
var _move: GunShow = GunShow.new()
var _id: String = ""
var _was: Dictionary[StringName, float] = {}  ## beat list -> the progress last seen


func reset(id: String) -> void:
	_id = id
	spent = 0
	junk = next_junk
	_cycling = false
	cut()


## A reload broken off by a shot: the gun is up at once.
func cut() -> void:
	first = false
	_move.stop(true)
	_was.clear()
	_fall = -1.0


## A shot: whatever the reload was doing is over, at once.
func shot() -> void:
	if _fall >= 0.0:
		spent = 0  # they had fallen out already
	cut()
	_cycling = true
	spent = mini(spent + 1, WeaponModel.CANS)


## A reload began; `roll` (PlayerWeapon.reload_roll) decides what a whole new drum brings.
func started(full: bool, dry: bool, roll: int = 0) -> void:
	empty = dry
	if full:
		next_junk = pick(roll)
	_was.clear()
	_fall = -1.0
	first = not full
	if not full:
		_move.play(GunShow.OPEN, _id)


## Another round began loading.
func next_round() -> void:
	first = false
	_was.erase(&"round")


func ended(full: bool) -> void:
	first = false
	_was.clear()
	spent = 0
	junk = next_junk
	_fall = -1.0
	if full:
		_move.stop(true)
	else:
		_move.play(GunShow.CLOSE, _id)


## Whether the reload keeps the gun in its held tilt (WeaponModel.HOLD): not when the tracks of a
## whole reload open and shut it themselves.
func holds(full: bool) -> bool:
	var whole: Dictionary = WeaponModel.FULL.get(_id, {}) as Dictionary
	return not (full and (whole.has("swing") or whole.has("hold")))


## The round's progress as its tracks take it (the first one starts late).
func round_progress(frac: float) -> float:
	return WeaponModel.first_round(_id, frac) if first else frac


## One frame on: `reload` the progress its tracks are at (-1 none), `full` the whole magazine at once,
## `show` the gun's other move, `cycle` the time since the last shot over the time between shots.
func step(delta: float, reload: float, full: bool, show: GunShow, cycle: float = INF) -> void:
	_move.step(delta)
	_land((&"empty" if empty else &"tac") if WeaponModel.RELOAD.has(_id) else (&"full" if full else &"round"), reload)
	if reload >= 0.0:
		_cycling = false  # here, not in started(): a shot may be announced after its reload began
	if _cycling and cycle < 1.5:
		_land(&"cycle", cycle)
	_land(_move.kind(), _move.progress())
	_land(show.kind(), show.progress())
	var open: Dictionary = (WeaponModel.SHOWS[GunShow.OPEN] as Dictionary).get(_id, {}) as Dictionary
	if _fall >= 0.0:
		_fall += delta
	elif _move.kind() == GunShow.OPEN and _move.progress() >= float(open.get("dump", 2.0)):
		_fall = 0.0
	if _fall > WeaponModel.DUMP_TIME + 0.2:
		spent = 0
		_fall = -1.0


func add_to(s: Dictionary) -> Dictionary:
	s["spent"] = spent
	s["fall"] = _fall
	s["junk"] = junk
	s["next_junk"] = next_junk
	return _move.add_to(s, "act")


## Two different finds for the launcher's spare chambers.
static func pick(roll: int) -> Vector2i:
	var rng := RandomNumberGenerator.new()
	rng.seed = roll
	var a: int = rng.randi_range(0, WeaponModel.JUNK.size() - 1)
	return Vector2i(a, (a + rng.randi_range(1, WeaponModel.JUNK.size() - 1)) % WeaponModel.JUNK.size())


## How far the launcher's drum has turned back (radians, 0 or less) for the grenades loaded since: `was`
## would be missing without them, `missing` are. Each goes in behind the one before it, so the last one in is the next to fire and the
## spare chambers stay behind them all. A whole new drum turns nothing.
static func drum_loaded(was: int, missing: int, full: bool) -> float:
	return 0.0 if full else -WeaponModel.DRUM_STEP * float(maxi(was - missing, 0))


func active() -> bool:
	return _move.active()


func _land(list: StringName, t: float) -> void:
	if list == &"" or t < 0.0:
		return
	var was: float = _was.get(list, -1.0)
	if t < was:
		was = -1.0  # it began again
	_was[list] = t
	for b: Array in (WeaponModel.BEATS.get(_id, {}) as Dictionary).get(list, []) as Array:
		if was < float(b[0]) and t >= float(b[0]) and not (b[1] == "gl_dump" and spent == 0 and list == GunShow.OPEN):
			beat.emit(b[1], b[2])
