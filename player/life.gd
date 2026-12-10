class_name Life
extends Node
## Whether a player is alive, and their spawn protection. Everything in STATE_PROPS is rewound,
## so a replay agrees on when a player died or came back. The host's Combat decides deaths and
## respawns and asks for them with request_death / request_respawn (the Magnet pattern, as
## AbilitySlots.request_pull): the requests themselves are not rewound and each names the tick
## it happens on. life_tick / life_key (rewound) name the last request applied, and requests are
## applied in (tick, key) order, so a replay from before a request applies it again on the same
## tick, one from after it never applies it twice, and a state from the host that names a request
## this game hasn't received yet re-applies nothing older.
## Nothing here plays sound: PlayerEvents turns death_count / respawn_count into signals.

## Life state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = [
	"alive", "protect_left", "death_count", "respawn_count", "life_key", "life_tick", "look_yaw", "look_pitch",
]
static var _NET: PackedState = PackedState.new(STATE_PROPS)
## What other players' games get instead (see Player.view_state): the fields anything outside this
## component reads (events, visuals, abilities, combat). The rest only drives this player's own
## simulation, which only its own game and the host run.
const VIEW_PROPS: PackedStringArray = [
	"alive", "protect_left", "death_count", "respawn_count",
]
static var _VIEW: PackedState = PackedState.new(VIEW_PROPS)
var view_state: Variant:
	get:
		return _VIEW.pack(self)
	set(v):
		_VIEW.unpack(self, v)
## All of STATE_PROPS as one value: what netfox records and sends (see PackedState).
var net_state: Variant:
	get:
		return _NET.pack(self)
	set(v):
		_NET.unpack(self, v)

const MAX_REQUESTS: int = 8  ## requests kept (far more than a 12-tick rewind can reach back over)
## Looking around more than this in a tick ends spawn protection: TagRush's half a pixel of mouse
## at its default sensitivity (0.10 degrees a pixel).
const LOOK_EPS: float = 0.5 * 0.10 * PI / 180.0

## Seconds of spawn protection after a respawn.
@export var spawn_protection: float = 3.0

# --- State (rewound by netfox)
var alive: bool = true
var protect_left: float = 0.0  ## spawn protection left (counts down while alive)
var death_count: int = 0  ## event counter: died
var respawn_count: int = 0  ## event counter: respawned
var life_key: String = ""  ## the last request applied...
var life_tick: int = -1  ## ...and its tick
var look_yaw: float = 0.0  ## last tick's look (looking around ends protection)
var look_pitch: float = 0.0

## Requests from the host in (tick, key) order: {key, tick, respawn, pos, full, loadout}. Not rewound on purpose.
var _requests: Array[Dictionary] = []


## Host (Combat): this player dies on `tick`. `key` names the request, so asking again changes nothing.
func request_death(key: String, tick: int) -> void:
	_add({"key": key, "tick": tick, "respawn": false, "pos": Vector3.ZERO, "full": false, "loadout": {}})


## Host (Combat): this player comes back at `pos` on `tick`. `full` is a round start (whether
## they were dead or not): a Support ability's cooldown is reset too, and there is no spawn
## protection (TagRush respawn(pos, false)). `loadout` {weapon, active, passive} is the one the
## new life starts with ({} keeps the current one): picked while dead on the loadout screen.
func request_respawn(key: String, tick: int, pos: Vector3, full: bool = false, loadout: Dictionary = {}) -> void:
	_add({"key": key, "tick": tick, "respawn": true, "pos": pos, "full": full, "loadout": loadout})


## Host (Combat): on `tick`, if this player is alive, a full magazine and `loadout` ({} keeps the
## current one) where they stand: a Scrapyard break between waves. Ignored if they are dead then.
func request_resupply(key: String, tick: int, loadout: Dictionary = {}) -> void:
	_add({"key": key, "tick": tick, "respawn": false, "resupply": true, "pos": Vector3.ZERO, "full": false, "loadout": loadout})


func is_protected() -> bool:
	return alive and protect_left > 0.0


## First thing in each tick: applies, in order and once each, every request due by `tick` that
## comes after the last one the current (possibly rewound) state has applied.
func tick_requests(player: Player, tick: int) -> void:
	for req: Dictionary in _requests:
		var t: int = req["tick"]
		if t > tick:
			break
		if not _after_applied(t, req["key"]):
			continue
		life_tick = t
		life_key = req["key"]
		if req["respawn"]:
			_respawn(player, req, tick)
		elif req.get("resupply", false):
			if alive:
				_resupply(player, req)
		elif alive:
			alive = false
			protect_left = 0.0
			death_count += 1
			player.slots.on_death()  # the Killstreak ends


## What the player has done so far, for protection_tick (call before the alive tick's steps).
func activity(player: Player) -> Array:
	var m: Motor = player.motor
	var s: AbilitySlots = player.slots
	var moving_uses: int = s.active_use_count if s.active != null and s.active.use_ends_protection() else 0
	return [
		m.jump_count + m.bounce_count + m.mantle_count + moving_uses + player.weapon.shot_count,
		m.sliding, m.wallrunning, s.pull_key,
	]


## After an alive tick: protection counts down, and ends (as TagRush's _on_moved) if the player
## moved, looked around, jumped, bounced, mantled, started a slide or wallrun, fired the Grapple
## or swung on it, warped, fired, or was pulled by a Magnet this tick. Other abilities (Phantom,
## Magnet as the puller, arming Rocket Jump) don't end it, as in TagRush. `before` is activity()
## from the start of the tick.
func protection_tick(player: Player, before: Array, delta: float) -> void:
	protect_left = maxf(0.0, protect_left - delta)
	var i: PlayerInput = player.input
	var now: Array = activity(player)
	var swinging: bool = player.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED  # TagRush _apply_grapple
	var acted: bool = int(now[0]) != int(before[0]) or (now[1] and not before[1]) \
		or (now[2] and not before[2]) or now[3] != before[3] or swinging
	var looked: bool = absf(angle_difference(look_yaw, i.yaw)) > LOOK_EPS or absf(i.pitch - look_pitch) > LOOK_EPS
	if acted or looked or i.move != Vector2.ZERO:
		protect_left = 0.0
	look_yaw = i.yaw
	look_pitch = i.pitch


## `req` is the respawn request; whether its loadout changed the active ability is kept on it the
## first time, so a replay of this tick (the ability already swapped) resets the same way.
func _respawn(player: Player, req: Dictionary, tick: int) -> void:
	var full: bool = req["full"]
	var loadout: Dictionary = req["loadout"]
	if not loadout.is_empty():
		var changed: bool = player.apply_loadout(str(loadout["weapon"]), str(loadout["active"]), str(loadout["passive"]))
		if not req.has("new_active"):
			req["new_active"] = changed
	var new_active: bool = req.get("new_active", false)
	player.teleport(req["pos"])
	player.motor.reset_state()
	player.motor.refresh_contacts()  # on the floor at the spawn from the first tick
	# A Support ability's cooldown carries on, except into a new round or onto a different ability.
	player.slots.reset_state(not full and not new_active)
	player.slots.skip_pulls_until(tick)  # nothing asked of the old life pulls the new one
	player.slots.skip_kill_bonuses_until(tick)  # ...or rewards it for the old life's kills
	player.slots.skip_link_breaks_until(tick)  # ...or starts a cooldown for the old life's link
	player.weapon.refill()
	alive = true
	protect_left = 0.0 if full else spawn_protection
	respawn_count += 1
	look_yaw = player.input.yaw  # where you were looking while dead doesn't count as looking around
	look_pitch = player.input.pitch


## A resupply while alive: the loadout (if any) and a full magazine, no move. A new active ability
## starts fresh (no cooldown carried over from the old one).
func _resupply(player: Player, req: Dictionary) -> void:
	var loadout: Dictionary = req["loadout"]
	if not loadout.is_empty():
		var changed: bool = player.apply_loadout(str(loadout["weapon"]), str(loadout["active"]), str(loadout["passive"]))
		if not req.has("new_active"):
			req["new_active"] = changed
	if req.get("new_active", false):
		player.slots.reset_state()
	player.weapon.refill()


## True if a request (t, key) comes after the last applied one (life_tick, life_key).
func _after_applied(t: int, key: String) -> bool:
	return t > life_tick or (t == life_tick and key > life_key)


func _add(req: Dictionary) -> void:
	for r: Dictionary in _requests:
		if r["key"] == req["key"]:
			return
	var at: int = _requests.size()
	while at > 0 and (int(_requests[at - 1]["tick"]) > int(req["tick"]) \
			or (int(_requests[at - 1]["tick"]) == int(req["tick"]) and String(_requests[at - 1]["key"]) > String(req["key"]))):
		at -= 1
	_requests.insert(at, req)
	if _requests.size() > MAX_REQUESTS:
		_requests.pop_front()
