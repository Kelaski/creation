extends MoveTestBase
## The guns other players hold are posed again only when something about them changed (WorldModel._posed_as):
## shot, emptied, reloaded, drawn and left alone, each must look frame for frame like one posed every time,
## and cost much less while nobody works it.
##   tests/tools/run_headless.sh world_model_still_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const FRAMES: int = 1100

var _wm: WorldModel
var _w: PlayerWeapon


func _ready() -> void:
	await _setup()
	_wm = _p.world_model
	_w = _p.weapon
	for n: Node in [_p, _p.motor, _p.head, _p.view_model, _wm, _p.events, _w]:
		n.set_process(false)
		n.set_physics_process(false)
	for id: String in IDS:
		var every: Array = _play(id, true)
		var kept: Array = _play(id, false)
		var off: int = 0
		for i: int in every.size():
			off += int(not _same(every[i] as Array, kept[i] as Array))
		_check(off == 0, "%s: looks the same as posed every frame (%d of %d frames differ)" % [id, off, every.size()])
		var always: int = _idle(true)
		var still: int = _idle(false)
		_check(still < always, "%s: left alone it costs %.1f us a frame (posed every time: %.1f)" % [id, still / 500.0, always / 500.0])
	_finish()


## Shoots, empties, reloads, aims and draws the gun over FRAMES: every part's place in each of them.
func _play(id: String, always: bool) -> Array:
	_w.weapon_id = id
	_w.shot_count = 0
	_w.reloading = 0.0
	_w.ammo = _w.stats().mag
	_wm._rebuild()
	_wm._shots = 0
	_wm._since_fire = 10.0
	_wm._act = GunAct.new()
	_wm._show = GunShow.new()
	_wm._kick = 0.0
	var out: Array = []
	for i: int in FRAMES:
		if i in [60, 75, 130, 300, 420] and _w.ammo > 0:
			_w.shot_count += 1
			_w.ammo -= 1
		if i == 480:
			_w.ammo = 0
		if i == 520 and id != "bat":
			_w.reload_full = false
			_w.reloading = _w.reload_duration()
		elif _w.reloading > 0.0:
			_w.reloading = maxf(_w.reloading - DT, 0.0)
			if _w.reloading == 0.0:
				_w.ammo = _w.stats().mag
		if i == 900:
			_p.life.respawn_count += 1
		if always:
			_wm._posed_as = {}
		_wm._process(DT)
		var row: Array = [_wm._model.transform, _wm.hand_point(&"L"), _wm.hand_point(&"R"), _wm.hand_turn(&"L"), _wm.hand_straight(&"R")]
		for n: Node in _wm._model.get_children():
			if n is Node3D:
				row.append((n as Node3D).transform)
				row.append((n as Node3D).visible)
		out.append(row)
	return out


func _same(a: Array, b: Array) -> bool:
	if a.size() != b.size():
		return false
	for i: int in a.size():
		if a[i] != b[i]:
			return false
	return true


func _idle(always: bool) -> int:
	var from: int = Time.get_ticks_usec()
	for i: int in 500:
		if always:
			_wm._posed_as = {}
		_wm._process(DT)
	return Time.get_ticks_usec() - from
