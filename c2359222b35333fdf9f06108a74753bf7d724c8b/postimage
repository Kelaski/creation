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
	await _reload_ring()
	await _scope_dot()
	_hands_take_your_color()
	await _ability_bar()
	await _rebind_after_free()
	await _tag_hud()
	await _ffa_bar()
	await _scoreboard()
	await _name_tags()
	await _bubble_vignette()
	await _death_screen()
	await _minimap()
	await _sizes()
	await _still_overlay()
	_mouse_filters(_hud)
	_finish()


func _health_bar() -> void:
	_p.health.apply(40.0, 100.0)
	await get_tree().process_frame
	var h: HealthAmmo = _hud.health_ammo
	_check(is_equal_approx(h.health_fraction(), 0.4), "Health.changed sets the bar (%s)" % h.health_fraction())
	_check(h.hp_text() == "40", "health text shows 40 (%s)" % h.hp_text())
	_check(not h.is_low(), "40 of 100 is not low health")
	_p.health.apply(20.0, 100.0)
	_check(h.is_low(), "20 of 100 is low health: the bar goes red")
	_p.health.apply(40.0, 100.0)
	# One bar at the bottom middle, about a quarter of the screen wide (docs/decisions/2026-12-13-hud-ui-direction.md).
	var r: Rect2 = h.get_global_rect()
	var screen: Vector2 = h.get_viewport_rect().size
	_check(absf(r.get_center().x - screen.x * 0.5) < 1.0 and r.end.y > screen.y - 60.0, "the bar is at the bottom middle (%s of %s)" % [r, screen])
	_check(absf(r.size.x * 1.2 - 500.0) < 1.0, "the bar is 500 px wide at 1080p (%.0f)" % (r.size.x * 1.2))
	var slot: Rect2 = _hud.ability_bar.slot_rect()
	slot.position += _hud.ability_bar.global_position
	_check(slot.get_center().distance_to(r.get_center()) < 1.0, "the ability's slot is in the middle of the bar (%s, %s)" % [slot.get_center(), r.get_center()])


func _ammo_and_reload() -> void:
	var w: PlayerWeapon = _p.weapon
	var h: HealthAmmo = _hud.health_ammo
	w.ammo = 7
	w.reloading = 0.0
	await get_tree().process_frame
	_check(h.ammo_text() == "7" and h.mag_text() == "/ %d" % w.stats().mag, "ammo counter follows the weapon (%s %s)" % [h.ammo_text(), h.mag_text()])
	_check(h.weapon_text() == Weapons.display_name(w.weapon_id).to_upper(), "the weapon's name is in the bar (%s)" % h.weapon_text())
	_check(h.reload_fraction() < 0.0, "no reload fill when not reloading")
	w.reloading = w.reload_time() * 0.5
	await get_tree().process_frame
	_check(absf(h.reload_fraction() - 0.5) < 0.01, "reload fill half way (%s)" % h.reload_fraction())
	w.reloading = 0.0
	var was: String = w.weapon_id
	w.weapon_id = "bat"
	await get_tree().process_frame
	_check(h.ammo_text() == "" and h.weapon_text() != "", "the bat shows its name and no count")
	w.weapon_id = was
	for id: String in Loadout.weapons():  # every gun's name fits left of its count
		w.weapon_id = id
		w.refill()
		await get_tree().process_frame
		_check(h.weapon_name_fits(), "%s fits in the bar" % h.weapon_text())
	w.weapon_id = was
	w.refill()


func _hit_marker_and_numbers() -> void:
	var m: HitMarker = _hud.hit_marker
	var n: DamageNumbers = _hud.damage_numbers
	_check(not m.is_active() and n.count() == 0, "nothing shown before a hit")
	_combat.hit_confirmed.emit(2, 25.0, false, false)
	_check(m.is_active() and not m.head, "hit shows the marker, body variant")
	_check(is_zero_approx(_hud.health_ammo.kill_flash()), "a hit doesn't flash the bar")
	_check(n.count() == 1, "one damage number (%d)" % n.count())
	var body_px: int = (n.get_child(0) as Label).get_theme_font_size(&"font_size")
	_check(body_px == 9, "damage numbers: small by default, 125%% of 7 px (%d)" % body_px)
	_combat.hit_confirmed.emit(2, 80.0, true, false)
	_check(m.is_active() and m.head, "headshot shows the head variant")
	_check(n.count() == 2, "second hit, second number (%d)" % n.count())
	var head_px: int = (n.get_child(1) as Label).get_theme_font_size(&"font_size")
	_check(head_px > body_px and head_px <= 10, "a headshot's is a little bigger (%d)" % head_px)
	_combat.hit_confirmed.emit(2, 80.0, false, true)
	_check(m.kill, "kill flag reaches the marker")
	_check(_hud.health_ammo.kill_flash() > 0.0 and _hud.ability_bar.passive_pop() > 0.0, "a kill flashes the bar's edge and pops the passive's count")
	# The HUD tab's size slider, applied to the very next number.
	GameSettings.set_value(&"damage_number_size", 3.0)
	_combat.hit_confirmed.emit(2, 25.0, false, false)
	var big: Label = n.get_child(n.count() - 1) as Label
	_check(big.get_theme_font_size(&"font_size") == 21, "size 300%% draws it at 3 times 7 px (%d)" % big.get_theme_font_size(&"font_size"))
	_check(big.get_theme_constant(&"outline_size") == 6, "and its outline with it (%d)" % big.get_theme_constant(&"outline_size"))
	GameSettings.set_value(&"damage_number_size", 99.0)
	_check(is_equal_approx(GameSettings.damage_number_size, GameSettings.DAMAGE_NUMBER_SIZE_MAX), "clamped to the slider's range")
	GameSettings.reset()
	_check(is_equal_approx(GameSettings.damage_number_size, 1.25), "reset: back to 125%")


func _kill_feed() -> void:
	var f: KillFeed = _hud.kill_feed
	_combat.kill_feed.emit(3, 4, "ar", false)
	_check(f.row_count() == 1, "kill adds a row")
	_check("Player 3" in f.row_text(0) and "Player 4" in f.row_text(0), "row names killer and victim (%s)" % f.row_text(0))
	for i: int in 7:
		_combat.kill_feed.emit(5 + i, 4, "ar", i == 6)
	_check(f.row_count() == KillFeed.MAX_ROWS, "rows past %d drop off (%d)" % [KillFeed.MAX_ROWS, f.row_count()])
	_check("Player 11" in f.row_text(f.row_count() - 1), "newest row is last (%s)" % f.row_text(f.row_count() - 1))
	_combat.kill_feed.emit(0, 4, ScrapyardMatch.robot_weapon(&"heavy"), false)
	var robot_row: String = f.row_text(f.row_count() - 1)
	_check(robot_row.begins_with("Heavy robot") and robot_row.ends_with("Player 4") and not "[" in robot_row,
			"Scrapyard: the robot kind killed the player (%s)" % robot_row)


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
	# Aiming down the sights replaces the crosshair; it is back at hip, mid-reload and on the bat.
	w.ads_t = 1.0
	await get_tree().process_frame
	_check(not x.visible, "aimed: the sights replace the crosshair")
	w.reloading = 1.0
	await get_tree().process_frame
	_check(x.visible, "aimed mid-reload: the crosshair is back")
	w.reloading = 0.0
	w.weapon_id = "bat"
	await get_tree().process_frame
	_check(x.visible, "the bat has no sights: crosshair stays")
	w.weapon_id = "ar"
	w.ads_t = 0.0
	await get_tree().process_frame
	_check(x.visible, "hip: crosshair shown")
	# The crosshair follows the settings at once; a static style ignores spread.
	GameSettings.set_value(&"crosshair_gap", 10.0)
	GameSettings.set_value(&"crosshair_style", Crosshair.Style.STATIC_CROSS)
	await get_tree().process_frame
	await get_tree().process_frame
	_check(is_equal_approx(x.base_gap, 10.0) and is_equal_approx(x.gap, 10.0), "crosshair settings apply at once; a static style ignores spread (%.1f)" % x.gap)
	GameSettings.reset_crosshair()
	await get_tree().process_frame


## The optional ring round the crosshair: off by default, fills over a reload or a re-chamber.
func _reload_ring() -> void:
	var w: PlayerWeapon = _p.weapon
	var ring: ReloadRing = _hud.reload_ring
	w.weapon_id = "ar"
	w.ads_t = 0.0
	w.fire_cd = 0.0
	w.reloading = w.reload_time() * 0.5
	await get_tree().process_frame
	_check(not GameSettings.crosshair_ring and not ring.visible, "reload ring: off by default")
	GameSettings.set_value(&"crosshair_ring", true)
	await get_tree().process_frame
	_check(ring.visible and absf(ring.progress - 0.5) < 0.02, "reload ring: half round, half way through a reload (%.2f)" % ring.progress)
	_check(ring.radius() > _hud.crosshair.extent(), "...and outside the crosshair (%.1f px, crosshair %.1f)" % [ring.radius(), _hud.crosshair.extent()])
	ring.progress = 0.25
	var filling: Vector2 = ring.lit()
	GameSettings.set_value(&"crosshair_ring_empties", true)
	var emptying: Vector2 = ring.lit()
	_check(is_equal_approx(filling.y - filling.x, TAU * 0.25) and is_equal_approx(emptying.y - emptying.x, TAU * 0.75), "reload ring: fills, or empties when set to")
	w.reloading = 0.0
	w.fire_cd = w.shot_interval() * 0.5
	await get_tree().process_frame
	_check(not ring.visible, "reload ring: nothing between the AR's shots")
	for id: String in Weapons.RECHAMBER:
		w.weapon_id = id
		w.fire_cd = w.shot_interval() * 0.25
		await get_tree().process_frame
		_check(ring.visible and absf(ring.progress - 0.75) < 0.02, "reload ring: the %s re-chambering, three quarters done (%.2f)" % [id, ring.progress])
	w.fire_cd = 0.0
	await get_tree().process_frame
	_check(not ring.visible, "reload ring: gone once the gun is ready")
	w.weapon_id = "ar"
	GameSettings.reset_crosshair()


func _scope_dot() -> void:
	_check(GameSettings.crosshair_scope_dot and _hud.scope.dot_shown(), "scope dot: on by default")
	GameSettings.set_value(&"crosshair_scope_dot", false)
	await get_tree().process_frame
	_check(not _hud.scope.dot_shown(), "scope dot: the setting turns it off")
	GameSettings.reset_crosshair()


## Your first-person hands are the color your body is: your lobby color, or your team's in tag.
func _hands_take_your_color() -> void:
	_p.apply_color()
	_check(_p.view_model.hand_color() == _p.body_color(), "hands: your lobby color (%s)" % _p.view_model.hand_color())
	var was: int = _p.team
	_p.team_colors = true
	for team: int in 2:
		_p.team = team
		_p.apply_color()
		_check(_p.view_model.hand_color() == PlayerColors.TEAM[team], "hands: your team's color in tag (%d)" % team)
	_p.team = was
	_p.team_colors = false
	_p.apply_color()


## The ability bar names both abilities, sweeps the active cooldown with the seconds left,
## goes amber while the ability runs and flashes when it comes back.
func _ability_bar() -> void:
	var bar: AbilityBar = _hud.ability_bar
	var sl: AbilitySlots = _p.slots
	var old_a: Ability = sl.active
	var old_p: Ability = sl.passive
	sl.active = load("res://abilities/active/warp.tres") as Ability
	sl.passive = load("res://abilities/passive/killstreak.tres") as Ability
	sl.active_cd = 0.0
	sl.active_time = 0.0
	sl.streak = 0
	await get_tree().process_frame
	_check(bar.visible and bar.slots == sl and bar.active_text() == "" and is_zero_approx(bar.active_fraction()), "ability bar: bound to the player, active ability ready")
	_check(AbilityBar._id(sl.active) == "warp" and bar.key_text() != "—", "ability bar: knows the ability (%s) and its key (%s)" % [AbilityBar._id(sl.active), bar.key_text()])
	sl.active_cd = sl.active.cd * 0.5
	await get_tree().process_frame
	_check(is_equal_approx(bar.active_fraction(), 0.5) and bar.active_text() == str(ceili(sl.active.cd * 0.5)), "ability bar: half the cooldown left sweeps half (%s s)" % bar.active_text())
	sl.active_cd = 0.4
	_check(bar.active_text() == "0.4", "ability bar: under a second shows tenths (%s)" % bar.active_text())
	sl.active_cd = 0.0
	await get_tree().process_frame
	_check(bar._flash > 0.0, "ability bar: flashes when the ability comes back")
	sl.active_time = 1.0
	_check(bar.is_running(), "ability bar: a running ability shows as running")
	sl.active_time = 0.0
	sl.streak = 3
	_check(bar.passive_text() == "x3", "ability bar: Killstreak shows its stacks (%s)" % bar.passive_text())
	sl.streak = 0
	sl.active_use_count += 1
	await get_tree().process_frame
	_check(bar.press_amount() > 0.0, "ability bar: a use pushes the slot in")
	for i: int in 10:
		await get_tree().process_frame
	_check(is_zero_approx(bar.press_amount()), "ability bar: the slot springs back")
	sl.active = load("res://abilities/active/uav.tres") as Ability
	_check(not bar.uav_active(), "ability bar: no UAV waves before it's used")
	sl.uav_t = 3.0
	_check(bar.uav_active(), "ability bar: UAV counts as going while its reveal runs")
	sl.uav_pulse_count += 1
	await get_tree().process_frame
	_check(bar.wave_count() == 1, "ability bar: using UAV sends one wave out (%d)" % bar.wave_count())
	bar.press_key()
	await get_tree().process_frame
	_check(is_zero_approx(bar.press_amount()) and is_zero_approx(bar.shake_left()), "ability bar: pressing while UAV is going neither pushes nor shakes")
	sl.uav_t = 0.0
	for i: int in 70:
		await get_tree().process_frame
	_check(bar.wave_count() == 0, "ability bar: the wave fades out")
	sl.active_cd = 5.0
	bar.press_key()
	_check(bar.shake_left() > 0.0, "ability bar: pressing while cooling shakes the slot")
	sl.active_cd = 0.0
	sl.active = load("res://abilities/active/interlink.tres") as Ability
	sl.link_on = true
	_check(bar.tethered() and not bar.uav_active(), "ability bar: Interlink shows the tether while linked")
	await get_tree().process_frame  # draws the tether once
	sl.link_on = false
	_check(not bar.tethered(), "ability bar: no tether once the link breaks")
	for id: String in Loadout.actives():
		_check(id == "" or AbilityIcon.of(id) != null, "ability bar: %s has its own icon" % id)
	_duration_fill(bar, sl)
	sl.active = old_a
	sl.passive = old_p


## Abilities with a duration show an orange band in the slot that empties while they run; the
## cooldown's dark band starts once it is up.
func _duration_fill(bar: AbilityBar, sl: AbilitySlots) -> void:
	var hider := load("res://abilities/active/hider.tres") as HiderAbility
	sl.active = hider
	sl.invis_t = 0.0
	_check(bar.duration_fraction() < 0.0, "ability bar: no duration fill while Hider is off")
	sl.invis_t = hider.time * 0.75
	_check(is_equal_approx(bar.duration_fraction(), 0.25), "ability bar: a quarter through Hider fills a quarter (%.2f)" % bar.duration_fraction())
	sl.invis_t = 0.0
	var bubble := load("res://abilities/active/bubble.tres") as BubbleAbility
	sl.active = bubble
	sl.bubble_t = bubble.time * 0.5
	_check(is_equal_approx(bar.duration_fraction(), 0.5), "ability bar: half through Bubble fills half (%.2f)" % bar.duration_fraction())
	sl.bubble_t = 0.0
	var phantom := load("res://abilities/active/phantom.tres") as PhantomAbility
	sl.active = phantom
	sl.phasing = phantom.time * 0.25
	_check(is_equal_approx(bar.duration_fraction(), 0.75), "ability bar: Phantom fills as it runs (%.2f)" % bar.duration_fraction())
	sl.phasing = 0.0
	var uav := load("res://abilities/active/uav.tres") as UavAbility
	sl.active = uav
	sl.uav_t = uav.duration
	_check(is_zero_approx(bar.duration_fraction()), "ability bar: UAV just used is empty (%.2f)" % bar.duration_fraction())
	sl.uav_t = uav.duration * 0.25
	_check(is_equal_approx(bar.duration_fraction(), 0.75), "ability bar: UAV three quarters through fills three quarters (%.2f)" % bar.duration_fraction())
	sl.uav_t = 0.0
	_check(bar.duration_fraction() < 0.0, "ability bar: no UAV fill once it is over")
	var grapple := load("res://abilities/active/grapple.tres") as GrappleAbility
	sl.active = grapple
	sl.grapple_state = AbilitySlots.GrappleState.ATTACHED
	sl.grapple_t = grapple.max_time * 0.5
	_check(is_equal_approx(bar.duration_fraction(), 0.5), "ability bar: Grapple fills as the rope time runs (%.2f)" % bar.duration_fraction())
	sl.grapple_state = AbilitySlots.GrappleState.NONE
	sl.active = load("res://abilities/active/interlink.tres") as Ability
	sl.link_on = true
	_check(is_equal_approx(bar.duration_fraction(), 1.0), "ability bar: a link (no time limit) shows full")
	sl.link_on = false
	sl.active = hider
	_check(is_zero_approx(bar.time_left_fraction()), "ability bar: no band while nothing runs")
	sl.invis_t = hider.time * 0.75
	_check(is_equal_approx(bar.time_left_fraction(), 0.75), "ability bar: the band empties with the time left (%.2f)" % bar.time_left_fraction())
	sl.invis_t = 0.0
	sl.active = load("res://abilities/active/interlink.tres") as Ability
	sl.link_on = true
	_check(is_equal_approx(bar.time_left_fraction(), 1.0), "ability bar: a link (no time limit) keeps it full")
	sl.link_on = false


## Your own Bubble up: a soft vignette round the screen in the bubble's color, flashing on a hit.
func _bubble_vignette() -> void:
	var v: BubbleVignette = _hud.bubble_vignette
	_p.slots.bubble_t = 0.0
	await get_tree().process_frame
	_check(not v.visible, "no bubble vignette without a bubble")
	_p.slots.bubble_t = 2.0
	for i: int in 30:
		await get_tree().process_frame
	_check(v.visible and v.strength() > 0.9, "your bubble up: the vignette shows (%.2f)" % v.strength())
	var c: Color = v.color()
	_check(Color(c, 1.0).is_equal_approx(Color(PlayerVisuals.BUBBLE_COLOR, 1.0)), "the vignette is the bubble's color (%s)" % c)
	_p.slots.bubble_t = 0.0
	for i: int in 60:
		await get_tree().process_frame
	_check(not v.visible, "bubble gone: the vignette fades away")


## Your death: who killed you and with what, their health then, the respawn countdown, a red
## vignette and the loadout key; gone once you're back.
func _death_screen() -> void:
	var ds: DeathScreen = _hud.death_screen
	var me: int = _combat.id_of(_p)
	_check(ds != null and not ds.visible, "no death screen while alive")
	_combat.died.emit({"victim": me + 5, "killer": me, "weapon": "rifle", "head": false, "respawn": 3.0, "killer_hp": 50.0, "killer_max": 100.0})
	await get_tree().process_frame
	_check(not ds.visible, "someone else's death shows nothing")
	_combat.died.emit({"victim": me, "killer": 7, "weapon": "shotgun", "head": true, "respawn": 0.6, "killer_hp": 41.6, "killer_max": 150.0})
	await get_tree().process_frame
	_check(ds.visible, "your death shows the death screen")
	_check(ds.killer_text().contains(PlayerNames.display_name(7)) and ds.killer_text().contains(Weapons.display_name("shotgun")),
			"who killed you and with what (%s)" % ds.killer_text())
	_check(ds.killer_text().to_lower().contains("head"), "a headshot says so (%s)" % ds.killer_text())
	_check(ds.health_text().contains("42") and ds.health_text().contains("150"), "the killer's health then (%s)" % ds.health_text())
	_check(ds.timer_text().contains("0.6") or ds.timer_text().contains("0.5"), "the respawn countdown (%s)" % ds.timer_text())
	_check(ds.hint_text().contains(GameSettings.binding_text(&"loadout")), "the loadout key, as bound (%s)" % ds.hint_text())
	var red: Color = ds.vignette_color()
	_check(red.r > 0.6 and red.g < 0.3 and red.b < 0.3, "a red vignette (%s)" % red)
	await get_tree().create_timer(1.1).timeout  # the 0.6 s wait, then the fade
	_check(not ds.visible, "back alive after the wait: the death screen goes")
	_combat.died.emit({"victim": me, "killer": me, "weapon": "", "head": false, "respawn": 0.3, "killer_hp": -1.0, "killer_max": -1.0})
	await get_tree().process_frame
	_check(ds.visible and ds.killer_text().to_lower().contains("yourself") and ds.health_text() == "",
			"killing yourself: no killer and no health (%s / %s)" % [ds.killer_text(), ds.health_text()])
	await get_tree().create_timer(0.8).timeout
	# Scrapyard: out until the wave is cleared, no countdown; it goes once you are back.
	_combat.died.emit({"victim": me, "killer": 0, "weapon": ScrapyardMatch.robot_weapon(&"runner"), "head": false, "respawn": ScrapyardRules.OUT_UNTIL_BREAK_S, "killer_hp": -1.0, "killer_max": -1.0})
	_p.life.alive = false
	await get_tree().create_timer(0.5).timeout
	_check(ds.visible and ds.timer_text() == "Back when the wave is cleared", "Scrapyard: no countdown while out (%s)" % ds.timer_text())
	_check(ds.killer_text() == "Killed by a runner robot", "Scrapyard: says which robot (%s)" % ds.killer_text())
	_p.life.alive = true
	await get_tree().create_timer(0.6).timeout
	_check(not ds.visible, "Scrapyard: back in the break, the death screen goes")


## The minimap, top left: the map turned so the way you face is up, your teammates, the tag, and
## enemies only while your team's UAV shows them.
func _minimap() -> void:
	var mm: Minimap = _hud.minimap
	_check(mm.visible, "the minimap shows")
	var r: Rect2 = mm.get_global_rect()
	_check(r.position.x < 40.0 and r.position.y < 40.0, "the minimap is in the top left (%s)" % r)
	var me := Vector3(10, 0, 10)
	var fwd := Vector3(0, 0, -1)
	var ahead: Vector2 = Minimap.to_map(me, fwd, me + Vector3(0, 0, -5), 2.0)
	_check(ahead.is_equal_approx(Vector2(0, -10)), "a point ahead of you is up on the minimap (%s)" % ahead)
	var right: Vector2 = Minimap.to_map(me, fwd, me + Vector3(5, 0, 0), 2.0)
	_check(right.is_equal_approx(Vector2(10, 0)), "a point on your right is right (%s)" % right)
	var turned: Vector2 = Minimap.to_map(me, Vector3(1, 0, 0), me + Vector3(5, 0, 0), 2.0)
	_check(turned.is_equal_approx(Vector2(0, -10)), "turned to face +x, that point is ahead (%s)" % turned)
	_map_clip(mm)
	await _place(Vector3(0, 0.05, 60))
	var other: Player = PLAYER_SCENE.instantiate() as Player
	add_child(other)
	other.global_position = Vector3(6, 0.05, 50)
	other.input.set_multiplayer_authority(2)
	other.refresh_owner()
	other.team = _p.team
	await get_tree().process_frame
	_check(_kinds(mm).count("mate") == 1, "a teammate shows (%s)" % [_kinds(mm)])
	other.team = _p.team + 1
	_check(not "mate" in _kinds(mm) and not "enemy" in _kinds(mm), "an enemy doesn't show without a UAV (%s)" % [_kinds(mm)])
	_p.slots.uav_t = 5.0
	_combat.scan.update()
	_check("enemy" in _kinds(mm), "an enemy your UAV shows is on the minimap (%s)" % [_kinds(mm)])
	var robot: RobotView = RobotView.create(RobotSwarm.KINDS[&"standard"])
	add_child(robot)
	robot.global_position = Vector3(-6, 0.05, 50)
	_combat.scan.update()
	_check(_kinds(mm).count("enemy") == 2, "...and so is a Scrapyard robot (%s)" % [_kinds(mm)])
	_p.slots.uav_t = 0.0
	_combat.scan.update()
	_check(not "enemy" in _kinds(mm), "and both go when the UAV ends (%s)" % [_kinds(mm)])
	robot.queue_free()
	var m: TagMatch = TagMatch.new()
	m.combat = _combat
	add_child(m)
	m.now_tick = func() -> int: return 1000
	mm.tag_match = m
	_check(not "tag" in _kinds(mm), "no tag before the round")
	_tag_state(m, TagRound.Phase.RUSH, {"tag_pos": Vector3(0, 0, 40)})
	var tag: Array = mm.markers().filter(func(k: Dictionary) -> bool: return k.kind == "tag")
	_check(tag.size() == 1 and (tag[0].pos as Vector3).is_equal_approx(Vector3(0, 0, 40)), "the tag shows where it lies (%s)" % [tag])
	mm.tag_match = null
	m.free()
	other.free()
	await _minimap_settings(mm)


## The map picture is drawn only where it covers: near the rim of the arena it is clipped to its own
## square (UVs inside 0..1), never clamped into stretched streaks of its edge pixels.
func _map_clip(mm: Minimap) -> void:
	var half: float = mm._map_half
	var c := Vector2(90, 90)
	var disc := PackedVector2Array()
	for i: int in Minimap.RIM_SEGMENTS:
		var a: float = TAU * float(i) / float(Minimap.RIM_SEGMENTS)
		disc.append(c + Vector2(cos(a), sin(a)) * 90.0)
	var scale: float = 90.0 / 30.0
	var inside: Array[PackedVector2Array] = mm.map_polygons(disc, c, Vector3.ZERO, Vector3(0, 0, -1), scale)
	_check(inside.size() == 1 and inside[0].size() == disc.size(), "in the middle of the arena the whole disc shows the map")
	var worst: float = 0.0
	var covered: float = 0.0
	for fwd: Vector3 in [Vector3(0, 0, -1), Vector3(1, 0, -1).normalized()]:
		var parts: Array[PackedVector2Array] = mm.map_polygons(disc, c, Vector3(half - 5.0, 0, half - 10.0), fwd, scale)
		for part: PackedVector2Array in parts:
			for uv: Vector2 in mm._map_uvs(part, c, Vector3(half - 5.0, 0, half - 10.0), fwd, scale):
				worst = maxf(worst, maxf(maxf(-uv.x, uv.x - 1.0), maxf(-uv.y, uv.y - 1.0)))
			covered += absf(_area(part))
	_check(worst < 0.001, "at the arena's corner the map's UVs stay inside the picture (%.4f past)" % worst)
	var share: float = covered / (2.0 * absf(_area(disc)))  # two facings
	_check(share > 0.0 and share < 0.9, "and only part of the disc shows it there (%.0f%%)" % (share * 100.0))


func _area(poly: PackedVector2Array) -> float:
	var a: float = 0.0
	for i: int in poly.size():
		a += poly[i].cross(poly[(i + 1) % poly.size()])
	return a * 0.5


## HUD > Minimap's options, after Counter-Strike 2's radar.
func _minimap_settings(mm: Minimap) -> void:
	GameSettings.minimap_size = 1.5
	await get_tree().process_frame
	_check(is_equal_approx(mm.size.x, Minimap.BASE_SIZE * 1.5), "size: 150%% draws it 1.5 times as big (%s)" % mm.size)
	GameSettings.minimap_size = 0.7
	await get_tree().process_frame
	_check(is_equal_approx(mm.size.x, Minimap.BASE_SIZE * 0.7), "size: back down to 70%% shrinks it (%s)" % mm.size)
	GameSettings.minimap_size = 1.5
	await get_tree().process_frame
	GameSettings.minimap_zoom = 2.0
	_check(is_equal_approx(mm.view_range(), Minimap.BASE_RANGE / 2.0), "zoom 2x shows half as far (%.1f m)" % mm.view_range())
	GameSettings.minimap_rotate = false
	_set_input(Vector2.ZERO, PI * 0.5)
	await get_tree().process_frame
	_check(mm.view_forward().is_equal_approx(Vector3.FORWARD), "fixed: north stays up however you turn (%s)" % mm.view_forward())
	GameSettings.minimap_rotate = true
	_check(not mm.view_forward().is_equal_approx(Vector3.FORWARD), "rotating: the way you face is up (%s)" % mm.view_forward())
	GameSettings.minimap_centered = false
	_check(mm.view_center().is_equal_approx(Vector3.ZERO) and mm.view_range() >= 30.0, "not centered: the whole arena, centered on it (%s, %.0f m)" % [mm.view_center(), mm.view_range()])
	GameSettings.minimap_centered = true
	_check(mm.view_center().is_equal_approx(_p.global_position), "centered on you")
	GameSettings.minimap_icon_scale = 2.0
	_check(is_equal_approx(mm.marker_radius(), Minimap.MARKER_RADIUS * 2.0), "marker size 200%% doubles the dots")
	GameSettings.minimap_shape = 1
	var far: Vector2 = mm.to_edge(Vector2(1000, 5))
	var half: float = mm.size.x * 0.5
	_check(far.x <= half and far.x > half - 12.0 and absf(far.y) < 1.0, "square: a far marker sits on the square's side (%s)" % far)
	GameSettings.minimap_shape = 0
	var far2: Vector2 = mm.to_edge(Vector2(1000, 1000))
	_check(far2.length() <= half and far2.length() > half - 12.0, "round: on the circle (%s)" % far2)
	GameSettings.minimap_show = false
	await get_tree().process_frame
	_check(not mm.visible, "hidden when switched off")
	GameSettings.minimap_show = true
	Minimap.previewing = true
	await get_tree().process_frame
	_check(not mm.visible, "hidden while the settings show their own (the preview)")
	Minimap.previewing = false
	var arena: Node = (load(Minimap.PREVIEW_MAP) as PackedScene).instantiate()
	Minimap._strip_net(arena)
	var net: Array[String] = []
	var walk: Array[Node] = [arena]
	while not walk.is_empty():
		var n: Node = walk.pop_back()
		if n is DoorSystem or n is RollbackSynchronizer:
			net.append(str(n.name))
		walk.append_array(n.get_children())
	_check(net.is_empty(), "the preview's arena keeps nothing that joins rollback (%s)" % [net])
	arena.free()
	GameSettings.reset()
	await get_tree().process_frame


func _kinds(mm: Minimap) -> Array:
	return mm.markers().map(func(k: Dictionary) -> String: return k.kind)


func _rebind_after_free() -> void:
	var old: Player = PLAYER_SCENE.instantiate() as Player
	add_child(old)
	await get_tree().physics_frame
	_hud.bind(old)
	old.free()  # a respawn frees the old Player (and its Health) before the next bind
	_hud.bind(_p)
	await get_tree().process_frame
	_p.health.apply(55.0, 100.0)
	_check(is_equal_approx(_hud.health_ammo.health_fraction(), 0.55), "rebinding after the old player was freed follows the new Health")


func _mouse_filters(n: Node) -> void:
	var bad: Array[String] = []
	_collect_bad(n, bad)
	_check(bad.is_empty(), "every HUD Control ignores the mouse %s" % [bad])


func _collect_bad(n: Node, out: Array[String]) -> void:
	if n is Control and (n as Control).mouse_filter != Control.MOUSE_FILTER_IGNORE:
		out.append(String(n.name))
	for c: Node in n.get_children():
		_collect_bad(c, out)


# ---- Free-for-all top bar

func _ffa_state(m: FfaMatch, phase: FfaRound.Phase, extra: Dictionary = {}) -> void:
	var d: Dictionary = m.state.to_dict()
	d["phase"] = phase
	for k: String in extra:
		d[k] = extra[k]
	m.state.apply_dict(d)
	m.state_changed.emit()


## The CS2-style bar: a clock, "First to N", and a tile per player sorted by kills, yours
## underlined, the dead dimmed; hidden in tag mode and before the match starts.
func _ffa_bar() -> void:
	var bar: FfaBar = _hud.ffa_bar
	_check(bar != null and not bar.visible, "the FfaBar is there, hidden with no match")
	if bar == null:
		return
	var sc := MatchScores.new()
	add_child(sc)
	var m := FfaMatch.new()
	m.combat = _combat
	m.scores = sc
	add_child(m)
	m.now_tick = func() -> int: return 1000
	bar.tickrate = 60
	_hud.ffa_match = m
	_hud.scores = sc
	_hud.bind(_p)
	_check(not bar.visible, "still hidden while the match is IDLE (tag mode, or before it starts)")
	var me: int = _combat.id_of(_p)
	_combat.register(_p)
	for id: int in [me, 7, 8]:
		sc.add_player(id)
	sc.note_kill(7, 8)
	sc.note_kill(7, me)
	sc.note_kill(7, 8)
	sc.note_kill(me, 8)
	_ffa_state(m, FfaRound.Phase.COUNTDOWN, {"kill_target": 20, "limit_ticks": 600 * 60, "freeze_from_tick": 1000, "freeze_until_tick": 1000 + 150, "end_tick": 1150 + 600 * 60})
	_check(bar.visible, "the bar shows once the match's state arrives")
	_check(bar.status.text == "3", "countdown: 3 seconds left (%s)" % bar.status.text)
	_check(bar.clock.text == "10:00", "countdown: the clock shows the whole limit (%s)" % bar.clock.text)
	_check(bar.target.text == "First to 20" and bar.target.visible, "the kill target beside the clock (%s)" % bar.target.text)
	_check(bar.target.get_parent() == bar.clock.get_parent() and bar.clock.get_parent() is HBoxContainer, "the kill target sits on the clock's row")
	_check(bar.clock.get_theme_font_size("font_size") <= 24 and PlayerTile.SIZE.y <= 32, "the bar is compact (clock %d px, tiles %d px)" % [bar.clock.get_theme_font_size("font_size"), PlayerTile.SIZE.y])
	var order: Array = bar.tiles().map(func(t: PlayerTile) -> int: return t.peer_id)
	_check(order == [7, me, 8], "one tile per player, most kills first (%s)" % [order])
	var kills: Array = bar.tiles().map(func(t: PlayerTile) -> String: return t.kills_label.text)
	_check(kills == ["3", "1", "0"], "each tile shows its kills (%s)" % [kills])
	var underlined: Array = bar.tiles().map(func(t: PlayerTile) -> bool: return t.underline.visible)
	_check(underlined == [false, true, false], "your own tile is underlined (%s)" % [underlined])
	bar.refresh()
	var dead: Array = bar.tiles().map(func(t: PlayerTile) -> bool: return t.dead)
	_check(dead == [true, false, true], "players with no living player are dimmed (%s)" % [dead])
	_check(bar.tiles()[2].modulate.a < 0.8 and bar.tiles()[1].modulate.a > 0.99, "a dimmed tile is see-through")
	_check(bar.tiles()[0].letter.text == "P" and bar.tiles()[0].letter.visible, "no Steam picture: the name's letter on a colored tile (%s)" % bar.tiles()[0].letter.text)
	_ffa_state(m, FfaRound.Phase.LIVE, {"end_tick": 1000 + 5400})
	_check(bar.clock.text == "1:30" and bar.status.text == "", "live: the time left (%s / %s)" % [bar.clock.text, bar.status.text])
	_ffa_state(m, FfaRound.Phase.OVERTIME, {"end_tick": 900, "leaders": [7, me]})
	_check(bar.clock.text == "0:00" and bar.status.text == "OVERTIME", "overtime (%s / %s)" % [bar.clock.text, bar.status.text])
	_ffa_state(m, FfaRound.Phase.LIVE, {"end_tick": 0, "kill_target": 0})
	_check(not bar.clock.visible and not bar.target.visible, "no limit and no target: no clock, no target line")
	sc.note_kill(8, 7)
	sc.note_kill(8, 7)
	sc.note_kill(8, 7)
	sc.note_kill(8, 7)
	order = bar.tiles().map(func(t: PlayerTile) -> int: return t.peer_id)
	_check(order == [8, 7, me], "the tiles reorder when the scores change (%s)" % [order])
	var same: Array[PlayerTile] = bar.tiles()
	var shown: String = same[0].kills_label.text
	for i: int in 9:
		sc.note_kill(8, 7)
	_check(same[0].kills_label.text == shown, "nine kills at once: the tiles wait for the next frame")
	await get_tree().process_frame
	await get_tree().process_frame
	_check(same[0].kills_label.text == str(sc.kills_of(8)) and bar.tiles() == same, "...then the same tiles show them all (%s)" % same[0].kills_label.text)
	_hud.ffa_match = null
	_hud.bind(_p)
	_check(not bar.visible, "no match: hidden again")
	m.queue_free()
	sc.queue_free()
	await get_tree().process_frame


# ---- Scoreboard (hold Tab)

func _scoreboard() -> void:
	var board: Scoreboard = _hud.scoreboard
	_check(board != null and not board.visible, "the Scoreboard is there, hidden")
	if board == null:
		return
	PlayerInput.ensure_interact_action()
	_check(InputMap.has_action(PlayerInput.SCOREBOARD_ACTION) and InputMap.action_get_events(PlayerInput.SCOREBOARD_ACTION).any(func(e: InputEvent) -> bool: return e is InputEventKey and (e as InputEventKey).keycode == KEY_TAB), "the scoreboard action is on Tab")
	var sc := MatchScores.new()
	add_child(sc)
	_hud.scores = sc
	_hud.ffa_match = null
	_hud.tag_match = null
	_hud.bind(_p)
	var me: int = _combat.id_of(_p)
	for id: int in [me, 7, 8]:
		sc.add_player(id)
	sc.note_kill(7, 8)
	sc.note_kill(7, 8)
	sc.note_kill(me, 8)
	sc.note_kill(8, me)
	sc.set_ping(7, 55)
	Input.action_press(PlayerInput.SCOREBOARD_ACTION)
	await get_tree().process_frame
	_check(board.visible, "holding Tab shows the scoreboard")
	_check(board.shown_ids() == [7, me, 8], "free-for-all: most kills first, then fewer deaths (%s)" % [board.shown_ids()])
	_check(board.headers().is_empty(), "free-for-all: no team headers")
	_check(board.highlighted() == me, "your own row is highlighted")
	_check(board.cells(7) == ["Player 7", "2", "0", "55"], "a row: name, kills, deaths, ping (%s)" % [board.cells(7)])
	Input.action_release(PlayerInput.SCOREBOARD_ACTION)
	await get_tree().process_frame
	_check(not board.visible, "letting go of Tab hides it")
	board.show_rows([
		{"id": 4, "name": "A", "team": 1, "kills": 1, "deaths": 0, "ping": 0},
		{"id": 5, "name": "B", "team": 0, "kills": 3, "deaths": 0, "ping": 0},
		{"id": 6, "name": "C", "team": 1, "kills": 2, "deaths": 0, "ping": 0},
	], [2, 1], 6)
	_check(board.headers() == ["Red 2", "Blue 1"], "tag: a header per team with its round score (%s)" % [board.headers()])
	_check(board.shown_ids() == [5, 6, 4], "tag: rows under their team, by kills within it (%s)" % [board.shown_ids()])
	_hud.scores = null
	sc.queue_free()
	await get_tree().process_frame


# ---- Tag mode HUD

func _tag_state(m: TagMatch, phase: TagRound.Phase, extra: Dictionary = {}) -> void:
	var d: Dictionary = m.state.to_dict()
	d["phase"] = phase
	d["round_num"] = 1
	for k: String in extra:
		d[k] = extra[k]
	m.state.apply_dict(d)
	m.state_changed.emit()


func _tag_hud() -> void:
	var th: TagHud = _hud.tag_hud
	_check(not th.visible, "the TagHud is hidden in free-for-all")
	var m: TagMatch = TagMatch.new()
	m.combat = _combat
	add_child(m)
	m.now_tick = func() -> int: return 1000
	th.tickrate = 60
	_hud.tag_match = m
	_hud.bind(_p)  # again, now with a match
	_check(not th.visible, "the TagHud stays hidden until the match is on")
	var ticks: int = m.state.paused_left  # a full round
	_tag_state(m, TagRound.Phase.RUSH)
	_check(th.visible, "the TagHud shows once the state arrives")
	_check(th.clock.text == "%d:%02d" % [ticks / 60 / 60, (ticks / 60) % 60], "clock in RUSH shows the full round (%s)" % th.clock.text)
	_tag_state(m, TagRound.Phase.HELD, {"holder": 7, "holding_team": 1, "end_tick": 1000 + 5400})
	_check(th.clock.text == "1:30", "clock with 5400 ticks left reads 1:30 (%s)" % th.clock.text)
	_tag_state(m, TagRound.Phase.HELD, {"holder": 7, "holding_team": 1, "end_tick": 1000 + 5401})
	_check(th.clock.text == "1:31", "clock rounds up (%s)" % th.clock.text)
	_check(th.clock.modulate.is_equal_approx(TagHud.TEAM_COLORS[1]), "clock is tinted with the holding team's color")
	_tag_state(m, TagRound.Phase.DROPPED, {"holder": 0, "holding_team": 1, "end_tick": 900})
	_check(th.clock.text == "OVERTIME", "clock reads OVERTIME in overtime (%s)" % th.clock.text)
	_check(th.phase_text.text == "OVERTIME! GRAB THE TAG", "phase text in overtime (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.DROPPED, {"holder": 0, "holding_team": 1, "end_tick": 2000})
	_check(th.phase_text.text == "TAG DROPPED", "phase text when dropped (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.PREROUND, {"holder": 0, "holding_team": -1, "phase_end_tick": 1000 + 150})
	_check(th.phase_text.text == "3", "countdown shows 3 (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.PREROUND, {"phase_end_tick": 1000 + 61})
	_check(th.phase_text.text == "2", "countdown rounds up to 2 (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.RUSH)
	_check(th.phase_text.text == "GET THE TAG", "phase text in RUSH (%s)" % th.phase_text.text)
	# HELD: the holder, a teammate, an enemy. The bound player is `me`, on my_team.
	var me: int = multiplayer.get_unique_id()
	th.bind(m, me, 0)
	_tag_state(m, TagRound.Phase.HELD, {"holder": me, "holding_team": 0, "end_tick": 1000 + 600})
	_check(th.phase_text.text == "YOU HAVE THE TAG", "phase text for the holder (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.HELD, {"holder": me + 1, "holding_team": 0, "end_tick": 1000 + 600})
	_check(th.phase_text.text == "DEFEND YOUR RUNNER", "phase text for a teammate (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.HELD, {"holder": me + 1, "holding_team": 1, "end_tick": 1000 + 600})
	_check(th.phase_text.text == "HUNT THE RUNNER", "phase text for an enemy (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.ROUND_END, {"holder": 0, "holding_team": 1})
	_check(th.phase_text.text == "BLUE WINS THE ROUND", "round end text (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.MATCH_END, {"holder": 0, "holding_team": 0})
	_check(th.phase_text.text == "RED WINS THE MATCH", "match end text (%s)" % th.phase_text.text)
	_tag_state(m, TagRound.Phase.RUSH, {"holder": 0, "holding_team": -1, "scores": [2, 1]})
	_check(th.score_labels[0].text == "2" and th.score_labels[1].text == "1", "scores shown (%s, %s)" % [th.score_labels[0].text, th.score_labels[1].text])
	# Announcements.
	m.announced.emit(TagRound.Announce.PICKUP, 4, 1)
	_check(th.announce.text == "Player 4 has the Tag" and th.announce.visible, "pickup announcement (%s)" % th.announce.text)
	m.announced.emit(TagRound.Announce.RUNNER_KILL, 4, 1)
	_check(th.announce.text == "Runner kill! -5s", "runner kill announcement (%s)" % th.announce.text)
	m.announced.emit(TagRound.Announce.DROP, 4, 1)
	_check(th.announce.text == "The Tag was dropped", "drop announcement (%s)" % th.announce.text)
	m.announced.emit(TagRound.Announce.OVERTIME, 0, 0)
	_check(th.announce.text == "OVERTIME! First to grab the Tag wins!", "overtime announcement (%s)" % th.announce.text)
	m.announced.emit(TagRound.Announce.ROUND_WON, 0, 0)
	_check(th.announce.text == "Red team wins round 1", "round won announcement (%s)" % th.announce.text)
	m.announced.emit(TagRound.Announce.MATCH_WON, 1, 0)
	_check(th.announce.text == "BLUE TEAM WINS THE MATCH!", "match won announcement (%s)" % th.announce.text)
	th.step(2.0)
	_check(th.announce.visible, "the announcement is still up after 2 s")
	th.step(1.5)
	_check(not th.announce.visible or th.announce.modulate.a <= 0.01, "the announcement is gone after 3.5 s")
	# Marker.
	var cam: Camera3D = get_viewport().get_camera_3d()
	_check(cam != null, "there is a camera for the marker")
	if cam == null:
		return
	var screen: Rect2 = get_viewport().get_visible_rect()
	var behind: Vector3 = cam.global_position + cam.global_basis.z * 20.0
	_tag_state(m, TagRound.Phase.DROPPED, {"holder": 0, "holding_team": 1, "end_tick": 5000, "tag_pos": behind})
	th.step(0.0)
	_check(th.marker.visible and screen.has_point(th.marker_screen_pos), "a tag behind the camera is clamped inside the screen (%s)" % th.marker_screen_pos)
	var ahead: Vector3 = cam.global_position - cam.global_basis.z * 10.0
	_tag_state(m, TagRound.Phase.DROPPED, {"tag_pos": ahead})
	th.step(0.0)
	_check(th.marker.visible and th.marker_screen_pos.distance_to(cam.unproject_position(ahead + Vector3(0, TagHud.MARKER_LIFT, 0))) < 1.0, "a tag ahead is drawn where it projects (%s)" % th.marker_screen_pos)
	_tag_state(m, TagRound.Phase.HELD, {"holder": me, "holding_team": 0, "end_tick": 1000 + 600})
	th.step(0.0)
	_check(not th.marker.visible, "no marker while I hold the tag")
	# Someone else carrying it, in plain view: still no marker (it only marks the tag on the ground).
	var runner: Player = PLAYER_SCENE.instantiate() as Player
	add_child(runner)
	runner.input.set_multiplayer_authority(4242)
	runner.global_position = cam.global_position - cam.global_basis.z * 8.0
	_combat.register(runner)
	_tag_state(m, TagRound.Phase.HELD, {"holder": 4242, "holding_team": 1, "end_tick": 1000 + 600})
	th.step(0.0)
	_check(_combat.player_of(4242) == runner and not th.marker.visible, "no marker over a runner carrying the tag")
	runner.queue_free()
	_tag_state(m, TagRound.Phase.ROUND_END, {"holder": 0})
	th.step(0.0)
	_check(not th.marker.visible, "no marker between rounds")
	m.queue_free()
	_hud.tag_match = null


## Another player straight ahead gets a name tag in their color; looking away hides it after the
## linger; the body wears the color too.
func _name_tags() -> void:
	await _place(Vector3(0, 0.05, 60))
	var other: Player = PLAYER_SCENE.instantiate() as Player
	add_child(other)
	other.global_position = Vector3(0, 0.05, 54)
	other.input.set_multiplayer_authority(2)
	other.refresh_owner()
	for i: int in 10:
		await get_tree().process_frame
	var tag := other.visuals.get_node_or_null(NodePath(NameTags.TAG_NAME)) as Label3D
	_check(tag != null and tag.visible, "name tag: a player in the crosshair shows their tag")
	_check(tag != null and "Player 2" in tag.text, "name tag: shows the name (%s)" % (tag.text if tag else ""))
	_check(tag != null and tag.font_size == 50 and tag.outline_size == 15, "name tag: 125%% by default (%d)" % (tag.font_size if tag else 0))
	GameSettings.set_value(&"name_tag_size", 2.0)
	await get_tree().process_frame
	_check(tag != null and tag.font_size == 80 and tag.outline_size == 24, "name tag: the size slider applies to one on screen (%d)" % (tag.font_size if tag else 0))
	GameSettings.set_value(&"name_tag_size", 99.0)
	_check(is_equal_approx(GameSettings.name_tag_size, GameSettings.NAME_TAG_SIZE_MAX), "name tag: size clamped to the slider's range")
	GameSettings.reset()
	_check(is_equal_approx(GameSettings.name_tag_size, 1.25), "name tag: reset goes back to 125%")
	_check(other.visuals.body_color() == PlayerColors.color_of(2), "body color: the player's color")
	_set_input(Vector2.ZERO, PI * 0.5)  # look away
	for i: int in 40:
		await get_tree().process_frame
	_check(tag != null and not tag.visible, "name tag: hidden once the crosshair leaves")
	var tags := NameTags.new()
	tags.bind(_p, null)
	var made: int = _objects_made()
	_check(tags._clear(Vector3(0, 1, 60), Vector3(0, 1, 54)) and not tags._clear(Vector3(0, 1, 60), Vector3(0, -5, 60)), "name tag: seen across open ground, not through the floor")
	made = _objects_made() - made - 1
	_check(made == 0, "name tag: looking for what is in the way creates no objects (made %d)" % made)
	tags.free()
	other.free()


## Interface > Sizes: the HUD size grows the panels around their corner; the crosshair keeps its size.
func _sizes() -> void:
	var hp := _hud.bottom_bar
	var before: Rect2 = hp.get_global_rect()
	var corner: Vector2 = before.position + Vector2(before.size.x * 0.5, before.size.y)
	GameSettings.set_value(&"size_hud", 1.4)
	GameSettings.set_value(&"size_scoreboard", 0.7)
	await get_tree().process_frame
	var r: Rect2 = hp.get_global_rect()
	_check(is_equal_approx(hp.scale.x, 1.4) and (r.position + Vector2(r.size.x * 0.5, r.size.y)).distance_to(corner) < 1.0,
			"HUD size grows the bar around the bottom middle (%s -> %s)" % [before, r])
	_check(is_equal_approx(_hud.scoreboard.scale.x, 0.7) and is_equal_approx(_hud.crosshair.scale.x, 1.0),
			"the scoreboard has its own size; the crosshair keeps its own")
	GameSettings.set_value(&"size_hud", 1.0)
	GameSettings.set_value(&"size_scoreboard", 1.0)
	await get_tree().process_frame


## Dev builds: standing still for over 2 s shows the picture at the top of your screen; moving,
## dying or a menu hides it, and a live build never shows it.
func _still_overlay() -> void:
	var o: StillOverlay = _hud.still_overlay
	_check(o != null and o.texture != null, "the stand-still picture is loaded")
	_check(o != null and o.mouse_filter == Control.MOUSE_FILTER_IGNORE, "the picture never takes the mouse")
	_p.life.alive = true
	_p.velocity = Vector3.ZERO
	_p.input.move = Vector2.ZERO
	PlayerInput.menu_open = false
	o.reset()
	for i: int in 90:
		await get_tree().process_frame
	_check(not o.visible, "still for 1.5 s: no picture yet")
	for i: int in 45:
		await get_tree().process_frame
	_check(o.visible, "still for over 2 s: the picture shows")
	var top: float = o.get_global_rect().position.y
	_check(top < 40.0 and absf(o.get_global_rect().get_center().x - o.get_viewport_rect().size.x * 0.5) < 2.0, "it sits at the top center (top %.0f)" % top)
	_p.input.move = Vector2(0.0, -1.0)
	o.step(1.0 / 60.0)
	_check(not o.visible, "a movement key hides it at once")
	_p.input.move = Vector2.ZERO
	o.step(3.0)
	_check(o.visible, "still again for 2 s: back")
	_p.velocity = Vector3(4.0, 0.0, 0.0)
	o.step(1.0 / 60.0)
	_check(not o.visible, "sliding or flung with no key held: hidden")
	_p.velocity = Vector3(0.0, -6.0, 0.0)
	o.step(3.0)
	_check(o.visible, "only horizontal speed counts (falling straight down still counts as still)")
	_p.velocity = Vector3.ZERO
	PlayerInput.menu_open = true
	o.step(3.0)
	_check(not o.visible, "a menu (pause, settings, loadout) hides it")
	PlayerInput.menu_open = false
	_p.life.alive = false
	o.step(3.0)
	_check(not o.visible, "dead: hidden")
	_p.life.alive = true
	DevBalance.live_for_checks = true
	o.step(3.0)
	o.step(3.0)
	_check(not o.visible, "a live build never shows it")
	DevBalance.live_for_checks = false
	o.reset()
