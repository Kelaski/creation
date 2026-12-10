class_name PlayerSounds
extends Node
## The sounds one player makes (placeholders from Sfx; docs/decisions/2026-12-04-hud-sounds-minimap.md),
## all from PlayerEvents and the rewound state, so nothing here is rollback state:
## - Movement (steps, jumps, landings, slides, mantles, bounces): only other players', at their
##   place. You never hear your own.
## - Abilities: each use, the grapple latching and letting go, the bubble going up, taking a hit and
##   going down, Hider and Phantom ending, Phantom getting stuck inside something, a link breaking.
##   Your own play in your head, others' at their place. Your own ability coming off cooldown pings.
## - Passives that act on a kill, your own only: Reloader refilling the gun, Cooldown Kill resetting
##   the cooldown, a Killstreak stack (higher with each). (The link being made is LinkBeams'.)
## Effects keeps the gun, reload, hurt and respawn sounds. Made and bound by Player.

## Every Sfx key this can play.
const ALL: Array[String] = [
	"step", "land", "jump", "wall_jump", "double_jump", "slide", "mantle", "bounce",
	"grapple_throw", "grapple_hit", "grapple_release", "bubble_up", "bubble_hit", "bubble_down",
	"hider_on", "hider_off", "uav_launch", "magnet", "phantom_on", "phantom_off", "interlink",
	"unlink", "rocket_arm", "rocket_jump", "blink", "ability_ready", "phantom_stuck",
	"reloader", "cooldown_kill", "killstreak",
]
## The sound of each active ability's use, by its id (.tres name).
const USE: Dictionary = {
	"warp": "blink", "grapple": "grapple_throw", "bubble": "bubble_up", "hider": "hider_on",
	"uav": "uav_launch", "magnet": "magnet", "phantom": "phantom_on", "interlink": "interlink",
	"rocket_jump": "rocket_arm",
}
const STEP_LEN: float = 2.2  ## m run between two steps
const STEP_MIN_SPEED: float = 1.5  ## m/s: slower than this makes no steps
const CUT_MIN: float = 0.5  ## s of cooldown gone in one frame that is Cooldown Kill, not time passing
const STREAK_PITCH: float = 0.08  ## Killstreak's sound goes up this much per stack

## A sound went out: `own` when it played in your head (your own player). For the checks.
signal played(key: String, own: bool)

var _p: Player
var _last_pos: Vector3
var _walked: float = 0.0
var _hidden: bool = false
var _phasing: bool = false
var _linked: bool = false
var _cooling: bool = false
var _stuck: bool = false
var _cd: float = 0.0
var _skip_cooldown: bool = false
var _passive_cd: float = 0.0
var _streak: int = 0
var _alive: bool = false


func bind(p: Player) -> void:
	_p = p
	_last_pos = p.global_position
	var e: PlayerEvents = p.events
	e.jumped.connect(_on_jumped)
	e.landed.connect(_on_landed)
	e.slide_started.connect(_move.bind("slide"))
	e.mantle_started.connect(_move.bind("mantle"))
	e.bounced.connect(_move.bind("bounce"))
	e.ability_used.connect(_on_ability_used)
	e.grapple_changed.connect(_on_grapple_changed)
	e.bubble_changed.connect(_on_bubble_changed)
	p.health.struck.connect(_on_struck)


func _process(delta: float) -> void:
	if _p != null:
		update(delta)


## One frame: footsteps from how far another player's body moved on the ground, and the ends of
## timed abilities (the checks call it directly).
func update(delta: float) -> void:
	var pos: Vector3 = _p.global_position
	var moved: Vector3 = pos - _last_pos
	_last_pos = pos
	var m: Motor = _p.motor
	var ground: bool = (m.contact_floor and not m.sliding) or m.wallrunning
	var speed: float = Vector2(moved.x, moved.z).length() / maxf(delta, 0.0001)
	if _local() or not _p.life.alive or not ground or speed < STEP_MIN_SPEED or speed > 60.0:
		_walked = minf(_walked, STEP_LEN * 0.5)  # the first step comes soon after you start
	else:
		_walked += Vector2(moved.x, moved.z).length()
		if _walked >= STEP_LEN:
			_walked = 0.0
			_play("step", 0.0, randf_range(0.9, 1.1))
	var s: AbilitySlots = _p.slots
	var hidden: bool = s.invis_t > 0.0
	if _hidden and not hidden:
		_play("hider_off")
	_hidden = hidden
	var phasing: bool = s.phasing > 0.0
	if _phasing and not phasing:
		_play("phantom_off")
	_phasing = phasing
	if _linked and not s.link_on:
		_play("unlink")
	_linked = s.link_on
	if phasing and s.phase_stuck and not _stuck:
		_play("phantom_stuck")
	_stuck = phasing and s.phase_stuck
	var cooling: bool = s.active_cd > 0.0
	if _cooling and not cooling and _local() and _p.life.alive and not _cut_by_kill(s):
		_play("ability_ready")
	_cooling = cooling
	_passives(s)


## Your own passive acting on a kill (state changes no one else needs to hear).
func _passives(s: AbilitySlots) -> void:
	var own: bool = _local() and _p.life.alive and _alive  # not a respawn's reset
	if own and s.passive is ReloaderAbility and s.passive_cd > 0.0 and _passive_cd <= 0.0:
		_play("reloader")
	if own and (_cut_by_kill(s) or (s.passive is CooldownKillAbility and s.skip_cooldown and not _skip_cooldown)):
		_play("cooldown_kill")
	if own and s.passive is KillstreakAbility and s.streak > _streak:
		_play("killstreak", 0.0, 1.0 + STREAK_PITCH * (s.streak - 1))
	_passive_cd = s.passive_cd
	_cd = s.active_cd
	_skip_cooldown = s.skip_cooldown
	_streak = s.streak
	_alive = _p.life.alive


## Cooldown Kill reset the cooldown since the last frame: its own sound stands in for "ready".
func _cut_by_kill(s: AbilitySlots) -> bool:
	return s.passive is CooldownKillAbility and _cd - s.active_cd > CUT_MIN


func _local() -> bool:
	return _p.input.is_multiplayer_authority()


## A movement sound: never your own.
func _move(key: String, vol_db: float = 0.0) -> void:
	if not _local():
		_play(key, vol_db)


func _on_jumped(kind: int) -> void:
	match kind:
		Motor.JumpKind.ROCKET:
			_play("rocket_jump")  # the rocket itself: you hear your own too
		Motor.JumpKind.WALL:
			_move("wall_jump")
		Motor.JumpKind.DOUBLE:
			_move("double_jump")
		_:
			_move("jump")


func _on_landed(fall_speed: float) -> void:
	_move("land", clampf(-8.0 + fall_speed * 0.5, -8.0, 0.0))  # a hard landing a bit louder


func _on_ability_used(_slot: int, ability: Ability) -> void:
	var id: String = AbilityBar._id(ability)
	if USE.has(id):
		_play(USE[id])


func _on_grapple_changed(state: int) -> void:
	if state == AbilitySlots.GrappleState.ATTACHED:
		_play("grapple_hit")
	elif state == AbilitySlots.GrappleState.NONE:
		_play("grapple_release")


func _on_bubble_changed(up: bool) -> void:
	if not up:
		_play("bubble_down")


func _on_struck() -> void:
	if _p.slots.bubble_t > 0.0:
		_play("bubble_hit")


## Plays `key`: in your head for your own player, else at this player (how loud and how far is
## Sfx's mix).
func _play(key: String, vol_db: float = 0.0, pitch: float = 1.0) -> void:
	var own: bool = _local()
	played.emit(key, own)
	if own:
		Sfx.play(key, vol_db, pitch)
	else:
		Sfx.play_at(key, _p.global_position + Vector3.UP, vol_db, -1.0, pitch)
