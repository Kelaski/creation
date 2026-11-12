class_name ThrownGun
extends Node3D
## A bat kill's thrown gun: the victim's gun flies where the batter is looking (TagRush
## world.gd launch_thrown_gun / _update_projectiles, with its numbers). Every game flies it;
## only the host's hits count (Projectiles calls Combat.thrown_hit).

const SPEED: float = 32.0  ## m/s
const GRAVITY: float = 4.0  ## m/s^2
const LIFE: float = 3.0  ## s
const MASK: int = Combat.MASK_WALLS | Motor.L_PLAYER

var shooter: int = 0
var victim: int = 0
var spawn_tick: int = 0
var steps: int = 0
var pos: Vector3 = Vector3.ZERO
var vel: Vector3 = Vector3.ZERO
var life: float = LIFE
var exclude: Array[RID] = []  ## the thrower's and the victim's bodies


func setup(from_shooter: int, from_victim: int, start: Vector3, start_vel: Vector3, tick: int) -> void:
	shooter = from_shooter
	victim = from_victim
	pos = start
	vel = start_vel
	spawn_tick = tick


func _ready() -> void:
	var mesh := MeshInstance3D.new()  # placeholder (Task 9 makes effects)
	var box := BoxMesh.new()
	box.size = Vector3(0.1, 0.2, 0.6)
	mesh.mesh = box
	add_child(mesh)
	global_position = pos


## One tick. Returns the ray hit (empty if none); the gun is done when it hits or its life ends.
func step(space: PhysicsDirectSpaceState3D, delta: float) -> Dictionary:
	steps += 1
	life -= delta
	vel += Vector3.DOWN * GRAVITY * delta
	var nxt: Vector3 = pos + vel * delta
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(pos, nxt, MASK, exclude))
	pos = nxt
	if is_inside_tree():
		global_position = nxt
		rotate_x(delta * 18.0)
	return hit
