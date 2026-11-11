extends Node
## With netfox ticking (offline) and the player turning steadily, the camera's actual world yaw
## must match the look angle the mouse set, every rendered frame (no lag from the body's tick
## smoothing). Exits 0 on a pass.
##   godot --headless --path . res://tests/headless/camera_follow_probe.tscn

const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")
const ARENA_SCENE: PackedScene = preload("res://maps/test_arena.tscn")

var _p: Player
var _frames: int = 0
var _worst: float = 0.0
var _sum: float = 0.0


func _ready() -> void:
	process_priority = 1000  # measure at the end of the frame, as it's drawn
	Engine.max_fps = 144
	add_child(ARENA_SCENE.instantiate())
	_p = PLAYER_SCENE.instantiate() as Player
	_p.position = Vector3(0, 0.05, 40)
	add_child(_p)
	_p.input.set_process(false)
	NetworkTime.start()


func _process(_delta: float) -> void:
	if _frames > 60:  # let netfox settle first
		var cam_yaw: float = _p.head.camera.global_rotation.y
		var err: float = absf(rad_to_deg(angle_difference(cam_yaw, _p.input.yaw)))
		_worst = maxf(_worst, err)
		_sum += err
	_p.input.add_look(Vector2(20, 0))  # a steady fast turn: 2 degrees per frame
	_frames += 1
	if _frames >= 600:
		var ok: bool = _worst < 0.01
		print("%s camera follows the mouse exactly (worst %.3f deg, mean %.3f deg)" % ["PASS" if ok else "FAIL", _worst, _sum / (_frames - 61)])
		print("TEST PASS" if ok else "TEST FAIL")
		get_tree().quit(0 if ok else 1)
