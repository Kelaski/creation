extends MoveTestBase
## Every weapon kills in its own way (docs/decisions/2026-12-17-body-animations.md), on an offline host:
## a sniper headshot blows the head up and the body sways before it drops, a body shot cuts it in two, a
## shotgun up close and a grenade leave only bits, from far a limb comes off, a rifle shakes the body, and
## the bat sends it flying until a wall stops it, or takes the head off.

const SPOT: Vector3 = Vector3(50, 0.05, 80)

var _combat: Combat
var _victim: Player
var _id: int = 0
var _bursts: int = 0


func _ready() -> void:
	await _setup(120.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_victim = PLAYER_SCENE.instantiate() as Player
	_victim.name = "2"
	add_child(_victim)
	_victim.input.set_multiplayer_authority(2)
	_victim.visuals.set_color(Color.ORANGE)
	_combat.register(_victim)
	_check(_victim.visuals.skin().has_meta(&"burned"), "a new player's burned skin is ready before any grenade")
	_id = _combat.id_of(_victim)
	_combat.ragdolls.burst.connect(func(_v: int, _at: Vector3) -> void: _bursts += 1)
	await _sniper_head()
	await _sniper_body()
	await _shotgun()
	await _launcher()
	await _rifle()
	await _bat()
	await _censored()
	_finish()


## Blood censored: the same deaths, with every drop, stain and cut end white.
func _censored() -> void:
	var gore: Gore = _combat.ragdolls.gore
	for s: Array in gore._splats:  # the earlier deaths' stains would fade while this counts
		(s[0] as Decal).free()
	gore._splats.clear()
	await _again(8.0)
	_combat._kill(_id, _combat.id_of(_p), "sniper", true)
	await _frames(20)
	_check(_colors() == [true, true], "blood is red by default")
	var splats: int = gore.splat_count()
	GameSettings.censor_blood = true
	await _frames(2)
	_check(_colors() == [false, false], "censored mid-death: what is already there turns white")
	_check(splats > 0 and gore.splat_count() >= splats and gore.drop_count() > 0, "...and stays (%d stains, %d drops)" % [gore.splat_count(), gore.drop_count()])
	await _again(5.0)
	_combat._kill(_id, _combat.id_of(_p), "shotgun", false)
	await _frames(20)
	_check(_colors() == [false, false] and gore.drop_count() > 100, "the next death is white too, with as much of it (%d)" % gore.drop_count())
	GameSettings.censor_blood = false
	await _frames(2)
	_check(_colors() == [true, true], "turned back off: red again")


## Whether the drops and cut ends are red, and whether the stains all are; white is anything pale and even.
func _colors() -> Array[bool]:
	var out: Array[bool] = []
	var stains: Array[Color] = []
	for s: Array in _combat.ragdolls.gore._splats:
		var d := s[0] as Decal
		stains.append(d.modulate * d.texture_albedo.get_image().get_pixel(Gore.SPLAT_PX / 2, Gore.SPLAT_PX / 2))
	for group: Array in [[Gore._red.albedo_color], stains]:
		var red: int = 0
		var white: int = 0
		for c: Color in group:
			red += int(c.r > c.g * 5.0)
			white += int(minf(minf(c.r, c.g), c.b) > 0.6)
		_check(group.size() > 0 and (red == group.size() or white == group.size()), "all of one color (%d red, %d white of %d)" % [red, white, group.size()])
		out.append(red > 0)
	return out


## The victim alive again `away` m ahead of you, you aiming `pitch` at them; all old gore gone.
func _again(away: float, pitch: float = 0.0) -> void:
	for p: Gore.Piece in _combat.ragdolls.gore._pieces:
		p.node.free()
	_combat.ragdolls.gore._pieces.clear()
	_combat.ragdolls.gore._drops.clear()
	for id: int in _combat.ragdolls._all.keys():
		_combat.ragdolls._remove(id)
	await _place(SPOT)
	_combat._dead.erase(_id)
	_combat._ev_respawned(_id, SPOT + Vector3(0, 0, -away), NetworkTime.tick, 100.0, "t%d" % randi())
	_combat._hp[_id] = 100.0
	await _frames(30)
	_victim.life.alive = true
	_victim.global_position = SPOT + Vector3(0, 0, -away)
	_victim.velocity = Vector3.ZERO
	_victim.motor.contact_floor = true
	_p.motor.pitch = pitch
	_bursts = 0
	await _frames(5)


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame


func _body() -> Ragdoll:
	return _combat.ragdolls.body_of(_id)


func _pieces() -> int:
	return _combat.ragdolls.gore.piece_count()


func _sniper_head() -> void:
	await _again(8.0)
	_combat.hurt(_id, 1, 1000.0, true, "sniper", true)
	var b: Ragdoll = _body()
	_check(b != null and not b.bodies.has(&"head"), "a sniper headshot: the body has no head")
	if b == null:
		return
	_check(_pieces() >= 7, "...it flew apart in chunks, eyes too (%d pieces)" % _pieces())
	var drops: int = _combat.ragdolls.gore.drop_count()
	var up: float = b.center().y
	await _frames(36)
	_check(b.center().y > up - 0.15, "...the body still stands after 0.6 s (%.2f from %.2f)" % [b.center().y, up])
	_check(drops > 10, "...with blood (%d drops)" % drops)
	await _frames(84)
	_check(b.center().y < up - 0.5, "...and has dropped by 2 s (%.2f)" % b.center().y)
	var before: int = _pieces()
	await _frames(40)
	_check(_bursts == 1 and _body() == null, "...it bursts after 2.5 s")
	_check(_pieces() == before + 6, "...into what was left of it: no second head (%d more)" % (_pieces() - before))


func _sniper_body() -> void:
	await _again(8.0)
	_combat.hurt(_id, 1, 1000.0, false, "sniper")
	var low: Ragdoll = _body()
	var top: Ragdoll = _combat.ragdolls.body_of(-_id)
	_check(low != null and top != null, "a sniper body shot: two halves")
	if low == null or top == null:
		return
	_check(low.bodies.has(&"thigh_r") and not low.bodies.has(&"chest") and top.bodies.has(&"chest") and not top.bodies.has(&"hips"), "...the legs, and the rest")
	await _frames(2)
	_check(top.drawn(&"chest").distance_to(top.bodies[&"chest"].global_position) < 0.35, "...the top half is drawn where it is (%.2f m off)" % top.drawn(&"chest").distance_to(top.bodies[&"chest"].global_position))
	await _frames(60)
	_check(top.bodies[&"chest"].global_position.distance_to(low.bodies[&"hips"].global_position) > 1.2, "...they fly apart (%.1f m)" % top.bodies[&"chest"].global_position.distance_to(low.bodies[&"hips"].global_position))
	await _frames(100)
	_check(_bursts == 1 and _pieces() == 7, "...and burst into the 7 pieces between them (%d)" % _pieces())


func _shotgun() -> void:
	await _again(5.0)
	seed(1)  # the same dice every run: a dozen pieces thrown at random can average out anywhere
	_combat.hurt(_id, 1, 1000.0, false, "shotgun")
	_check(_body() == null and _bursts == 1, "a shotgun up close: no body, it bursts at once")
	_check(_pieces() >= 12, "...into bits (%d)" % _pieces())
	var mean := Vector3.ZERO
	for p: Gore.Piece in _combat.ragdolls.gore._pieces:
		mean += p.velocity / _pieces()
	_check(mean.z < -2.0, "...sprayed away from the shooter (%s)" % mean)
	await _again(20.0)
	_combat.hurt(_id, 1, 1000.0, false, "shotgun")
	_check(_body() != null and _pieces() == 1, "a shotgun from far: one limb off (%d)" % _pieces())
	if _body() != null:
		_check(_body().bodies.size() == Ragdoll.PARTS.size() - 3, "...and the body without it (%d parts)" % _body().bodies.size())
		await _frames(40)
		_check(_body().center().z < SPOT.z - 20.5, "...thrown back")


func _launcher() -> void:
	await _again(8.0)
	_combat.ragdolls.blast_at = _victim.global_position + Vector3(1.0, 0.0, 0.0)
	seed(1)  # as for the shotgun
	_combat.hurt(_id, 1, 1000.0, false, "gl")
	_check(_body() == null and _bursts == 1 and _pieces() >= 12, "a grenade: only bits (%d)" % _pieces())
	var mean := Vector3.ZERO
	for p: Gore.Piece in _combat.ragdolls.gore._pieces:
		mean += p.velocity / _pieces()
	_check(mean.y > 4.0 and mean.x < -0.5, "...thrown high, away from the blast (%s)" % mean)
	var gore: Gore = _combat.ragdolls.gore
	var burned: Array[Material] = _scorched()
	_check(burned.size() > 1 and burned.size() <= 3 and not _victim.visuals.skin() in burned, "...burned in a few shades (%d)" % burned.size())
	# All of the skin's shades: one grenade's pieces pick among them at random, and can miss one.
	var shades: Array[BaseMaterial3D] = Gore.burned(_victim.visuals.skin() as BaseMaterial3D).duplicate()
	_check(burned.all(func(m: Material) -> bool: return m in shades), "...the ones kept for this player's skin")
	_check(gore.find_children("*", "MeshInstance3D", true, false).all(func(m: MeshInstance3D) -> bool: return m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF), "no flying piece casts a shadow")
	_check(gore.find_children("*", "Skeleton3D", true, false).size() == 1, "one body's bits share one frozen pose (%d)" % gore.find_children("*", "Skeleton3D", true, false).size())
	await _again(8.0)
	_combat.hurt(_id, 1, 1000.0, false, "gl")
	_check(_scorched().all(func(m: Material) -> bool: return m in shades), "the next grenade makes no new materials")


## The different skins on the flying pieces.
func _scorched() -> Array[Material]:
	var out: Array[Material] = []
	for p: Gore.Piece in _combat.ragdolls.gore._pieces:
		for n: Node in p.node.find_children("*", "MeshInstance3D", true, false):
			var m: Material = (n as MeshInstance3D).get_surface_override_material(0)
			if not m in out:
				out.append(m)
	return out


func _rifle() -> void:
	await _again(8.0)
	_combat.hurt(_id, 1, 1000.0, false, "ar")
	var b: Ragdoll = _body()
	_check(b != null and _pieces() == 1, "the rifle: the limb that was hit comes off (%d)" % _pieces())
	if b == null:
		return
	var up: float = b.center().y
	await _frames(14)
	_check(b.center().y > up - 0.15, "...the body shakes on its feet (%.2f from %.2f)" % [b.center().y, up])
	await _frames(70)
	_check(b.center().y < up - 0.5, "...then drops (%.2f)" % b.center().y)


func _bat() -> void:
	await _again(1.5, -0.45)
	_combat.hurt(_id, 1, 1000.0, false, "bat")
	var b: Ragdoll = _body()
	_check(b != null and _pieces() == 0, "the bat to the body: it stays whole")
	if b != null:
		await _frames(20)
		_check(b.center().z < SPOT.z - 5.0, "...and is sent flying (%.1f m)" % (SPOT.z - 1.5 - b.center().z))
	await _again(1.5, -0.45)
	var wall := StaticBody3D.new()
	wall.collision_layer = Motor.L_WALL
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(20, 20, 0.5)
	shape.shape = box
	wall.add_child(shape)
	add_child(wall)
	wall.global_position = SPOT + Vector3(0, 0, -8)
	await _frames(3)
	_combat.hurt(_id, 1, 1000.0, false, "bat")
	await _frames(45)
	_check(_bursts == 1 and _body() == null, "...and splatters on the first wall")
	wall.queue_free()
	await _again(1.5, 0.0)
	_combat.hurt(_id, 1, 1000.0, false, "bat")
	_check(_body() != null and not _body().bodies.has(&"head") and _pieces() == 1, "the bat to the head: it flies off whole (%d)" % _pieces())
