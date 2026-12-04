class_name TagHud
extends Control
## Tag mode's HUD: the round clock, a line of what to do, both teams' scores, announcements, and
## a marker that points at the tag through walls while it lies on the ground (none while it is
## carried). Hidden in free-for-all (no match, or no state yet). bind() gives it the match, your
## player id and your team; PlayerHud does that.
##
## Everything is drawn from the TagMatch's state, each frame and on every state event, so the
## clock is the same on every game.

## Team colours by team index (the names are TagMatch.TEAM_NAMES).
const TEAM_COLORS: Array[Color] = PlayerColors.TEAM
## The marker floats this far above the tag lying on the ground (m).
const MARKER_LIFT: float = 1.4
const EDGE_MARGIN: float = 56.0
const ANNOUNCE_TIME: float = 3.0
const ANNOUNCE_FADE: float = 0.5
const MARKER_COLOR: Color = Color(1.0, 0.8, 0.15)

## Ticks a second. 0 = NetworkTime.tickrate (the checks set it).
var tickrate: int = 0
## Where the marker is, in screen pixels (its centre).
var marker_screen_pos: Vector2 = Vector2.ZERO

var _match: TagMatch
var _me: int = 0
var _my_team: int = 0
var _announce_left: float = 0.0

@onready var clock: Label = %Clock
@onready var phase_text: Label = %PhaseText
@onready var score_labels: Array[Label] = [%ScoreRed as Label, %ScoreBlue as Label]
@onready var announce: Label = %Announce
@onready var marker: Control = %TagMarker


## The sound of each announcement (placeholders).
const ANNOUNCE_SOUND: Dictionary = {
	TagRound.Announce.PICKUP: "tag_pickup", TagRound.Announce.DROP: "tag_drop",
	TagRound.Announce.RUNNER_KILL: "beep", TagRound.Announce.OVERTIME: "go",
	TagRound.Announce.ROUND_WON: "round_won", TagRound.Announce.MATCH_WON: "match_end",
}
var _count: int = 0  ## the countdown second last shown (0: no countdown)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	marker.draw.connect(_draw_marker)
	for i: int in score_labels.size():
		score_labels[i].add_theme_color_override("font_color", TEAM_COLORS[i])
	announce.visible = false
	marker.visible = false
	visible = false


## Follows `m` (null: hidden). `me` is your player id and `my_team` your team.
func bind(m: TagMatch, me: int, my_team: int) -> void:
	if _match != null and _match != m:
		_match.state_changed.disconnect(_on_state_changed)
		_match.announced.disconnect(_on_announced)
	if m != null and m != _match:
		m.state_changed.connect(_on_state_changed)
		m.announced.connect(_on_announced)
	_match = m
	_me = me
	_my_team = my_team
	refresh()


## Moves the announcement's timer and the marker `delta` seconds on (every frame).
func step(delta: float) -> void:
	if _announce_left > 0.0:
		_announce_left = maxf(0.0, _announce_left - delta)
		announce.visible = _announce_left > 0.0
		announce.modulate.a = clampf(_announce_left / ANNOUNCE_FADE, 0.0, 1.0)
	refresh()


## Puts the texts, scores and marker where the match's state says.
func refresh() -> void:
	if _match == null or _match.state == null or _match.state.phase == TagRound.Phase.IDLE:
		visible = false
		return
	visible = true
	var s: TagRound = _match.state
	var t: int = int(_match.now_tick.call())
	var rate: int = _rate()
	clock.text = "OVERTIME" if s.is_overtime(t) else _clock_text(s.time_left_ticks(t), rate)
	var held: bool = s.phase == TagRound.Phase.HELD and s.holding_team >= 0
	clock.modulate = TEAM_COLORS[s.holding_team] if held and s.holding_team < TEAM_COLORS.size() else Color.WHITE
	phase_text.text = _phase_text(s, t, rate)
	var count: int = maxi(1, ceili(float(s.phase_end_tick - t) / float(rate))) if s.phase == TagRound.Phase.PREROUND else 0
	var cue: String = countdown_cue(_count, count)
	if cue != "":
		Sfx.play(cue)
	_count = count
	for i: int in score_labels.size():
		score_labels[i].text = str(s.scores[i])
	_update_marker(s)


## The countdown's beeps: one per second shown, then "go" as it ends (placeholder sounds).
static func countdown_cue(was: int, now: int) -> String:
	if now == was:
		return ""
	if now > 0:
		return "beep"
	return "go" if was > 0 else ""


func _rate() -> int:
	return tickrate if tickrate > 0 else NetworkTime.tickrate


## M:SS of `ticks`, rounded up to the second.
func _clock_text(ticks: int, rate: int) -> String:
	var secs: int = ceili(float(ticks) / float(rate))
	return "%d:%02d" % [secs / 60, secs % 60]


func _phase_text(s: TagRound, t: int, rate: int) -> String:
	match s.phase:
		TagRound.Phase.PREROUND:
			return str(maxi(1, ceili(float(s.phase_end_tick - t) / float(rate))))
		TagRound.Phase.RUSH:
			return "GET THE TAG"
		TagRound.Phase.HELD:
			if s.holder == _me:
				return "YOU HAVE THE TAG"
			return "DEFEND YOUR RUNNER" if s.holding_team == _my_team else "HUNT THE RUNNER"
		TagRound.Phase.DROPPED:
			return "OVERTIME! GRAB THE TAG" if s.is_overtime(t) else "TAG DROPPED"
		TagRound.Phase.ROUND_END:
			return "%s WINS THE ROUND" % _team_name(s.holding_team).to_upper()
		TagRound.Phase.MATCH_END:
			return "%s WINS THE MATCH" % _team_name(s.holding_team).to_upper()
	return ""


func _team_name(team: int) -> String:
	return TagMatch.team_name(team)


func _on_state_changed() -> void:
	refresh()


func _on_announced(kind: TagRound.Announce, a: int, _b: int) -> void:
	var text: String = ""
	match kind:
		TagRound.Announce.PICKUP:
			text = "%s has the Tag" % PlayerNames.display_name(a)
		TagRound.Announce.DROP:
			text = "The Tag was dropped"
		TagRound.Announce.RUNNER_KILL:
			text = "Runner kill! -%ds" % roundi(_match.tuning.runner_kill_reward)
		TagRound.Announce.OVERTIME:
			text = "OVERTIME! First to grab the Tag wins!"
		TagRound.Announce.ROUND_WON:
			text = "%s team wins round %d" % [_team_name(a), _match.state.round_num]
		TagRound.Announce.MATCH_WON:
			text = "%s TEAM WINS THE MATCH!" % _team_name(a).to_upper()
	announce.text = text
	var sound: String = ANNOUNCE_SOUND.get(kind, "")
	if sound != "":
		Sfx.play(sound)
	announce.modulate.a = 1.0
	announce.visible = true
	_announce_left = ANNOUNCE_TIME


func _process(delta: float) -> void:
	step(delta)


# ---- Marker

## The world point the marker floats at, or null when there is none to show. It only marks the tag
## lying on the ground (before and during the rush, and once dropped): a runner carrying it gets no
## marker, so hunters have to find them by sight; between rounds it is hidden.
func _marker_target(s: TagRound) -> Variant:
	match s.phase:
		TagRound.Phase.PREROUND, TagRound.Phase.RUSH, TagRound.Phase.DROPPED:
			return s.tag_pos + Vector3(0.0, MARKER_LIFT, 0.0)
	return null


func _update_marker(s: TagRound) -> void:
	var target: Variant = _marker_target(s)
	var cam: Camera3D = get_viewport().get_camera_3d()
	if target == null or cam == null:
		marker.visible = false
		return
	var world: Vector3 = target as Vector3
	var screen: Vector2 = get_viewport().get_visible_rect().size
	var rect: Rect2 = Rect2(Vector2(EDGE_MARGIN, EDGE_MARGIN), screen - Vector2(EDGE_MARGIN, EDGE_MARGIN) * 2.0)
	var sp: Vector2 = cam.unproject_position(world)
	if cam.is_position_behind(world) or not rect.has_point(sp):
		# Off screen or behind you: on the edge, towards where it is (reversed when behind).
		var centre: Vector2 = screen * 0.5
		var dir: Vector2 = sp - centre
		if cam.is_position_behind(world):
			dir = -dir
		dir = dir.normalized() if dir.length() >= 1.0 else Vector2(0.0, 1.0)
		var half: Vector2 = rect.size * 0.5
		var k: float = minf(half.x / maxf(absf(dir.x), 0.001), half.y / maxf(absf(dir.y), 0.001))
		sp = centre + dir * k
	marker_screen_pos = sp
	marker.position = sp - marker.size * 0.5
	marker.visible = true


func _draw_marker() -> void:
	var c: Vector2 = marker.size * 0.5
	var r: float = minf(c.x, c.y)
	var pts: PackedVector2Array = PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.7, 0), c + Vector2(0, r), c + Vector2(-r * 0.7, 0)])
	marker.draw_colored_polygon(pts, MARKER_COLOR)
	pts.append(pts[0])
	marker.draw_polyline(pts, Color(0, 0, 0, 0.85), 2.0)
