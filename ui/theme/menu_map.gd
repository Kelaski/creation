class_name MenuMap
extends Node
## The live map behind the menus (docs/decisions/2026-12-13-hud-ui-direction.md): the small arena, always
## at dusk, in a world of its own, with a slow camera drifting along a few street spots and a short
## fade between them. Main keeps one; every MenuBackdrop draws its picture.
##
## It only runs while a backdrop is on screen, and Main stops it (the arena is freed) before a match
## loads its own map. On the Low preset it draws one frame, keeps that picture and frees the arena.
## The picture is saved in user:// too, so the next start has something to show while the map loads.
## Render-only: the doors and anything else that would join rollback is taken out. Off in headless runs.

const ARENA: String = "res://maps/arena_small_01.tscn"
const TIME_OF_DAY: String = "dusk"
## Where the still picture is kept; still_path() adds what it was taken of.
const STILL_DIR: String = "user://"
const STILL_NAME: String = "menu_still"
## The view is never drawn taller than this (px): menus don't need more, and 4K screens would pay for it.
const MAX_HEIGHT: int = 1080
const PART_USEC: int = 4000  ## spent adding parts of the arena in one frame
const SPOT_SECONDS: float = 16.0  ## on each street spot
const FADE_SECONDS: float = 0.8  ## out of one and into the next
## The street spots: camera from, camera to, look at from, look at to, field of view (vertical).
const SPOTS: Array[Array] = [
	[Vector3(-5.3, 2.2, -7.5), Vector3(-4.2, 2.3, -7.3), Vector3(-2.5, 2.35, 0.0), Vector3(-2.5, 2.35, 0.0), 60.0],  # the statue, from its front, always in the middle
	[Vector3(13.6, 1.8, -1.4), Vector3(14.8, 1.9, -1.0), Vector3(20.8, 4.4, -8.0), Vector3(21.4, 4.5, -8.0), 66.0],
	[Vector3(17.0, 2.4, 4.6), Vector3(15.6, 2.4, 4.8), Vector3(28.0, 1.8, 0.0), Vector3(27.4, 1.8, 0.0), 62.0],
	[Vector3(-19.0, 2.4, 4.6), Vector3(-17.8, 2.5, 4.4), Vector3(-30.0, 1.6, 0.0), Vector3(-29.4, 1.6, 0.0), 62.0],
]

## Main's one, for the backdrops (null: none, they draw their plain gradient).
static var current: MenuMap = null

var _vp: SubViewport
var _cam: Camera3D
var _t: float = 0.0
var _still: Texture2D
var _stopped: bool = false
var _up: bool = false  ## the whole arena is in and drawn
var _loading: bool = false
var _parts: Array[Array] = []  ## the arena's parts not in yet, while it loads
var _job: int = -1  ## the worker making the streets
var _run: int = 0  ## counts stops, so a load that was under way when it stopped gives up


## The still picture's file: another one for each game version and first street spot, so a changed
## map or camera never keeps an old picture.
static func still_path() -> String:
	return STILL_DIR.path_join("%s_%08x.jpg" % [STILL_NAME, hash("%s %s" % [GameVersion.current(), SPOTS[0]])])


## Where the camera is at `t` seconds: its transform.
static func pose_at(t: float) -> Transform3D:
	var spot: Array = SPOTS[int(t / SPOT_SECONDS) % SPOTS.size()]
	var k: float = fposmod(t, SPOT_SECONDS) / SPOT_SECONDS
	var at: Vector3 = (spot[0] as Vector3).lerp(spot[1] as Vector3, k)
	var to: Vector3 = (spot[2] as Vector3).lerp(spot[3] as Vector3, k)
	return Transform3D(Basis.looking_at(to - at), at)


## How lit the picture is at `t` seconds (0 black .. 1): black as the camera changes spots.
static func light_at(t: float) -> float:
	var s: float = fposmod(t, SPOT_SECONDS)
	return smoothstep(0.0, FADE_SECONDS, minf(s, SPOT_SECONDS - s))


func _enter_tree() -> void:
	current = self


func _exit_tree() -> void:
	if current == self:
		current = null
	if _job >= 0:  # closed while the map was loading
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
	_free_parts(_parts)


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		_stopped = true
		return
	if FileAccess.file_exists(still_path()):
		var img := Image.new()
		if img.load(still_path()) == OK:
			_still = ImageTexture.create_from_image(img)


## The picture to draw now, or null before there is any.
func picture() -> Texture2D:
	return _vp.get_texture() if live() else _still


## How lit to draw it.
func light() -> float:
	return light_at(_t) if live() else 1.0


## Whether the moving view is up.
func live() -> bool:
	return _up


## Frees the arena, until start(): a match is about to load its own.
func stop() -> void:
	_stopped = true
	_free_view()


func start() -> void:
	_stopped = DisplayServer.get_name() == "headless"


func _process(delta: float) -> void:
	if _stopped:
		return
	var wanted: bool = _wanted()
	if VideoQuality.preset_of() == 0:  # Low: one picture is enough
		if live():
			_free_view()
		if wanted and _still == null and not _loading:
			_load(true)
		return
	if not live():
		if wanted and not _loading:
			_load(false)
		return
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if wanted else SubViewport.UPDATE_DISABLED
	if not wanted:
		return
	_fit()
	_t = fposmod(_t + minf(delta, 0.1), SPOT_SECONDS * SPOTS.size())
	_aim()


## A backdrop is showing.
func _wanted() -> bool:
	for n: Node in get_tree().get_nodes_in_group(MenuBackdrop.GROUP):
		if (n as Control).is_visible_in_tree():
			return true
	return false


func _aim() -> void:
	_cam.global_transform = pose_at(_t)
	_cam.fov = float(SPOTS[int(_t / SPOT_SECONDS) % SPOTS.size()][4])


func _fit() -> void:
	var screen: Vector2i = get_tree().root.size
	var h: int = clampi(screen.y, 2, MAX_HEIGHT)
	var want := Vector2i(maxi(2, roundi(float(h) * screen.x / maxf(screen.y, 1.0))), h)
	if _vp.size != want:
		_vp.size = want
	VideoQuality.apply_viewport(_vp)


func _free_view() -> void:
	_run += 1
	_loading = false
	_up = false
	if _vp != null:
		_vp.free()
		_vp = null
		_cam = null


## Loads the arena in the background and puts it in its own world. once: keeps one picture only.
func _load(once: bool) -> void:
	_loading = true
	var run: int = _run
	ResourceLoader.load_threaded_request(ARENA)
	while ResourceLoader.load_threaded_get_status(ARENA) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		await get_tree().process_frame
		if run != _run:
			return
	var scene := ResourceLoader.load_threaded_get(ARENA) as PackedScene
	if scene == null:
		_stopped = true  # nothing to show: the plain gradient stays
		return
	var arena: Node = scene.instantiate()
	Minimap._strip_net(arena)
	var sky := arena.find_child("TimeOfDay", true, false) as ArenaTimeOfDay
	if sky != null:
		sky.use_preset(TIME_OF_DAY)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.audio_listener_enable_3d = false
	vp.handle_input_locally = false
	vp.positional_shadow_atlas_size = get_tree().root.positional_shadow_atlas_size
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var cam := Camera3D.new()
	cam.far = 400.0
	vp.add_child(arena)
	vp.add_child(cam)
	cam.current = true
	_vp = vp
	_cam = cam
	_fit()
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var parts: Array[Array] = _take_apart(arena)
	add_child(vp)
	_parts = parts
	for i: int in parts.size():
		if parts[i][1] == sky:  # last: it sets every light in the arena as it comes in
			parts.append(parts.pop_at(i))
			break
	# The streets' meshes take a second or two to make: on a worker thread, so the menu never freezes.
	var streets: CityStreets = _streets_in(parts)
	if streets != null:
		_job = WorkerThreadPool.add_task(streets.rebuild, false, "menu map streets")
		while not WorkerThreadPool.is_task_completed(_job):
			await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
	while run == _run and not parts.is_empty():  # the rest goes in a few parts a frame
		var t0: int = Time.get_ticks_usec()
		while not parts.is_empty() and Time.get_ticks_usec() - t0 < PART_USEC:
			var next: Array = parts.pop_front()
			(next[0] as Node).add_child(next[1] as Node)
		await get_tree().process_frame
	if run != _run:  # stopped meanwhile: what never went in goes too
		_free_parts(parts)
		return
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_t = 0.0
	_aim()
	for i: int in 4:  # its first frames are drawn unseen
		await RenderingServer.frame_post_draw
		if run != _run:
			return
	_up = true
	_keep_still()
	_loading = false
	if once:
		_free_view()


func _keep_still() -> void:
	var img: Image = _vp.get_texture().get_image()
	if img == null or img.is_empty():
		return
	_still = ImageTexture.create_from_image(img)
	for f: String in DirAccess.get_files_at(STILL_DIR):  # older versions' pictures
		if f.begins_with(STILL_NAME) and f.ends_with(".jpg") and f != still_path().get_file():
			DirAccess.remove_absolute(STILL_DIR.path_join(f))
	img.save_jpg(still_path(), 0.9)


## Takes the arena's parts out of it, in order, as [parent, part]: a plain holder (Buildings, Rim)
## goes in empty, its own parts after it.
static func _take_apart(from: Node) -> Array[Array]:
	var parts: Array[Array] = []
	for part: Node in from.get_children():
		part.owner = null
		from.remove_child(part)
		parts.append([from, part])
		if part.get_script() == null and part.get_class() == "Node3D" and part.scene_file_path == "":
			parts.append_array(_take_apart(part))
	return parts


static func _free_parts(parts: Array[Array]) -> void:
	for p: Array in parts:
		(p[1] as Node).free()
	parts.clear()


static func _streets_in(parts: Array[Array]) -> CityStreets:
	for p: Array in parts:
		if p[1] is CityStreets:
			return p[1] as CityStreets
	return null
