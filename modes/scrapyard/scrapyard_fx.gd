class_name ScrapyardFx
extends Node3D
## Scrapyard's world feedback (render-only, outside rollback): a robot killed by a player bursts
## into scrap that tumbles to the ground and shrinks away, with a metal crash where it fell. Robots
## cleared at a run's end (no killer) just vanish. A sneaking runner that revs up is heard. Placeholder pieces until the robot art pass.

## Every Sfx key this plays (ScrapyardHud plays the wave ones).
const SOUNDS_USED: Array[String] = ["wave_start", "wave_clear", "robot_down", "robot_rev"]
const PIECES: int = 12
const PIECE_LIFE: float = 1.8  ## s a piece lasts
const SHRINK_S: float = 0.4  ## ...the last of it shrinking away
const GRAVITY: float = 14.0
const BOUNCE: float = 0.35  ## of the fall speed kept on hitting the ground
const LIFT: float = 0.8  ## m above the feet the burst starts

var _pieces: Array[Dictionary] = []  ## {node, vel, spin, ground, age}
var _mats: Array[StandardMaterial3D] = []
var _meshes: Array[Mesh] = []
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	for c: Color in [Color(0.78, 0.42, 0.14), Color(0.55, 0.57, 0.6), Color(0.22, 0.22, 0.24)]:
		var m: StandardMaterial3D = StandardMaterial3D.new()
		m.albedo_color = c
		m.metallic = 0.6
		m.roughness = 0.5
		_mats.append(m)
	var plate: BoxMesh = BoxMesh.new()
	plate.size = Vector3(0.22, 0.04, 0.16)
	var bolt: CylinderMesh = CylinderMesh.new()
	bolt.top_radius = 0.035
	bolt.bottom_radius = 0.035
	bolt.height = 0.12
	bolt.radial_segments = 8
	var gear: CylinderMesh = CylinderMesh.new()
	gear.top_radius = 0.09
	gear.bottom_radius = 0.09
	gear.height = 0.03
	gear.radial_segments = 10
	_meshes.assign([plate, bolt, gear])


## Follows `swarm`'s robot deaths and rev-ups.
func bind(swarm: RobotSwarm) -> void:
	swarm.robot_died.connect(func(_id: int, killer: int, at: Vector3) -> void:
		if killer != 0:
			burst(at))
	swarm.robot_acted.connect(func(_id: int, act: int, at: Vector3) -> void:
		if act == Robot.Act.REV:
			Sfx.play_at("robot_rev", at + Vector3.UP * LIFT))


## Scrap flies out from a robot that fell at `at` (its feet), with the crash.
func burst(at: Vector3) -> void:
	for i: int in PIECES:
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.mesh = _meshes[i % _meshes.size()]
		mi.material_override = _mats[_rng.randi() % _mats.size()]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		mi.global_position = at + Vector3(_rng.randf_range(-0.2, 0.2), LIFT + _rng.randf_range(-0.3, 0.3), _rng.randf_range(-0.2, 0.2))
		var out: Vector2 = Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(1.0, 3.5)
		_pieces.append({
			"node": mi, "vel": Vector3(out.x, _rng.randf_range(3.0, 6.0), out.y),
			"spin": Vector3(_rng.randf_range(-12, 12), _rng.randf_range(-12, 12), _rng.randf_range(-12, 12)),
			"ground": at.y, "age": 0.0,
		})
	Sfx.play_at("robot_down", at + Vector3.UP * LIFT)


func piece_count() -> int:
	return _pieces.size()


## The lowest piece's height (tests), INF with none.
func lowest_piece() -> float:
	var y: float = INF
	for p: Dictionary in _pieces:
		y = minf(y, (p["node"] as Node3D).global_position.y)
	return y


func _process(delta: float) -> void:
	var left: Array[Dictionary] = []
	for p: Dictionary in _pieces:
		var n: MeshInstance3D = p["node"]
		var age: float = float(p["age"]) + delta
		if age >= PIECE_LIFE:
			n.queue_free()
			continue
		p["age"] = age
		var vel: Vector3 = p["vel"]
		vel.y -= GRAVITY * delta
		var pos: Vector3 = n.global_position + vel * delta
		var ground: float = float(p["ground"]) + 0.02
		if pos.y < ground:
			pos.y = ground
			vel = Vector3(vel.x * 0.5, -vel.y * BOUNCE, vel.z * 0.5)
			p["spin"] = (p["spin"] as Vector3) * 0.5
		p["vel"] = vel
		n.global_position = pos
		n.rotation += (p["spin"] as Vector3) * delta
		n.scale = Vector3.ONE * clampf((PIECE_LIFE - age) / SHRINK_S, 0.01, 1.0)
		left.append(p)
	_pieces = left
