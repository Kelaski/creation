class_name PlayerSounds
extends Node
## The sounds one player makes (placeholders from Sfx; docs/decisions/2026-12-04-hud-sounds-minimap.md),
## all from PlayerEvents and the rewound state, so nothing here is rollback state:
## - Movement (steps, jumps, landings, slides, mantles, bounces): only other players', at their
##   place. You never hear your own.
## - Abilities: each use, the grapple latching and letting go, the bubble going up, taking a hit and
##   going down, Hider and Phantom ending, a link breaking. Your own play in your head, others' at
##   their place. Your own ability coming off cooldown pings.
## Effects keeps the gun, reload, hurt and respawn sounds. Made and bound by Player.

## Every Sfx key this can play.
const ALL: Array[String] = [
	"step", "land", "jump", "wall_jump", "double_jump", "slide", "mantle", "bounce",
	"grapple_throw", "grapple_hit", "grapple_release", "bubble_up", "bubble_hit", "bubble_down",
	"hider_on", "hider_off", "uav_launch", "magnet", "phantom_on", "phantom_off", "interlink",
	"unlink", "rocket_arm", "rocket_jump", "warp", "ability_ready",
]
## The sound of each active ability's use, by its id (.tres name).
const USE: Dictionary = {
	"warp": "warp", "grapple": "grapple_throw", "bubble": "bubble_up", "hider": "hider_on",
	"uav": "uav_launch", "magnet": "magnet", "phantom": "phantom_on", "interlink": "interlink",
	"rocket_jump": "rocket_arm",
}
const STEP_LEN: float = 2.2  ## m run between two steps
const STEP_MIN_SPEED: float = 1.5  ## m/s: slower than this makes no steps
const STEP_RANGE: float = 35.0  ## m a step carries
const MOVE_RANGE: float = 50.0  ## m jumps, landings and slides carry
const ABILITY_RANGE: float = 70.0

## A sound went out: `own` when it played in your head (your own player). For the checks.
signal played(key: String, own: bool)

var _p: Player
var _last_pos: Vector3
var _walked: float = 0.0
var _hidden: bool = false
var _phasing: bool = false
var _linked: bool = false
var _cooling: bool = false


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
			_play("step", -8.0, STEP_RANGE, randf_range(0.9, 1.1))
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
	var cooling: bool = s.active_cd > 0.0
	if _cooling and not cooling and _local() and _p.life.alive:
		_play("ability_ready", -4.0)
	_cooling = cooling


func _local() -> bool:
	return _p.input.is_multiplayer_authority()


## A movement sound: never your own.
func _move(key: String, vol_db: float = 0.0) -> void:
	if not _local():
		_play(key, vol_db, MOVE_RANGE)


func _on_jumped(kind: int) -> void:
	match kind:
		Motor.JumpKind.ROCKET:
			_play("rocket_jump")  # the rocket itself: you hear your own too
		Motor.JumpKind.WALL:
			_move("wall_jump")
		Motor.JumpKind.DOUBLE:
			_move("double_jump")
		_:
			_move("jump", -4.0)


func _on_landed(fall_speed: float) -> void:
	_move("land", clampf(-14.0 + fall_speed, -14.0, 0.0))


func _on_ability_used(_slot: int, ability: Ability) -> void:
	var id: String = AbilityBar._id(ability)
	if USE.has(id):
		_play(USE[id])


func _on_grapple_changed(state: int) -> void:
	if state == AbilitySlots.GrappleState.ATTACHED:
		_play("grapple_hit")
	elif state == AbilitySlots.GrappleState.NONE:
		_play("grapple_release", -4.0)


func _on_bubble_changed(up: bool) -> void:
	if not up:
		_play("bubble_down")


func _on_struck() -> void:
	if _p.slots.bubble_t > 0.0:
		_play("bubble_hit")


## Plays `key`: in your head for your own player, else at this player.
func _play(key: String, vol_db: float = 0.0, reach: float = ABILITY_RANGE, pitch: float = 1.0) -> void:
	var own: bool = _local()
	played.emit(key, own)
	if own:
		Sfx.play(key, vol_db, pitch)
	else:
		Sfx.play_at(key, _p.global_position + Vector3.UP, vol_db, reach, pitch)
