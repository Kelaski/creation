class_name WeaponModel
extends RefCounted
## The weapon models (assets/models/weapons/<id>.glb, made by assets/source/weapons/weapons_py/
## weapons.py). The same model is the first-person view model and the gun other players hold. A
## node called "Muzzle" marks the barrel tip (shots and the muzzle flash come from there). Guns
## point along -z, their origin at the grip. Moving parts are their own nodes: "Pump" (shotgun),
## "Mag" and "Charge" (rifle), "Bolt" (sniper), "Drum" (launcher); "Shell" and "Round" only show
## while a reload loads them. Purely visual.
##
## The animations are keyframed tracks (`pose`): the whole gun's offset (returned for ViewModel to
## add) and each part's offset from where it rests, eased between keys. Reloads run on the reload's
## progress: the rifle swaps its magazine and racks the charging handle only when it was empty (as
## Call of Duty: a round still chambered needs no rack), the sniper works its bolt round a fresh
## round, the shotgun and launcher stay tilted while they load round by round (as THE FINALS'
## launcher, grenade by grenade into the drum). The pump and the bolt cycle on the time between
## shots, so they are home exactly when the next shot can go. The launcher's drum turns one chamber
## per shot (as THE FINALS' MGL32); to reload it swings out on its hinge, a grenade goes into the top
## chamber's rear each round, the drum clicks round, and it swings back in. The bat never reloads:
## Reload twirls it.
##
## Aiming: the empties "SightRear" and "SightFront" mark each gun's sight line; `ads_position` puts
## it on the camera axis, through the middle of the screen, far enough out that no part of the gun
## reaches the camera's near plane (`eye_push` keeps every pose clear of it too). A "ScopeLens"
## empty marks a scoped gun: ViewModel hides it and the HUD draws the full-screen scope instead.

const PATH: String = "res://assets/models/weapons/%s.glb"
## Parts that only show while a reload uses them.
const RELOAD_ONLY: Array[StringName] = [&"Shell", &"Round"]
const DRUM_STEP: float = TAU / 6.0
const DRUM_TURN_TIME: float = 0.1  ## s: the launcher's drum snaps one chamber per shot, overshooting
const DRUM_SWING: float = PI * 0.5  ## the drum swings this far out on its hinge to reload
const CHAMBER_R: float = 0.042  ## m from the drum's axle to each chamber
const DRUM_HALF: float = 0.07  ## m: half the drum's length (its rear face)
const IRON_RELIEF: float = 0.16  ## m from the eye to the rear sight when aiming, at the least
## m every part of the gun keeps in front of the camera's near plane (the check wants 1 cm).
const EYE_CLEAR: float = 0.015
## Each gun's hip hold, added to ViewModel's: [position offset (m), rotation offset (degrees)].
const HIP: Dictionary = {
	"ar": [Vector3.ZERO, Vector3.ZERO],
	"shotgun": [Vector3(0.0, 0.005, 0.0), Vector3.ZERO],
	"sniper": [Vector3(0.0, -0.005, 0.0), Vector3.ZERO],
	"gl": [Vector3(0.01, -0.02, 0.0), Vector3.ZERO],
	"bat": [Vector3(0.0, -0.02, 0.0), Vector3(20, 0, -10)],
}
const FLOURISH_TIME: float = 0.9  ## s: the bat twirl

## Keys: [t (0..1), position offset (m), rotation offset (degrees)]; rest before the first key and
## after the last. "gun" moves the whole model.
const RELOAD: Dictionary = {
	"ar": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.12, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)],
			[0.56, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)], [0.6, Vector3(-0.06, 0.065, 0.0), Vector3(10, 6, -38)],
			[0.66, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -32)], [0.72, Vector3(-0.04, 0.03, 0.03), Vector3(2, -10, 14)],
			[0.8, Vector3(-0.04, 0.03, 0.06), Vector3(0, -10, 16)], [0.84, Vector3(-0.04, 0.03, 0.02), Vector3(3, -8, 12)],
			[1.0, Vector3.ZERO, Vector3.ZERO]],
		"Mag": [[0.14, Vector3.ZERO, Vector3.ZERO], [0.32, Vector3(0.0, -0.34, 0.14), Vector3(35, 0, 0)],
			[0.42, Vector3(0.0, -0.3, 0.06), Vector3(-15, 0, 0)], [0.56, Vector3(0.0, -0.015, 0.0), Vector3(-4, 0, 0)],
			[0.6, Vector3.ZERO, Vector3.ZERO]],
		"Charge": [[0.74, Vector3.ZERO, Vector3.ZERO], [0.8, Vector3(0.0, 0.0, 0.075), Vector3.ZERO],
			[0.83, Vector3.ZERO, Vector3.ZERO]],
		"hide": {&"Mag": [0.32, 0.42]},
	},
	"ar_tac": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.14, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)],
			[0.66, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)], [0.7, Vector3(-0.06, 0.065, 0.0), Vector3(10, 6, -38)],
			[0.76, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -32)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Mag": [[0.16, Vector3.ZERO, Vector3.ZERO], [0.36, Vector3(0.0, -0.34, 0.14), Vector3(35, 0, 0)],
			[0.48, Vector3(0.0, -0.3, 0.06), Vector3(-15, 0, 0)], [0.66, Vector3(0.0, -0.015, 0.0), Vector3(-4, 0, 0)],
			[0.7, Vector3.ZERO, Vector3.ZERO]],
		"hide": {&"Mag": [0.36, 0.48]},
	},
	"sniper": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.1, Vector3(-0.05, 0.04, 0.02), Vector3(4, 8, 26)],
			[0.7, Vector3(-0.05, 0.04, 0.02), Vector3(4, 8, 26)], [0.74, Vector3(-0.05, 0.05, 0.0), Vector3(8, 8, 28)],
			[0.8, Vector3(-0.05, 0.04, 0.02), Vector3(4, 8, 24)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Bolt": [[0.12, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3.ZERO, Vector3(0, 0, 65)],
			[0.3, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)], [0.62, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)],
			[0.68, Vector3.ZERO, Vector3(0, 0, 65)], [0.74, Vector3.ZERO, Vector3.ZERO]],
		"Round": [[0.3, Vector3(-0.09, 0.09, 0.06), Vector3(0, 0, -40)], [0.46, Vector3(-0.02, 0.03, 0.03), Vector3(0, 0, -10)],
			[0.58, Vector3(0.0, 0.0, 0.0), Vector3.ZERO], [0.68, Vector3(0.0, 0.0, -0.06), Vector3.ZERO]],
		"show": {&"Round": [0.3, 0.68]},
	},
}
## Per round of a round-by-round reload (shotgun shells, launcher grenades).
const ROUND: Dictionary = {
	"shotgun": {
		"gun": [[0.3, Vector3.ZERO, Vector3.ZERO], [0.45, Vector3(0.0, 0.012, 0.0), Vector3(5, 0, -3)], [0.65, Vector3.ZERO, Vector3.ZERO]],
		"Shell": [[0.0, Vector3(0.03, -0.1, 0.1), Vector3(0, 0, 20)], [0.3, Vector3(0.0, 0.0, 0.02), Vector3.ZERO],
			[0.48, Vector3(0.0, 0.055, -0.07), Vector3.ZERO]],
		"show": {&"Shell": [0.0, 0.5]},
	},
	"gl": {
		"gun": [[0.35, Vector3.ZERO, Vector3.ZERO], [0.45, Vector3(-0.01, 0.01, 0.0), Vector3(4, 0, 4)], [0.65, Vector3.ZERO, Vector3.ZERO]],
		"show": {&"Round": [0.0, 0.44]},  # its path follows the swung-out drum (_load_round)
	},
}
## Held while a round-by-round reload goes on (blended in and out by ViewModel).
const HOLD: Dictionary = {
	"shotgun": [Vector3(-0.05, 0.05, 0.02), Vector3(4, 8, -40)],
	"gl": [Vector3(-0.08, 0.06, 0.02), Vector3(4, 25, -10)],
}
## Between shots, on the share of the time until the next shot can go.
const CYCLE: Dictionary = {
	"shotgun": {
		"gun": [[0.3, Vector3.ZERO, Vector3.ZERO], [0.5, Vector3(0.0, -0.01, 0.02), Vector3(-3, 0, -8)], [0.78, Vector3.ZERO, Vector3.ZERO]],
		"Pump": [[0.32, Vector3.ZERO, Vector3.ZERO], [0.52, Vector3(0.0, 0.0, 0.09), Vector3.ZERO], [0.76, Vector3.ZERO, Vector3.ZERO]],
	},
	"sniper": {
		"gun": [[0.25, Vector3.ZERO, Vector3.ZERO], [0.42, Vector3(-0.01, 0.0, 0.01), Vector3(-2, 4, 10)], [0.66, Vector3.ZERO, Vector3.ZERO]],
		"Bolt": [[0.26, Vector3.ZERO, Vector3.ZERO], [0.34, Vector3.ZERO, Vector3(0, 0, 65)],
			[0.44, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)], [0.54, Vector3.ZERO, Vector3(0, 0, 65)],
			[0.62, Vector3.ZERO, Vector3.ZERO]],
	},
}
const FLOURISH: Dictionary = {
	"bat": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3(-0.08, 0.1, 0.05), Vector3(35, 20, -30)],
			[0.75, Vector3(-0.08, 0.1, 0.05), Vector3(35, 20, -390)], [1.0, Vector3.ZERO, Vector3(0, 0, -360)]],
	},
}

static var _scenes: Dictionary = {}


## A new model for weapon `id` ("grenade": the launcher's round). An id with no model gets an
## empty node with a Muzzle half a metre out.
static func build(id: String) -> Node3D:
	var root: Node3D
	var scene: PackedScene = _scene(id)
	if scene != null:
		root = scene.instantiate() as Node3D
	else:
		root = Node3D.new()
	root.name = "Model_" + id
	if root.get_node_or_null(^"Muzzle") == null:
		var muzzle := Marker3D.new()
		muzzle.name = "Muzzle"
		muzzle.position = Vector3(0.0, 0.02, -0.5)
		root.add_child(muzzle)
	_no_shadows(root)
	for part: Node in root.get_children():
		if part is Node3D:
			part.set_meta(&"rest", (part as Node3D).position)
			part.set_meta(&"rest_rot", (part as Node3D).rotation)
			if StringName(part.name) in RELOAD_ONLY:
				(part as Node3D).visible = false
	return root


## Poses the moving parts and returns the whole gun's offset [position, rotation (radians)] for
## ViewModel to add. `s`: "cycle" (time since the last shot over the time between shots; 1 or more:
## done), "reload" (progress through the reload, or through the round being loaded on the shotgun
## and launcher; -1: not reloading), "empty" (the reload started on an empty gun), "hold" (0..1:
## how far into a round-by-round reload's held tilt; the launcher's drum swings out as far), "drum"
## (the launcher drum's angle, radians), "flourish" (the bat twirl's progress; -1: none).
static func pose(model: Node3D, id: String, s: Dictionary) -> Array:
	var pos: Vector3 = Vector3.ZERO
	var rot: Vector3 = Vector3.ZERO
	var tracks: Dictionary = {}
	var t: float = -1.0
	var reload: float = float(s.get("reload", -1.0))
	var flourish: float = float(s.get("flourish", -1.0))
	if reload >= 0.0 and ROUND.has(id):
		tracks = ROUND[id]
		t = reload
	elif reload >= 0.0 and RELOAD.has(id):
		tracks = RELOAD[id + ("" if bool(s.get("empty", true)) or not RELOAD.has(id + "_tac") else "_tac")]
		t = reload
	elif flourish >= 0.0 and FLOURISH.has(id):
		tracks = FLOURISH[id]
		t = flourish
	elif CYCLE.has(id):
		tracks = CYCLE[id]
		t = float(s.get("cycle", 1.0))
	if HOLD.has(id):
		var w: float = clampf(float(s.get("hold", 0.0)), 0.0, 1.0)
		pos += (HOLD[id][0] as Vector3) * w
		rot += (HOLD[id][1] as Vector3) * w
	for part: Node in model.get_children():
		var p := part as Node3D
		if p == null or not p.has_meta(&"rest"):
			continue
		var name: StringName = StringName(p.name)
		var off: Array = _sample(tracks.get(String(name), []) as Array, t)
		p.position = (p.get_meta(&"rest") as Vector3) + (off[0] as Vector3)
		p.rotation = (p.get_meta(&"rest_rot") as Vector3) + (off[1] as Vector3) * (PI / 180.0)
		var vis: bool = not name in RELOAD_ONLY
		var show: Dictionary = tracks.get("show", {}) as Dictionary
		var hide: Dictionary = tracks.get("hide", {}) as Dictionary
		if show.has(name):
			vis = t >= float(show[name][0]) and t < float(show[name][1])
		if hide.has(name) and t >= float(hide[name][0]) and t < float(hide[name][1]):
			vis = false
		p.visible = vis
	if id == "gl":
		var swing: float = DRUM_SWING * clampf(float(s.get("hold", 0.0)), 0.0, 1.0)
		var drum := model.get_node_or_null(^"Drum") as Node3D
		var hinge := model.get_node_or_null(^"DrumHinge") as Node3D
		if drum != null:
			var centre: Vector3 = _swung(drum, hinge, swing)
			drum.position = centre
			drum.rotation.z = swing + float(s.get("drum", 0.0))
			var round_node := model.get_node_or_null(^"Round") as Node3D
			if round_node != null and round_node.visible:
				round_node.position = _load_round(centre, t)
				round_node.rotation = Vector3.ZERO
	var g: Array = _sample(tracks.get("gun", []) as Array, t)
	return [pos + (g[0] as Vector3), (rot + (g[1] as Vector3)) * (PI / 180.0)]


## Where the drum's centre is, swung `angle` out about its hinge (both axes run along z).
static func _swung(drum: Node3D, hinge: Node3D, angle: float) -> Vector3:
	var rest: Vector3 = drum.get_meta(&"rest", drum.position) as Vector3
	if hinge == null:
		return rest
	var h: Vector3 = hinge.position
	var d: Vector2 = Vector2(rest.x - h.x, rest.y - h.y).rotated(angle)
	return Vector3(h.x + d.x, h.y + d.y, rest.z)


## A grenade `t` into its round: in from behind and above, nose first into the top chamber's rear
## (the drum swung out puts a chamber on top), gone once it is in.
static func _load_round(centre: Vector3, t: float) -> Vector3:
	var mouth: Vector3 = centre + Vector3(0.0, CHAMBER_R, DRUM_HALF + 0.05)
	var start: Vector3 = mouth + Vector3(-0.06, 0.08, 0.16)
	var inside: Vector3 = mouth + Vector3(0.0, 0.0, -0.09)
	if t < 0.25:
		return start.lerp(mouth, smoothstep(0.0, 0.25, t))
	return mouth.lerp(inside, smoothstep(0.25, 0.42, t))


## Where ViewModel holds the gun when aiming: its sight line (SightRear to SightFront) on the camera
## axis, the rear sight at least IRON_RELIEF in front of the eye and far enough out that the whole
## gun at rest (its stock, the scope's eyecup) stays EYE_CLEAR beyond a `near` plane. A gun without
## sights keeps `fallback`.
static func ads_position(model: Node3D, fallback: Vector3, near: float = 0.05) -> Vector3:
	var rear := model.get_node_or_null(^"SightRear") as Node3D if model != null else null
	if rear == null:
		return fallback
	var back: float = rest_aabb(model).end.z  # the gun's rearmost point, model space
	var relief: float = maxf(IRON_RELIEF, back - rear.position.z + near + EYE_CLEAR)
	return Vector3(-rear.position.x, -rear.position.y, -relief - rear.position.z)


## The gun's bounds at rest in its own space (every visible part, reload-only ones left out).
static func rest_aabb(model: Node3D) -> AABB:
	var box: AABB = AABB()
	var first: bool = true
	for part: Node in model.get_children():
		var mi := part as MeshInstance3D
		if mi == null or mi.mesh == null or StringName(mi.name) in RELOAD_ONLY:
			continue
		var at: Transform3D = Transform3D(Basis.from_euler(mi.get_meta(&"rest_rot", mi.rotation) as Vector3),
			mi.get_meta(&"rest", mi.position) as Vector3)
		var b: AABB = at * mi.mesh.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


## How far (m, 0 or more) the gun must move along the view (-z) so every corner of every shown
## part's bounds, posed as it is now and placed by `gun` (the model's transform in camera space),
## stays EYE_CLEAR beyond the camera's `near` plane. ViewModel moves it that far each frame.
static func eye_push(model: Node3D, gun: Transform3D, near: float) -> float:
	var limit: float = -(near + EYE_CLEAR)
	var worst: float = -INF
	for part: Node in model.get_children():
		var mi := part as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.visible:
			continue
		var b: AABB = mi.mesh.get_aabb()
		var to_cam: Transform3D = gun * mi.transform
		for i: int in 8:
			worst = maxf(worst, (to_cam * b.get_endpoint(i)).z)
	return maxf(worst - limit, 0.0)


static func has_scope(model: Node3D) -> bool:
	return model != null and model.get_node_or_null(^"ScopeLens") != null


## How far the launcher's drum has turned for the round being loaded (`frac` into it): one chamber,
## clicked round once the grenade is in.
static func drum_load_turn(frac: float) -> float:
	return DRUM_STEP * smoothstep(0.55, 0.72, frac) if frac >= 0.0 else 0.0


## The drum's turn `since` seconds after a shot: one chamber in DRUM_TURN_TIME, from the shot on,
## snapping a little past and settling back.
static func drum_shot_turn(since: float) -> float:
	var x: float = clampf(since / DRUM_TURN_TIME, 0.0, 1.0)
	var c1: float = 1.70158
	return DRUM_STEP * (1.0 + (c1 + 1.0) * pow(x - 1.0, 3.0) + c1 * pow(x - 1.0, 2.0))


## [position, rotation degrees] of a track at `t`, eased between keys and held at the first and last
## keys (every track starts and ends at rest, or on a reload-only part that is hidden there). No
## track, or t < 0: rest.
static func _sample(keys: Array, t: float) -> Array:
	if keys.is_empty() or t < 0.0:
		return [Vector3.ZERO, Vector3.ZERO]
	var first: Array = keys[0]
	var last: Array = keys[keys.size() - 1]
	if t <= float(first[0]):
		return [first[1], first[2]]
	if t >= float(last[0]):
		return [last[1], last[2]]
	for i: int in range(1, keys.size()):
		var b: Array = keys[i]
		if t <= float(b[0]):
			var a: Array = keys[i - 1]
			var x: float = smoothstep(float(a[0]), float(b[0]), t)
			return [(a[1] as Vector3).lerp(b[1] as Vector3, x), (a[2] as Vector3).lerp(b[2] as Vector3, x)]
	return [Vector3.ZERO, Vector3.ZERO]


static func _scene(id: String) -> PackedScene:
	if not _scenes.has(id):
		var path: String = PATH % id
		_scenes[id] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scenes[id] as PackedScene


static func _no_shadows(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c: Node in n.get_children():
		_no_shadows(c)
