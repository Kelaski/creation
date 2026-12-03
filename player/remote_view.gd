class_name RemoteView
extends Node
## On a joiner, how another player's body is drawn: BUFFER_TICKS behind the newest state the host
## has sent, blending between the host's states, so a state that arrives late or not at all
## (packet loss) is smoothed over instead of holding the body still and then jumping it forward.
## Without it, at 150 ms with 5% loss, the other player stalled on ~9% of frames and jumped on ~11%
## (tests/tools/net_smooth.py on run_net_check.sh combat-lag).
##
## Render-only: it moves the body between netfox's tick loops, like TickInterpolator (switched off
## for this player while this is on), and that TickInterpolator still puts the body back to the
## host's state before each tick loop. Nothing here is rolled back or sent.
##
## Every other player is drawn at the same host tick, `shown_tick`, which PlayerInput sends as
## view_tick so the host's lag compensation tests shots against what was on screen.

const BUFFER_TICKS: float = 2.0  ## how far behind the newest state (ticks): rides out a lost or late one
const KEEP_TICKS: int = 64  ## states kept per player
const SEARCH_TICKS: int = 16  ## how far either side of the shown tick a state is looked for
const SNAP_TICKS: float = 8.0  ## the clock jumps instead of easing when this far off
const CATCH_UP: float = 4.0  ## per second: how fast the clock eases toward its target

## The host tick every other player is drawn at this frame (fractional), -1 before any state.
static var shown_tick: float = -1.0
static var _clock_frame: int = -1
static var _views: Array[RemoteView] = []

var active: bool = false:
	set(v):
		if v == active:
			return
		active = v
		_states.clear()
		if v:
			_views.append(self)
		else:
			_views.erase(self)
var _player: Player
var _states: Dictionary[int, Transform3D] = {}  ## host tick -> the body's transform in the host's state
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


## The newest host state any other player has (-1: none yet).
static func newest_state() -> int:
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
	var target: float = float(newest) - BUFFER_TICKS
	var dt: float = (Engine.get_main_loop() as SceneTree).root.get_process_delta_time()
	if shown_tick < 0.0 or absf(target - shown_tick) > SNAP_TICKS:
		shown_tick = target
	else:
		shown_tick += dt * NetworkTime.tickrate  # time moves on...
		shown_tick += (target - shown_tick) * minf(1.0, dt * CATCH_UP)  # ...pulled toward the target
	shown_tick = minf(shown_tick, float(newest))  # never ahead of what the host sent


## During netfox's rollback the body carries each tick's state from the host (prepare). A tick with
## no state of its own (lost) carries the tick before's, unchanged: it is left out and blended over.
func _on_after_prepare_tick(tick: int) -> void:
	if not active or tick > _player.rollback.get_last_known_state():
		return
	var xf: Transform3D = _player.global_transform
	var repeat: bool = _prev_tick == tick - 1 and xf == _prev_xf
	_prev_tick = tick
	_prev_xf = xf
	if repeat:
		return  # lost, or standing still: either way the blend draws the same
	_states[tick] = xf
	if _states.size() > KEEP_TICKS:
		var oldest: int = tick - KEEP_TICKS
		for t: int in _states.keys():
			if t < oldest:
				_states.erase(t)


func _process(_delta: float) -> void:
	if not active:
		return
	update_clock()
	if shown_tick < 0.0:
		return
	var at: int = floori(shown_tick)
	var a: int = -1
	for t: int in range(at, at - SEARCH_TICKS, -1):
		if _states.has(t):
			a = t
			break
	if a < 0:
		return  # nothing that old: leave netfox's (newest) state
	var b: int = -1
	for t: int in range(at + 1, at + 1 + SEARCH_TICKS):
		if _states.has(t):
			b = t
			break
	var xf: Transform3D = _states[a]
	if b >= 0:
		xf = xf.interpolate_with(_states[b], clampf((shown_tick - a) / float(b - a), 0.0, 1.0))
	_player.global_transform = xf
