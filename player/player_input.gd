class_name PlayerInput
extends Node
## One tick of a player's input, sent to the host by netfox's RollbackSynchronizer. The only
## script that reads Input. Presses are latched between ticks, so a key pressed and released
## within one tick still counts exactly once. Look angles update at once (every frame) so the
## camera turns smoothly; the tick reads whatever they are when it runs.

const INPUT_PROPS: PackedStringArray = [
	"move", "yaw", "pitch",
	"jump_held", "jump_pressed",
	"crouch_held", "crouch_pressed", "crouch_only_pressed",
	"ability_pressed", "ability_held",
	"fire_held", "fire_pressed", "ads_held", "reload_pressed", "view_tick",
	"interact_pressed", "wallrun_manual", "melee_held",
]
## Interact (open / shut doors): F by default, added at runtime when the project has no such action
## (E is Ability).
const INTERACT_ACTION: StringName = &"interact"
const INTERACT_KEY: Key = KEY_F
## Opens the loadout screen while dead (Main; docs/decisions/2026-12-03-loadout-screen.md).
const LOADOUT_ACTION: StringName = &"loadout"
const LOADOUT_KEY: Key = KEY_B
## Held: the scoreboard (PlayerHud).
const SCOREBOARD_ACTION: StringName = &"scoreboard"
const SCOREBOARD_KEY: Key = KEY_TAB
## Sprays your picture where you look (SprayLayer).
const SPRAY_ACTION: StringName = &"spray"
const SPRAY_KEY: Key = KEY_T
## Turns your gun over to look at it (InspectRelay).
const INSPECT_ACTION: StringName = &"inspect"
const INSPECT_KEY: Key = KEY_Y
## A quick punch with your weapon (docs/decisions/2026-12-19-quick-melee.md).
const MELEE_ACTION: StringName = &"melee"
const MELEE_KEY: Key = KEY_V
## Kills yourself, dev builds only (Main asks the host; Combat.req_self_kill).
const SELF_KILL_ACTION: StringName = &"self_kill"
const SELF_KILL_KEY: Key = KEY_K

## Toggle crouch: a tap of Crouch / Slide or Crouch crouches until the next tap (or a jump).
@export var toggle_crouch: bool = false
## Manual wall runs: a wall run only starts while A or D is held into the wall, instead of the
## wall grabbing you. Off by default.
@export var manual_wallrun: bool = false
## Degrees of turn per pixel of mouse movement (TagRush's "sensitivity" setting, default 0.10).
@export var mouse_sensitivity: float = 0.10
## Furthest you can look up or down, in degrees (as TagRush).
const PITCH_LIMIT_DEG: float = 89.0
## A menu (pause, settings) is open over the match: the local player takes no input and stands
## still. Main sets it.
static var menu_open: bool = false
## A bot's player id (Bots.is_bot), 0 for a person's player. A bot's input belongs to the host (its
## multiplayer authority is 1), but it is never "local": no keyboard, no mouse, no camera
## (docs/decisions/2026-12-10-lobby-bots.md). Set when spawning, on every game.
var bot_id: int = 0
## Host, a bot: fills this tick's input fields (BotBrain), called with the tick before it runs.
var driver: Callable = Callable()

# --- Sent each tick
var move: Vector2 = Vector2.ZERO
var yaw: float = 0.0
var pitch: float = 0.0
var jump_held: bool = false
var jump_pressed: bool = false
var crouch_held: bool = false
var crouch_pressed: bool = false  ## Crouch / Slide: also starts slides
var crouch_only_pressed: bool = false  ## Crouch: only ever crouches
var ability_pressed: bool = false
var ability_held: bool = false
var fire_held: bool = false
var fire_pressed: bool = false
var ads_held: bool = false
var reload_pressed: bool = false
var interact_pressed: bool = false
var melee_held: bool = false  ## Melee is down, or was pressed since the last tick
## The tick of the other players' state this game is showing (for lag compensation): the tick
## being gathered on the host; on a joiner, the host tick of the other players' state that was on
## screen when the input was latched (see note_shown and shown_view).
var view_tick: int = 0
## The player's manual_wallrun setting, sent with every tick so the host and replays start (or
## don't start) the same wall runs.
var wallrun_manual: bool = false

## The buttons among INPUT_PROPS, in net_input's bit order.
const _NET_BUTTONS: Array[StringName] = [
	&"jump_held", &"jump_pressed", &"crouch_held", &"crouch_pressed", &"crouch_only_pressed",
	&"ability_pressed", &"ability_held", &"fire_held", &"fire_pressed", &"ads_held",
	&"reload_pressed", &"interact_pressed", &"wallrun_manual", &"melee_held",
]
const _NET_INPUT_BYTES: int = 30

## Every field of INPUT_PROPS as one value: what netfox records, sends and applies for a tick's
## input. As 17 separate values each input message (6 ticks, for redundancy) was ~615 bytes, 80 KB/s
## of upload per joiner at 128 Hz; packed it is 30 bytes a tick. Nothing is rounded: move's two
## 32-bit floats, the look angles at their full 64 bits, the buttons as bits and view_tick as 32 bits. A new sent field goes into INPUT_PROPS and here (player_input_check).
var net_input: Variant:
	get:
		var b := StreamPeerBuffer.new()
		b.put_float(move.x)
		b.put_float(move.y)
		b.put_double(yaw)
		b.put_double(pitch)
		var bits: int = 0
		for i: int in _NET_BUTTONS.size():
			if get(_NET_BUTTONS[i]):
				bits |= 1 << i
		b.put_u16(bits)
		b.put_32(view_tick)
		return b.data_array
	set(v):
		if not v is PackedByteArray or (v as PackedByteArray).size() != _NET_INPUT_BYTES:
			return  # an empty netfox snapshot gives null
		var b := StreamPeerBuffer.new()
		b.data_array = v
		move = Vector2(b.get_float(), b.get_float())
		yaw = b.get_double()
		pitch = b.get_double()
		var bits: int = b.get_u16()
		for i: int in _NET_BUTTONS.size():
			set(_NET_BUTTONS[i], bits & (1 << i) != 0)
		view_tick = b.get_32()

# --- What a joiner shows of the other players (TickInterpolator blends from one to the other)
var _shown_from: int = -1
var _shown_to: int = -1
var _view_now: int = 0

# --- Between ticks
var _move_now: Vector2 = Vector2.ZERO
var _jump_now: bool = false
var _crouch_now: bool = false
var _crouch_only_now: bool = false
var _ability_now: bool = false
var _jump_latch: bool = false
var _crouch_latch: bool = false
var _crouch_only_latch: bool = false
var _ability_latch: bool = false
var weapon: PlayerWeapon  ## set by Player: how far you are aimed, for the mouse speed (read only)
var _fire_now: bool = false
var _ads_now: bool = false
var _reload_now: bool = false
var _fire_latch: bool = false
var _reload_latch: bool = false
var _crouch_toggle: bool = false
var _interact_now: bool = false
var _interact_latch: bool = false
var _melee_now: bool = false
var _melee_latch: bool = false
var _fire_swallow: bool = false  ## fire held since the mouse was free: not read until let go
var _ads_swallow: bool = false


## On the tick signals only while in the tree: a despawned player is taken out of the tree and lives
## on until the end of the frame, and a tick run meanwhile must not reach it (it can't ask for its
## authority there).
func _enter_tree() -> void:
	ensure_interact_action()
	# Before every tick, not once per frame: below 60 fps netfox runs several ticks in a frame and
	# records input after each, so a press must be handed to the first of them only.
	NetworkTime.before_tick.connect(_on_before_tick)
	NetworkTime.after_tick_loop.connect(_on_after_tick_loop)


func _exit_tree() -> void:
	NetworkTime.before_tick.disconnect(_on_before_tick)
	NetworkTime.after_tick_loop.disconnect(_on_after_tick_loop)


## This game's own player: its keyboard, mouse and camera. Never a bot.
func is_local() -> bool:
	return bot_id == 0 and is_multiplayer_authority()


## Whose player this is: the peer that owns the input, or the bot's id.
func player_id() -> int:
	return bot_id if bot_id != 0 else get_multiplayer_authority()


func _process(_delta: float) -> void:
	if not is_local():
		return
	sync_settings()
	if menu_open:
		_mouse_buttons(false, false, false)
		_latch(false, false, false, false, Vector2.ZERO)
		latch_interact(false)
		latch_melee(false)
		return
	_count_new_presses()
	var mouse: Array[bool] = _mouse_buttons(
		down(&"fire"),
		down(&"ads"),
		BackgroundRun.mouse_live())
	_latch(
		down(&"jump"),
		down(&"crouch"),
		down(&"crouch_only"),
		down(&"ability"),
		Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_back"),
		mouse[0],
		mouse[1],
		down(&"reload"))
	latch_interact(down(INTERACT_ACTION))
	latch_melee(down(MELEE_ACTION))


## Held now, or pressed since the last frame. A mouse wheel notch is a press and a release in the
## same frame, so the held state alone never sees it; this counts it as one frame's press.
static func down(action: StringName) -> bool:
	return Input.is_action_pressed(action) or Input.is_action_just_pressed(action)


## A press this frame is a new press even when the action looked held last frame, so wheel notches
## in back-to-back frames are separate taps (scroll to jump), not one long hold.
func _count_new_presses() -> void:
	if Input.is_action_just_pressed(&"jump"):
		_jump_now = false
	if Input.is_action_just_pressed(&"crouch"):
		_crouch_now = false
	if Input.is_action_just_pressed(&"crouch_only"):
		_crouch_only_now = false
	if Input.is_action_just_pressed(&"ability"):
		_ability_now = false
	if Input.is_action_just_pressed(&"fire"):
		_fire_now = false
	if Input.is_action_just_pressed(&"reload"):
		_reload_now = false
	if Input.is_action_just_pressed(INTERACT_ACTION):
		_interact_now = false
	if Input.is_action_just_pressed(MELEE_ACTION):
		_melee_now = false


## Adds the Interact (INTERACT_KEY), Loadout (LOADOUT_KEY), Scoreboard (SCOREBOARD_KEY), Spray
## (SPRAY_KEY), Inspect (INSPECT_KEY), Melee (MELEE_KEY) and Self-kill (SELF_KILL_KEY) actions when the project's input map has none.
static func ensure_interact_action() -> void:
	for pair: Array in [[INTERACT_ACTION, INTERACT_KEY], [LOADOUT_ACTION, LOADOUT_KEY], [SCOREBOARD_ACTION, SCOREBOARD_KEY], [SPRAY_ACTION, SPRAY_KEY], [INSPECT_ACTION, INSPECT_KEY], [MELEE_ACTION, MELEE_KEY], [SELF_KILL_ACTION, SELF_KILL_KEY]]:
		if InputMap.has_action(pair[0]):
			continue
		InputMap.add_action(pair[0])
		var ev := InputEventKey.new()
		ev.keycode = pair[1]
		InputMap.action_add_event(pair[0], ev)


## Interact as it is now; a press since the last tick stays pressed until then.
func latch_interact(down: bool) -> void:
	_interact_latch = _interact_latch or (down and not _interact_now)
	_interact_now = down


## Melee as it is now; a press since the last tick stays down until then.
func latch_melee(down: bool) -> void:
	_melee_latch = _melee_latch or (down and not _melee_now)
	_melee_now = down


## Fire and ADS as the tick should see them: up while the mouse is free (a click to refocus the
## window or in a menu is not a shot, and a shot ends spawn protection), and a button still held
## from the click that captured the mouse again stays up until it is let go.
func _mouse_buttons(fire: bool, ads: bool, captured: bool) -> Array[bool]:
	if not captured:
		_fire_swallow = true
		_ads_swallow = true
		return [false, false]
	_fire_swallow = _fire_swallow and fire
	_ads_swallow = _ads_swallow and ads
	return [fire and not _fire_swallow, ads and not _ads_swallow]


func _unhandled_input(event: InputEvent) -> void:
	if not is_local():
		return
	var motion := event as InputEventMouseMotion
	if motion != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		add_look(motion.screen_relative)  # real pixels, whatever the window's stretch (as TagRush)


## The player's settings (GameSettings) when the game loaded them: sensitivity and toggle
## crouch. Without them (headless checks) the exported values stand.
func sync_settings() -> void:
	if not GameSettings.loaded:
		return
	mouse_sensitivity = GameSettings.sensitivity
	toggle_crouch = GameSettings.toggle_crouch
	manual_wallrun = GameSettings.manual_wallrun


## Turns the view now (not on the next tick), so the camera follows the mouse every frame. With
## the settings loaded: their sensitivity, Y inverted if set. Aiming slows the turn by the weapon's
## zoom, so a move of the mouse covers as much of the screen as at the hip, and the aim multiplier
## goes on top; both come in with ads_t (docs/decisions/2026-12-13-aiming-view-model-standards.md).
func add_look(rel: Vector2) -> void:
	var limit: float = deg_to_rad(PITCH_LIMIT_DEG)
	var sens: float = mouse_sensitivity
	var dy: float = rel.y
	if GameSettings.loaded:
		sens = GameSettings.sensitivity
		if GameSettings.invert_y:
			dy = -dy
	if weapon != null:
		var multiplier: float = GameSettings.ads_sensitivity if GameSettings.loaded else 1.0
		sens *= lerpf(1.0, multiplier, weapon.ads_t) / weapon.zoom_now()
	yaw -= deg_to_rad(rel.x * sens)
	pitch = clampf(pitch - deg_to_rad(dy * sens), -limit, limit)


## Records the keys as they are now; a key that went down since the last tick stays pressed until then.
func _latch(jump: bool, crouch: bool, crouch_only: bool, ability: bool, move_now: Vector2,
		fire: bool = false, ads: bool = false, reload: bool = false) -> void:
	_fire_latch = _fire_latch or (fire and not _fire_now)
	_reload_latch = _reload_latch or (reload and not _reload_now)
	_fire_now = fire
	_ads_now = ads
	_reload_now = reload
	_jump_latch = _jump_latch or (jump and not _jump_now)
	_crouch_latch = _crouch_latch or (crouch and not _crouch_now)
	_crouch_only_latch = _crouch_only_latch or (crouch_only and not _crouch_only_now)
	_ability_latch = _ability_latch or (ability and not _ability_now)
	_jump_now = jump
	_crouch_now = crouch
	_crouch_only_now = crouch_only
	_ability_now = ability
	_move_now = move_now
	_view_now = _current_view()


## Copies what happened since the last tick into the fields the tick reads. The presses are
## used up: the next tick (even in the same frame) only sees new ones.
func gather(tick: int = 0) -> void:
	if bot_id != 0:
		_gather_bot(tick)
		return
	view_tick = _view_tick_for(tick)
	fire_held = _fire_now
	fire_pressed = _fire_latch
	ads_held = _ads_now
	reload_pressed = _reload_latch
	interact_pressed = _interact_latch
	melee_held = _melee_now or _melee_latch
	_fire_latch = false
	_reload_latch = false
	_interact_latch = false
	_melee_latch = false
	move = _move_now
	wallrun_manual = manual_wallrun
	jump_held = _jump_now
	jump_pressed = _jump_latch
	crouch_pressed = _crouch_latch
	crouch_only_pressed = _crouch_only_latch
	ability_held = _ability_now
	ability_pressed = _ability_latch
	_jump_latch = false
	_crouch_latch = false
	_crouch_only_latch = false
	_ability_latch = false
	if toggle_crouch:
		if crouch_pressed or crouch_only_pressed:
			_crouch_toggle = not _crouch_toggle
		if jump_pressed:
			_crouch_toggle = false  # jumping out of a crouch stands you up, as in TagRush
		crouch_held = _crouch_toggle
	else:
		crouch_held = _crouch_now or _crouch_only_now


## A bot's tick: its driver writes the fields (presses included: it decides them tick by tick).
## A bot aims at the players where the host has them now, so its shots are never rewound.
func _gather_bot(tick: int) -> void:
	view_tick = tick
	if driver.is_valid():
		driver.call(tick)


## After the tick loop: presses have been used.
func clear_presses() -> void:
	_fire_latch = false
	_reload_latch = false
	_interact_latch = false
	_melee_latch = false
	fire_pressed = false
	reload_pressed = false
	interact_pressed = false
	_jump_latch = false
	_crouch_latch = false
	_crouch_only_latch = false
	_ability_latch = false
	jump_pressed = false
	crouch_pressed = false
	crouch_only_pressed = false
	ability_pressed = false


func _on_before_tick(_delta: float, tick: int) -> void:
	if is_multiplayer_authority():
		gather(tick)


func _view_tick_for(tick: int) -> int:
	return view_for(tick, multiplayer.is_server())


## The tick of the other players on screen when the input was latched: RemoteView's clock (the
## host rewinds each victim a further RemoteView.lag_ticks). With nobody else drawn yet: the tick
## itself on the host; on a joiner the newest state of its own player.
func view_for(tick: int, is_host: bool) -> int:
	if is_host:
		return _view_now if RemoteView.shown_tick >= 0.0 and _view_now >= 0 else tick
	if _shown_to >= 0:
		return mini(_view_now, tick)  # just joined, the host's newest state can be ahead of our clock
	var sync := get_parent().get_node_or_null(^"RollbackSynchronizer") as RollbackSynchronizer
	return sync.get_last_known_state() if sync != null else tick  # nobody else here yet


## After each tick loop on a joiner, with the other players' last state tick received from the host
## (get_last_known_state). netfox displays that state, even when it is older than one received
## before it (an out-of-order packet): its rollback re-records the ticks after it from it.
## TickInterpolator then blends from the previous loop's shown state to this one.
func note_shown(state_tick: int, now: int) -> void:
	var shown: int = mini(state_tick, now)
	_shown_from = _shown_to if _shown_to >= 0 else shown
	_shown_to = shown


## The host tick of the other players on screen this frame: RemoteView's clock once it runs (a
## joiner), otherwise the blend between the last two states shown (TickInterpolator's).
func _current_view() -> int:
	RemoteView.update_clock()
	if RemoteView.shown_tick >= 0.0:
		return roundi(RemoteView.shown_tick)
	return shown_view(NetworkTime.tick_factor)


## The tick on screen at the frame's tick fraction `f` (as TickInterpolator draws it).
func shown_view(f: float) -> int:
	return roundi(lerpf(float(_shown_from), float(_shown_to), f))


## The newest host state tick of any other player (-1 if there are none).
func _others_state_tick() -> int:
	var newest: int = -1
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p == null or p == get_parent() or p.rollback == null:
			continue
		newest = maxi(newest, p.rollback.get_last_known_state())
	return newest


func _on_after_tick_loop() -> void:
	if bot_id != 0:
		return  # the driver sets every field each tick
	if is_multiplayer_authority():
		clear_presses()
		if not multiplayer.is_server():
			var newest: int = _others_state_tick()
			if newest >= 0:
				note_shown(newest, NetworkTime.tick)
