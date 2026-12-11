class_name UavScan
extends Node
## UAV as this game shows it (keter's rework, docs/decisions/2026-12-10-playtest-tweaks.md): while
## a UAV of this game's player's team runs (AbilitySlots.uav_t on you or a teammate; in
## free-for-all only yours), every live enemy shows through walls, live: players on other teams
## (PlayerVisuals' wall highlight, as Tag's runner) and Scrapyard's robots (RobotView's). It ends
## with the UAV. Render-only: it reads the synced ability state and sets nothing in rollback.

## The highlight's color: the UAV's scan red.
const COLOR: Color = Color(1.0, 0.22, 0.18)
const ALPHA: float = 1.0

var combat: Combat

var _active: bool = false
var _players: Dictionary[int, Player] = {}  ## id -> lit enemy
var _robots: Array[RobotView] = []


func _ready() -> void:
	# After TagView (100), which sets the tag runner's wall highlight every frame: a revealed runner
	# shows in the UAV's color, and TagView takes them back the frame after the UAV ends.
	process_priority = 110


func _process(_delta: float) -> void:
	update()


## A UAV of your team is running now.
func active() -> bool:
	return _active


## Enemy players highlighted right now.
func revealed_ids() -> Array[int]:
	var out: Array[int] = []
	out.assign(_players.keys())
	return out


## The highlighted player `id`, or null.
func revealed_player(id: int) -> Player:
	var p: Player = _players.get(id)
	return p if p != null and is_instance_valid(p) else null


## Robots highlighted right now.
func revealed_robots() -> Array[RobotView]:
	var out: Array[RobotView] = []
	for r: RobotView in _robots:
		if is_instance_valid(r):
			out.append(r)
	return out


func update() -> void:
	var me: Player = _me()
	var on: bool = me != null and _team_uav(me)
	if on and not _active:
		Sfx.play("uav_ping")
	_active = on
	var lit: Dictionary[int, Player] = {}
	var bots: Array[RobotView] = []
	if on:
		for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
			var e := n as Player
			if e == null or e == me or e.team == me.team or not e.life.alive or not e.is_inside_tree():
				continue
			lit[_id_of(e)] = e
		for n: Node in get_tree().get_nodes_in_group(RobotView.GROUP):
			var r := n as RobotView
			if r != null and r.is_inside_tree() and not r.is_queued_for_deletion():
				bots.append(r)
	for id: int in _players:
		var p: Player = _players[id]
		if not lit.has(id) and is_instance_valid(p):
			p.visuals.set_highlight(Color.BLACK, 0.0)
	for r: RobotView in _robots:
		if not bots.has(r) and is_instance_valid(r):
			r.set_highlight(Color.BLACK, 0.0)
	for p: Player in lit.values():
		p.visuals.set_highlight(COLOR, ALPHA)
	for r: RobotView in bots:
		r.set_highlight(COLOR, ALPHA)
	_players = lit
	_robots = bots


## This game's own player (the one whose input it owns), or null (a server with no player).
func _me() -> Player:
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p != null and p.input.is_multiplayer_authority():
			return p
	return null


## You or a live teammate has a UAV running. Other players' uav_t arrives in their view state.
func _team_uav(me: Player) -> bool:
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p := n as Player
		if p != null and (p == me or p.team == me.team) and p.life.alive and p.slots.uav_t > 0.0:
			return true
	return false


func _id_of(p: Player) -> int:
	return p.input.get_multiplayer_authority()
