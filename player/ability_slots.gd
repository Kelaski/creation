class_name AbilitySlots
extends Node
## The player's equipped abilities: one active (used with the Use Ability key) and one passive.
## Motor asks it for multipliers and jump hooks; passives answer those, as in TagRush. All the
## ability state that changes in a match is here, so netfox can save and rewind it.

enum GrappleState { NONE, FLYING, ATTACHED }

const MASK_PHASE: int = Motor.L_FLOOR | Motor.L_SOLID | Motor.L_SKY  ## phasing: through walls and doors
const MASK_PHASE_DOWN: int = Motor.L_SOLID | Motor.L_SKY  ## dropping through a floor too
const DOUBLE_TAP: float = 0.35  ## crouch taps this close together drop you through a floor while phasing

## Ability state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = [
	"active_cd", "active_time", "active_use_count", "rocket_armed",
	"grapple_state", "grapple_point", "grapple_t", "hook_pos", "hook_dir", "hook_dist", "rope_len",
	"phasing", "floor_phase", "crouch_tap_age", "phase_stuck",
	"pull_t", "pull_from", "pull_to", "pull_time", "pull_key",
	"bubble_t", "bubble_break_key",
	"passive_cd", "streak", "kill_tick", "kill_key",
	"invis_t", "uav_left", "uav_next", "uav_pulse_count", "link_on", "link_break_key",
	"grapple_target", "grapple_offset", "skip_cooldown",
]
static var _NET: PackedState = PackedState.new(STATE_PROPS)
## What other players' games get instead (see Player.view_state): the fields anything outside this
## component reads (events, visuals, abilities, combat). The rest only drives this player's own
## simulation, which only its own game and the host run.
const VIEW_PROPS: PackedStringArray = [
	"active_cd", "active_use_count", "rocket_armed", "grapple_state", "grapple_point", "grapple_t",
	"hook_pos", "hook_dir", "hook_dist", "rope_len", "phasing", "phase_stuck",
	"pull_key", "bubble_t", "passive_cd", "streak", "invis_t", "uav_left",
	"uav_next", "uav_pulse_count", "link_on", "grapple_target", "grapple_offset",
]
static var _VIEW: PackedState = PackedState.new(VIEW_PROPS)
var view_state: Variant:
	get:
		return _pack_view()
	set(v):
		_unpack_view(v)
## All of STATE_PROPS as one value: what netfox records and sends (see PackedState).
var net_state: Variant:
	get:
		return _pack_state()
	set(v):
		_unpack_state(v)

const MAX_KILL_REQUESTS: int = 8  ## kill bonuses kept (far more than a 12-tick rewind can reach back over)

@export var active: Ability
@export var passive: Ability

# --- State (rewound by netfox)
var active_cd: float = 0.0  ## cooldown left on the active ability
var active_time: float = 0.0  ## time left on a running active ability
var active_use_count: int = 0  ## event counter: the active ability was used
var rocket_armed: bool = false  ## Rocket Jump: the next jump launches you
var grapple_state: int = GrappleState.NONE
var grapple_point: Vector3 = Vector3.ZERO  ## where the hook is attached
var grapple_t: float = 0.0  ## time left on the rope
var hook_pos: Vector3 = Vector3.ZERO  ## flying hook: where it was thrown from...
var hook_dir: Vector3 = Vector3.ZERO  ## ...which way...
var hook_dist: float = 0.0  ## ...and how far it has gone
var rope_len: float = 0.0  ## only ever shortens, so you swing below the anchor
var phasing: float = 0.0  ## Phantom: time left passing through walls
var floor_phase: float = 0.0  ## Phantom: time left dropping through floors
var phase_stuck: bool = false  ## Phantom: the phase is over but you're still inside something (the host hurts you)
var crouch_tap_age: float = 10.0  ## time since the last crouch tap (double tap)
var pull_t: float = 0.0  ## Magnet: being pulled to a teammate for this much longer
var pull_from: Vector3 = Vector3.ZERO
var pull_to: Vector3 = Vector3.ZERO
var pull_time: float = 0.5  ## length of the current pull
var pull_key: String = ""  ## which pull request was started ("puller@tick")
var bubble_t: float = 0.0  ## Bubble: time left (the shield's health is the host's, in Combat)
var bubble_break_key: String = ""  ## the last Bubble break request applied
var passive_cd: float = 0.0  ## cooldown left on the passive (Reloader)
var streak: int = 0  ## Killstreak: kills stacked this life (changes speed and reload)
var kill_tick: int = -1  ## the last kill bonus applied (its tick...
var kill_key: String = ""  ## ...and its key), as Life's life_tick / life_key
var invis_t: float = 0.0  ## Hider: time left nearly invisible
var uav_left: int = 0  ## UAV: pulses still to send...
var uav_next: float = 0.0  ## ...and how long until the next one
var uav_pulse_count: int = 0  ## event counter: a UAV pulse went out (the host sends it to the team)
var link_on: bool = false  ## Interlink: you asked for a link that hasn't broken (the link is the host's)
var link_break_key: String = ""  ## the last Interlink break request applied
var grapple_target: int = 0  ## the player the hook is in (their peer id), 0 for none...
var grapple_offset: Vector3 = Vector3.ZERO  ## ...and where on them, from their feet
var skip_cooldown: bool = false  ## Cooldown Kill: the running ability will end with no cooldown

## Set by Player before each tick (abilities that make requests use it). Not state.
var current_tick: int = 0
## Host: the latest Magnet pull asked of this player. Not rewound on purpose: a replay from before
## its tick has to find it again and start it on the same tick.
var _pull_request: Dictionary = {}
## Host: the latest Bubble break asked of this player ({key, tick}); not rewound, for the same reason.
var _bubble_break: Dictionary = {}
## Host: kill bonuses asked for this player, {key, tick} in (tick, key) order; not rewound, for the same reason.
var _kill_requests: Array[Dictionary] = []
## Host: the latest Interlink break asked of this player ({key, tick, cooldown}); not rewound, as above.
var _link_break: Dictionary = {}
## Set by Player: the gun a kill bonus (Reloader) refills. Not state.
var weapon: PlayerWeapon

## Host only: an ability asks the host for something that involves another player ("link",
## "unlink", "yank"), from inside a tick, replays included (Combat acts once per key).
signal host_request(kind: StringName, target: Player, tick: int)


## Back to nothing running and nothing cooling down (spawning, respawning, tests). pull_key and
## the pull request stay: the request isn't rewound (a replay must find it again), and the key is
## what stops a pull that already happened from starting again.
## With `respawning`, a Support ability's cooldown carries on (TagRush respawn: Support cooldowns
## carry on through death).
func reset_state(respawning: bool = false) -> void:
	if not (respawning and active != null and active.is_support()):
		active_cd = 0.0
	active_time = 0.0
	active_use_count = 0
	rocket_armed = false
	grapple_state = GrappleState.NONE
	grapple_point = Vector3.ZERO
	grapple_t = 0.0
	hook_pos = Vector3.ZERO
	hook_dir = Vector3.ZERO
	hook_dist = 0.0
	rope_len = 0.0
	phasing = 0.0
	floor_phase = 0.0
	phase_stuck = false
	crouch_tap_age = 10.0
	pull_t = 0.0
	pull_from = Vector3.ZERO
	pull_to = Vector3.ZERO
	pull_time = 0.5
	bubble_t = 0.0
	passive_cd = 0.0
	streak = 0
	invis_t = 0.0
	uav_left = 0
	uav_next = 0.0
	link_on = false
	grapple_target = 0
	grapple_offset = Vector3.ZERO
	skip_cooldown = false


## The cooldown of an ability that was running starts now (Bubble, Hider, UAV, Interlink), unless
## you got a kill while it ran (Cooldown Kill).
func start_cooldown() -> void:
	active_cd = 0.0 if skip_cooldown else active.cd
	skip_cooldown = false


## Died: the streak ends, Hider's invisibility and UAV's pulses stop (TagRush set_alive; the rest
## is reset on respawn).
func on_death() -> void:
	streak = 0
	invis_t = 0.0
	_apply_link_break()  # Interlink: a death breaks the link on its tick, starting the (Support) cooldown
	if uav_left > 0 and active is UavAbility:  # the pulses stop, and the cooldown starts
		start_cooldown()
	uav_left = 0


## Hider ends (its time ran out, or a shot on this tick): the cooldown starts.
func end_invis() -> void:
	if invis_t <= 0.0:
		return
	invis_t = 0.0
	if active is HiderAbility:
		start_cooldown()


## Respawning on `tick`: an Interlink break asked for on or before it belonged to the life that ended.
func skip_link_breaks_until(tick: int) -> void:
	if not _link_break.is_empty() and int(_link_break["tick"]) <= tick:
		link_break_key = _link_break["key"]


## Respawning on `tick`: kill bonuses asked for on or before it belonged to the life that ended.
func skip_kill_bonuses_until(tick: int) -> void:
	if tick > kill_tick or (tick == kill_tick and kill_key < "￿"):
		kill_tick = tick
		kill_key = "￿"


## Respawning on `tick`: a pull asked for on or before it belonged to the life that ended, so it
## counts as done (rewound state only, so replays agree).
func skip_pulls_until(tick: int) -> void:
	if not _pull_request.is_empty() and int(_pull_request["tick"]) <= tick:
		pull_key = _pull_request["key"]


## Runs every tick between Motor.begin_tick and Motor.finish_tick.
func tick(input: PlayerInput, motor: Motor, delta: float) -> void:
	_apply_bubble_break()
	_apply_link_break()
	_apply_kill_bonuses(input)
	active_cd = maxf(0.0, active_cd - delta)
	passive_cd = maxf(0.0, passive_cd - delta)
	active_time = maxf(0.0, active_time - delta)
	crouch_tap_age += delta
	if input.crouch_pressed or input.crouch_only_pressed:
		if phasing > 0.0 and crouch_tap_age < DOUBLE_TAP:
			floor_phase = 0.4  # Phantom: drop through the floor
		crouch_tap_age = 0.0
	if floor_phase > 0.0:
		floor_phase -= delta
		if floor_phase <= 0.0 and motor.probe().overlaps(Motor.L_FLOOR):
			floor_phase = 0.05  # still inside the floor: keep falling through
	if active != null:
		if input.ability_pressed and not active.switch_off(self, motor) and active_cd <= 0.0:
			if active.use(self, motor):
				active_use_count += 1
		active.tick(self, motor, input, delta)
	if passive != null:
		passive.tick(self, motor, input, delta)


## Magnet (host): ask this player to be pulled to `to` over `time` seconds from `tick` on. `key`
## names the request ("puller@tick"), so the puller's replays repeat it instead of adding more.
func request_pull(key: String, tick: int, to: Vector3, time: float) -> void:
	_pull_request = {"key": key, "tick": tick, "to": to, "time": maxf(time, 0.01)}


## Bubble (host, Combat): this player's Bubble broke on `tick`. `key` names the break, so asking
## again changes nothing.
func request_bubble_break(key: String, tick: int) -> void:
	_bubble_break = {"key": key, "tick": tick}


## Applies a requested break on its tick (once, even across replays): the bubble ends and its
## cooldown starts.
func _apply_bubble_break() -> void:
	if _bubble_break.is_empty() or current_tick < int(_bubble_break["tick"]) or bubble_break_key == String(_bubble_break["key"]):
		return
	bubble_break_key = _bubble_break["key"]
	if bubble_t > 0.0:
		bubble_t = 0.0
		if active is BubbleAbility:
			start_cooldown()


## Interlink (host, Combat): this player's link broke, or was refused, on `tick`. With `cooldown`
## (a break) the cooldown starts then; a refusal just ends it. `key` names it, so asking again
## changes nothing.
func request_link_break(key: String, tick: int, cooldown: bool) -> void:
	_link_break = {"key": key, "tick": tick, "cooldown": cooldown}


func _apply_link_break() -> void:
	if _link_break.is_empty() or current_tick < int(_link_break["tick"]) or link_break_key == String(_link_break["key"]):
		return
	link_break_key = _link_break["key"]
	if link_on:
		link_on = false
		active_time = 0.0
		if bool(_link_break["cooldown"]) and active is InterlinkAbility:
			start_cooldown()
		else:
			skip_cooldown = false  # refused: that use never happened


## Kill (host, Combat): this player killed someone on `tick`. `key` names the kill, so asking again
## changes nothing. Their abilities' on_kill runs when the tick comes, inside the tick.
func request_kill_bonus(key: String, tick: int) -> void:
	for r: Dictionary in _kill_requests:
		if r["key"] == key:
			return
	var at: int = _kill_requests.size()
	while at > 0 and (int(_kill_requests[at - 1]["tick"]) > tick \
			or (int(_kill_requests[at - 1]["tick"]) == tick and String(_kill_requests[at - 1]["key"]) > key)):
		at -= 1
	_kill_requests.insert(at, {"key": key, "tick": tick})
	if _kill_requests.size() > MAX_KILL_REQUESTS:
		_kill_requests.pop_front()


## Applies, in order and once each, every kill bonus due by this tick that comes after the last one
## the current (possibly rewound) state has applied: so a replay applies the same ones on the same ticks.
func _apply_kill_bonuses(input: PlayerInput) -> void:
	for r: Dictionary in _kill_requests:
		var t: int = r["tick"]
		if t > current_tick:
			break
		if t < kill_tick or (t == kill_tick and String(r["key"]) <= kill_key):
			continue
		kill_tick = t
		kill_key = r["key"]
		if active != null:
			active.on_kill(self, input)
		if passive != null:
			passive.on_kill(self, input)


func _start_pull(motor: Motor, to: Vector3, time: float) -> void:
	pull_t = time
	pull_time = time
	pull_from = motor.body().global_position
	pull_to = to
	motor.body().velocity = Vector3.ZERO
	motor.hvel = Vector3.ZERO
	motor.sliding = false
	motor.mantle_t = 0.0
	motor.vault_t = 0.0
	if motor.wallrunning:
		motor.end_wallrun()
	end_grapple()


## Starts a requested pull on its tick (once per request, even across replays), then while being
## pulled you fly straight to the teammate and do nothing else. True while pulling.
func tick_pull(motor: Motor, delta: float, tick: int) -> bool:
	if not _pull_request.is_empty() and tick >= int(_pull_request["tick"]) and pull_key != String(_pull_request["key"]):
		pull_key = _pull_request["key"]
		_start_pull(motor, _pull_request["to"], _pull_request["time"])
	if pull_t <= 0.0:
		return false
	pull_t = maxf(0.0, pull_t - delta)
	motor.body().global_position = pull_from.lerp(pull_to, 1.0 - pull_t / pull_time)
	motor.body().velocity = Vector3.ZERO
	return true


## Lets go of the rope (or reels the hook in), with the short miss cooldown if it never latched.
func end_grapple() -> void:
	if grapple_state == GrappleState.NONE:
		return
	if grapple_state == GrappleState.FLYING and active is GrappleAbility:
		active_cd = maxf(active_cd, (active as GrappleAbility).miss_cd)
	grapple_state = GrappleState.NONE
	grapple_target = 0


func speed_mult(motor: Motor) -> float:
	return passive.speed_mult(motor) if passive else 1.0


func gravity_mult() -> float:
	return passive.gravity_mult() if passive else 1.0


func air_accel_mult() -> float:
	return passive.air_accel_mult() if passive else 1.0


func air_strafe_mult() -> float:
	return passive.air_strafe_mult() if passive else 1.0


func speed_cap_bonus() -> float:
	return passive.speed_cap_bonus() if passive else 0.0


func extra_wall_jumps() -> int:
	return passive.extra_wall_jumps() if passive else 0


## Upward speed for a jump: v normally; an armed Rocket Jump launches higher.
func jump_speed(v: float, motor: Motor) -> float:
	return active.jump_speed(v, self, motor) if active else v


## A jump pressed in the air with no wall or coyote time: true if an ability used it (Double Jump).
func try_air_jump(motor: Motor) -> bool:
	return passive.try_air_jump(self, motor) if passive else false


## The body's collision mask this tick: Phantom passes through walls (and floors when dropping).
func collision_mask_now() -> int:
	if floor_phase > 0.0:
		return MASK_PHASE_DOWN
	if phasing > 0.0:
		return MASK_PHASE
	return Motor.MASK_FULL


#region generated: packed state (tests/headless/packed_codegen_check -- --write). Do not edit.
# The same bytes as PackedState gives for STATE_PROPS and VIEW_PROPS, reading the fields directly.

func _pack_state() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(5)
	b.seek(5)
	var m0: int = 0
	var m1: int = 0
	var m2: int = 0
	var m3: int = 0
	var m4: int = 0
	if active_cd != 0.0:
		b.put_float(active_cd)
		m0 |= 1
	if active_time != 0.0:
		b.put_float(active_time)
		m0 |= 2
	if active_use_count != 0:
		b.put_32(active_use_count)
		m0 |= 4
	if rocket_armed:
		m0 |= 8
	if grapple_state != 0:
		b.put_32(grapple_state)
		m0 |= 16
	if grapple_point != Vector3.ZERO:
		b.put_float(grapple_point.x)
		b.put_float(grapple_point.y)
		b.put_float(grapple_point.z)
		m0 |= 32
	if grapple_t != 0.0:
		b.put_float(grapple_t)
		m0 |= 64
	if hook_pos != Vector3.ZERO:
		b.put_float(hook_pos.x)
		b.put_float(hook_pos.y)
		b.put_float(hook_pos.z)
		m0 |= 128
	if hook_dir != Vector3.ZERO:
		b.put_float(hook_dir.x)
		b.put_float(hook_dir.y)
		b.put_float(hook_dir.z)
		m1 |= 1
	if hook_dist != 0.0:
		b.put_float(hook_dist)
		m1 |= 2
	if rope_len != 0.0:
		b.put_float(rope_len)
		m1 |= 4
	if phasing != 0.0:
		b.put_float(phasing)
		m1 |= 8
	if floor_phase != 0.0:
		b.put_float(floor_phase)
		m1 |= 16
	if crouch_tap_age != 0.0:
		b.put_float(crouch_tap_age)
		m1 |= 32
	if phase_stuck:
		m1 |= 64
	if pull_t != 0.0:
		b.put_float(pull_t)
		m1 |= 128
	if pull_from != Vector3.ZERO:
		b.put_float(pull_from.x)
		b.put_float(pull_from.y)
		b.put_float(pull_from.z)
		m2 |= 1
	if pull_to != Vector3.ZERO:
		b.put_float(pull_to.x)
		b.put_float(pull_to.y)
		b.put_float(pull_to.z)
		m2 |= 2
	if pull_time != 0.0:
		b.put_float(pull_time)
		m2 |= 4
	if not pull_key.is_empty():
		b.put_utf8_string(pull_key)
		m2 |= 8
	if bubble_t != 0.0:
		b.put_float(bubble_t)
		m2 |= 16
	if not bubble_break_key.is_empty():
		b.put_utf8_string(bubble_break_key)
		m2 |= 32
	if passive_cd != 0.0:
		b.put_float(passive_cd)
		m2 |= 64
	if streak != 0:
		b.put_32(streak)
		m2 |= 128
	if kill_tick != 0:
		b.put_32(kill_tick)
		m3 |= 1
	if not kill_key.is_empty():
		b.put_utf8_string(kill_key)
		m3 |= 2
	if invis_t != 0.0:
		b.put_float(invis_t)
		m3 |= 4
	if uav_left != 0:
		b.put_32(uav_left)
		m3 |= 8
	if uav_next != 0.0:
		b.put_float(uav_next)
		m3 |= 16
	if uav_pulse_count != 0:
		b.put_32(uav_pulse_count)
		m3 |= 32
	if link_on:
		m3 |= 64
	if not link_break_key.is_empty():
		b.put_utf8_string(link_break_key)
		m3 |= 128
	if grapple_target != 0:
		b.put_32(grapple_target)
		m4 |= 1
	if grapple_offset != Vector3.ZERO:
		b.put_float(grapple_offset.x)
		b.put_float(grapple_offset.y)
		b.put_float(grapple_offset.z)
		m4 |= 2
	if skip_cooldown:
		m4 |= 4
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	out[2] = m2
	out[3] = m3
	out[4] = m4
	return out


func _unpack_state(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 5:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(5)
	var m0: int = d[0]
	var m1: int = d[1]
	var m2: int = d[2]
	var m3: int = d[3]
	var m4: int = d[4]
	active_cd = b.get_float() if m0 & 1 else 0.0
	active_time = b.get_float() if m0 & 2 else 0.0
	active_use_count = b.get_32() if m0 & 4 else 0
	rocket_armed = m0 & 8 != 0
	grapple_state = b.get_32() if m0 & 16 else 0
	grapple_point = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 32 else Vector3.ZERO
	grapple_t = b.get_float() if m0 & 64 else 0.0
	hook_pos = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 128 else Vector3.ZERO
	hook_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m1 & 1 else Vector3.ZERO
	hook_dist = b.get_float() if m1 & 2 else 0.0
	rope_len = b.get_float() if m1 & 4 else 0.0
	phasing = b.get_float() if m1 & 8 else 0.0
	floor_phase = b.get_float() if m1 & 16 else 0.0
	crouch_tap_age = b.get_float() if m1 & 32 else 0.0
	phase_stuck = m1 & 64 != 0
	pull_t = b.get_float() if m1 & 128 else 0.0
	pull_from = Vector3(b.get_float(), b.get_float(), b.get_float()) if m2 & 1 else Vector3.ZERO
	pull_to = Vector3(b.get_float(), b.get_float(), b.get_float()) if m2 & 2 else Vector3.ZERO
	pull_time = b.get_float() if m2 & 4 else 0.0
	pull_key = b.get_utf8_string() if m2 & 8 else ""
	bubble_t = b.get_float() if m2 & 16 else 0.0
	bubble_break_key = b.get_utf8_string() if m2 & 32 else ""
	passive_cd = b.get_float() if m2 & 64 else 0.0
	streak = b.get_32() if m2 & 128 else 0
	kill_tick = b.get_32() if m3 & 1 else 0
	kill_key = b.get_utf8_string() if m3 & 2 else ""
	invis_t = b.get_float() if m3 & 4 else 0.0
	uav_left = b.get_32() if m3 & 8 else 0
	uav_next = b.get_float() if m3 & 16 else 0.0
	uav_pulse_count = b.get_32() if m3 & 32 else 0
	link_on = m3 & 64 != 0
	link_break_key = b.get_utf8_string() if m3 & 128 else ""
	grapple_target = b.get_32() if m4 & 1 else 0
	grapple_offset = Vector3(b.get_float(), b.get_float(), b.get_float()) if m4 & 2 else Vector3.ZERO
	skip_cooldown = m4 & 4 != 0
	return true


func _pack_view() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(3)
	b.seek(3)
	var m0: int = 0
	var m1: int = 0
	var m2: int = 0
	if active_cd != 0.0:
		b.put_float(active_cd)
		m0 |= 1
	if active_use_count != 0:
		b.put_32(active_use_count)
		m0 |= 2
	if rocket_armed:
		m0 |= 4
	if grapple_state != 0:
		b.put_32(grapple_state)
		m0 |= 8
	if grapple_point != Vector3.ZERO:
		b.put_float(grapple_point.x)
		b.put_float(grapple_point.y)
		b.put_float(grapple_point.z)
		m0 |= 16
	if grapple_t != 0.0:
		b.put_float(grapple_t)
		m0 |= 32
	if hook_pos != Vector3.ZERO:
		b.put_float(hook_pos.x)
		b.put_float(hook_pos.y)
		b.put_float(hook_pos.z)
		m0 |= 64
	if hook_dir != Vector3.ZERO:
		b.put_float(hook_dir.x)
		b.put_float(hook_dir.y)
		b.put_float(hook_dir.z)
		m0 |= 128
	if hook_dist != 0.0:
		b.put_float(hook_dist)
		m1 |= 1
	if rope_len != 0.0:
		b.put_float(rope_len)
		m1 |= 2
	if phasing != 0.0:
		b.put_float(phasing)
		m1 |= 4
	if phase_stuck:
		m1 |= 8
	if not pull_key.is_empty():
		b.put_utf8_string(pull_key)
		m1 |= 16
	if bubble_t != 0.0:
		b.put_float(bubble_t)
		m1 |= 32
	if passive_cd != 0.0:
		b.put_float(passive_cd)
		m1 |= 64
	if streak != 0:
		b.put_32(streak)
		m1 |= 128
	if invis_t != 0.0:
		b.put_float(invis_t)
		m2 |= 1
	if uav_left != 0:
		b.put_32(uav_left)
		m2 |= 2
	if uav_next != 0.0:
		b.put_float(uav_next)
		m2 |= 4
	if uav_pulse_count != 0:
		b.put_32(uav_pulse_count)
		m2 |= 8
	if link_on:
		m2 |= 16
	if grapple_target != 0:
		b.put_32(grapple_target)
		m2 |= 32
	if grapple_offset != Vector3.ZERO:
		b.put_float(grapple_offset.x)
		b.put_float(grapple_offset.y)
		b.put_float(grapple_offset.z)
		m2 |= 64
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	out[2] = m2
	return out


func _unpack_view(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 3:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(3)
	var m0: int = d[0]
	var m1: int = d[1]
	var m2: int = d[2]
	active_cd = b.get_float() if m0 & 1 else 0.0
	active_use_count = b.get_32() if m0 & 2 else 0
	rocket_armed = m0 & 4 != 0
	grapple_state = b.get_32() if m0 & 8 else 0
	grapple_point = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 16 else Vector3.ZERO
	grapple_t = b.get_float() if m0 & 32 else 0.0
	hook_pos = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 64 else Vector3.ZERO
	hook_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m0 & 128 else Vector3.ZERO
	hook_dist = b.get_float() if m1 & 1 else 0.0
	rope_len = b.get_float() if m1 & 2 else 0.0
	phasing = b.get_float() if m1 & 4 else 0.0
	phase_stuck = m1 & 8 != 0
	pull_key = b.get_utf8_string() if m1 & 16 else ""
	bubble_t = b.get_float() if m1 & 32 else 0.0
	passive_cd = b.get_float() if m1 & 64 else 0.0
	streak = b.get_32() if m1 & 128 else 0
	invis_t = b.get_float() if m2 & 1 else 0.0
	uav_left = b.get_32() if m2 & 2 else 0
	uav_next = b.get_float() if m2 & 4 else 0.0
	uav_pulse_count = b.get_32() if m2 & 8 else 0
	link_on = m2 & 16 != 0
	grapple_target = b.get_32() if m2 & 32 else 0
	grapple_offset = Vector3(b.get_float(), b.get_float(), b.get_float()) if m2 & 64 else Vector3.ZERO
	return true

#endregion
