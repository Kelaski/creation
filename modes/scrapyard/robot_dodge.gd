class_name RobotDodge
extends RefCounted
## How a Scrapyard runner jumps aside when it is shot from afar (docs/decisions/2026-12-07-
## scrapyard-mode.md, "Smarter robots"): across the line of the shot, to whichever side has floor,
## then a pause before it can again. Server only; it goes out in the snapshots (Robot.Act, the
## sideways lean of RobotPose).

var dir: Vector3 = Vector3.ZERO  ## the way it jumps now, zero when it doesn't
var _t: float = 0.0  ## s left of this jump
var _wait_t: float = 0.0  ## s until it may again


func step(delta: float) -> void:
	_wait_t = maxf(_wait_t - delta, 0.0)
	_t = maxf(_t - delta, 0.0)
	if _t <= 0.0:
		dir = Vector3.ZERO


func active() -> bool:
	return dir != Vector3.ZERO


## Shot from `from`: it jumps, if it can now.
func shot(r: Robot, from: Vector3) -> void:
	var line: Vector3 = (r.global_position - from) * Vector3(1, 0, 1)
	if _wait_t > 0.0 or line.length() < r.tactics.dodge_range or r.move_state != Robot.Move.WALK or r.on_climb() \
			or r.flank.act == Robot.Act.REV:
		return
	var across: Vector3 = line.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
	for way: Vector3 in [across, -across]:
		if _floor_there(r, way * r.tactics.dodge_s * r.tactics.dodge_speed):
			dir = way
			_t = r.tactics.dodge_s
			_wait_t = r.tactics.dodge_wait_s
			return


func _floor_there(r: Robot, off: Vector3) -> bool:
	if r.nav() == null or not r.nav().is_ready():
		return true
	for part: float in [0.5, 1.0]:
		var p: Vector3 = r.global_position + off * part
		var f: Vector3 = r.nav().closest(p)
		if Vector2(f.x - p.x, f.z - p.z).length() > 0.3 or absf(f.y - p.y) > 0.8:
			return false
	return true


## Which way it leans, as it faces `yaw`: -1 left, 1 right, 0 not at all.
func side(yaw: float) -> float:
	return 0.0 if dir == Vector3.ZERO else signf(dir.dot(Basis(Vector3.UP, yaw) * Vector3.RIGHT))
