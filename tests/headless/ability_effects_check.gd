extends MoveTestBase
## Ability effects (docs/decisions/2026-12-05-ability-effects.md), drawn from the rewound ability
## state: another player's Warp leaves an afterimage, a streak and a ring (a jump without a Warp use,
## or a respawn, leaves nothing); Phantom glows over the body with wisps, red while stuck, and the
## glow comes off after; Hider shows others nothing new (no puff); your own
## screen shows Warp's burst, Phantom's edge (red when stuck) and Hider's smoke; Interlink's tether
## runs between the two linked players' chests, however far apart, and goes when
## the link breaks; the new sounds exist and play. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/ability_effects_check.tscn

const WARP: Ability = preload("res://abilities/active/warp.tres")
const PHANTOM: Ability = preload("res://abilities/active/phantom.tres")
const HIDER: Ability = preload("res://abilities/active/hider.tres")
const INTERLINK: Ability = preload("res://abilities/active/interlink.tres")

var _fx: AbilityFx
var _spawned: Array[String] = []
var _heard: Array[String] = []


func _ready() -> void:
	await _setup(60.0)
	await _place(Vector3(50, 0.05, 80))
	_p.set_physics_process(false)
	_fx = _p.ability_fx
	_fx.set_process(false)
	_fx.spawned.connect(func(kind: String, _n: Node3D) -> void: _spawned.append(kind))
	_p.sounds.played.connect(func(key: String, _own: bool) -> void: _heard.append(key))
	_as(2)
	_warp_leaves_a_trail()
	_phantom_glows()
	_hider_no_puff()
	_as(1)
	_screen_fx()
	_passive_sounds()
	await _link_tether()
	_finish()


func _as(peer: int) -> void:
	_p.input.set_multiplayer_authority(peer)
	_p.refresh_owner()


func _frames(n: int) -> void:
	for i: int in n:
		_fx.update(DT)


func _warp_leaves_a_trail() -> void:
	var s: AbilitySlots = _p.slots
	s.active = WARP
	_frames(2)
	_spawned.clear()
	_p.global_position += Vector3(0, 0, -8)  # a jump with no Warp use
	_frames(2)
	_check(_spawned.is_empty(), "a jump without a Warp use leaves nothing (%s)" % [_spawned])
	s.active_use_count += 1
	_fx.update(DT)  # the use reaches the state before the drawn body moves (RemoteView's delay)
	var from: Vector3 = _p.global_position
	_p.global_position += Vector3(0, 0, -8)
	_fx.update(DT)
	var want: Array[String] = ["afterimage"]
	for k: int in AbilityFx.ECHOES:
		want.append("afterimage")
	want.append_array(["streak", "sparks", "ring"])
	_check(_spawned == want, "another player's blink: afterimage, echoes, streak, sparkles, ring (%s)" % [_spawned])
	var streak: Node3D = _fx.find_child("WarpStreak", false, false) as Node3D
	_check(streak != null and AbilityFx.STREAK_TIME >= 1.95, "the trail lingers about two seconds for enemies to follow")
	var after: Node3D = _fx.find_child("WarpAfterimage", false, false) as Node3D
	_check(after != null and after.global_position.distance_to(from) < 0.01,
		"the afterimage is where they blinked from (%s vs %s)" % [after.global_position if after else Vector3.ZERO, from])
	_check(after != null and after.get_child_count() > 0, "the afterimage is a copy of their body")
	_spawned.clear()
	_frames(2)
	_p.global_position += Vector3(0, 0, -8)
	_fx.update(DT)
	_check(_spawned.is_empty(), "one use, one trail (%s)" % [_spawned])
	_p.life.alive = false
	s.active_use_count += 1
	_fx.update(DT)
	_p.life.alive = true
	_p.global_position += Vector3(0, 0, 8)
	_fx.update(DT)
	_check(_spawned.is_empty(), "a respawn's jump leaves no trail (%s)" % [_spawned])
	_check("blink" in Sfx.streams and PlayerSounds.USE["warp"] == "blink", "Warp has its own sound (respawning keeps \"warp\")")


func _body() -> MeshInstance3D:
	return _p.visuals.part_mesh("chest")


func _phantom_glows() -> void:
	var s: AbilitySlots = _p.slots
	s.active = PHANTOM
	s.phasing = 2.0
	s.phase_stuck = false
	_frames(20)
	_check(is_equal_approx(_fx.phantom_strength(), 1.0) and _fx.phantom_stuck() == 0.0, "phasing: the ghost glow is on (%.2f)" % _fx.phantom_strength())
	_check(_body().material_overlay is ShaderMaterial, "the glow is drawn over the body")
	_check(_fx.wisps_node().emitting, "wisps trail off a phasing player")
	_heard.clear()
	s.phase_stuck = true
	_frames(20)
	_p.sounds.update(DT)
	_check(_fx.phantom_stuck() > 0.99, "stuck inside something: the glow turns red (%.2f)" % _fx.phantom_stuck())
	_check(_heard.count("phantom_stuck") == 1, "getting stuck buzzes once (%s)" % [_heard])
	s.phasing = 0.0
	s.phase_stuck = false
	_frames(20)
	_check(_fx.phantom_strength() == 0.0 and _body().material_overlay == null, "the phase over: the glow comes off")
	_check(not _fx.wisps_node().emitting, "and the wisps stop")


func _hider_no_puff() -> void:
	var s: AbilitySlots = _p.slots
	s.active = HIDER
	_spawned.clear()
	s.invis_t = 5.0
	_fx.update(DT)
	s.invis_t = 0.0
	_fx.update(DT)
	_check(_spawned.is_empty(), "Hider going on and off shows others nothing (%s)" % [_spawned])


func _screen_fx() -> void:
	var sf := AbilityScreenFx.new()
	add_child(sf)
	sf.set_process(false)
	sf.bind(_p)
	var s: AbilitySlots = _p.slots
	sf.update(DT)
	_check(not sf.visible, "nothing on your screen with no ability going")
	s.active = WARP
	s.active_use_count += 1
	sf.update(DT)
	_check(sf.visible and sf.strength("warp") > 0.9, "your blink: the speed lines burst (%.2f)" % sf.strength("warp"))
	for i: int in 30:
		sf.update(DT)
	_check(sf.strength("warp") == 0.0 and not sf.visible, "then they are gone")
	s.active = PHANTOM
	s.phasing = 2.0
	for i: int in 20:
		sf.update(DT)
	_check(sf.strength("phantom") > 0.99 and sf.strength("stuck") == 0.0, "phasing: the mint edge shows")
	s.phase_stuck = true
	for i: int in 20:
		sf.update(DT)
	_check(sf.strength("stuck") > 0.99, "stuck: it turns red")
	s.phasing = 0.0
	s.phase_stuck = false
	s.active = HIDER
	s.invis_t = 5.0
	for i: int in 20:
		sf.update(DT)
	_check(sf.strength("hider") > 0.99 and sf.strength("phantom") == 0.0, "hidden: the smoky edge shows, the phase's is gone")
	s.invis_t = 0.0
	for i: int in 20:
		sf.update(DT)
	_check(not sf.visible, "all over: your screen is clear")
	sf.free()


func _passive_sounds() -> void:
	var s: AbilitySlots = _p.slots
	var keep: Ability = s.passive
	var snd: PlayerSounds = _p.sounds
	for k: String in PlayerSounds.ALL:
		_check(Sfx.streams.has(k), "Sfx has %s" % k)
	_check(Sfx.streams.has("link_made"), "Sfx has link_made")
	s.passive = load("res://abilities/passive/reloader.tres") as Ability
	s.passive_cd = 0.0
	snd.update(DT)
	snd.update(DT)
	_heard.clear()
	s.passive_cd = 3.0
	snd.update(DT)
	_check(_heard == ["reloader"], "Reloader refilling your gun is heard (%s)" % [_heard])
	s.passive = load("res://abilities/passive/cooldownkill.tres") as Ability
	s.active_cd = 8.0
	snd.update(DT)
	_heard.clear()
	s.active_cd = 7.99
	snd.update(DT)
	_check(_heard.is_empty(), "the cooldown running down is silent (%s)" % [_heard])
	s.active_cd = 2.99
	snd.update(DT)
	_check(_heard == ["cooldown_kill"], "Cooldown Kill cutting it is heard (%s)" % [_heard])
	s.active_cd = 0.0
	snd.update(DT)
	s.passive = load("res://abilities/passive/killstreak.tres") as Ability
	s.streak = 0
	snd.update(DT)
	_heard.clear()
	s.streak = 1
	snd.update(DT)
	_check(_heard == ["killstreak"], "a Killstreak stack is heard (%s)" % [_heard])
	s.streak = 0
	s.passive = keep
	_heard.clear()
	snd.update(DT)


func _link_tether() -> void:
	var combat := Combat.new()
	combat.name = "Combat"
	add_child(combat)
	var mate: Player = PLAYER_SCENE.instantiate() as Player
	add_child(mate)
	mate.input.set_multiplayer_authority(2)
	mate.refresh_owner()
	await get_tree().physics_frame
	mate.set_physics_process(false)
	combat.register(_p)
	combat.register(mate)
	mate.global_position = _p.global_position + Vector3(6, 0, 0)
	var fx := Effects.new()
	fx.name = "Effects"
	fx.combat = combat
	add_child(fx)
	var beams: LinkBeams = fx.link_beams
	beams.set_process(false)
	var s: AbilitySlots = _p.slots
	s.active = INTERLINK
	s.link_on = true
	combat._ev_link_view(1, 2)
	for i: int in 20:
		beams.update(DT)
	var b: Node3D = beams.beam_of(1)
	var from: Vector3 = _p.global_position + LinkBeams.CHEST
	var to: Vector3 = mate.global_position + LinkBeams.CHEST
	_check(b != null and b.visible and beams.strength_of(1) > 0.99, "linked: a tether shows")
	_check(b != null and b.global_position.distance_to(from) < 0.01 and absf(b.global_basis.z.length() - from.distance_to(to)) < 0.01,
		"it runs from the user's chest to the partner's")
	_check(get_tree().get_nodes_in_group(LinkBeams.G_RING).size() == 2, "a ring bursts round both as the link is made")
	mate.global_position = _p.global_position + Vector3((INTERLINK as InterlinkAbility).pick_reach + 20.0, 0, 0)
	for i: int in 30:
		beams.update(DT)
	_check(b.visible and beams.strength_of(1) > 0.99 and is_equal_approx(float(beams.material_of(1).get_shader_parameter(&"sharing")), 1.0),
		"far apart: it stays, as bright (still sharing)")
	# Drawn after the players are placed for the frame (RemoteView, TickInterpolator), or the cord
	# jumps between where netfox's newest state has them and where they are drawn.
	var mover := FramePlacer.new()
	mover.target = mate
	mover.process_priority = 50  # RemoteView's
	add_child(mover)
	beams.set_process(true)
	var worst: float = 0.0
	for i: int in 6:
		await get_tree().process_frame
		worst = maxf(worst, absf(b.global_basis.z.length() - (b.global_position).distance_to(mate.global_position + LinkBeams.CHEST)))
	beams.set_process(false)
	mover.queue_free()
	_check(worst < 0.01, "the tether ends where the partner is drawn this frame (off by %.2f m)" % worst)
	# A late joiner: the host sends it the links already made (catch_up, on peer_connected), quietly.
	combat._team._links[1] = 2
	combat._team._links[2] = 1
	combat._team._link_owner[1] = 2
	combat.link_view.clear()
	var rings: int = get_tree().get_nodes_in_group(LinkBeams.G_RING).size()
	combat.catch_up(1)
	_check(combat.link_view.get(1, 0) == 2, "a late joiner gets the links made before they joined")
	_check(get_tree().get_nodes_in_group(LinkBeams.G_RING).size() == rings, "with no ring or chime (the link wasn't just made)")
	for i: int in 3:
		beams.update(DT)
	_check(beams.beam_of(1) != null and beams.beam_of(1).visible, "and its tether shows")
	b = beams.beam_of(1)
	s.link_on = false
	for i: int in 20:
		beams.update(DT)
	_check(beams.strength_of(1) == 0.0 and not b.visible, "the link broken in the user's state: the tether goes at once")
	combat._ev_link_view(1, 0)
	beams.update(DT)
	_check(beams.beam_of(1) == null, "and the host's word that it ended clears it")


## Moves a player every frame at RemoteView's place in the frame, as it does to someone drawn late.
class FramePlacer extends Node:
	var target: Player

	func _process(_delta: float) -> void:
		target.global_position += Vector3(0.0, 0.0, 0.5)
