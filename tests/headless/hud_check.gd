extends MoveTestBase
## Combat HUD: health bar, ammo and reload bar, hit marker and damage numbers, kill feed,
## damage-direction indicator and the crosshair gap. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/hud_check.tscn

var _hud: PlayerHud
var _combat: Combat


func _ready() -> void:
	await _setup()
	_combat = Combat.new()
	add_child(_combat)
	_hud = (load("res://ui/player_hud.tscn") as PackedScene).instantiate() as PlayerHud
	add_child(_hud)
	_hud.combat = _combat
	await _place(Vector3(0, 0.05, 60))
	_hud.bind(_p)
	await get_tree().process_frame
	await _health_bar()
	await _ammo_and_reload()
	await _hit_marker_and_numbers()
	_kill_feed()
	_indicator()
	await _crosshair()
	await _rebind_after_free()
	_mouse_filters(_hud)
	_finish()


func _health_bar() -> void:
	_p.health.apply(40.0, 100.0)
	await get_tree().process_frame
	var h: HealthAmmo = _hud.health_ammo
	_check(is_equal_approx(h.health_bar.value, 40.0) and is_equal_approx(h.health_bar.max_value, 100.0), "Health.changed sets the bar (%s/%s)" % [h.health_bar.value, h.health_bar.max_value])
	_check("40" in h.hp_label.text, "health text shows 40 (%s)" % h.hp_label.text)


func _ammo_and_reload() -> void:
	var w: PlayerWeapon = _p.weapon
	var h: HealthAmmo = _hud.health_ammo
	w.ammo = 7
	w.reloading = 0.0
	await get_tree().process_frame
	_check(h.ammo_label.text == "7", "ammo counter follows the weapon (%s)" % h.ammo_label.text)
	_check(not h.reload_bar.visible, "reload bar hidden when not reloading")
	w.reloading = w.reload_time() * 0.5
	await get_tree().process_frame
	_check(h.reload_bar.visible and absf(h.reload_bar.value - 0.5) < 0.01, "reload bar half full (%s)" % h.reload_bar.value)
	w.reloading = 0.0


func _hit_marker_and_numbers() -> void:
	var m: HitMarker = _hud.hit_marker
	var n: DamageNumbers = _hud.damage_numbers
	_check(not m.is_active() and n.count() == 0, "nothing shown before a hit")
	_combat.hit_confirmed.emit(2, 25.0, false, false)
	_check(m.is_active() and not m.head, "hit shows the marker, body variant")
	_check(n.count() == 1, "one damage number (%d)" % n.count())
	_combat.hit_confirmed.emit(2, 80.0, true, false)
	_check(m.is_active() and m.head, "headshot shows the head variant")
	_check(n.count() == 2, "second hit, second number (%d)" % n.count())
	_combat.hit_confirmed.emit(2, 80.0, false, true)
	_check(m.kill, "kill flag reaches the marker")


func _kill_feed() -> void:
	var f: KillFeed = _hud.kill_feed
	_combat.kill_feed.emit(3, 4, "ar", false)
	_check(f.row_count() == 1, "kill adds a row")
	_check("Player 3" in f.row_text(0) and "Player 4" in f.row_text(0), "row names killer and victim (%s)" % f.row_text(0))
	for i: int in 7:
		_combat.kill_feed.emit(5 + i, 4, "ar", i == 6)
	_check(f.row_count() == KillFeed.MAX_ROWS, "rows past %d drop off (%d)" % [KillFeed.MAX_ROWS, f.row_count()])
	_check("Player 11" in f.row_text(f.row_count() - 1), "newest row is last (%s)" % f.row_text(f.row_count() - 1))


func _indicator() -> void:
	var d: DamageIndicator = _hud.damage_indicator
	var at: Vector3 = _p.global_position
	_combat.damaged_me.emit(10.0, at + Vector3(0, 0, -10))
	_check(absf(angle_difference(d.last_angle, -PI * 0.5)) < 0.01, "hit from the front points up (%.2f)" % d.last_angle)
	_combat.damaged_me.emit(10.0, at + Vector3(10, 0, 0))
	_check(absf(angle_difference(d.last_angle, 0.0)) < 0.01, "hit from the right points right (%.2f)" % d.last_angle)
	_combat.damaged_me.emit(10.0, at + Vector3(0, 0, 10))
	_check(absf(angle_difference(d.last_angle, PI * 0.5)) < 0.01, "hit from behind points down (%.2f)" % d.last_angle)
	_check(d.active_count() >= 1, "arcs are showing")


func _crosshair() -> void:
	var w: PlayerWeapon = _p.weapon
	var x: Crosshair = _hud.crosshair
	w.weapon_id = "ar"
	w.ads_t = 1.0
	await get_tree().process_frame
	var tight: float = x.gap
	w.ads_t = 0.0
	await get_tree().process_frame
	var hip: float = x.gap
	_check(hip > tight, "hip gap %.1f > aimed gap %.1f" % [hip, tight])
	w.weapon_id = "shotgun"
	await get_tree().process_frame
	_check(x.gap > hip, "shotgun cone widens the gap more (%.1f)" % x.gap)
	_check(is_equal_approx(w.spread_deg(), (w.stats() as ShotgunStats).cone * 0.5), "spread_deg is the shotgun's pellet cone")
	w.weapon_id = "ar"


func _rebind_after_free() -> void:
	var old: Player = PLAYER_SCENE.instantiate() as Player
	add_child(old)
	await get_tree().physics_frame
	_hud.bind(old)
	old.free()  # a respawn frees the old Player (and its Health) before the next bind
	_hud.bind(_p)
	await get_tree().process_frame
	_p.health.apply(55.0, 100.0)
	_check(is_equal_approx(_hud.health_ammo.health_bar.value, 55.0), "rebinding after the old player was freed follows the new Health")


func _mouse_filters(n: Node) -> void:
	var bad: Array[String] = []
	_collect_bad(n, bad)
	_check(bad.is_empty(), "every HUD Control ignores the mouse %s" % [bad])


func _collect_bad(n: Node, out: Array[String]) -> void:
	if n is Control and (n as Control).mouse_filter != Control.MOUSE_FILTER_IGNORE:
		out.append(String(n.name))
	for c: Node in n.get_children():
		_collect_bad(c, out)
