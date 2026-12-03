class_name RemoteView
extends Node
## How someone else's player is drawn, on the host and on joiners: a little in the past, blending
## between states that are final, so a state or input that arrives late or not at all (packet loss,
## jitter) is smoothed over instead of holding the body still and then jumping it forward.
##
## Two delays, both eased so nobody is seen to stop or jump when they change:
## - The clock (`shown_tick`, shared by every player drawn here): the newest final tick here minus
##   `buffer_ticks`, which grows when states come in too late to blend (this game's own connection
##   is jittery) and shrinks back slowly while they arrive on time.
## - The player's own lateness (`lag_ticks`): how far behind the host's tick that player's inputs
##   reach it. The host measures it (a high percentile over the last second) and sends it to
##   everyone, so a player with a slow or jittery connection is drawn further back, smoothly, on
##   every screen, and nobody else is held back by them. Lateness over MAX_LAG_S is not covered:
##   that player stutters (they are lagging) and shots aim where they really were.
##
## Lag compensation uses the same numbers: PlayerInput sends `shown_tick` as view_tick, and the
## host rewinds each victim a further `lag_ticks` (LagCompensation.record keeps it per tick).
##
## Render-only: it moves the body between netfox's tick loops, like TickInterpolator (switched off
## for this player while this is on); netfox puts the body back to its state before each tick.
## Nothing here is rolled back.

const BUFFER_MIN_S: float = 0.02  ## the clock's smallest delay behind the newest final state
const BUFFER_MAX_S: float = 0.15
const BUFFER_STEP_S: float = 0.008  ## added each time the clock runs out of states
const BUFFER_RELAX_S: float = 0.004  ## taken off per second once it has not run out for RELAX_AFTER_S
const RELAX_AFTER_S: float = 2.0
const KEEP_S: float = 1.5  ## states kept per player
const SEARCH_S: float = 0.25  ## how far either side of the drawn tick a state is looked for
const SNAP_S: float = 0.25  ## the clock jumps instead of easing when this far off
const CATCH_UP: float = 4.0  ## per second: how fast the clock eases toward its target
const MAX_LAG_S: float = 0.25  ## the most lateness a player is drawn back for
const LAG_WINDOW_S: float = 1.0  ## lateness samples the host keeps per player
const LAG_PERCENTILE: float = 0.95
const LAG_MARGIN_TICKS: float = 1.0
const LAG_SEND_S: float = 0.1  ## how often the host sends each player's lateness
const LAG_SLEW: float = 0.15  ## ticks of lateness change per tick: drawn time runs 15% slow or fast meanwhile

## The tick every other player is drawn at this frame, before their own lateness (fractional);
## -1 before there is anyone to draw.
static var shown_tick: float = -1.0
static var buffer_ticks: float = 0.0
static var _calm_s: float = 0.0
static var _clock_frame: int = -1
static var _views: Array[RemoteView] = []

var active: bool = false:
	set(v):
		if v == active:
			return
		active = v
		_states.clear()
		_lag_samples.clear()
		if v:
			_views.append(self)
		else:
			_views.erase(self)
## This player's lateness, in ticks: drawn this much further back than the clock (see above).
## On the host, also what lag compensation rewinds them by.
var lag_ticks: float = 0.0
var _lag_target: float = 0.0
var _lag_samples: PackedFloat32Array = []  ## host: lateness each frame, oldest first
var _lag_sent_at: float = -1.0
var _player: Player
var _states: Dictionary[int, Transform3D] = {}  ## tick -> the body's transform in its final state
var _prev_tick: int = -1  ## the tick sampled just before, in this rollback...
var _prev_xf: Transform3D  ## ...and the body's transform then


func _init(player: Player) -> void:
	_player = player
	name = "RemoteView"
	process_priority = 50  # after other nodes' _process (PlayerVisuals reads the body's place)


func _ready() -> void:
	NetworkRollback.after_prepare_tick.connect(_on_after_prepare_tick)
	NetworkRollback.before_loop.connect(func() -> void: _prev_tick = -1)


func _exit_tree() -> void:
	active = false


static func _ticks(seconds: float) -> float:
	return seconds * NetworkTime.tickrate


## The newest tick whose state is final for this player here. On a joiner: the newest state the host
## has sent. On the host: one past the newest input that has reached it (the tick after an input's
## is the result of simulating it with that input).
## (NetworkRollback's record of it, not RollbackSynchronizer.get_last_known_input(): that one scans
## the whole input buffer, and per tick it cost the host ~10 ms a frame.)
func final_tick() -> int:
	if _player.multiplayer.is_server():
		var latest: int = NetworkRollback.get_latest_input_tick(_player)
		return mini(latest + 1, NetworkTime.tick) if latest >= 0 else -1
	return _player.rollback.get_last_known_state()


## The newest final tick of anyone drawn here: the host's own tick on the host; on a joiner, the
## newest host state of any other player (-1: none yet).
static func newest_state() -> int:
	if _views.is_empty():
		return -1
	if _views[0]._player.multiplayer.is_server():
		return NetworkTime.tick
	var newest: int = -1
	for v: RemoteView in _views:
		if is_instance_valid(v._player):
			newest = maxi(newest, v._player.rollback.get_last_known_state())
	return newest


## Moves the shared clock on, once per frame (anyone may call it first).
static func update_clock() -> void:
	var frame: int = Engine.get_process_frames()
	if frame == _clock_frame:
		return
	_clock_frame = frame
	var newest: int = newest_state()
	if newest < 0:
		shown_tick = -1.0
		return
	var dt: float = (Engine.get_main_loop() as SceneTree).root.get_process_delta_time()
	buffer_ticks = clampf(buffer_ticks, _ticks(BUFFER_MIN_S), _ticks(BUFFER_MAX_S))
	var target: float = float(newest) - buffer_ticks
	if shown_tick < 0.0 or absf(target - shown_tick) > _ticks(SNAP_S):
		shown_tick = target
	else:
		shown_tick += dt * NetworkTime.tickrate  # time moves on...
		shown_tick += (target - shown_tick) * minf(1.0, dt * CATCH_UP)  # ...pulled toward the target
	if shown_tick >= float(newest):  # ran out of states: draw further back from now on
		shown_tick = float(newest)
		buffer_ticks = minf(buffer_ticks + _ticks(BUFFER_STEP_S), _ticks(BUFFER_MAX_S))
		_calm_s = 0.0
	else:
		_calm_s += dt
		if _calm_s > RELAX_AFTER_S:
			buffer_ticks = maxf(buffer_ticks - _ticks(BUFFER_RELAX_S) * dt, _ticks(BUFFER_MIN_S))


## During netfox's rollback the body carries each tick's state (prepare). Only final states are
## kept. A tick that repeats the tick before (lost, or standing still) is left out and blended over.
func _on_after_prepare_tick(tick: int) -> void:
	if not active or tick > final_tick():
		return
	var xf: Transform3D = _player.global_transform
	var repeat: bool = _prev_tick == tick - 1 and xf == _prev_xf
	_prev_tick = tick
	_prev_xf = xf
	if repeat:
		return
	_states[tick] = xf
	var keep: int = roundi(_ticks(KEEP_S))
	if _states.size() > keep:
		var oldest: int = tick - keep
		for t: int in _states.keys():
			if t < oldest:
				_states.erase(t)


## The host: this frame's lateness sample, and every LAG_SEND_S the target from the last second's.
func _measure_lag() -> void:
	if NetworkRollback.get_latest_input_tick(_player) < 0:
		return  # no input yet (just joined)
	_lag_samples.append(float(NetworkTime.tick - final_tick()))
	var window: int = maxi(1, roundi(LAG_WINDOW_S * Engine.get_frames_per_second()))
	if _lag_samples.size() > window:
		_lag_samples = _lag_samples.slice(_lag_samples.size() - window)
	var now: float = Time.get_ticks_msec() / 1000.0
	if now - _lag_sent_at < LAG_SEND_S:
		return
	_lag_sent_at = now
	var sorted: PackedFloat32Array = _lag_samples.duplicate()
	sorted.sort()
	var p: float = sorted[mini(sorted.size() - 1, floori(sorted.size() * LAG_PERCENTILE))]
	_lag_target = clampf(p + LAG_MARGIN_TICKS, 0.0, _ticks(MAX_LAG_S))
	_net_lag.rpc(_lag_target)


## The host tells everyone how late this player's inputs reach it (see above). "any_peer": this node
## belongs to the player's own game; only the host's word counts.
@rpc("any_peer", "call_remote", "unreliable_ordered")
func _net_lag(target: float) -> void:
	if multiplayer.get_remote_sender_id() != 1:
		return
	_lag_target = clampf(target, 0.0, _ticks(MAX_LAG_S))


func _process(delta: float) -> void:
	if not active:
		return
	update_clock()
	if _player.multiplayer.is_server():
		_measure_lag()
	lag_ticks = move_toward(lag_ticks, _lag_target, LAG_SLEW * NetworkTime.tickrate * delta)
	if shown_tick < 0.0:
		return
	var draw: float = minf(shown_tick - lag_ticks, float(final_tick()))  # past the final tick: lagging
	var at: int = floori(draw)
	var search: int = roundi(_ticks(SEARCH_S))
	var a: int = -1
	for t: int in range(at, at - search, -1):
		if _states.has(t):
			a = t
			break
	if a < 0:
		return  # nothing that old: leave netfox's (newest) state
	var b: int = -1
	for t: int in range(at + 1, at + 1 + search):
		if _states.has(t):
			b = t
			break
	var xf: Transform3D = _states[a]
	if b >= 0:
		xf = xf.interpolate_with(_states[b], clampf((draw - a) / float(b - a), 0.0, 1.0))
	_player.global_transform = xf
