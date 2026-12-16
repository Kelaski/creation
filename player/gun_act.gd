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

# The launcher's drum, in chambers turned since it was new: it only ever turns on, the finds going round with
# it. The rest by WeaponModel.CANS is the chamber on top (0 the first of a full one, WeaponModel.MAG - 1 the last).
# It may come to rest shut only on one that takes a grenade.
var _on_top: int = 0  ## once the last shot's turn is done
var _shot_steps: int = 0  ## chambers that turn goes on by
var _dry_at: int = -1  ## the last grenade went from this chamber: the drum stays on it (-1: some are left)
var _loading: int = 0  ## the chamber a grenade goes into while it hangs open (past the spare two)
var _one_by_one: bool = false  ## grenades are going in one at a time
var _whole: bool = false  ## a whole new drum is
var _missing: int = 0  ## grenades short of a full drum, last frame
var _shots: int = 0  ## and the shots fired by then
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
	_on_top = 0
	_loading = 0
	_shot_steps = 0
	_dry_at = -1


## A reload broken off by a shot: the gun is up at once.
func cut() -> void:
	first = false
	_settle()
	_move.stop(true)
	_was.clear()
	_fall = -1.0


## A shot: whatever the reload was doing is over, at once. `dry`: it was the last round.
func shot(dry: bool = false) -> void:
	if _fall >= 0.0:
		spent = 0  # they had fallen out already
	var emptied: bool = _whole and not _whole_in()  # its reload began before the shot was announced
	cut()
	_cycling = true
	spent = mini(spent + 1, WeaponModel.CANS)
	if dry:
		_dry_at = _on_top if _dry_at < 0 else _dry_at
		_shot_steps = 0
		_whole = emptied
	else:
		_dry_at = -1
		_shot_steps = WeaponModel.drum_steps(posmod(_on_top, WeaponModel.CANS))
		_on_top += _shot_steps
	_loading = _on_top


## A reload began; `roll` (PlayerWeapon.reload_roll) decides what a whole new drum brings.
func started(full: bool, dry: bool, roll: int = 0) -> void:
	empty = dry
	if full:
		next_junk = pick(roll)
		_whole = true
		_one_by_one = false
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
	if full:
		_settle()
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
	s["spill"] = WeaponModel.DRUM_STEP * _shown()
	return _move.add_to(s, "act")


## Two different finds for the launcher's spare chambers.
static func pick(roll: int) -> Vector2i:
	var rng := RandomNumberGenerator.new()
	rng.seed = roll
	var a: int = rng.randi_range(0, WeaponModel.JUNK.size() - 1)
	return Vector2i(a, (a + rng.randi_range(1, WeaponModel.JUNK.size() - 1)) % WeaponModel.JUNK.size())


## The chamber on top of the launcher's drum, the next to fire.
func drum_next() -> int:
	return posmod(_on_top, WeaponModel.CANS) if _dry_at < 0 else posmod(posmod(_dry_at, WeaponModel.CANS) + 1, WeaponModel.MAG)


## Counts what went into the launcher since the last frame: `missing` grenades are now, after `shots`
## shots in all. They go in in the order they were fired, the open drum turning on past its spare
## chambers; a full one turns on to its first chamber as it shuts, one not filled to its next grenade.
func count(missing: int, shots: int, reloading: bool) -> void:
	for i: int in maxi(_missing + shots - _shots - missing, 0) if _one_by_one else 0:
		_loading += _load_steps(_missing + shots - _shots - i)
	_missing = missing
	_shots = shots
	if _one_by_one and missing == 0:
		_on_top = _ahead(_loading, 0)
		_shot_steps = 0
	var was: bool = _one_by_one
	_one_by_one = reloading and not _whole and missing > 0
	if _one_by_one and not was:
		_loading = _ahead(_shown(), WeaponModel.load_chamber(drum_next(), missing))
	elif was and not _one_by_one and missing > 0:
		_on_top = _ahead(_loading, drum_next())
		_shot_steps = 0


## The launcher drum's angle (radians): `cycle` as step, `at` the reload's progress (-1 none), `held` how
## far the gun is in its loading hold (0..1).
func drum_angle(cycle: float, at: float, held: float) -> float:
	var shut: float = WeaponModel.DRUM_STEP * (_on_top - _shot_steps) + WeaponModel.drum_shot_turn(cycle, _shot_steps)
	if _dry_at >= 0:
		shut = WeaponModel.DRUM_STEP * _dry_at
	var shown: float = WeaponModel.DRUM_STEP * _shown()
	if _whole:
		var by: Array[float] = WeaponModel.WHOLE_TURN
		var home: float = WeaponModel.DRUM_STEP * _ahead(_shown(), 0)
		return lerpf(lerpf(shut, shown, smoothstep(by[0], by[1], at)), home, smoothstep(by[2], by[3], at))
	var open: float = WeaponModel.DRUM_STEP * _loading
	var out: float = smoothstep(0.0, 1.0, held)
	if first:  # the spare two in sight until the hand is there with a grenade
		open = lerpf(shown, open, smoothstep(0.18, 0.36, at))
		out = smoothstep(0.0, 0.045, at)
	var turn: float = WeaponModel.drum_load_turn(at, _load_steps(_missing)) if _one_by_one else 0.0
	return lerpf(shut, open, out) + turn


## Turned on from `from` until `chamber` is on top.
static func _ahead(from: int, chamber: int) -> int:
	return from + posmod(chamber - from, WeaponModel.CANS)


## The turn at which the open drum has the spare two in sight.
func _shown() -> int:
	return _ahead(_on_top if _dry_at < 0 else _dry_at, WeaponModel.DRUM_SHOWN)


## Chambers the drum turns on once a grenade is in, `missing` with it: none after the last.
func _load_steps(missing: int) -> int:
	return WeaponModel.drum_steps(posmod(_loading, WeaponModel.CANS)) if missing > 1 else 0


## Whether the whole new drum is on already.
func _whole_in() -> bool:
	return _whole and _was.get(&"full", 0.0) > 0.5


## The drum is where it will fire from, whatever the reload was doing with it.
func _settle() -> void:
	if _whole_in():
		_on_top = _ahead(_shown(), 0)
		_shot_steps = 0
		_dry_at = -1
	elif _one_by_one:
		_on_top = _ahead(_loading, posmod(_on_top, WeaponModel.CANS))
	_loading = _on_top
	_whole = false
	_one_by_one = false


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
