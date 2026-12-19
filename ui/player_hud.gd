class_name PlayerHud
extends CanvasLayer
## On-screen display for your own player: speed readout (what movement tech builds up) with your
## top speed this life, plus the combat HUD: crosshair (gap follows the weapon's spread), hit
## marker, health and ammo, kill feed, damage numbers and the damage-direction indicator.
## bind(player) hooks up Health, PlayerWeapon and the map's Combat (set `combat` to it).

## Speeds at or above this show in the "fast" color (sprint is 7.4 m/s).
@export var fast_speed: float = 12.0
@export var normal_color: Color = Color(1, 1, 1)
@export var fast_color: Color = Color(1.0, 0.75, 0.3)
## The map's Combat node (hit, kill and damage signals). Optional.
@export var combat: Combat
## The map's TagMatch (tag mode's HUD follows it). Optional: without it the tag HUD stays hidden.
@export var tag_match: TagMatch
## The map's FfaMatch and MatchScores (free-for-all's top bar follows them). Optional: without
## them the bar stays hidden.
@export var ffa_match: FfaMatch
@export var scores: MatchScores

var _player: Player
var _peak: float = 0.0

@onready var _speed: Label = %Speed
@onready var _readout: Control = $Readout  ## hidden by the Show speedometer setting
@onready var _peak_label: Label = %Peak
## ads_t past which the sights replace the crosshair.
const ADS_HIDES_CROSSHAIR: float = 0.5

@onready var crosshair: Crosshair = %Crosshair
@onready var scope: ScopeOverlay = %ScopeOverlay
@onready var hit_marker: HitMarker = %HitMarker
@onready var bottom_bar: Control = %BottomBar  ## holds HealthAmmo and the AbilityBar over it
@onready var health_ammo: HealthAmmo = %HealthAmmo
@onready var kill_feed: KillFeed = %KillFeed
@onready var damage_numbers: DamageNumbers = %DamageNumbers
@onready var damage_indicator: DamageIndicator = %DamageIndicator
@onready var tag_hud: TagHud = %TagHud
@onready var ffa_bar: FfaBar = %FfaBar
@onready var scoreboard: Scoreboard = %Scoreboard
@onready var ability_bar: AbilityBar = %AbilityBar
var name_tags: NameTags  ## tags over other players (made in _ready)
var bubble_vignette: BubbleVignette  ## your own Bubble round the screen's edge (made in _ready)
var ability_screen_fx: AbilityScreenFx  ## your own Warp, Phantom and Hider on screen (made in _ready)
var reload_ring: ReloadRing  ## round the crosshair, when the setting is on (made in _ready)
var minimap: Minimap  ## top left (made in _ready)
var death_screen: DeathScreen  ## your death: killer, their health, respawn, loadout key (made in _ready)
var still_overlay: StillOverlay  ## dev builds: a picture at the top once you stand still (made in _ready)


func bind(player: Player) -> void:
	_player = player
	_peak = 0.0
	visible = true
	health_ammo.bind(player.health, player.weapon)
	ability_bar.bind(player.slots)
	damage_indicator.bind(player)
	bubble_vignette.bind(player)
	ability_screen_fx.bind(player)
	death_screen.bind(player, combat.id_of(player) if combat != null else multiplayer.get_unique_id(), combat)
	minimap.bind(player, combat, tag_match, _arena())
	name_tags.bind(player, combat)
	still_overlay.bind(player)
	tag_hud.bind(tag_match, multiplayer.get_unique_id(), player.team)
	if ffa_bar.avatars == null:
		ffa_bar.avatars = Avatars.for_steam(NetSession.get("steam") as SteamLobbies)
	ffa_bar.bind(ffa_match, scores, combat, combat.id_of(player) if combat != null else multiplayer.get_unique_id())
	if scores != null and not scores.changed.is_connected(_on_scores_changed):
		scores.changed.connect(_on_scores_changed)
	if combat != null:
		_connect(combat.hit_confirmed, _on_hit_confirmed)
		_connect(combat.kill_feed, _on_kill_feed)
		_connect(combat.damaged_me, _on_damaged_me)


## The map's Arena (whose floor sizes the minimap's picture), found from Combat's spawns.
func _arena() -> Node3D:
	if combat == null or combat.spawn_root == null:
		return null
	return combat.spawn_root.get_parent() as Node3D


func _connect(sig: Signal, handler: Callable) -> void:
	if not sig.is_connected(handler):
		sig.connect(handler)


func _ready() -> void:
	visible = false  # until bind()
	GameTheme.install()  # maps run on their own too (tests, the editor)
	name_tags = NameTags.new()
	name_tags.name = &"NameTags"
	add_child(name_tags)
	bubble_vignette = BubbleVignette.new()
	bubble_vignette.name = &"BubbleVignette"
	add_child(bubble_vignette)
	move_child(bubble_vignette, 0)  # under everything else
	ability_screen_fx = AbilityScreenFx.new()
	ability_screen_fx.name = &"AbilityScreenFx"
	add_child(ability_screen_fx)
	move_child(ability_screen_fx, 1)  # with the bubble's vignette, under everything else
	death_screen = DeathScreen.new()
	death_screen.name = &"DeathScreen"
	add_child(death_screen)
	move_child(death_screen, 2)  # over the screen effects, under the rest of the HUD
	reload_ring = ReloadRing.new()
	reload_ring.name = &"ReloadRing"
	reload_ring.crosshair = crosshair
	crosshair.add_sibling(reload_ring)
	minimap = Minimap.new()
	minimap.name = &"Minimap"
	add_child(minimap)
	still_overlay = StillOverlay.new()
	still_overlay.name = &"StillOverlay"
	add_child(still_overlay)


func _on_hit_confirmed(victim: int, amount: float, head: bool, kill: bool) -> void:
	hit_marker.show_hit(head, kill)
	if kill:
		health_ammo.on_kill()
		ability_bar.on_kill()
	var v: Player = combat.player_of(victim) if combat != null else null
	if v != null:
		damage_numbers.spawn(amount, head, kill, v.global_position, true)
	else:
		damage_numbers.spawn(amount, head, kill)


func _on_kill_feed(killer: int, victim: int, weapon: String, head: bool) -> void:
	kill_feed.add_kill(killer, victim, weapon, head)


func _on_damaged_me(_amount: float, from_pos: Vector3) -> void:
	damage_indicator.hit_from(from_pos)


## Fills the scoreboard from the scores: your row highlighted, tag's teams with their round scores.
func refresh_scoreboard() -> void:
	if scores == null:
		return
	var team_of: Callable = combat.rules.team_of if combat != null else func(id: int) -> int: return id
	var rows: Array[Dictionary] = scores.rows(team_of, func(id: int) -> String: return PlayerNames.display_name(id))
	var team_scores: Array[int] = []
	if tag_match != null and tag_match.state != null and tag_match.state.phase != TagRound.Phase.IDLE:
		team_scores.assign(tag_match.state.scores)
	var me: int = combat.id_of(_player) if combat != null and _player != null and is_instance_valid(_player) else multiplayer.get_unique_id()
	scoreboard.show_rows(rows, team_scores, me)


func _on_scores_changed() -> void:
	if scoreboard.visible:
		refresh_scoreboard()


## Interface > Sizes: the HUD's panels and the scoreboard, each grown around the corner it is pinned
## to. Not the crosshair, minimap, damage numbers or name tags (they have their own sizes).
func _apply_sizes() -> void:
	var hud: float = float(GameSettings.value(&"size_hud"))
	for c: Control in [_readout, kill_feed, ffa_bar, bottom_bar, tag_hud.get_node(^"Clock"), tag_hud.get_node(^"PhaseText"),
			tag_hud.get_node(^"Scores"), tag_hud.get_node(^"Announce")]:
		MenuFrame.around_anchor(c, hud)
	MenuFrame.around_anchor(scoreboard, float(GameSettings.value(&"size_scoreboard")))


func _process(_delta: float) -> void:
	_apply_sizes()
	var held: bool = scores != null and InputMap.has_action(PlayerInput.SCOREBOARD_ACTION) 			and Input.is_action_pressed(PlayerInput.SCOREBOARD_ACTION) and not PlayerInput.menu_open
	if held and not scoreboard.visible:
		refresh_scoreboard()
	scoreboard.visible = held
	_readout.visible = GameSettings.show_speedometer
	if _player == null or not is_instance_valid(_player):
		scope.visible = false
		return
	var v: Vector3 = _player.velocity
	var speed: float = Vector2(v.x, v.z).length()
	_peak = maxf(_peak, speed)
	_speed.text = "%.1f m/s" % speed
	_speed.modulate = fast_color if speed >= fast_speed else normal_color
	_peak_label.text = "top %.1f" % _peak
	crosshair.set_spread(_player.weapon.spread_deg())
	# Aiming down a gun's sights (or scope) replaces the crosshair; the bat has none.
	var w: PlayerWeapon = _player.weapon
	crosshair.visible = not (w.ads_t > ADS_HIDES_CROSSHAIR and w.weapon_id != "bat" and w.reloading <= 0.0)
	reload_ring.follow(w)
	scope.visible = _player.view_model != null and _player.view_model.scope_active()
