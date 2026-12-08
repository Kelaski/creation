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
## it on the camera axis, through the middle of the screen. A "ScopeLens" empty marks a scoped gun:
## ViewModel hides it and the HUD draws the full-screen scope instead.
##
## Clipping: ViewModel draws the gun with its own depth range (view_model.gdshader), so the near
## plane never cuts it and it never sinks into walls; the gun just has to keep clear of the eye.

const PATH: String = "res://assets/models/weapons/%s.glb"
## Parts that only show while a reload uses them.
const RELOAD_ONLY: Array[StringName] = [&"Shell", &"Round"]
const DRUM_STEP: float = TAU / 6.0
## The launcher's drum turns one chamber per shot over the time between shots: from DRUM_TURN_FROM
## of the interval, a touch past by DRUM_TURN_PAST, settled home by DRUM_TURN_HOME (before the next
## shot can go).
const DRUM_TURN_FROM: float = 0.1
const DRUM_TURN_PAST: float = 0.72
const DRUM_TURN_HOME: float = 0.85
const DRUM_SWING: float = PI / 3.0  ## the drum swings this far out on its hinge to reload (a chamber stays on top)
const CHAMBER_R: float = 0.042  ## m from the drum's axle to each chamber
const DRUM_HALF: float = 0.07  ## m: half the drum's length (its rear face)
const IRON_RELIEF: float = 0.07  ## m from the eye to the rear sight when aiming, unless ADS_RELIEF says
## Guns brought right up to the eye when aiming (m from the eye to the rear sight); the sniper keeps
## IRON_RELIEF (its scope takes over) and the bat does not aim.
const CHEST: Dictionary = {"gl": Vector3(0.0, -0.06, 0.0), "shotgun": Vector3(0.0, -0.056, 0.0)}
## Each gun's chest-carry rise at the lowest Weapon FOV (m), where ViewModel.chest_low_fov_lift does not
## suit it: the narrow FOV draws the gun bigger, so the sniper (high scope) carries a little lower or
## it fills the screen (view_model_clear_check keeps every gun's top edge in the lower half at every FOV).
const CHEST_LOW_FOV_LIFT: Dictionary = {"sniper": -0.02, "shotgun": 0.063}  # just enough that a bit of the low-carried shotgun shows
const ADS_RELIEF: Dictionary = {"ar": 0.035, "shotgun": 0.035, "gl": 0.04}
## Your own gun's size on screen (ViewModel only; others see it full size): the launcher is big.
const VIEW_SCALE: Dictionary = {"ar": 0.7, "shotgun": 0.9, "sniper": 0.9, "bat": 0.8, "gl": 0.75}
## Each gun's hip hold, added to ViewModel's: [position offset (m), rotation offset (degrees)].
const HIP: Dictionary = {
	# Low and out to the right so the guns leave the middle of the screen free (2026-12-08).
	"ar": [Vector3(0.02, -0.012, 0.0), Vector3.ZERO],
	"shotgun": [Vector3(0.015, -0.01, 0.0), Vector3.ZERO],
	"sniper": [Vector3(0.0, -0.005, 0.0), Vector3.ZERO],
	"gl": [Vector3(0.0, 0.015, 0.025), Vector3(-3, 0, 0)],  # pulled back and tipped down: it is the biggest gun
	# The bat raised, near upright, tilted back and out to the right, ready to swing.
	"bat": [Vector3(0.16, -0.115, -0.12), Vector3(100, 56, 0)],
}
const FLOURISH_TIME: float = 0.9  ## s: the bat twirl
## Your hands' holds when no window below moves them (ViewHands): R on the grip, L under the front
## of the gun (the shotgun's pump, so it rides every pump). [part ("" the gun), offset (m)].
const HAND_REST: Dictionary = {
	"ar": {&"R": ["", Vector3(-0.015, -0.04, 0.04)], &"L": ["", Vector3(-0.02, -0.08, -0.29)]},
	"shotgun": {&"R": ["", Vector3(-0.015, -0.04, 0.04)], &"L": ["Pump", Vector3(-0.02, -0.04, 0.0)]},
	"sniper": {&"R": ["", Vector3(-0.015, -0.04, 0.04)], &"L": ["", Vector3(-0.02, -0.08, -0.3)]},
	"gl": {&"R": ["", Vector3(-0.015, -0.04, 0.04)], &"L": ["", Vector3(0.0, -0.06, -0.3)]},
	"bat": {&"R": ["", Vector3(0.0, 0.0, 0.0)], &"L": ["", Vector3(0.0, 0.0, -0.09)]},
}
const _MAG_HOLD: Vector3 = Vector3(0.0, -0.11, 0.0)  ## the hand under a magazine
const _CHARGE_HOLD: Vector3 = Vector3(0.0, 0.035, 0.01)  ## on top of the rifle's charging handle
const _BOLT_HOLD: Vector3 = Vector3(0.065, -0.01, 0.0)  ## on the bolt handle's knob
const _SHELL_HOLD: Vector3 = Vector3(0.0, -0.02, 0.082)  ## behind and under a shell's brass end, pushing it in
## A shotgun shell's way into the loading port (offsets from its rest under the receiver; the nose
## turns up as degrees about x): picked up, brought under the port, pressed half in,
## slid forward along the gun, then shoved on and up toward the tube under the barrel; the hand
## strokes on forward after it.
const _FEED_FROM: Vector3 = Vector3(-0.02, -0.055, 0.05)
const _FEED_UNDER: Vector3 = Vector3(0.0, 0.028, 0.012)
const _FEED_PRESS: Vector3 = Vector3(0.0, 0.047, 0.008)
const _FEED_SLID: Vector3 = Vector3(0.0, 0.049, -0.038)
const _FEED_IN: Vector3 = Vector3(0.0, 0.064, -0.07)
const _FROM_TURN: Vector3 = Vector3(25, 0, 0)
const _UNDER_TURN: Vector3 = Vector3(16, 0, 0)
const _SLIDE_TURN: Vector3 = Vector3(9, 0, 0)
const _IN_TURN: Vector3 = Vector3(3, 0, 0)
## Where the hand strokes on to along the gun once the shell is in (the shell is hidden by then).
const _FEED_FOLLOW: Vector3 = Vector3(0.0, 0.026, -0.17)
## While shells go in, the grip hand holds farther back, so the two hands read apart.
const _GRIP_BACK: Vector3 = Vector3(-0.015, -0.045, 0.18)
## The gun's beat as a shell is slammed home: a sharp kick, then a smaller rebound (m, degrees).
const _SEAT_KICK: Vector3 = Vector3(0.0, 0.009, 0.007)
const _SEAT_TURN: Vector3 = Vector3(4.0, 0.0, -3.5)
const _SEAT_BACK: Vector3 = Vector3(0.0, -0.003, -0.002)
const _SEAT_BACK_TURN: Vector3 = Vector3(-1.4, 0.0, 1.2)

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
		"hands": {&"L": [[0.08, 0.6, "Mag", _MAG_HOLD], [0.68, 0.84, "Charge", _CHARGE_HOLD]]},
	},
	"ar_tac": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.14, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)],
			[0.66, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -34)], [0.7, Vector3(-0.06, 0.065, 0.0), Vector3(10, 6, -38)],
			[0.76, Vector3(-0.06, 0.05, 0.02), Vector3(6, 6, -32)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Mag": [[0.16, Vector3.ZERO, Vector3.ZERO], [0.36, Vector3(0.0, -0.34, 0.14), Vector3(35, 0, 0)],
			[0.48, Vector3(0.0, -0.3, 0.06), Vector3(-15, 0, 0)], [0.66, Vector3(0.0, -0.015, 0.0), Vector3(-4, 0, 0)],
			[0.7, Vector3.ZERO, Vector3.ZERO]],
		"hide": {&"Mag": [0.36, 0.48]},
		"hands": {&"L": [[0.1, 0.7, "Mag", _MAG_HOLD]]},
	},
	"sniper": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.1, Vector3(-0.06, -0.06, -0.14), Vector3(-14, 25, 65)],
			[0.7, Vector3(-0.06, -0.06, -0.14), Vector3(-14, 25, 65)], [0.74, Vector3(-0.06, -0.055, -0.15), Vector3(-11, 25, 67)],
			[0.8, Vector3(-0.06, -0.06, -0.14), Vector3(-14, 25, 63)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Bolt": [[0.12, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3.ZERO, Vector3(0, 0, 65)],
			[0.3, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)], [0.62, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)],
			[0.68, Vector3.ZERO, Vector3(0, 0, 65)], [0.74, Vector3.ZERO, Vector3.ZERO]],
		# In from the right, down through the open port ahead of the pulled-back bolt face, seated on the
		# bolt's axis, then pushed forward into the chamber as the bolt closes.
		"Round": [[0.3, Vector3(0.08, 0.02, 0.075), Vector3(0, 0, -20)], [0.44, Vector3(0.02, 0.012, 0.075), Vector3(0, 0, -5)],
			[0.52, Vector3(0.0, 0.0, 0.075), Vector3.ZERO], [0.62, Vector3(0.0, 0.0, 0.075), Vector3.ZERO],
			[0.68, Vector3(0.0, 0.0, 0.0), Vector3.ZERO]],
		"show": {&"Round": [0.3, 0.68]},
		# The right hand works the bolt, feeds the round in, closes the bolt.
		"hands": {&"R": [[0.06, 0.3, "Bolt", _BOLT_HOLD], [0.3, 0.52, "Round", Vector3(0.04, 0.0, 0.03)],
			[0.56, 0.76, "Bolt", _BOLT_HOLD]]},
	},
}
## Per round of a round-by-round reload (shotgun shells, launcher grenades). The shotgun's hand
## stays with the shell the whole round, slides it forward along the gun and shoves it home just before the counter
## ticks (the next round's click lands on the kick).
const ROUND: Dictionary = {
	"shotgun": {
		"gun": [[0.88, Vector3.ZERO, Vector3.ZERO], [0.915, _SEAT_KICK, _SEAT_TURN], [0.96, _SEAT_BACK, _SEAT_BACK_TURN],
			[1.0, Vector3.ZERO, Vector3.ZERO]],
		"Shell": [[0.0, _FEED_FOLLOW, _IN_TURN], [0.04, _FEED_FOLLOW, _IN_TURN], [0.25, _FEED_FROM, _FROM_TURN],
			[0.45, _FEED_UNDER, _UNDER_TURN], [0.52, _FEED_PRESS, _SLIDE_TURN], [0.82, _FEED_SLID, _SLIDE_TURN],
			[0.84, _FEED_SLID, _SLIDE_TURN], [0.88, _FEED_IN, _IN_TURN], [0.89, _FEED_IN, _IN_TURN],
			[0.995, _FEED_FOLLOW, _IN_TURN]],
		"show": {&"Shell": [0.235, 0.89]},
		"hands": {&"L": [[0.0, 1.01, "Shell", _SHELL_HOLD]], &"R": [[0.0, 1.01, "", _GRIP_BACK]]},
	},
	"gl": {
		"gun": [[0.35, Vector3.ZERO, Vector3.ZERO], [0.45, Vector3(-0.01, 0.01, 0.0), Vector3(4, 0, 4)], [0.65, Vector3.ZERO, Vector3.ZERO]],
		"show": {&"Round": [0.0, 0.44]},  # its path follows the swung-out drum (_load_round)
		"hands": {&"L": [[0.12, 0.42, "Round", Vector3(0.0, -0.045, 0.01)]]},  # under it as it goes in
	},
}
## A full reload from empty (PlayerWeapon.reload_full), on its whole progress: shells fed in quick
## succession, then the pump racked. "show" may list several [from, to] windows.
const FULL: Dictionary = {
	"shotgun": {
		"gun": [
			[0.128, Vector3.ZERO, Vector3.ZERO], [0.139, _SEAT_KICK, _SEAT_TURN], [0.151, _SEAT_BACK, _SEAT_BACK_TURN], [0.162, Vector3.ZERO, Vector3.ZERO],
			[0.288, Vector3.ZERO, Vector3.ZERO], [0.299, _SEAT_KICK, _SEAT_TURN], [0.311, _SEAT_BACK, _SEAT_BACK_TURN], [0.322, Vector3.ZERO, Vector3.ZERO],
			[0.448, Vector3.ZERO, Vector3.ZERO], [0.459, _SEAT_KICK, _SEAT_TURN], [0.471, _SEAT_BACK, _SEAT_BACK_TURN], [0.482, Vector3.ZERO, Vector3.ZERO],
			[0.608, Vector3.ZERO, Vector3.ZERO], [0.619, _SEAT_KICK, _SEAT_TURN], [0.631, _SEAT_BACK, _SEAT_BACK_TURN], [0.642, Vector3.ZERO, Vector3.ZERO],
			[0.768, Vector3.ZERO, Vector3.ZERO], [0.779, _SEAT_KICK, _SEAT_TURN], [0.791, _SEAT_BACK, _SEAT_BACK_TURN], [0.802, Vector3.ZERO, Vector3.ZERO],
			[0.855, Vector3.ZERO, Vector3.ZERO], [0.885, Vector3(0.0, 0.016, 0.028), Vector3(-6, 0, -11)],
			[0.905, Vector3(0.0, 0.014, 0.024), Vector3(-5, 0, -10)], [0.93, Vector3(0.0, -0.006, -0.012), Vector3(6, 0, 4)],
			[0.962, Vector3(0.0, 0.003, 0.004), Vector3(-2, 0, -1.5)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Shell": [
			[0.036, _FEED_FROM, _FROM_TURN], [0.058, _FEED_UNDER, _UNDER_TURN], [0.07, _FEED_PRESS, _SLIDE_TURN], [0.114, _FEED_SLID, _SLIDE_TURN], [0.118, _FEED_SLID, _SLIDE_TURN], [0.128, _FEED_IN, _IN_TURN], [0.132, _FEED_IN, _IN_TURN], [0.152, _FEED_FOLLOW, _IN_TURN],
			[0.196, _FEED_FROM, _FROM_TURN], [0.218, _FEED_UNDER, _UNDER_TURN], [0.23, _FEED_PRESS, _SLIDE_TURN], [0.274, _FEED_SLID, _SLIDE_TURN], [0.278, _FEED_SLID, _SLIDE_TURN], [0.288, _FEED_IN, _IN_TURN], [0.292, _FEED_IN, _IN_TURN], [0.312, _FEED_FOLLOW, _IN_TURN],
			[0.356, _FEED_FROM, _FROM_TURN], [0.378, _FEED_UNDER, _UNDER_TURN], [0.39, _FEED_PRESS, _SLIDE_TURN], [0.434, _FEED_SLID, _SLIDE_TURN], [0.438, _FEED_SLID, _SLIDE_TURN], [0.448, _FEED_IN, _IN_TURN], [0.452, _FEED_IN, _IN_TURN], [0.472, _FEED_FOLLOW, _IN_TURN],
			[0.516, _FEED_FROM, _FROM_TURN], [0.538, _FEED_UNDER, _UNDER_TURN], [0.55, _FEED_PRESS, _SLIDE_TURN], [0.594, _FEED_SLID, _SLIDE_TURN], [0.598, _FEED_SLID, _SLIDE_TURN], [0.608, _FEED_IN, _IN_TURN], [0.612, _FEED_IN, _IN_TURN], [0.632, _FEED_FOLLOW, _IN_TURN],
			[0.676, _FEED_FROM, _FROM_TURN], [0.698, _FEED_UNDER, _UNDER_TURN], [0.71, _FEED_PRESS, _SLIDE_TURN], [0.754, _FEED_SLID, _SLIDE_TURN], [0.758, _FEED_SLID, _SLIDE_TURN], [0.768, _FEED_IN, _IN_TURN], [0.772, _FEED_IN, _IN_TURN], [0.792, _FEED_FOLLOW, _IN_TURN]],
		"Pump": [[0.86, Vector3.ZERO, Vector3.ZERO], [0.888, Vector3(0.0, 0.0, 0.095), Vector3.ZERO],
			[0.905, Vector3(0.0, 0.0, 0.095), Vector3.ZERO], [0.928, Vector3.ZERO, Vector3.ZERO]],
		"show": {&"Shell": [[0.035, 0.132], [0.195, 0.292], [0.355, 0.452], [0.515, 0.612], [0.675, 0.772]]},
		"hands": {&"L": [[0.0, 0.78, "Shell", _SHELL_HOLD]], &"R": [[0.0, 0.8, "", _GRIP_BACK]]},
	},
}
## Held while a round-by-round reload goes on (blended in and out by ViewModel).
const HOLD: Dictionary = {
	"shotgun": [Vector3(-0.04, -0.07, -0.22), Vector3(-14, 65, -115)],  # pushed out, muzzle down and across, rolled: the loading port faces you
	"gl": [Vector3(-0.02, -0.04, -0.02), Vector3(-28, 14, -8)],  # muzzle tipped down, out of the way
}
## Added to HOLD at the narrowest Weapon FOV (m; less in between, nothing from 100): that FOV draws
## the gun bigger, which sank the shotgun's loading off the bottom of the screen.
const HOLD_NARROW: Dictionary = {"shotgun": Vector3(0.0, 0.02, -0.12)}  # farther out and up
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
		"hands": {&"R": [[0.2, 0.62, "Bolt", _BOLT_HOLD]]},
	},
}
const FLOURISH: Dictionary = {
	"bat": {
		# From the raised pose: brought in a little and spun a full turn about its own length.
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3(-0.03, 0.03, 0.0), Vector3(-15, 0, -30)],
			[0.75, Vector3(-0.03, 0.03, 0.0), Vector3(-15, 0, -390)], [1.0, Vector3.ZERO, Vector3(0, 0, -360)]],
	},
}

static var _scenes: Dictionary = {}


## A new model for weapon `id` ("grenade": the launcher's round). An id with no model gets an
## empty node with a Muzzle half a meter out.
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
## how far into a round-by-round reload's held tilt; the launcher's drum swings out as far), "full"
## (a full reload from empty: "reload" is its whole progress), "drum"
## (the launcher drum's angle, radians), "flourish" (the bat twirl's progress; -1: none), "narrow" (0..1: how far the Weapon FOV is below
## 100, for HOLD_NARROW).
static func pose(model: Node3D, id: String, s: Dictionary) -> Array:
	var pos: Vector3 = Vector3.ZERO
	var rot: Vector3 = Vector3.ZERO
	var tracks: Dictionary = {}
	var t: float = -1.0
	var reload: float = float(s.get("reload", -1.0))
	var flourish: float = float(s.get("flourish", -1.0))
	if reload >= 0.0 and bool(s.get("full", false)) and FULL.has(id):
		tracks = FULL[id]
		t = reload
	elif reload >= 0.0 and ROUND.has(id):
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
		pos += ((HOLD[id][0] as Vector3) + (HOLD_NARROW.get(id, Vector3.ZERO) as Vector3) * float(s.get("narrow", 0.0))) * w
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
			var windows: Array = show[name] if show[name][0] is Array else [show[name]]
			vis = false
			for win: Array in windows:
				vis = vis or (t >= float(win[0]) and t < float(win[1]))
		if hide.has(name) and t >= float(hide[name][0]) and t < float(hide[name][1]):
			vis = false
		p.visible = vis
	if id == "gl":
		var swing: float = DRUM_SWING * clampf(float(s.get("hold", 0.0)), 0.0, 1.0)
		var drum := model.get_node_or_null(^"Drum") as Node3D
		var hinge := model.get_node_or_null(^"DrumHinge") as Node3D
		if drum != null:
			var center: Vector3 = _swung(drum, hinge, swing)
			drum.position = center
			drum.rotation.z = swing + float(s.get("drum", 0.0))
			var round_node := model.get_node_or_null(^"Round") as Node3D
			if round_node != null and round_node.visible:
				round_node.position = _load_round(center, t)
				round_node.rotation = Vector3.ZERO
	var g: Array = _sample(tracks.get("gun", []) as Array, t)
	return [pos + (g[0] as Vector3), (rot + (g[1] as Vector3)) * (PI / 180.0), hand_holds(id, tracks, t)]


## Each hand's hold now (ViewHands): the first of the tracks' "hands" windows `t` is in, else rest.
static func hand_holds(id: String, tracks: Dictionary, t: float) -> Dictionary:
	var rest: Dictionary = HAND_REST.get(id, {}) as Dictionary
	var windows: Dictionary = tracks.get("hands", {}) as Dictionary
	var out: Dictionary = {}
	for h: StringName in [&"R", &"L"]:
		out[h] = rest.get(h, ["", Vector3.ZERO])
		for win: Array in windows.get(h, []) as Array:
			if t >= float(win[0]) and t < float(win[1]):
				out[h] = [win[2], win[3]]
				break
	return out


## Where the drum's center is, swung `angle` out about its hinge (both axes run along z).
static func _swung(drum: Node3D, hinge: Node3D, angle: float) -> Vector3:
	var rest: Vector3 = drum.get_meta(&"rest", drum.position) as Vector3
	if hinge == null:
		return rest
	var h: Vector3 = hinge.position
	var d: Vector2 = Vector2(rest.x - h.x, rest.y - h.y).rotated(angle)
	return Vector3(h.x + d.x, h.y + d.y, rest.z)


## A grenade `t` into its round: in from behind and above, nose first into the top chamber's rear
## (the drum swung out puts a chamber on top), gone once it is in.
static func _load_round(center: Vector3, t: float) -> Vector3:
	var mouth: Vector3 = center + Vector3(0.0, CHAMBER_R, DRUM_HALF + 0.05)
	var start: Vector3 = mouth + Vector3(-0.06, 0.08, 0.16)
	var inside: Vector3 = mouth + Vector3(0.0, 0.0, -0.09)
	if t < 0.25:
		return start.lerp(mouth, smoothstep(0.0, 0.25, t))
	return mouth.lerp(inside, smoothstep(0.25, 0.42, t))


## Where ViewModel holds the gun when aiming: its sight line (SightRear to SightFront) on the camera
## axis, the rear sight `relief` in front of the eye. A gun without sights keeps `fallback`.
## `scale`: the model's view scale (view_scale), which moves its sights.
static func ads_position(model: Node3D, fallback: Vector3, relief: float = IRON_RELIEF, scale: float = 1.0) -> Vector3:
	var rear := model.get_node_or_null(^"SightRear") as Node3D if model != null else null
	if rear == null:
		return fallback
	var r: Vector3 = rear.position * scale
	return Vector3(-r.x, -r.y, -relief - r.z)


## How big your own gun `id` is drawn (1: its modeled size).
static func view_scale(id: String) -> float:
	return float(VIEW_SCALE.get(id, 1.0))


## How far from the eye this gun's rear sight sits when aimed (m).
static func ads_relief(id: String) -> float:
	return float(ADS_RELIEF.get(id, IRON_RELIEF))


## Extra offset (m) for this gun when carried at the chest: the big launcher sits lower.
static func chest_offset(id: String) -> Vector3:
	return CHEST.get(id, Vector3.ZERO) as Vector3


## The chest carry's rise at the lowest Weapon FOV for gun `id` (`fallback` when it has none of its own).
static func chest_low_fov_lift(id: String, fallback: float) -> float:
	return float(CHEST_LOW_FOV_LIFT.get(id, fallback))


static func has_scope(model: Node3D) -> bool:
	return model != null and model.get_node_or_null(^"ScopeLens") != null


## How far the launcher's drum has turned for the round being loaded (`frac` into it): one chamber,
## clicked round once the grenade is in.
static func drum_load_turn(frac: float) -> float:
	return DRUM_STEP * smoothstep(0.55, 0.72, frac) if frac >= 0.0 else 0.0


## The drum's turn `cycle` (time since the shot over the time between shots) after a shot: one
## chamber, eased in and out over the downtime so the player sees it go round, a touch past and
## settled home before the next shot can go.
static func drum_shot_turn(cycle: float) -> float:
	if cycle >= DRUM_TURN_HOME:
		return DRUM_STEP
	var over: float = 1.04
	if cycle <= DRUM_TURN_PAST:
		return DRUM_STEP * over * smoothstep(DRUM_TURN_FROM, DRUM_TURN_PAST, cycle)
	return DRUM_STEP * lerpf(over, 1.0, smoothstep(DRUM_TURN_PAST, DRUM_TURN_HOME, cycle))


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
