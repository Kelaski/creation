@tool
extends McpTestSuite
## Weapons: TagRush's weapon numbers, checked against its .tres files.


func suite_name() -> String:
	return "weapons"


func _approx(actual: float, expected: float, msg: String, eps: float = 0.001) -> void:
	assert_true(absf(actual - expected) <= eps, "%s: got %f, expected %f" % [msg, actual, expected])


func test_order_and_rechamber() -> void:
	assert_eq(Weapons.ORDER, ["ar", "shotgun", "sniper", "gl", "bat"] as Array[String])
	assert_eq(Weapons.RECHAMBER, ["shotgun", "sniper", "gl"] as Array[String])


func test_ar_values() -> void:
	var w: RifleStats = Weapons.of("ar") as RifleStats
	assert_true(w != null, "ar is RifleStats")
	_approx(w.body, 20.0, "body")
	_approx(w.head, 25.0, "head")
	_approx(w.falloff, 25.0, "falloff")
	_approx(w.body_far, 15.0, "body_far")
	_approx(w.head_far, 20.0, "head_far")
	assert_eq(w.mag, 20)
	_approx(w.rps, 9.5, "rps")
	_approx(w.reload, 2.2, "reload")
	_approx(w.max_hp, 100.0, "max_hp")
	_approx(w.max_damage, 25.0, "max_damage")


func test_shotgun_values() -> void:
	var w: ShotgunStats = Weapons.of("shotgun") as ShotgunStats
	assert_true(w != null, "shotgun is ShotgunStats")
	assert_eq(w.pellets, 13)
	_approx(w.cone, 12.0, "cone")
	_approx(w.pellet_near, 15.0, "near")
	_approx(w.pellet_mid, 10.5, "mid")
	_approx(w.pellet_far, 6.0, "far")
	_approx(w.pellet_near_dist, 10.0, "near_dist")
	_approx(w.pellet_mid_dist, 15.0, "mid_dist")
	assert_eq(w.mag, 6)
	_approx(w.rps, 1.0, "rps")
	_approx(w.reload_per_round, 0.8, "reload_per_round")
	_approx(w.max_damage, 195.0, "max_damage")
	_approx(w.max_hp, 100.0, "max_hp")


func test_sniper_values() -> void:
	var w: SniperStats = Weapons.of("sniper") as SniperStats
	assert_true(w != null, "sniper is SniperStats")
	_approx(w.dmg, 100.0, "dmg")
	_approx(w.dmg_low, 90.0, "dmg_low")
	_approx(w.dmg_head, 150.0, "dmg_head")
	assert_eq(w.mag, 1)
	_approx(w.rps, 0.4, "rps")
	_approx(w.reload, 2.5, "reload")
	_approx(w.max_damage, 150.0, "max_damage")
	_approx(w.max_hp, 100.0, "max_hp")


func test_launcher_values() -> void:
	var w: LauncherStats = Weapons.of("gl") as LauncherStats
	assert_true(w != null, "gl is LauncherStats")
	_approx(w.dmg, 75.0, "dmg")
	_approx(w.launch_speed, 25.0, "launch_speed")
	_approx(w.shooter_speed_scale, 1.0, "shooter_speed_scale")
	_approx(w.grenade_gravity, 9.8, "gravity")
	_approx(w.proximity_radius, 0.5, "proximity")
	_approx(w.blast_radius, 2.25, "blast")
	_approx(w.knockback_speed, 12.0, "knockback")
	_approx(w.knockback_lift, 4.48, "lift")
	_approx(w.self_knockback, 0.5, "self_knockback")
	_approx(w.max_life, 6.0, "max_life")
	assert_eq(w.mag, 4)
	_approx(w.rps, 1.67, "rps")
	_approx(w.reload_per_round, 1.2, "reload_per_round")
	_approx(w.max_damage, 100.0, "max_damage")
	_approx(w.max_hp, 100.0, "max_hp")


func test_bat_values() -> void:
	var w: BatStats = Weapons.of("bat") as BatStats
	assert_true(w != null, "bat is BatStats")
	_approx(w.dmg, 25.0, "dmg")
	_approx(w.max_damage, 300.0, "max_damage")
	_approx(w.reach, 1.0, "reach")
	_approx(w.box_width, 0.5, "box_width")
	_approx(w.box_height, 0.5, "box_height")
	_approx(w.swing_time, 0.25, "swing_time")
	_approx(w.swing_cooldown, 1.25, "swing_cooldown")
	_approx(w.boost, 5.0, "boost")
	_approx(w.boost_cap, 15.0, "boost_cap")
	_approx(w.dmg_speed_min, 12.0, "dmg_speed_min")
	_approx(w.dmg_per_mps, 12.5, "dmg_per_mps")
	_approx(w.max_hp, 100.0, "max_hp")
	_approx(w.speed_mult, 1.0, "speed_mult")
	_approx(w.thrown_damage, 70.0, "thrown_damage")


func test_max_hp_and_damage_helpers() -> void:
	_approx(Weapons.max_hp("bat"), 100.0, "bat hp")
	_approx(Weapons.max_hp("ar"), 100.0, "ar hp")
	_approx(Weapons.max_hp("nope"), 100.0, "default hp")
	_approx(Weapons.max_damage("sniper"), 150.0, "sniper max")
	_approx(Weapons.max_damage("thrown"), (Weapons.of("bat") as BatStats).thrown_damage, "thrown")
	_approx(Weapons.max_damage("nope"), 50.0, "default max")


func test_bat_damage() -> void:
	var bat: BatStats = Weapons.of("bat") as BatStats
	_approx(Weapons.bat_damage(0.0), bat.dmg, "standing")
	_approx(Weapons.bat_damage(12.0), bat.dmg, "at the threshold")
	_approx(Weapons.bat_damage(15.0), 62.5, "15 m/s")
	_approx(Weapons.bat_damage(18.0), 100.0, "18 m/s")
	_approx(Weapons.bat_damage(30.0), 250.0, "30 m/s")
	_approx(Weapons.bat_damage(100.0), bat.max_damage, "capped")


func test_shotgun_pellet_tiers() -> void:
	_approx(Weapons.shotgun_pellet_damage(10.0), 15.0, "near edge")
	_approx(Weapons.shotgun_pellet_damage(0.0), 15.0, "point blank")
	_approx(Weapons.shotgun_pellet_damage(10.01), 10.5, "just past near")
	_approx(Weapons.shotgun_pellet_damage(15.0), 10.5, "mid edge")
	_approx(Weapons.shotgun_pellet_damage(15.01), 6.0, "far")


func test_grenade_speed_and_names() -> void:
	_approx(Weapons.grenade_speed(0.0), 25.0, "standing")
	_approx(Weapons.grenade_speed(7.0), 32.0, "moving")
	assert_eq(Weapons.display_name("ar"), "Assault Rifle")
	assert_eq(Weapons.display_name("bat"), "Spiked Bat")
	assert_eq(Weapons.display_name("thrown"), "Thrown Gun")
	assert_eq(Weapons.display_name("stuck"), "Stuck in a Wall")
	assert_eq(Weapons.display_name("zzz"), "zzz")
