class_name BotDirector
extends Node
## The host's bot runner for a match (docs/decisions/2026-12-10-lobby-bots.md): bakes the routes
## from the arena's collision and gives every bot player a BotBrain. Brains live here, not under
## their players, so a bot's Player is exactly the scene every game spawns. Host only.

## Physics frames to wait for the arena's collision before baking.
const WORLD_WAIT_FRAMES: int = 6

var combat: Combat
var arena: Node3D
var tag_match: TagMatch
var scrapyard: ScrapyardMatch  ## Scrapyard's run, else null
var nav: BotNav = BotNav.new()

var _brains: Dictionary[int, BotBrain] = {}
var _mode: BotMode


func _ready() -> void:
	nav.name = &"BotNav"
	add_child(nav)
	_bake()


func _bake() -> void:
	for i: int in WORLD_WAIT_FRAMES:
		await get_tree().physics_frame
	if is_inside_tree() and arena != null and is_instance_valid(arena):
		nav.bake_async(arena)


## Gives bot player `p` its brain at `level` ("easy", "medium", "hard").
func adopt(p: Player, level: String) -> BotBrain:
	var id: int = p.input.player_id()
	if _brains.has(id) and is_instance_valid(_brains[id]):
		_brains[id].queue_free()
	var brain := BotBrain.new()
	brain.name = "BotBrain%d" % id
	add_child(brain)
	brain.setup(p, combat, nav, level, mode())
	_brains[id] = brain
	p.tree_exiting.connect(func() -> void:
		if _brains.get(id) == brain:
			_brains.erase(id)
		if is_instance_valid(brain):
			brain.queue_free(), CONNECT_ONE_SHOT)
	return brain


func brain_of(id: int) -> BotBrain:
	var b: BotBrain = _brains.get(id)
	return b if b != null and is_instance_valid(b) else null


## The mode's goals for bots: Tag's while a tag match runs here, else free-for-all's.
func mode() -> BotMode:
	if scrapyard != null:
		if _mode == null:
			_mode = BotModeScrapyard.new(scrapyard.swarm)
		return _mode
	var tag_on: bool = tag_match != null and tag_match.active
	if _mode == null or (_mode is BotModeTag) != tag_on:
		_mode = BotModeTag.new(tag_match) if tag_on else BotMode.new()
	return _mode
