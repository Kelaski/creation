class_name Life
extends Node
## Whether a player is alive, and their spawn protection. Everything in STATE_PROPS is rewound,
## so a replay agrees on when a player died or came back. The host's Combat decides deaths and
## respawns and asks for them with request_death / request_respawn (the Magnet pattern, as
## AbilitySlots.request_pull): the requests themselves are not rewound, each names the tick it
## happens on, and life_key (rewound) remembers the last one applied, so a replay from before a
## request applies it again on the same tick, and one from after it never applies it twice.
## Nothing here plays sound: PlayerEvents turns death_count / respawn_count into signals.

## Life state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = ["alive", "protect_left", "death_count", "respawn_count", "life_key"]
const MAX_REQUESTS: int = 8  ## requests kept (far more than a 12-tick rewind can reach back over)

## Seconds of spawn protection after a respawn.
@export var spawn_protection: float = 3.0

# --- State (rewound by netfox)
var alive: bool = true
var protect_left: float = 0.0  ## spawn protection left (counts down while alive)
var death_count: int = 0  ## event counter: died
var respawn_count: int = 0  ## event counter: respawned
var life_key: String = ""  ## the last request applied

## Requests from the host, oldest tick first: {key, tick, respawn, pos}. Not rewound on purpose.
var _requests: Array[Dictionary] = []


## Host (Combat): this player dies on `tick`. `key` names the request, so asking again changes nothing.
func request_death(key: String, tick: int) -> void:
	_add({"key": key, "tick": tick, "respawn": false, "pos": Vector3.ZERO})


## Host (Combat): this player comes back at `pos` on `tick`.
func request_respawn(key: String, tick: int, pos: Vector3) -> void:
	_add({"key": key, "tick": tick, "respawn": true, "pos": pos})


func is_protected() -> bool:
	return alive and protect_left > 0.0


## First thing in each tick: applies every request due by `tick` that the current (possibly
## rewound) state hasn't applied yet, in order, once each.
func tick_requests(player: Player, tick: int) -> void:
	var i: int = _index_of(life_key) + 1
	while i < _requests.size() and int(_requests[i]["tick"]) <= tick:
		var req: Dictionary = _requests[i]
		life_key = req["key"]
		if req["respawn"]:
			_respawn(player, req["pos"], tick)
		elif alive:
			alive = false
			protect_left = 0.0
			death_count += 1
		i += 1


## Called by Player on ticks it is alive.
func count_down(delta: float) -> void:
	protect_left = maxf(0.0, protect_left - delta)


func _respawn(player: Player, pos: Vector3, tick: int) -> void:
	player.teleport(pos)
	player.motor.reset_state()
	player.motor.refresh_contacts()  # on the floor at the spawn from the first tick
	player.slots.reset_state()
	player.slots.skip_pulls_until(tick)  # nothing asked of the old life pulls the new one
	player.weapon.refill()
	alive = true
	protect_left = spawn_protection
	respawn_count += 1


func _add(req: Dictionary) -> void:
	if _index_of(req["key"]) >= 0:
		return
	var at: int = _requests.size()
	while at > 0 and int(_requests[at - 1]["tick"]) > int(req["tick"]):
		at -= 1
	_requests.insert(at, req)
	if _requests.size() > MAX_REQUESTS:
		_requests.pop_front()  # a dropped key reads as "before everything left", which it is


func _index_of(key: String) -> int:
	if key == "":
		return -1
	for i: int in _requests.size():
		if _requests[i]["key"] == key:
			return i
	return -1
