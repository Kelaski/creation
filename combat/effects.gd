class_name Effects
extends Node3D
## What combat looks and sounds like (placeholders): muzzle flashes, tracers, impact sparks, grenade
## blasts, spent casings, recoil kick and the shot, hit, hurt and reload sounds. Nothing here runs in a rollback
## tick; everything starts from PlayerEvents signals (counter-based, so a replayed tick shows
## nothing new) or from Combat's host events:
##   * your own shots come from PlayerEvents.fired at once, with tracer ends worked out here by a
##     cosmetic ray along each of the shot's directions (the host still decides the hits);
##   * other players' tracers come from Combat.shot_fx (the host's ends), never your own.
## Put one in the map next to Combat and point `combat` at it.

## Every Sfx key this pass plays (Sfx.streams must have them all).
const SOUNDS_USED: Array[String] = [
	"ar", "gl", "shotgun", "sniper", "bat", "bat_hit", "thrown", "reload",
	"bat_swing", "bat_smack", "bat_grip", "bat_draw", "bat_twirl", "bat_saw",
	"ar_grab", "ar_rip", "ar_fling", "ar_seat", "ar_slap", "ar_rack", "ar_bolt", "ar_draw",
	"sg_flip", "sg_shell", "sg_seat", "sg_grab", "sg_pump_back", "sg_pump_home", "sg_rack", "sg_draw",
	"sn_flip", "sn_lift", "sn_back", "sn_round", "sn_press", "sn_home", "sn_lock", "sn_grab", "sn_draw", "sn_slide",
	"gl_open", "gl_dump", "gl_thump", "gl_rattle", "gl_shove", "gl_click", "gl_close", "gl_draw", "gl_spin",
	"hit", "head", "kill", "hurt", "warp", "explosion",
]
## m/s a tracer flies at: hitscan, so it is gone almost at once (it was 320, which left a long streak
## hanging in the air behind a gun that had already moved on).
const TRACER_SPEED: float = 1400.0
const TRACER_LENGTH: float = 7.0
## Guns whose streak stays as a trail once it lands, and for how long (s): it thins out while its
## tail runs up to the hit, so it clears your gun first and never hangs off the barrel.
const TRACER_LINGER: Dictionary[String, float] = {"sniper": 0.4}
const FLASH_TIME: float = 0.04
## Each gun's muzzle radius (m, the flash hider / brake / ring at its tip, from weapons.py); the
## flash is FLASH_OVER times that, just in front of the barrel: a small pop, not a ball over the view.
const MUZZLE_RADIUS: Dictionary = {"ar": 0.025, "shotgun": 0.026, "sniper": 0.03, "gl": 0.058}
const FLASH_OVER: float = 1.15
const BLAST_GROW_TIME: float = 0.08  ## TagRush grenade_blast
const BLAST_FADE_TIME: float = 0.25
const MAX_TRACER_RANGE: float = 300.0
## Your own casings start at least this far from your eye (m): aimed, the gun is right at it, and one
## would fill a corner of the view for a frame.
const OWN_CASING_DISTANCE: float = 0.3
const G_FLASH: StringName = &"fx_flash"
const G_TRACER: StringName = &"fx_tracer"
const G_IMPACT: StringName = &"fx_impact"
const G_BLAST: StringName = &"fx_blast"

@export var combat: Combat
## Tracer color and the color of the muzzle flash.
@export var tracer_color: Color = Color(1.0, 0.9, 0.4)

## Interlink's tethers (made in attach).
var link_beams: LinkBeams
## Spent casings (made in attach).
var casings: Casings
var shells: Casings  ## the shotgun's
var tracer_speed: float = TRACER_SPEED  ## a check slows it to watch one fly
var _recoils: Dictionary = {}  ## player instance id -> RecoilState (your own shots only)
var _tracers: Array[Tracer] = []  ## streaks in flight, moved in _process
var _bound: Dictionary[int, bool] = {}  ## instance ids of players already hooked up
## Meshes and materials made once and shared by every effect of a kind (a new mesh and material per
## shot was a fresh resource for the renderer each time, and the local flash's view material cache
## grew by one entry per shot). key -> Resource.
var _shared: Dictionary = {}


## One streak in flight (add_tracer).
class Tracer:
	var mesh: MeshInstance3D
	var to: Vector3
	var shooter: Player  ## its live muzzle is the streak's start; null: `anchor` stays put
	var anchor: Vector3  ## the last muzzle seen, kept if the shooter goes away mid-flight
	var head: float = -1.0  ## meters from the muzzle the head has reached; < 0 until first drawn
	var landed: bool = false
	var linger: float = 0.0  ## s the trail stays after landing (TRACER_LINGER)
	var age: float = 0.0  ## s since it landed


func _ready() -> void:
	# Tracers move after the camera (PlayerCamera, 100) and your gun have moved this frame, so a
	# streak is drawn from the barrel where it shows on this very frame, not where it was last frame.
	process_priority = 150
	if combat != null:
		attach(combat)


## Starts listening to Combat and to every player it knows now or registers later.
func attach(c: Combat) -> void:
	combat = c
	if link_beams == null:
		link_beams = LinkBeams.new()
		link_beams.name = &"LinkBeams"
		add_child(link_beams)
	link_beams.attach(c)
	if casings == null:
		casings = Casings.new()
		casings.name = &"Casings"
		add_child(casings)
		shells = Casings.shells()
		add_child(shells)
	if not combat.registered.is_connected(_bind_player):
		combat.registered.connect(_bind_player)
		combat.shot_fx.connect(_on_shot_fx)
		combat.grenade_burst.connect(_on_grenade_burst)
		combat.hit_confirmed.connect(_on_hit_confirmed)
		combat.damaged_me.connect(_on_damaged_me)
	for id: int in combat.player_ids():
		_bind_player(combat.player_of(id))


func _bind_player(p: Player) -> void:
	if p == null or _bound.has(p.get_instance_id()):
		return
	_bound[p.get_instance_id()] = true
	p.events.fired.connect(_on_fired.bind(p))
	p.events.reloaded.connect(_on_reloaded.bind(p))
	p.view_model.beat.connect(_on_beat.bind(p, true))
	p.world_model.beat.connect(_on_beat.bind(p, false))
	p.events.died.connect(_on_died.bind(p))
	p.events.respawned.connect(_on_respawned.bind(p))
	p.tree_exiting.connect(func() -> void: _bound.erase(p.get_instance_id()), CONNECT_ONE_SHOT)


func _is_local(p: Player) -> bool:
	return p.input.is_multiplayer_authority()


## The barrel tip to draw from: your view model for your own player, the held gun for others.
func _muzzle_of(p: Player) -> Node3D:
	return p.shot_muzzle()


func _muzzle_pos(p: Player) -> Vector3:
	return p.shot_from()


# ---- Player events

func _on_fired(weapon_id: String, p: Player) -> void:
	var local: bool = _is_local(p)
	if local:
		p.view_model.raise_for_shot()
	if weapon_id != "bat":
		_flash(p, weapon_id)
		if not WeaponModel.EJECT_BEAT.has(weapon_id):
			_eject(p, weapon_id)
	if local:
		Sfx.play(weapon_id)
		if weapon_id in ["ar", "shotgun", "sniper"]:
			_own_tracers(p, weapon_id)
		p.view_model.on_fired()
		_kick(p, weapon_id)
	else:
		Sfx.play_at(weapon_id, _muzzle_pos(p))


## A moment of a gun being handled (WeaponModel.BEATS): yours from your view of it, others' at the gun.
func _on_beat(sound: String, p: Player, own: bool) -> void:
	if own != _is_local(p) or not p.life.alive:
		return
	if sound == WeaponModel.EJECT_BEAT.get(p.weapon.weapon_id, "-"):
		_eject(p, p.weapon.weapon_id)
	if own:
		Sfx.play(sound)
	else:
		Sfx.play_at(sound, _muzzle_pos(p))


func _on_reloaded(p: Player) -> void:
	if WeaponModel.BEATS.has(p.weapon.weapon_id):
		return  # each part of it has its own sound
	if _is_local(p):
		Sfx.play("reload")
	else:
		Sfx.play_at("reload", _muzzle_pos(p))


func _on_died(p: Player) -> void:
	Sfx.play_at("hurt", p.global_position + Vector3.UP, 0.0, -1.0, 0.6)


func _on_respawned(p: Player) -> void:
	Sfx.play_at("warp", p.global_position + Vector3.UP)


## TagRush player_weapons.gd: every shot lifts the look by kick * 0.35 degrees. Applied to the look
## itself, so the next tick's input carries it to the host.
func _kick(p: Player, weapon_id: String) -> void:
	var w: WeaponStats = Weapons.of(weapon_id)
	if w == null or w.kick <= 0.0:
		return
	var limit: float = deg_to_rad(PlayerInput.PITCH_LIMIT_DEG)
	var k: float = w.kick
	if w is RifleStats:
		k += (w as RifleStats).ads_kick * p.weapon.ads_t  # aimed in, the AR climbs a little more
	if w is RifleStats and not (w as RifleStats).pattern.is_empty():
		_recoil_of(p).shot(w as RifleStats, k, Time.get_ticks_msec() / 1000.0)  # _process moves the look
		return
	p.input.pitch = clampf(p.input.pitch + deg_to_rad(k * 0.35), -limit, limit)


## Moves your look by `deg` (x sideways, + right; y up), the pitch held inside its limit.
func _apply_look(p: Player, deg: Vector2) -> void:
	var limit: float = deg_to_rad(PlayerInput.PITCH_LIMIT_DEG)
	p.input.pitch = clampf(p.input.pitch + deg_to_rad(deg.y), -limit, limit)
	p.input.yaw -= deg_to_rad(deg.x)


func _recoil_of(p: Player) -> RecoilState:
	var id: int = p.get_instance_id()
	if not _recoils.has(id):
		_recoils[id] = RecoilState.new()
	return _recoils[id]


## Moves the look through each shot's kick (RecoilState.glide), and gives a spray's slight return
## once the gun has stopped (RecoilState.settle).
func _process(delta: float) -> void:
	_fly_tracers(delta)
	for id: int in _recoils.keys():
		var p: Player = instance_from_id(id) as Player
		if p == null or not is_instance_valid(p):
			_recoils.erase(id)
			continue
		var recoil: RecoilState = _recoils[id]
		var move: Vector2 = recoil.glide(delta)
		move += recoil.settle(Weapons.of("ar") as RifleStats, Time.get_ticks_msec() / 1000.0, delta)
		if move != Vector2.ZERO:
			_apply_look(p, move)


# ---- Combat events

func _on_shot_fx(shooter: int, ends: PackedVector3Array, weapon: String) -> void:
	if shooter == multiplayer.get_unique_id():
		return  # your own shot was drawn at once from fired
	var p: Player = combat.player_of(shooter)
	if p == null:
		return
	var from: Vector3 = _muzzle_pos(p)
	for e: Vector3 in ends:
		add_tracer(from, e, p, float(TRACER_LINGER.get(weapon, 0.0)))


func _on_grenade_burst(_gid: int, pos: Vector3) -> void:
	add_blast(pos)


func _on_hit_confirmed(_victim: int, _amount: float, head: bool, kill: bool) -> void:
	var me: Player = combat.player_of(multiplayer.get_unique_id())
	if me != null and me.weapon.weapon_id == "bat":
		Sfx.play("bat_hit")
	elif kill:
		Sfx.play("kill")
	elif head:
		Sfx.play("head")
	else:
		Sfx.play("hit")


func _on_damaged_me(_amount: float, _from_pos: Vector3) -> void:
	Sfx.play("hurt")


# ---- Drawing

func _flash(p: Player, weapon_id: String) -> void:
	var r: float = flash_radius(weapon_id)
	var mi := MeshInstance3D.new()
	mi.mesh = _sphere(r)
	mi.position = Vector3(0.0, 0.0, -r)  # just in front of the barrel (guns point along -z)
	if _is_local(p):
		# Your own gun draws over the world with its own depth: the flash has to as well, or the gun
		# hides it.
		mi.material_override = _flash_material(true)
		mi.layers = ViewModel.VIEW_LAYER
		mi.extra_cull_margin = ViewModel.CULL_MARGIN  # drawn at the Weapon FOV like the gun
	else:
		mi.material_override = _flash_material(false)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.add_to_group(G_FLASH)
	var m: Node3D = _muzzle_of(p)
	(m if m != null else self).add_child(mi)
	var t: Tween = mi.create_tween()
	t.tween_interval(FLASH_TIME)
	t.tween_callback(mi.queue_free)


## Throws the shot's casing out of the gun as this game draws it (your view model, or the gun others hold).
func _eject(p: Player, weapon_id: String) -> void:
	var m: Node3D = _muzzle_of(p)
	if m == null or not WeaponModel.EJECT.has(weapon_id):
		return
	var gun: Node3D = m.get_parent_node_3d()
	var at: Vector3 = gun.global_transform * (WeaponModel.EJECT[weapon_id] as Vector3)
	if _is_local(p):
		# Where the gun is, not where the Weapon FOV draws it (apparent): with a wide world FOV and a low
		# Weapon FOV that is far out to the side, and the casing is drawn in the world from there on.
		var eye: Vector3 = get_viewport().get_camera_3d().global_position if get_viewport().get_camera_3d() != null else p.motor.eye_position()
		at = eye + (at - eye).normalized() * maxf(OWN_CASING_DISTANCE, at.distance_to(eye))
	(shells if weapon_id == "shotgun" else casings).eject(at, gun.global_basis.orthonormalized(), p.velocity)


## Your own shot's tracers: a world ray along each direction of the shot, from your eye.
func _own_tracers(p: Player, weapon_id: String) -> void:
	var w: WeaponStats = Weapons.of(weapon_id)
	var aim: Basis = Basis(Vector3.UP, p.input.yaw) * Basis(Vector3.RIGHT, p.input.pitch)
	var dirs: PackedVector3Array = p.weapon.shot_dirs(p.weapon.last_shot_tick, aim)
	var origin: Vector3 = p.motor.eye_position()
	var from: Vector3 = _muzzle_pos(p)
	var reach: float = minf(w.max_range, MAX_TRACER_RANGE)
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	for i: int in dirs.size():
		if weapon_id == "shotgun" and i % 3 != 0:
			continue  # as the host sends: every third pellet
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(origin, origin + dirs[i] * reach, Combat.MASK_WALLS)
		q.exclude = [p.get_rid()]
		var hit: Dictionary = space.intersect_ray(q)
		add_tracer(from, hit.position if not hit.is_empty() else origin + dirs[i] * reach, p, float(TRACER_LINGER.get(weapon_id, 0.0)))


## A streak that flies from `from` to `to`, then sparks. Only the look. Its line always runs from
## `shooter`'s live muzzle to `to`, so a gun that kicks, turns or moves as it fires (the recoil
## pitches the view at once) never leaves the streak behind (_fly_tracers).
## `linger`: the whole path stays as a thinning trail for this long after it lands.
func add_tracer(from: Vector3, to: Vector3, shooter: Player = null, linger: float = 0.0) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = _box(Vector3(0.03, 0.03, 1.0))
	mi.material_override = _shared_unshaded(tracer_color)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.add_to_group(G_TRACER)
	mi.visible = false  # drawn first in _fly_tracers, this frame, from where the barrel shows
	add_child(mi)
	var t := Tracer.new()
	t.mesh = mi
	t.to = to
	t.shooter = shooter
	t.anchor = from
	t.linger = linger
	_tracers.append(t)


## Moves every streak in flight. The first frame a streak shows, its tail is on the barrel tip;
## after that each frame's streak starts where the last frame's head got to (or behind it), so
## however far it flies in a frame (TRACER_SPEED is hitscan-quick) it never leaves a hole along its
## path. Once its head has reached the end it sparks there and is gone the next frame, or, with a
## `linger`, stays where it was fired as a trail that thins out.
func _fly_tracers(delta: float) -> void:
	var i: int = 0
	while i < _tracers.size():
		var t: Tracer = _tracers[i]
		if is_instance_valid(t.mesh) and t.landed and t.age < t.linger:
			t.age += delta
			var gone: float = clampf(t.age / t.linger, 0.0, 1.0)
			_place_tracer(t, t.anchor.distance_to(t.to) * gone * gone, 1.0 - gone)
			i += 1
			continue
		if not is_instance_valid(t.mesh) or t.landed:
			if is_instance_valid(t.mesh):
				t.mesh.queue_free()
			_tracers.remove_at(i)
			continue
		if t.shooter != null and is_instance_valid(t.shooter):
			t.anchor = _muzzle_pos(t.shooter)
		var total: float = t.anchor.distance_to(t.to)
		var tail: float = 0.0
		if t.head < 0.0:
			t.head = minf(TRACER_LENGTH, total)
		else:
			var reached: float = minf(t.head + tracer_speed * delta, total)
			tail = 0.0 if t.linger > 0.0 else minf(t.head, maxf(reached - TRACER_LENGTH, 0.0))
			t.head = reached
		_place_tracer(t, tail, 1.0)
		if t.head >= total:
			t.landed = true
			add_impact(t.to)
		i += 1


## Stretches a streak from `tail` meters along its path to its head, `width` times its full width.
func _place_tracer(t: Tracer, tail: float, width: float) -> void:
	var a: Vector3 = t.anchor.move_toward(t.to, tail)
	var b: Vector3 = t.anchor.move_toward(t.to, t.head)
	var length: float = a.distance_to(b)
	t.mesh.visible = length >= 0.05 and width > 0.01
	if t.mesh.visible:
		var dir: Vector3 = b - a
		var up: Vector3 = Vector3.UP if absf(dir.normalized().y) < 0.99 else Vector3.RIGHT
		t.mesh.global_transform = Transform3D(Basis.looking_at(dir, up), (a + b) * 0.5).scaled_local(Vector3(width, width, length))


func add_impact(pos: Vector3) -> void:
	var sparks := CPUParticles3D.new()
	sparks.emitting = false
	sparks.one_shot = true
	sparks.amount = 8
	sparks.lifetime = 0.3
	sparks.explosiveness = 1.0
	sparks.direction = Vector3.UP
	sparks.spread = 70.0
	sparks.initial_velocity_min = 2.0
	sparks.initial_velocity_max = 4.0
	sparks.gravity = Vector3(0.0, -9.0, 0.0)
	sparks.mesh = _box(Vector3(0.04, 0.04, 0.04))
	sparks.material_override = _shared_unshaded(Color(1.0, 0.8, 0.3))
	sparks.add_to_group(G_IMPACT)
	add_child(sparks)
	sparks.global_position = pos
	sparks.finished.connect(sparks.queue_free)
	sparks.emitting = true


## A grenade blast: a ball that grows to the blast's exact reach and fades, with the bang.
func add_blast(pos: Vector3) -> void:
	Sfx.play_at("explosion", pos, 2.0, 160.0)
	var mi := MeshInstance3D.new()
	mi.mesh = _sphere(1.0)
	var mat: StandardMaterial3D = _unshaded(Color(1.0, 0.55, 0.15, 0.8))  # its own: each blast fades it
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.add_to_group(G_BLAST)
	add_child(mi)
	mi.global_position = pos
	var size: float = (Weapons.of("gl") as LauncherStats).blast_radius
	var t: Tween = mi.create_tween()
	t.tween_property(mi, "scale", Vector3.ONE * size, BLAST_GROW_TIME).from(Vector3.ONE * size * 0.3)
	t.tween_property(mat, "albedo_color:a", 0.0, BLAST_FADE_TIME)
	t.tween_callback(mi.queue_free)


## The muzzle flash's radius for a gun (m): a touch wider than its muzzle.
static func flash_radius(weapon_id: String) -> float:
	return float(MUZZLE_RADIUS.get(weapon_id, 0.025)) * FLASH_OVER


func _sphere(r: float) -> SphereMesh:
	var key: String = "sphere %f" % r
	if not _shared.has(key):
		var mesh := SphereMesh.new()
		mesh.radius = r
		mesh.height = r * 2.0
		_shared[key] = mesh
	return _shared[key] as SphereMesh


func _box(size: Vector3) -> BoxMesh:
	var key: String = "box %s" % size
	if not _shared.has(key):
		var mesh := BoxMesh.new()
		mesh.size = size
		_shared[key] = mesh
	return _shared[key] as BoxMesh


## The flash's material: drawn with the view-model shader over your own gun, or plain for others'.
func _flash_material(own: bool) -> Material:
	var col := Color(1.0, 0.85, 0.3)
	var key: String = "flash own" if own else "flash"
	if not _shared.has(key):
		if own:
			var base := StandardMaterial3D.new()
			base.albedo_color = col
			base.emission_enabled = true
			base.emission = col
			base.emission_energy_multiplier = 2.0
			_shared[key] = ViewModel.view_material(base)
		else:
			_shared[key] = _unshaded(col)
	return _shared[key] as Material


func _shared_unshaded(col: Color) -> StandardMaterial3D:
	var key: String = "unshaded %s" % col
	if not _shared.has(key):
		_shared[key] = _unshaded(col)
	return _shared[key] as StandardMaterial3D


func _unshaded(col: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = col
	return mat
