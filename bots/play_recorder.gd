class_name PlayRecorder
extends Node
## Records how a person plays, for training bots later (docs/decisions/2026-12-10-lobby-bots.md):
## one CSV row per network tick of our own player with where it is, how it moves, where it looks,
## what it presses and where the nearest living opponent is. Off unless the game was started with
## `-- --record-play`; files go to user://play_records/. Render-side only: nothing here touches
## the simulation.

const FLAG: String = "--record-play"
const DIR: String = "user://play_records"
const HEADER: String = "tick,x,y,z,vx,vy,vz,yaw,pitch,move_x,move_y,jump,crouch,slide,fire,ads,reload,ability,interact,on_floor,weapon,active,health,alive,foe_dx,foe_dy,foe_dz,foe_seen"
## Rows kept in memory before they are written.
const FLUSH_ROWS: int = 256

var path: String = ""

var _player: Player
var _combat: Combat
var _file: FileAccess
var _rows: PackedStringArray = PackedStringArray()


static func wanted() -> bool:
	return FLAG in OS.get_cmdline_user_args()


## Starts recording player `p` into a new file under `dir`.
func start(p: Player, combat: Combat, dir: String = DIR) -> void:
	_player = p
	_combat = combat
	DirAccess.make_dir_recursive_absolute(dir)
	path = "%s/%s_%d.csv" % [dir, Time.get_datetime_string_from_system().replace(":", "-"), Time.get_ticks_msec()]
	_file = FileAccess.open(path, FileAccess.WRITE)
	if _file == null:
		return
	_file.store_line(HEADER)
	p.ticked.connect(_on_ticked)
	p.tree_exiting.connect(stop)


func stop() -> void:
	if _file == null:
		return
	_flush()
	_file.close()
	_file = null


func _exit_tree() -> void:
	stop()


func _on_ticked(tick: int, is_fresh: bool) -> void:
	if not is_fresh or _file == null:
		return
	var p: Player = _player
	var i: PlayerInput = p.input
	var at: Vector3 = p.global_position
	var foe: Vector3 = Vector3.ZERO
	var seen: bool = false
	var best: float = INF
	if _combat != null and _combat.rules != null:
		var eye: Vector3 = at + Vector3(0.0, BotSenses.HEAD, 0.0)
		var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
		var mine: int = _combat.rules.team_of(i.player_id())
		for id: int in _combat.player_ids():
			var o: Player = _combat.player_of(id)
			if o == null or o == p or not _combat.is_alive(o) or _combat.rules.team_of(id) == mine:
				continue
			var d: float = o.global_position.distance_squared_to(at)
			if d < best:
				best = d
				foe = o.global_position - at
				seen = BotSenses.clear_line(eye, o, space, [p.get_rid()])
	_rows.append("%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f,%.2f,%.2f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%s,%s,%.0f,%d,%.2f,%.2f,%.2f,%d" % [
			tick, at.x, at.y, at.z, p.velocity.x, p.velocity.y, p.velocity.z, i.yaw, i.pitch, i.move.x, i.move.y,
			int(i.jump_held), int(i.crouch_held), int(i.crouch_pressed), int(i.fire_held), int(i.ads_held), int(i.reload_pressed),
			int(i.ability_held), int(i.interact_pressed), int(p.is_on_floor()), p.weapon.weapon_id, BotAbility.id_of(p),
			p.health.hp, int(p.life.alive), foe.x, foe.y, foe.z, int(seen)])
	if _rows.size() >= FLUSH_ROWS:
		_flush()


func _flush() -> void:
	for row: String in _rows:
		_file.store_line(row)
	_rows.clear()
	_file.flush()
