extends MoveTestBase
## What a server with no player of its own leaves out (docs/decisions/2026-12-19-server-unseen.md):
## nobody looks at its picture, so it throws no blood, body pieces or casings, and poses the bodies
## only PlayerVisuals.SERVER_POSE_HZ times a second. It still poses them: a ragdoll starts on every
## game from the server's pose.
##   tests/tools/run_headless.sh server_unseen_check

const SPOT: Vector3 = Vector3(0, 0.05, 60)

var _combat: Combat
var _victim: Player
var _steps: int = 0


func _ready() -> void:
	Lobby.dedicated = true
	await _setup()
	_combat = Combat.new()
	add_child(_combat)
	_combat.register(_p)
	_victim = PLAYER_SCENE.instantiate() as Player
	_victim.name = "2"
	add_child(_victim)
	_victim.input.set_multiplayer_authority(2)
	_victim.refresh_owner()
	_victim.visuals.set_color(Color.ORANGE)
	_combat.register(_victim)
	await _place(SPOT)
	_victim.global_position = SPOT + Vector3(0, 0, -6)
	await _pose_rate()
	await _running()
	_death()
	_casings()
	Lobby.dedicated = false
	_finish()


func _pose_rate() -> void:
	var pose: PlayerPose = _victim.visuals.animator().pose()
	pose.modification_processed.connect(func() -> void: _steps += 1)
	_steps = 0
	var s: float = 0.0
	var frames: int = 0
	while s < 2.0:
		await get_tree().process_frame
		s += get_process_delta_time()
		frames += 1
	_check(frames > 45.0 * s, "enough frames to tell (%d in %.1f s)" % [frames, s])
	_check(_steps <= 30.0 * s + 2.0, "the body is posed at most 30 times a second (%d in %.1f s, %d frames)" % [_steps, s, frames])
	_check(_steps >= 18.0 * s, "...and no less than 18 (%d)" % _steps)


func _running() -> void:
	var sk: Skeleton3D = _victim.visuals.animator().pose().get_skeleton()
	var shin: int = sk.find_bone("shin_l")
	var moved: float = 0.0
	var was: Vector3 = _victim.visuals.animator().pose().final[shin].origin
	for i: int in 60:
		_victim.velocity = -_victim.global_basis.z * 8.0
		await get_tree().process_frame
		var now: Vector3 = _victim.visuals.animator().pose().final[shin].origin
		moved += now.distance_to(was)
		was = now
	_check(moved > 0.5, "a running body's legs still move there (%.2f m)" % moved)
	_victim.velocity = Vector3.ZERO


func _death() -> void:
	var id: int = _combat.id_of(_victim)
	_combat.hurt(id, 1, 1000.0, true, "sniper")  # a head shot: chunks, eyes and a spray of blood
	var all: Ragdolls = _combat.ragdolls
	_check(all.body_of(id) != null, "the body still falls on the server")
	_check(all.gore.piece_count() == 0 and all.gore.drop_count() == 0, "no pieces (%d) and no blood (%d drops)" % [all.gore.piece_count(), all.gore.drop_count()])


func _casings() -> void:
	var fx := Effects.new()
	fx.combat = _combat
	add_child(fx)
	_victim.weapon.weapon_id = "ar"
	_victim.world_model._process(1.0)  # the held gun follows the weapon
	_check(_victim.shot_muzzle() != null, "the gun is in hand")
	_victim.weapon.shot_count += 1
	_victim.events.poll()
	_check(fx.casings.count() + fx.shells.count() == 0, "no casings (%d)" % (fx.casings.count() + fx.shells.count()))
