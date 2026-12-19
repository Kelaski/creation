class_name WeaponModel
extends RefCounted
## The weapon models (assets/models/weapons/<id>.glb, made by assets/source/weapons/weapons_py/
## weapons.py). One generator makes both the detailed first-person gun and the lighter one other
## players hold (world/<id>.glb), with the same parts and marks. A
## node called "Muzzle" marks the barrel tip (shots and the muzzle flash come from there). Guns
## point along -z, their origin at the grip. Moving parts are their own nodes: "Pump" (shotgun),
## "Mag" and "Charge" (rifle), "Bolt" (sniper), "Drum" and its arm "Crane" (launcher); "Shell" and "Round" only show
## while a reload loads them. Purely visual.
##
## The animations are keyframed tracks (`pose`): the whole gun's offset (returned for ViewModel to
## add) and each part's offset from where it rests, eased between keys. Reloads run on the reload's
## progress: the rifle swaps its magazine and racks the charging handle only when it was empty (as
## Call of Duty: a round still chambered needs no rack), the sniper works its bolt round a fresh
## round, the shotgun and launcher stay tilted while they load round by round (as THE FINALS'
## launcher, grenade by grenade into the drum). The pump and the bolt cycle on the time between
## shots, so they are home exactly when the next shot can go. The launcher's drum turns one chamber
## per shot (as THE FINALS' MGL32); to reload it swings out on its hinge, a grenade goes into the near left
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
## The lighter export of a rebuilt gun that others see; a gun without one shows its only model.
const WORLD_PATH: String = "res://assets/models/weapons/world/%s.glb"
const PAINT_SHADER: Shader = preload("res://player/gun_paint.gdshader")
## Parts that only show while a reload uses them.
const RELOAD_ONLY: Array[StringName] = [&"Shell", &"Round", &"Loader", &"Spare"]
const DRUM_STEP: float = TAU / 6.0
## The launcher's drum turns one chamber per shot over the time between shots: from DRUM_TURN_FROM
## of the interval, a touch past by DRUM_TURN_PAST, settled home by DRUM_TURN_HOME (before the next
## shot can go).
const DRUM_TURN_FROM: float = 0.1
const DRUM_TURN_PAST: float = 0.72
const DRUM_TURN_HOME: float = 0.85
const DRUM_SWING: float = PI / 3.0  ## the drum swings this far out on its hinge to reload (a chamber stays on top)
const LOAD_AT: float = PI * 5.0 / 6.0  ## the chamber a grenade goes into: the near left one, where your left hand is
const CHAMBER_R: float = 0.042  ## m from the drum's axle to each chamber
const DRUM_HALF: float = 0.07  ## m: half the drum's length (its rear face)
const LOADED: int = 0  ## a chamber (chambers)
const FIRED: int = 1
const EMPTY: int = 2
const SPARE: int = 3  ## never loaded: a find sits in it (JUNK)
const CANS: int = 6  ## the launcher's chambers: parts Can0.., copies of the model's Can seated in each
const SPARES: int = 2  ## the chambers beyond its magazine, always the same two: the drum's last in firing order
const MAG: int = CANS - SPARES
const DRUM_SHOWN: int = MAG - 1  ## with this one at LOAD_AT the spare two, right behind it, hang at the top: their faces are upright then
const OPEN_SPIN: Vector2 = Vector2(0.1, 0.42)  ## of the first round loaded: the open drum spins on to its first empty chamber
## What can sit in them (assets/source/weapons/weapons_py/junk.py), parts of junk.glb: nodes Junk0 and
## Junk1 hold one of each and show one (docs/decisions/2026-12-16-launcher-junk.md).
const JUNK: Array[StringName] = [&"Soda", &"Rat", &"Water", &"Maraca", &"Cat", &"Frog", &"Duck", &"EightBall", &"Corn", &"Bulb", &"Roll", &"Gnome"]
const JUNK_TILT: Array[float] = [0.16, -0.22]  ## radians off upright: nobody loaded them with care
const JUNK_OUT: Vector2 = Vector2(0.35, 0.8)  ## how far the drum hangs out (0..1) as they are pushed in, and stick all the way out
const JUNK_SQUEEZE: float = 0.84  ## how thin they are squeezed, pushed in level with the drum's back (always in sight)
const JUNK_POP: Vector2 = Vector2(0.65, 0.685)  ## of a whole reload: they spring out again as the plate leaves them
const DUMP_TIME: float = 0.55  ## s an empty falls for before it is gone
const CAN_SEAT: float = 0.0318  ## m behind the drum's middle: a can's origin once it is in
const LOADER_SEAT: float = 0.0698  ## m behind the drum's middle: the loader plate, its cans home
const FIRST_OPEN: float = 0.3  ## of the first round's time goes to throwing the drum open (first_round)
const CAN_IN: float = 0.53  ## of a round's load: from here the can belongs to its chamber
const IRON_RELIEF: float = 0.07  ## m from the eye to the rear sight when aiming, unless ADS_RELIEF says
## Guns brought right up to the eye when aiming (m from the eye to the rear sight); the sniper keeps
## IRON_RELIEF (its scope takes over) and the bat does not aim.
const ADS_RELIEF: Dictionary = {"ar": 0.04, "shotgun": 0.035, "gl": 0.04}
## Degrees the gun tips nose-down when aimed (about its rear sight): the AK's red dot is zeroed that
## much above its bore, so the dot stays on the eye line while the barrel drops out of the window.
const ADS_PITCH: Dictionary = {"ar": 4.5}
## Vertical FOV (degrees) each gun is drawn at when fully aimed, whatever the Weapon FOV setting (that
## one is for the hip): everyone gets the same sight picture, so sights are tuned for this one value.
const ADS_FOV: Dictionary[String, float] = {"ar": 100.0, "shotgun": 100.0, "sniper": 100.0, "gl": 100.0}
## Your own gun's size on screen (ViewModel only; others see it full size): the launcher is big.
const VIEW_SCALE: Dictionary = {"ar": 0.7, "shotgun": 0.9, "sniper": 0.9, "bat": 0.8, "gl": 0.75}
## Each gun's hip hold, tuned by eye at the default Weapon FOV (docs/decisions/2026-12-14-view-model-hold.md):
## [where the grip is from the eye (m), the gun's turn (degrees)]. Every gun is level and straight ahead,
## so its barrel points at the crosshair at every Weapon FOV (keter, 2026-12-14; barrel_line_check).
const HIP: Dictionary[String, Array] = {
	"ar": [Vector3(0.092, -0.118, -0.2625), Vector3.ZERO],
	"shotgun": [Vector3(0.11, -0.12, -0.3), Vector3.ZERO],
	"sniper": [Vector3(0.127, -0.164, -0.36), Vector3.ZERO],
	"gl": [Vector3(0.13, -0.138, -0.36), Vector3.ZERO],
	"bat": [Vector3(0.31, -0.27, -0.62), Vector3(122.0, 52.0, 80.0)],  # a batter's stance: cocked back over your right shoulder
}
## The turn (degrees) each gun's reload poses were tuned on, eased in with a reload.
const RELOAD_TILT: Dictionary[String, Vector3] = {"ar": Vector3(3.5, 3.0, 0.0), "shotgun": Vector3(3.5, 3.0, 0.0), "sniper": Vector3(3.0, 2.5, 0.0), "gl": Vector3(3.0, 3.0, 0.0)}
## Where a reload is held in your own view (m from the hip hold), so it covers less of the screen: lower and
## farther out. Eased in and out with the reload; others see the gun's own motion.
const RELOAD_AWAY: Dictionary[String, Vector3] = {"ar": Vector3(0.06, -0.015, -0.12), "shotgun": Vector3(0.03, -0.047, -0.11)}
## The turn (degrees, about the view's own axes) added there, so the gun points to the bottom right and
## leaves the middle of the screen free.
const RELOAD_ASIDE: Dictionary[String, Vector3] = {"ar": Vector3(-20.0, -25.0, 25.0), "shotgun": Vector3(-10.0, -35.0, 0.0)}
## The share of a reload (RELOAD, FULL) up to which it stays turned.
const ASIDE_UNTIL: Dictionary[String, float] = {"ar": 0.605, "ar_tac": 0.77, "shotgun": 0.82}
## From then on, for a gun still to be racked: [its turn (degrees), up to which share of the reload].
const ASIDE_RACK: Dictionary[String, Array] = {"ar": [Vector3(0.0, -30.0, 0.0), 0.8], "shotgun": [Vector3(-12.0, -14.0, 0.0), 0.93]}
## Each gun lowered while you sprint, as HIP: held across you, muzzle down and to the left. The bat stays raised.
const LOWERED: Dictionary[String, Array] = {
	"ar": [Vector3(0.105, -0.144, -0.315), Vector3(-4.0, 48.0, 12.0)],
	"shotgun": [Vector3(0.13, -0.165, -0.38), Vector3(-4.0, 48.0, 12.0)],
	"sniper": [Vector3(0.148, -0.217, -0.445), Vector3(-4.0, 48.0, 12.0)],
	"gl": [Vector3(0.14, -0.2, -0.42), Vector3(-4.0, 48.0, 12.0)],
}
## Share of ViewModel.kick_pitch each gun's barrel flips up by from the hip, so none covers the
## crosshair: the sniper's is the longest.
const HIP_KICK: Dictionary[String, float] = {"shotgun": 0.45, "sniper": 0.33, "gl": 0.5}
## A shot's punch in your own view, for a gun that slams back into you instead of ViewModel's kick
## (which scales with the weapon's `kick`): [at the hip, aimed], each (m back, degrees up, degrees of
## roll to either side). Only drawn: the aim's recoil is the weapon's `kick`. The AR's is zero: no
## visual recoil (docs/decisions/2026-12-09-ak-balance.md).
const PUNCH: Dictionary[String, Array] = {
	"bat": [Vector3.ZERO, Vector3.ZERO],  # the swing is all in CYCLE
	"ar": [Vector3.ZERO, Vector3.ZERO],
	"gl": [Vector3(0.06, 5.5, 3.0), Vector3(0.022, 1.5, 1.5)],
	"shotgun": [Vector3(0.07, 7.5, 4.0), Vector3(0.02, 6.0, 2.0)],
}
## Your hands' holds when no window below moves them (ViewHands): R on the grip, L under the front
## of the gun (the shotgun's pump, so it rides every pump). [part ("" the gun), offset (m),
## how the hand holds it (ViewHands.GRIPS)].
const HAND_REST: Dictionary = {
	"ar": {&"R": ["", Vector3(0.0, -0.0765, 0.0702), &"grip_ar"], &"L": ["", Vector3(0.0, 0.0, -0.285), &"fore_ar"]},
	"shotgun": {&"R": ["", Vector3(0.0, -0.0935, 0.1147), &"grip_shotgun"], &"L": ["Pump", Vector3.ZERO, &"fore_shotgun"]},
	"sniper": {&"R": ["", Vector3(0.0, -0.087, 0.1023), &"grip_sniper"], &"L": ["", Vector3(0.0, 0.0, -0.33), &"fore_sniper"]},
	"gl": {&"R": ["", Vector3(0.0, -0.095, 0.118), &"grip_gl"], &"L": ["", Vector3(0.0, -0.098, -0.282), &"fore_gl"]},
	"bat": {&"R": ["", Vector3(0.0, 0.0, 0.0), &"bat_r"], &"L": ["", Vector3(0.0, 0.0, -0.09), &"bat_l"]},
}
const _CLIP_HOLD: Vector3 = Vector3(0.0, -0.1104, -0.0402)  ## round a magazine's lower half
const _CLIP_BASE: Vector3 = Vector3(0.004, -0.137, -0.052)  ## the palm under its base
const _CLIP_BACK: Vector3 = Vector3(0.0, -0.34, -0.08)  ## and drawn back for the slap
const _CHARGE_HOLD: Vector3 = Vector3(0.024, 0.0, 0.0)  ## on the rifle's charging handle
const _BOLT_HOLD: Vector3 = Vector3(0.069, -0.022, 0.0215)  ## on the bolt handle's knob
const _ROUND_HOLD: Vector3 = Vector3(0.0, 0.0, 0.018)  ## a rifle round between fingertips and thumb, its tip out ahead
const _ROUND_PRESS: Vector3 = Vector3(0.018, 0.0, 0.018)  ## the fingertips on top of it, the hand clear of the stock
## The sniper laid flat on its left side to load: low in front of you, the muzzle down to about level, its port facing up.
const _OVER: Vector3 = Vector3(-0.038, 0.001, -0.275)
const _OVER_TURN: Vector3 = Vector3(4, -5, 86)
## A fresh round's way in (offsets from its rest in the chamber): from below your view to the port's lip,
## pressed down onto the bolt's line; the bolt pushes it home.
const _ROUND_FETCH: Vector3 = Vector3(-0.16, -0.24, 0.28)
const _ROUND_LIP: Vector3 = Vector3(0.042, 0.002, 0.0)
const _ROUND_IN: Vector3 = Vector3(0.0, 0.0, 0.0)
const _SHELL_HOLD: Vector3 = Vector3(0.0, 0.0, 0.0123)  ## a shell between fingertips and thumb, its nose out ahead
const _SHELL_PUSH: Vector3 = Vector3(0.0, 0.0, 0.037)  ## the thumb on its brass end, pushing it in
const _CAN_HOLD: Vector3 = Vector3(0.0, -0.011, 0.034)  ## behind the launcher's can, its base in the palm
const _PLATE_HOLD: Vector3 = Vector3(0.0, 0.0, 0.044)  ## round the loader plate's bar
const _DRUM_SIDE: Vector3 = Vector3(0.004, 0.05, 0.005)  ## on the drum's left side, on the crane so it swings along
const _CAN_PUSH: Vector3 = Vector3(-0.006, -0.010, 0.0155)  ## the open palm on its base
## A shotgun shell's way into the loading port (offsets from its rest under the receiver; the nose
## turns up as degrees about x): brought up from the screen's lower left, pressed half in, slid in one
## unhurried stroke forward along the port, then shoved home with the gun's one kick. It is all the
## way in before it passes the port's front edge, so it never shows through the gun's skin.
const _FEED_FETCH: Vector3 = Vector3(0.07, -0.061, 0.064)
const _FEED_FROM: Vector3 = Vector3(0.0, 0.03, -0.02)
const _FEED_PRESS: Vector3 = Vector3(0.0, 0.048, -0.025)
const _FEED_END: Vector3 = Vector3(0.0, 0.0683, -0.095)
const _FETCH_TURN: Vector3 = Vector3(25, 20, 0)
const _FROM_TURN: Vector3 = Vector3(22, 0, 0)
const _SLIDE_TURN: Vector3 = Vector3(20, 0, 0)
const _END_TURN: Vector3 = Vector3(14, 0, 0)
## The gun's beat as a shell seats: knocked away from your hand, once (m, degrees).
const _SEAT_KICK: Vector3 = Vector3(0.012, 0.007, -0.006)
const _SEAT_TURN: Vector3 = Vector3(4.5, -4.0, 4.0)

## Keys: [t (0..1), position offset (m), rotation offset (degrees)]; rest before the first key and
## after the last. "gun" moves the whole model.
const RELOAD: Dictionary = {
	# The rifle from empty: tipped over so hard the empty magazine flies off, the new one hooked in and
	# slapped home, then rolled the other way for the right hand to rack the handle.
	"ar": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.05, Vector3(0.006, -0.012, 0.01), Vector3(-5, -3, 14), &"whip"],
			[0.12, Vector3(-0.03, 0.06, -0.06), Vector3(28, 14, -72), &"slam"], [0.17, Vector3(-0.018, 0.05, -0.06), Vector3(24, 11, -60), &"whip"], [0.22, Vector3(-0.02, 0.055, -0.06), Vector3(26, 12, -64)],
			[0.37, Vector3(-0.02, 0.05, -0.06), Vector3(30, 9, -54)], [0.41, Vector3(-0.026, 0.044, -0.058), Vector3(28, 9, -50)], [0.44, Vector3(-0.012, 0.06, -0.066), Vector3(34, 8, -58), &"slam"],
			[0.5, Vector3(-0.022, 0.046, -0.058), Vector3(30, 9, -50), &"whip"], [0.545, Vector3(-0.024, 0.044, -0.056), Vector3(29, 9, -49)], [0.565, Vector3(0.002, 0.078, -0.07), Vector3(41, 5, -64), &"slam"],
			[0.61, Vector3(-0.02, 0.046, -0.06), Vector3(28, 9, -46), &"whip"], [0.67, Vector3(-0.055, 0.05, -0.095), Vector3(9, 9, 28), &"whip"], [0.69, Vector3(-0.055, 0.049, -0.097), Vector3(8, 9, 29)],
			[0.745, Vector3(-0.05, 0.042, -0.07), Vector3(13, 11, 33), &"whip"], [0.77, Vector3(-0.05, 0.042, -0.072), Vector3(12, 11, 32)], [0.795, Vector3(-0.05, 0.046, -0.12), Vector3(2, 6, 20), &"slam"],
			[0.88, Vector3(0.003, -0.008, 0.006), Vector3(-3, -1, -7), &"whip"], [0.94, Vector3(-0.001, 0.002, 0.0), Vector3(1, 0, 2)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Mag": [[0.11, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3(0.026, -1.115, -0.753), Vector3(110, 25, 40), &"slam"], [0.34, Vector3(0.1, -4.6, -0.04), Vector3(330, 70, 110), &"whip"], [0.4, Vector3(0.1, -4.6, -0.04), Vector3(330, 70, 110)], [0.41, Vector3.ZERO, Vector3.ZERO]],
		"Spare": [[0.0, Vector3(0.454, -0.639, 0.386), Vector3(-30, 0, 25)], [0.25, Vector3(0.454, -0.639, 0.386), Vector3(-30, 0, 25)], [0.35, Vector3(0.0, -0.075, -0.04), Vector3(14, 0, 0), &"whip"], [0.4, Vector3(0.0, -0.035, -0.014), Vector3(12, 0, 0)],
			[0.44, Vector3(0.0, -0.014, 0.0), Vector3(2, 0, 0), &"slam"], [0.545, Vector3(0.0, -0.014, 0.0), Vector3(2, 0, 0)], [0.56, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"Charge": [[0.69, Vector3.ZERO, Vector3.ZERO], [0.745, Vector3(0.0, 0.0, 0.075), Vector3.ZERO, &"whip"],
			[0.77, Vector3(0.0, 0.0, 0.075), Vector3.ZERO], [0.79, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"hide": {&"Mag": [0.4, 0.58]},
		"show": {&"Spare": [0.25, 0.58]},
		"hands": {&"L": [[0.04, 0.455, "Spare", _CLIP_HOLD, &"mag_ar"], [0.455, 0.505, "Spare", _CLIP_BACK, &"base"], [0.505, 0.6, "Spare", _CLIP_BASE, &"base"]],
			&"R": [[0.615, 0.775, "Charge", _CHARGE_HOLD, &"rack"]]},
	},
	# With rounds left: tipped over, the old magazine ripped out and thrown aside, the new one hooked in
	# at the front and rocked home.
	"ar_tac": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.06, Vector3(0.0, -0.012, 0.01), Vector3(-5, -2, 10), &"whip"],
			[0.14, Vector3(-0.024, 0.056, -0.06), Vector3(37, 8, -58), &"slam"], [0.19, Vector3(-0.02, 0.048, -0.06), Vector3(31, 8, -50), &"whip"], [0.215, Vector3(-0.018, 0.05, -0.06), Vector3(31, 8, -50)],
			[0.25, Vector3(-0.042, 0.034, -0.062), Vector3(24, 14, -62), &"slam"], [0.31, Vector3(-0.014, 0.055, -0.06), Vector3(34, 7, -50), &"whip"], [0.38, Vector3(-0.02, 0.05, -0.06), Vector3(32, 8, -52)],
			[0.5, Vector3(-0.02, 0.048, -0.06), Vector3(30, 8, -50)], [0.555, Vector3(-0.028, 0.042, -0.058), Vector3(27, 9, -46), &"whip"], [0.6, Vector3(0.0, 0.074, -0.07), Vector3(40, 5, -63), &"slam"],
			[0.66, Vector3(-0.022, 0.046, -0.058), Vector3(29, 9, -48), &"whip"], [0.71, Vector3(-0.02, 0.05, -0.06), Vector3(31, 8, -50)],
			[0.83, Vector3(0.004, -0.014, 0.01), Vector3(-6, -2, 10), &"slam"], [0.91, Vector3(-0.001, 0.004, -0.002), Vector3(2, 0.5, -3), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Mag": [[0.17, Vector3.ZERO, Vector3.ZERO], [0.215, Vector3(0.0, -0.005, -0.004), Vector3(7, 0, 0)], [0.25, Vector3(0.0, -0.06, -0.035), Vector3(14, 0, 0), &"slam"],
			[0.35, Vector3(-0.013, -0.745, 0.516), Vector3(-12, 0, -28), &"slam"], [0.36, Vector3.ZERO, Vector3.ZERO]],
		"Spare": [[0.17, Vector3.ZERO, Vector3.ZERO], [0.215, Vector3(0.0, -0.005, -0.004), Vector3(7, 0, 0)], [0.25, Vector3(0.0, -0.06, -0.035), Vector3(14, 0, 0), &"slam"],  # with the old one, for the hand
			[0.35, Vector3(-0.013, -0.745, 0.516), Vector3(-12, 0, -28), &"slam"], [0.36, Vector3(-0.013, -0.745, 0.516), Vector3(-12, 0, -28)], [0.5, Vector3(0.0, -0.075, -0.04), Vector3(14, 0, 0), &"whip"], [0.555, Vector3(0.0, -0.035, -0.014), Vector3(12, 0, 0)],
			[0.6, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"hide": {&"Mag": [0.35, 0.62]},
		"show": {&"Spare": [0.36, 0.62]},
		"hands": {&"L": [[0.06, 0.635, "Spare", _CLIP_HOLD, &"mag_ar"], [0.635, 0.7, "Spare", _CLIP_BASE, &"base"]]},
	},
	# Swung over so its right side faces you, the bolt thrown open (the spent case flies out), a round brought
	# up and pressed into the port with the thumb, the bolt slammed home and slapped down, the gun flung back.
	"sniper": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.03, Vector3(0.0, -0.014, 0.014), Vector3(-5, 4, -8), &"whip"], [0.132, Vector3(-0.0422, 0.0112, -0.2818), Vector3(6.2, -9.5, 91.4), &"slam"], [0.15, _OVER, _OVER_TURN, &"whip"],
			[0.17, Vector3(-0.038, 0.0078, -0.2733), Vector3(4.9, -5, 93.2), &"whip"], [0.186, Vector3(-0.038, 0.0044, -0.275), Vector3(4.5, -5, 90.5)], [0.215, Vector3(-0.0406, -0.0058, -0.2427), Vector3(7.6, -2.3, 87.8), &"whip"],
			[0.27, Vector3(-0.038, 0.0027, -0.2792), Vector3(3.5, -5.9, 85.1)], [0.33, _OVER, _OVER_TURN], [0.5, Vector3(-0.038, 0.0053, -0.2733), Vector3(4.7, -6.8, 88.7)], [0.525, Vector3(-0.038, 0.0044, -0.2733), Vector3(4.5, -5.9, 87.8)],
			[0.55, Vector3(-0.0422, -0.0109, -0.2767), Vector3(2.2, -3.2, 81.5), &"slam"], [0.59, Vector3(-0.038, 0.0027, -0.275), Vector3(4.5, -5, 86.9), &"whip"], [0.66, Vector3(-0.0389, -0.0007, -0.2665), Vector3(4.9, -4.1, 86)],
			[0.69, Vector3(-0.0338, 0.0044, -0.309), Vector3(1.8, -6.8, 85.1), &"slam"], [0.72, _OVER, _OVER_TURN, &"whip"], [0.73, _OVER, _OVER_TURN], [0.752, Vector3(-0.0338, -0.0126, -0.275), Vector3(2.2, -3.2, 76.1), &"slam"],
			[0.785, _OVER, _OVER_TURN, &"whip"], [0.885, Vector3(0.004, -0.014, 0.01), Vector3(-5, 3, -9), &"slam"], [0.94, Vector3(-0.001, 0.004, -0.002), Vector3(1.5, -0.5, 3), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Bolt": [[0.15, Vector3.ZERO, Vector3.ZERO], [0.17, Vector3.ZERO, Vector3(0, 0, 65), &"whip"], [0.188, Vector3.ZERO, Vector3(0, 0, 65)], [0.215, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65), &"whip"],
			[0.66, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)], [0.69, Vector3.ZERO, Vector3(0, 0, 65), &"slam"], [0.73, Vector3.ZERO, Vector3(0, 0, 65)], [0.752, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"Round": [[0.24, Vector3(0.06, -0.12, 0.2), Vector3.ZERO], [0.31, _ROUND_FETCH, Vector3.ZERO], [0.32, _ROUND_FETCH, Vector3.ZERO], [0.385, Vector3(0.055, -0.11, 0.14), Vector3.ZERO], [0.45, Vector3(0.068, -0.004, 0.085), Vector3(0, 5, 0)], [0.515, _ROUND_LIP + Vector3(0.0, 0.0, 0.075), Vector3.ZERO],
			[0.55, _ROUND_IN + Vector3(0.0, 0.0, 0.075), Vector3.ZERO, &"slam"], [0.66, _ROUND_IN + Vector3(0.0, 0.0, 0.075), Vector3.ZERO], [0.69, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"show": {&"Round": [0.315, 0.72]},
		"hands": {&"L": [[0.07, 0.85, "", Vector3(0.0, 0.0, -0.33), &"under_sniper"]],
			&"R": [[0.05, 0.23, "Bolt", _BOLT_HOLD, &"knob_over"], [0.23, 0.512, "Round", _ROUND_HOLD, &"cartridge"], [0.512, 0.575, "Round", _ROUND_PRESS, &"cartridge_push"],
			[0.575, 0.78, "Bolt", _BOLT_HOLD, &"knob_over"]]},
	},
}
## Per round of a round-by-round reload (shotgun shells, launcher grenades). The shotgun's hand
## stays with the shell the whole round and slides it forward along the gun; the gun kicks just before the
## counter ticks (the next round's click lands on the kick).
const ROUND: Dictionary = {
	"shotgun": {
		"gun": [[0.72, Vector3.ZERO, Vector3.ZERO], [0.77, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.9, Vector3.ZERO, Vector3.ZERO]],
		"Shell": [[0.0, _FEED_FETCH, _FETCH_TURN], [0.28, _FEED_FROM, _FROM_TURN], [0.37, _FEED_PRESS, _SLIDE_TURN], [0.74, _FEED_END, _END_TURN], [0.77, _FEED_END, _END_TURN], [1.0, _FEED_FETCH, _FETCH_TURN]],
		"show": {&"Shell": [0.0, 0.78]},
		"hands": {&"L": [[0.0, 0.38, "Shell", _SHELL_HOLD, &"shell"], [0.38, 0.82, "Shell", _SHELL_PUSH, &"shell_push"], [0.82, 1.01, "Shell", _SHELL_HOLD, &"shell"]]},
	},
	"gl": {
		# Gives as the can finds its chamber, leans back for the shove, lurches away from the fist, and
		# kicks over as the drum clicks round.
		"gun": [[0.14, Vector3.ZERO, Vector3.ZERO], [0.25, Vector3(-0.004, -0.004, 0.002), Vector3(-2.0, 1.5, -3.0)],
			[0.34, Vector3(-0.008, -0.014, 0.012), Vector3(-5.0, 2.5, -5.0), &"whip"], [0.46, Vector3(-0.01, -0.008, 0.022), Vector3(-7.0, 3.5, -7.0)],
			[0.52, Vector3(0.012, 0.014, -0.045), Vector3(9.0, -5.0, 9.0), &"slam"], [0.6, Vector3(-0.003, -0.006, 0.004), Vector3(-2.5, 1.0, -3.0), &"whip"],
			[0.67, Vector3.ZERO, Vector3.ZERO], [0.72, Vector3(0.002, -0.006, 0.0), Vector3(0.0, 0.0, 6.0), &"slam"], [0.84, Vector3.ZERO, Vector3.ZERO, &"whip"]],
		"show": {&"Round": [0.1, CAN_IN]},  # its path follows the swung-out drum (CAN_PATH)
		"hands": {&"L": [[0.0, 0.38, "Round", _CAN_HOLD, &"can"], [0.38, 0.58, "Round", _CAN_PUSH, &"push"],
			[0.58, 1.01, "Round", _CAN_HOLD, &"can"]]},
	},
}
## A full reload from empty (PlayerWeapon.reload_full), on its whole progress: shells fed in quick
## succession, then the pump racked. "show" may list several [from, to] windows.
const FULL: Dictionary = {
	# The shotgun: thrown over, six shells shoved in one after the other, flung back up and racked hard.
	"shotgun": {
		"hold": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.055, Vector3.RIGHT, Vector3.ZERO], [0.79, Vector3.RIGHT, Vector3.ZERO], [0.85, Vector3.ZERO, Vector3.ZERO]],
		"gun": [
			[0.0, Vector3.ZERO, Vector3.ZERO], [0.02, Vector3(0.0, -0.014, 0.012), Vector3(-6, 3, 10), &"whip"], [0.055, Vector3(0.0, 0.02, -0.01), Vector3(7, 3, -14), &"slam"], [0.08, Vector3.ZERO, Vector3.ZERO, &"whip"],
			[0.1388, Vector3.ZERO, Vector3.ZERO], [0.146, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.1628, Vector3.ZERO, Vector3.ZERO],
			[0.2588, Vector3.ZERO, Vector3.ZERO], [0.266, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.2828, Vector3.ZERO, Vector3.ZERO],
			[0.3788, Vector3.ZERO, Vector3.ZERO], [0.386, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.4028, Vector3.ZERO, Vector3.ZERO],
			[0.4988, Vector3.ZERO, Vector3.ZERO], [0.506, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.5228, Vector3.ZERO, Vector3.ZERO],
			[0.6188, Vector3.ZERO, Vector3.ZERO], [0.626, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.6428, Vector3.ZERO, Vector3.ZERO],
			[0.7388, Vector3.ZERO, Vector3.ZERO], [0.746, _SEAT_KICK, _SEAT_TURN, &"slam"], [0.7628, Vector3.ZERO, Vector3.ZERO],
			[0.79, Vector3.ZERO, Vector3.ZERO], [0.852, Vector3(-0.016, 0.024, -0.012), Vector3(12, 5, 12), &"slam"],
			[0.882, Vector3(-0.012, 0.034, 0.03), Vector3(19, 6, -11), &"whip"], [0.908, Vector3(-0.012, 0.032, 0.026), Vector3(17, 6, -10)], [0.933, Vector3(-0.004, -0.014, -0.04), Vector3(-7, -2, 9), &"slam"],
			[0.966, Vector3(0.0, 0.004, 0.006), Vector3(2, 0, -3), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"Shell": [
			[0.0, _FEED_FETCH, _FETCH_TURN],
			[0.0824, _FEED_FROM, _FROM_TURN], [0.0932, _FEED_PRESS, _SLIDE_TURN], [0.1412, _FEED_END, _END_TURN], [0.1440, _FEED_END, _END_TURN], [0.1780, _FEED_FETCH, _FETCH_TURN],
			[0.2024, _FEED_FROM, _FROM_TURN], [0.2132, _FEED_PRESS, _SLIDE_TURN], [0.2612, _FEED_END, _END_TURN], [0.2640, _FEED_END, _END_TURN], [0.2980, _FEED_FETCH, _FETCH_TURN],
			[0.3224, _FEED_FROM, _FROM_TURN], [0.3332, _FEED_PRESS, _SLIDE_TURN], [0.3812, _FEED_END, _END_TURN], [0.3840, _FEED_END, _END_TURN], [0.4180, _FEED_FETCH, _FETCH_TURN],
			[0.4424, _FEED_FROM, _FROM_TURN], [0.4532, _FEED_PRESS, _SLIDE_TURN], [0.5012, _FEED_END, _END_TURN], [0.5040, _FEED_END, _END_TURN], [0.5380, _FEED_FETCH, _FETCH_TURN],
			[0.5624, _FEED_FROM, _FROM_TURN], [0.5732, _FEED_PRESS, _SLIDE_TURN], [0.6212, _FEED_END, _END_TURN], [0.6240, _FEED_END, _END_TURN], [0.6580, _FEED_FETCH, _FETCH_TURN],
			[0.6824, _FEED_FROM, _FROM_TURN], [0.6932, _FEED_PRESS, _SLIDE_TURN], [0.7412, _FEED_END, _END_TURN], [0.7440, _FEED_END, _END_TURN], [0.7780, _FEED_FETCH, _FETCH_TURN]],
		"Pump": [[0.858, Vector3.ZERO, Vector3.ZERO], [0.88, Vector3(0.0, 0.0, 0.09), Vector3.ZERO, &"whip"], [0.91, Vector3(0.0, 0.0, 0.09), Vector3.ZERO], [0.932, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"Bolt": [[0.858, Vector3.ZERO, Vector3.ZERO], [0.88, Vector3(0.0, 0.0, 0.07), Vector3.ZERO, &"whip"], [0.91, Vector3(0.0, 0.0, 0.07), Vector3.ZERO], [0.932, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"show": {&"Shell": [[0, 0.146], [0.1748, 0.266], [0.2948, 0.386], [0.4148, 0.506], [0.5348, 0.626], [0.6548, 0.746]]},
		"hands": {&"L": [[0.0, 0.012, "Pump", Vector3.ZERO, &"fore_shotgun"],
			[0.012, 0.0932, "Shell", _SHELL_HOLD, &"shell"], [0.0932, 0.1508, "Shell", _SHELL_PUSH, &"shell_push"],
			[0.1508, 0.2132, "Shell", _SHELL_HOLD, &"shell"], [0.2132, 0.2708, "Shell", _SHELL_PUSH, &"shell_push"],
			[0.2708, 0.3332, "Shell", _SHELL_HOLD, &"shell"], [0.3332, 0.3908, "Shell", _SHELL_PUSH, &"shell_push"],
			[0.3908, 0.4532, "Shell", _SHELL_HOLD, &"shell"], [0.4532, 0.5108, "Shell", _SHELL_PUSH, &"shell_push"],
			[0.5108, 0.5732, "Shell", _SHELL_HOLD, &"shell"], [0.5732, 0.6308, "Shell", _SHELL_PUSH, &"shell_push"],
			[0.6308, 0.6932, "Shell", _SHELL_HOLD, &"shell"], [0.6932, 0.7508, "Shell", _SHELL_PUSH, &"shell_push"], [0.7508, 0.82, "Shell", _SHELL_HOLD, &"shell"]]},
	},
	# The launcher: thrown open, stood on end so the empties pour out, slammed back down, six cans pushed
	# in off a cog plate and punched home, the plate tossed aside, the drum flung shut.
	"gl": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.05, Vector3(0.0, -0.014, 0.012), Vector3(-7, 4, 9), &"whip"],
			[0.095, Vector3(-0.04, 0.03, -0.04), Vector3(14, 16, -24), &"slam"], [0.12, Vector3(-0.035, 0.025, -0.04), Vector3(10, 14, -18), &"whip"],
			[0.185, Vector3(-0.07, 0.12, -0.13), Vector3(52, 4, 14), &"whip"], [0.215, Vector3(-0.07, 0.095, -0.12), Vector3(43, 4, 11), &"slam"],
			[0.25, Vector3(-0.07, 0.125, -0.13), Vector3(55, 4, 14), &"whip"], [0.285, Vector3(-0.065, 0.12, -0.125), Vector3(52, 5, 12)],
			[0.35, Vector3(-0.025, -0.01, -0.06), Vector3(-29, 15, -11), &"slam"], [0.4, Vector3(-0.02, 0.032, -0.07), Vector3(-17, 13, -6), &"whip"],
			[0.46, Vector3(-0.02, 0.025, -0.07), Vector3(-20, 14, -8)], [0.51, Vector3(-0.024, 0.016, -0.06), Vector3(-24, 16, -11), &"whip"],
			[0.565, Vector3(-0.03, 0.018, -0.045), Vector3(-27, 17, -14)], [0.6, Vector3(0.0, 0.045, -0.13), Vector3(-9, 7, 5), &"slam"],
			[0.645, Vector3(-0.024, 0.018, -0.062), Vector3(-23, 15, -11), &"whip"], [0.69, Vector3(-0.02, 0.025, -0.07), Vector3(-20, 14, -8)],
			[0.765, Vector3(0.01, 0.0, -0.04), Vector3(-6, -8, 26), &"whip"], [0.785, Vector3(0.012, 0.0, -0.038), Vector3(-5, -9, 28)],
			[0.825, Vector3(-0.035, 0.035, -0.055), Vector3(8, 12, -26), &"slam"], [0.88, Vector3(0.006, -0.01, 0.014), Vector3(-4, -2, 8), &"whip"],
			[0.94, Vector3(-0.001, 0.002, -0.002), Vector3(1, 0.5, -2)], [1.0, Vector3.ZERO, Vector3.ZERO]],
		"swing": [[0.055, Vector3.ZERO, Vector3.ZERO], [0.1, Vector3.RIGHT * 1.14, Vector3.ZERO, &"slam"], [0.13, Vector3.RIGHT * 0.93, Vector3.ZERO, &"whip"],
			[0.16, Vector3.RIGHT, Vector3.ZERO], [0.785, Vector3.RIGHT, Vector3.ZERO], [0.825, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"dump": 0.17,
		"up": 0.25,
		"load": 0.6,
		"show": {&"Loader": [0.41, 0.76]},
		"hands": {&"L": [[0.0, 0.08, "Crane", _DRUM_SIDE, &"slap"], [0.08, 0.33, "Crane", _DRUM_SIDE, &"prop"], [0.33, 0.71, "Loader", _PLATE_HOLD, &"plate"],
			[0.71, 0.76, "Loader", _PLATE_HOLD, &"plate"], [0.76, 0.79, "Crane", _DRUM_SIDE, &"prop"], [0.79, 0.84, "Crane", _DRUM_SIDE, &"slap"]]},
	},
}
## Held while a round-by-round reload goes on (blended in and out by ViewModel).
const HOLD: Dictionary = {
	"shotgun": [Vector3(0.02, 0.025, -0.06), Vector3(12, 42, -92)],  # up in front of you, its belly turned left to your left hand
	"gl": [Vector3(-0.02, 0.025, -0.07), Vector3(-20, 14, -8)],  # muzzle tipped down, out of the way
}
## Added to HOLD at the narrowest Weapon FOV (none at the default and above, in between in proportion).
const HOLD_NARROW: Dictionary = {
	"shotgun": [Vector3(-0.005, 0.0, -0.02), Vector3.ZERO],
}
## Where a gun throws its spent casing out (m, the gun's frame); a gun not here throws none.
const EJECT: Dictionary[String, Vector3] = {"ar": Vector3(0.034, 0.026, 0.0), "shotgun": Vector3(0.036, 0.0185, -0.05), "sniper": Vector3(0.022, 0.05, 0.07)}
## Guns that throw it as their action is worked, not with the shot: the beat (BEATS) it leaves on.
const EJECT_BEAT: Dictionary[String, String] = {"shotgun": "sg_pump_back", "sniper": "sn_back"}
## Guns whose action the shot itself works: their CYCLE parts finish even when the last round starts
## the reload at once.
const SELF_LOADING: Array[String] = ["ar"]
## Between shots, on the share of the time until the next shot can go.
const CYCLE: Dictionary = {
	"bat": {
		# The batter's stance (keter: "A"): a short coil, swept across to the left edge first, the wrists rolling over
		# as it wraps round, held a moment, then drawn back low and up over the shoulder. Keyed on the 1.75 s between
		# swings: it hits at once, so the barrel is through the middle by 0.13 s. The swing spins up the saw blade.
		"gun": [[0, Vector3(0, 0, 0), Vector3(0, 0, 0)], [0.0343, Vector3(0.03, 0.02, 0.06), Vector3(13, 6, 5), &"whip"], [0.0743, Vector3(-0.23, 0.12, 0.05), Vector3(-104.5, -27, -70), &"slam"],
			[0.1143, Vector3(-0.44, 0.07, 0.03), Vector3(-125.5, 16, -10), &"whip"], [0.1714, Vector3(-0.51, 0.07, 0.09), Vector3(-129.5, 32, 45), &"whip"], [0.2629, Vector3(-0.5, 0.06, 0.1), Vector3(-127.5, 29, 43)],
			[0.39, Vector3(-0.21, -0.06, 0.04), Vector3(-100, -14, 12)], [0.5257, Vector3(0.012, -0.022, 0.025), Vector3(9, 6, 6)], [0.5943, Vector3(-0.004, 0.008, -0.006), Vector3(-4, -2, -3), &"whip"], [0.7143, Vector3(0, 0, 0), Vector3(0, 0, 0)]],
		"Blade": [[0.03, Vector3.ZERO, Vector3.ZERO], [1.0, Vector3.ZERO, Vector3(-1440, 0, 0), &"whip"]],
	},
	"ar": {
		"Charge": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.22, Vector3(0.0, 0.0, 0.065), Vector3.ZERO],
			[0.4, Vector3(0.0, 0.0, 0.065), Vector3.ZERO], [0.75, Vector3.ZERO, Vector3.ZERO]],
	},
	# Dips back from the kick, then the pump is yanked back and slammed home.
	"shotgun": {
		"gun": [[0.07, Vector3.ZERO, Vector3.ZERO], [0.16, Vector3(0.0, -0.006, -0.006), Vector3(-2.5, 0, 1.5), &"whip"], [0.33, Vector3.ZERO, Vector3(1, 0, -2)],
			[0.43, Vector3(-0.002, 0.004, 0.03), Vector3(5, 2, -11), &"whip"], [0.53, Vector3(-0.002, 0.003, 0.026), Vector3(4, 2, -9)], [0.59, Vector3(0.0, -0.011, -0.022), Vector3(-4, -1, 7), &"slam"],
			[0.71, Vector3(0.0, 0.002, 0.004), Vector3(1.2, 0, -2), &"whip"], [0.85, Vector3.ZERO, Vector3.ZERO]],
		"Pump": [[0.36, Vector3.ZERO, Vector3.ZERO], [0.43, Vector3(0.0, 0.0, 0.09), Vector3.ZERO, &"whip"], [0.53, Vector3(0.0, 0.0, 0.09), Vector3.ZERO], [0.59, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"Bolt": [[0.36, Vector3.ZERO, Vector3.ZERO], [0.43, Vector3(0.0, 0.0, 0.07), Vector3.ZERO, &"whip"], [0.53, Vector3(0.0, 0.0, 0.07), Vector3.ZERO], [0.59, Vector3.ZERO, Vector3.ZERO, &"slam"]],
	},
	# Only seen when something refills the gun and the reload is skipped: the same stroke of the bolt, the gun tipped toward it.
	"sniper": {
		"gun": [[0.08, Vector3.ZERO, Vector3.ZERO], [0.17, Vector3(0.0275, 0.0311, -0.2043), Vector3(10.9, -32.9, 8.8), &"slam"], [0.22, Vector3(0.03, 0.026, -0.2), Vector3(9, -31, 6), &"whip"], [0.26, Vector3(0.03, 0.0328, -0.1983), Vector3(10.9, -31, 11.7), &"whip"],
			[0.28, Vector3(0.03, 0.0311, -0.2), Vector3(9.9, -31, 9.8)], [0.33, Vector3(0.0275, 0.0226, -0.1745), Vector3(15.6, -29.1, 7.9), &"whip"], [0.42, Vector3(0.0283, 0.0243, -0.1788), Vector3(13.8, -30.1, 7)], [0.47, Vector3(0.0317, 0.0294, -0.2298), Vector3(5.2, -32.9, 6), &"slam"],
			[0.51, Vector3(0.03, 0.026, -0.2), Vector3(9, -31, 6), &"whip"], [0.54, Vector3(0.0317, 0.0141, -0.2), Vector3(5.2, -29.1, -2.5), &"slam"], [0.58, Vector3(0.03, 0.026, -0.2), Vector3(9, -31, 6), &"whip"],
			[0.7, Vector3(0.003, -0.01, 0.008), Vector3(-4, 2, -6), &"slam"], [0.78, Vector3.ZERO, Vector3(1, 0, 2), &"whip"], [0.86, Vector3.ZERO, Vector3.ZERO]],
		"Bolt": [[0.22, Vector3.ZERO, Vector3.ZERO], [0.26, Vector3.ZERO, Vector3(0, 0, 65), &"whip"], [0.28, Vector3.ZERO, Vector3(0, 0, 65)], [0.33, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65), &"whip"],
			[0.42, Vector3(0.0, 0.0, 0.08), Vector3(0, 0, 65)], [0.47, Vector3.ZERO, Vector3(0, 0, 65), &"slam"], [0.51, Vector3.ZERO, Vector3(0, 0, 65)], [0.54, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		"hands": {&"R": [[0.1, 0.58, "Bolt", _BOLT_HOLD, &"knob"]]},
	},
}
## Show moves (GunShow), each "time" seconds long: the draw as you spawn, and the inspect. "gun", parts
## and "hands" as above; the launcher's "swing" is how far its drum hangs out (0..1) and "spin" how many
## turns it makes, each in x.
const SHOWS: Dictionary[StringName, Dictionary] = {
	&"twirl": {
		"bat": {
			"time": 0.9,
			# Let go by the left hand, whipped once round by the right wrist and caught again.
			"gun": [[0, Vector3(0, 0, 0), Vector3(0, 0, 0)], [0.14, Vector3(0, 0.02, 0.03), Vector3(12, -6, 0), &"whip"], [0.42, Vector3(-0.02, 0.03, 0), Vector3(-150, -28, 0), &"slam"],
				[0.74, Vector3(0, 0.015, 0.01), Vector3(-372, 2, 0), &"whip"], [0.86, Vector3(0, -0.008, 0), Vector3(-355, -1, 0)], [1, Vector3(0, 0, 0), Vector3(-360, 0, 0)]],
			"hands": {&"L": [[0.08, 0.72, "@view", Vector3(-0.16, -0.36, -0.45), &"slap"]]},
		},
	},
	&"draw": {
		"bat": {
			"time": 0.6,
			# Swung up from low on the right by one hand, smacked into the other and shouldered.
			"gun": [[0, Vector3(0, -0.29, 0.12), Vector3(-132, -82, -30)], [0.45, Vector3(-0.11, 0.1, 0.04), Vector3(-72, -37, -50), &"slam"], [0.56, Vector3(-0.105, 0.082, 0.04), Vector3(-66, -34, -45), &"whip"],
				[0.8, Vector3(0.012, -0.015, 0.015), Vector3(8, 5, 5)], [1, Vector3(0, 0, 0), Vector3(0, 0, 0)]],
			"hands": {&"L": [[0.0, 0.3, "@view", Vector3(-0.16, -0.36, -0.45), &"slap"]]},
		},
		"sniper": {
			"time": 0.7,
			# Heaved up from your right side, long barrel high, caught by the front hand; the bolt handle slapped down.
			"gun": [[0.0, Vector3(0.05, -0.34, 0.06), Vector3(38, -14, 30)], [0.44, Vector3(-0.014, 0.022, -0.02), Vector3(-6, 3, -12), &"slam"], [0.58, Vector3(-0.02, 0.016, -0.03), Vector3(5, -12, 8), &"whip"],
				[0.65, Vector3(-0.02, 0.014, -0.03), Vector3(4, -11, 7)], [0.71, Vector3(-0.01, -0.014, -0.01), Vector3(-3, -5, -8), &"slam"], [0.84, Vector3(0.0, 0.004, 0.002), Vector3(1.5, 0, 3), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"Bolt": [[0.0, Vector3.ZERO, Vector3(0, 0, 65)], [0.65, Vector3.ZERO, Vector3(0, 0, 65)], [0.705, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"hands": {&"L": [[0.0, 0.22, "", Vector3(-0.12, -0.3, -0.2), &"fore_sniper"]], &"R": [[0.4, 0.76, "Bolt", _BOLT_HOLD, &"knob"]]},
		},
		"shotgun": {
			"time": 0.64,
			# Swung up from your right side, muzzle high, caught by the pump and racked.
			"gun": [[0.0, Vector3(0.06, -0.3, 0.04), Vector3(34, -18, 40)], [0.38, Vector3(-0.012, 0.016, -0.012), Vector3(8, 4, -10), &"slam"], [0.5, Vector3(-0.01, 0.026, 0.028), Vector3(14, 5, -15), &"whip"],
				[0.57, Vector3(-0.01, 0.024, 0.024), Vector3(12, 5, -13)], [0.66, Vector3(0.0, -0.013, -0.026), Vector3(-5, -1, 8), &"slam"], [0.81, Vector3(0.0, 0.003, 0.004), Vector3(1.5, 0, -2), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"Pump": [[0.42, Vector3.ZERO, Vector3.ZERO], [0.5, Vector3(0.0, 0.0, 0.09), Vector3.ZERO, &"whip"], [0.57, Vector3(0.0, 0.0, 0.09), Vector3.ZERO], [0.655, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"Bolt": [[0.42, Vector3.ZERO, Vector3.ZERO], [0.5, Vector3(0.0, 0.0, 0.07), Vector3.ZERO, &"whip"], [0.57, Vector3(0.0, 0.0, 0.07), Vector3.ZERO], [0.655, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"hands": {&"L": [[0.0, 0.2, "", Vector3(-0.12, -0.3, -0.2), &"fore_shotgun"]]},
		},
		"ar": {
			"time": 0.5,
			# Swung up from your right side, muzzle high, and caught by the front hand.
			"gun": [[0.0, Vector3(0.06, -0.3, 0.04), Vector3(34, -18, 40)], [0.54, Vector3(-0.01, 0.022, -0.016), Vector3(-5, 3, -10), &"slam"],
				[0.77, Vector3(0.002, -0.005, 0.004), Vector3(2, 0, 4), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"hands": {&"L": [[0.0, 0.3, "", Vector3(-0.12, -0.3, -0.2), &"fore_ar"]]},
		},
		"gl": {
			"time": 0.5,
			# Heaved up from below, muzzle high; the front hand catches it as it swings past level.
			"gun": [[0.0, Vector3(0.05, -0.32, 0.05), Vector3(38, 20, -35)], [0.56, Vector3(-0.012, 0.026, -0.02), Vector3(-7, -3, 11), &"slam"],
				[0.78, Vector3(0.003, -0.006, 0.005), Vector3(2.5, 0, -4), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"hands": {&"L": [[0.0, 0.3, "", Vector3(-0.12, -0.3, -0.2), &"fore_gl"]]},
		},
	},
	# A round-by-round reload's first and last moments (GunAct), on top of the held tilt: "swing" is then
	# how far the drum hangs out, "dump" when the empties start to fall.
	&"open": {
		"shotgun": {
			"time": 0.4,
			# Dipped, then thrown over onto its side.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3(0.0, -0.014, 0.012), Vector3(-6, 3, 12), &"whip"], [0.55, Vector3(0.0, 0.02, -0.01), Vector3(8, 4, -16), &"slam"],
				[0.78, Vector3(0.0, -0.004, 0.0), Vector3(-2, -1, 4), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"hands": {&"L": [[0.0, 0.2, "Pump", Vector3.ZERO, &"fore_shotgun"]]},
		},
		"gl": {
			"time": 0.58,
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.16, Vector3(0.0, -0.014, 0.012), Vector3(-6, 4, 9), &"whip"],
				[0.33, Vector3(-0.02, 0.02, 0.0), Vector3(20, 5, -18), &"slam"], [0.55, Vector3(-0.03, 0.07, -0.03), Vector3(50, -6, 16), &"whip"],
				[0.68, Vector3(-0.03, 0.065, -0.03), Vector3(47, -6, 14)], [0.87, Vector3(-0.002, -0.026, 0.01), Vector3(-9, 1, -4), &"slam"],
				[1.0, Vector3.ZERO, Vector3.ZERO, &"whip"]],
			"swing": [[0.18, Vector3.ZERO, Vector3.ZERO], [0.34, Vector3.RIGHT * 1.14, Vector3.ZERO, &"slam"], [0.48, Vector3.RIGHT * 0.94, Vector3.ZERO, &"whip"], [0.6, Vector3.RIGHT, Vector3.ZERO]],
			"dump": 0.3,
			"up": 0.6,
			"hands": {&"L": [[0.0, 0.26, "Crane", _DRUM_SIDE, &"slap"], [0.26, 0.72, "Crane", _DRUM_SIDE, &"prop"]]},
		},
	},
	&"close": {
		"shotgun": {
			"time": 0.42,
			# Flung back upright past level, the front hand slapping onto the pump.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.2, Vector3(0.004, 0.012, 0.0), Vector3(5, 3, -6), &"whip"], [0.58, Vector3(-0.004, -0.014, 0.01), Vector3(-5, -2, 14), &"slam"],
				[0.79, Vector3(0.0, 0.004, -0.002), Vector3(1.5, 0.5, -4), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"hands": {&"L": [[0.0, 0.26, "", Vector3(0.07, -0.17, 0.05), &"shell"]]},
		},
		"gl": {
			"time": 0.46,
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.24, Vector3(0.02, -0.012, 0.012), Vector3(6, -12, 28), &"whip"], [0.29, Vector3(0.02, -0.012, 0.012), Vector3(6, -12, 29)],
				[0.46, Vector3(-0.025, 0.026, -0.016), Vector3(7, 8, -24), &"slam"], [0.68, Vector3(0.005, -0.008, 0.012), Vector3(-3, -2, 7), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"swing": [[0.29, Vector3.RIGHT, Vector3.ZERO], [0.46, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"hands": {&"L": [[0.0, 0.34, "Crane", _DRUM_SIDE, &"prop"], [0.34, 0.5, "Crane", _DRUM_SIDE, &"slap"]]},
		},
	},
	&"inspect": {
		"bat": {
			"time": 2.8,
			# Laid across in front of you, the saw blade slapped into a spin and watched, then flipped back up.
			"gun": [[0, Vector3(0, 0, 0), Vector3(0, 0, 0)], [0.13, Vector3(-0.06, 0.13, 0.06), Vector3(-109.5, 22, 98), &"whip"], [0.3, Vector3(-0.055, 0.135, 0.065), Vector3(-107.5, 26, 102)],
				[0.345, Vector3(-0.055, 0.115, 0.06), Vector3(-112.5, 24, 94), &"slam"], [0.41, Vector3(-0.055, 0.135, 0.065), Vector3(-107.5, 26, 102), &"whip"], [0.72, Vector3(-0.05, 0.145, 0.07), Vector3(-104.5, 30, 108)],
				[0.84, Vector3(0.01, 0, 0.02), Vector3(10, 6, 6), &"slam"], [0.91, Vector3(0, 0.006, 0), Vector3(-3, -2, -2), &"whip"], [1, Vector3(0, 0, 0), Vector3(0, 0, 0)]],
			"Blade": [[0.335, Vector3.ZERO, Vector3.ZERO], [0.84, Vector3.ZERO, Vector3(-2160, 0, 0), &"whip"]],
			"hands": {&"L": [[0.05, 0.3, "", Vector3(0.07, -0.15, -0.64), &"slap_over"], [0.3, 0.345, "", Vector3(0.05, -0.11, -0.66), &"slap_over"],
				[0.345, 0.44, "", Vector3(0.08, 0.13, -0.62), &"slap_over"], [0.44, 0.8, "@view", Vector3(-0.16, -0.36, -0.45), &"slap"]]},
		},
		"sniper": {
			"time": 3.0,
			# A look along its left side and the spare rounds in their loops, then swung over, the bolt eased back
			# on the chambered round for a look and shoved home.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.11, Vector3(-0.17, 0.075, -0.2), Vector3(9, 40, -16), &"whip"], [0.35, Vector3(-0.19, 0.085, -0.2), Vector3(12, 47, -22)],
				[0.45, _OVER, Vector3(6, -8, 94), &"slam"], [0.49, _OVER, _OVER_TURN, &"whip"], [0.54, Vector3(-0.038, 0.0044, -0.2733), Vector3(4.9, -5, 90.5)], [0.6, Vector3(-0.0389, 0.001, -0.258), Vector3(5.8, -5, 89.6)],
				[0.745, Vector3(-0.0372, 0.0053, -0.2563), Vector3(6.2, -7.7, 93.2)], [0.775, Vector3(-0.0338, 0.0027, -0.3048), Vector3(1.8, -5.9, 86), &"slam"], [0.8, _OVER, _OVER_TURN, &"whip"], [0.82, Vector3(-0.0338, -0.0126, -0.275), Vector3(2.2, -3.2, 77), &"slam"],
				[0.85, _OVER, _OVER_TURN, &"whip"], [0.93, Vector3(0.003, -0.01, 0.008), Vector3(-4, 2, -7), &"slam"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"Bolt": [[0.51, Vector3.ZERO, Vector3.ZERO], [0.545, Vector3.ZERO, Vector3(0, 0, 65), &"whip"], [0.56, Vector3.ZERO, Vector3(0, 0, 65)], [0.62, Vector3(0.0, 0.0, 0.055), Vector3(0, 0, 65)],
				[0.745, Vector3(0.0, 0.0, 0.058), Vector3(0, 0, 65)], [0.772, Vector3.ZERO, Vector3(0, 0, 65), &"slam"], [0.8, Vector3.ZERO, Vector3(0, 0, 65)], [0.82, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"show": {&"Round": [0.5, 0.8]},
			"Round": [[0.56, Vector3.ZERO, Vector3.ZERO], [0.62, Vector3(0.0, 0.0, 0.05), Vector3.ZERO], [0.745, Vector3(0.0, 0.0, 0.053), Vector3.ZERO], [0.772, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"hands": {&"L": [[0.4, 0.88, "", Vector3(0.0, 0.0, -0.33), &"under_sniper"]], &"R": [[0.44, 0.855, "Bolt", _BOLT_HOLD, &"knob_over"]]},
		},
		"shotgun": {
			"time": 2.8,
			# A look along the spare shells on its left side, then swung over and the pump drawn back for a look in the port.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.12, Vector3(-0.07, 0.05, -0.085), Vector3(9, 34, -26), &"whip"],
				[0.36, Vector3(-0.075, 0.055, -0.08), Vector3(12, 39, -31)], [0.47, Vector3(-0.05, 0.055, -0.045), Vector3(13, -30, 22), &"slam"], [0.52, Vector3(-0.05, 0.046, -0.045), Vector3(10, -28, 16), &"whip"],
				[0.6, Vector3(-0.052, 0.048, -0.025), Vector3(13, -31, 22)], [0.745, Vector3(-0.052, 0.05, -0.022), Vector3(14, -33, 25)], [0.775, Vector3(-0.04, 0.035, -0.075), Vector3(3, -22, 10), &"slam"],
				[0.89, Vector3(0.003, -0.008, 0.006), Vector3(-3, -1, -7), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"Pump": [[0.54, Vector3.ZERO, Vector3.ZERO], [0.6, Vector3(0.0, 0.0, 0.08), Vector3.ZERO], [0.745, Vector3(0.0, 0.0, 0.084), Vector3.ZERO], [0.772, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"Bolt": [[0.54, Vector3.ZERO, Vector3.ZERO], [0.6, Vector3(0.0, 0.0, 0.062), Vector3.ZERO], [0.745, Vector3(0.0, 0.0, 0.065), Vector3.ZERO], [0.772, Vector3.ZERO, Vector3.ZERO, &"slam"]],
		},
		"ar": {
			"time": 2.8,
			# A look along its left side, then rolled over and the handle drawn back for a look in the chamber.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.12, Vector3(-0.05, 0.05, -0.02), Vector3(12, -30, -24), &"whip"],
				[0.36, Vector3(-0.054, 0.055, -0.014), Vector3(15, -35, -29)], [0.46, Vector3(-0.055, 0.058, -0.095), Vector3(12, 10, 36), &"slam"], [0.51, Vector3(-0.055, 0.05, -0.095), Vector3(9, 9, 30), &"whip"],
				[0.6, Vector3(-0.052, 0.046, -0.075), Vector3(13, 11, 37)], [0.75, Vector3(-0.05, 0.048, -0.073), Vector3(14, 12, 41)], [0.775, Vector3(-0.05, 0.05, -0.115), Vector3(4, 6, 24), &"slam"],
				[0.89, Vector3(0.003, -0.008, 0.006), Vector3(-3, -1, -7), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"Charge": [[0.54, Vector3.ZERO, Vector3.ZERO], [0.6, Vector3(0.0, 0.0, 0.06), Vector3.ZERO], [0.75, Vector3(0.0, 0.0, 0.064), Vector3.ZERO], [0.772, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"hands": {&"R": [[0.46, 0.755, "Charge", _CHARGE_HOLD, &"rack"]]},
		},
		"gl": {
			"time": 2.8,
			# A look along its side, the drum knocked open and spun, then flicked shut.
			"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.11, Vector3(-0.06, 0.03, 0.02), Vector3(6, -34, -10), &"whip"],
				[0.3, Vector3(-0.062, 0.034, 0.026), Vector3(8, -38, -14)], [0.4, Vector3(-0.06, 0.05, -0.06), Vector3(-10, 16, -24), &"slam"], [0.45, Vector3(-0.05, 0.035, -0.06), Vector3(-20, 14, -8), &"whip"],
				[0.71, Vector3(-0.047, 0.041, -0.06), Vector3(-18, 16, -5)], [0.765, Vector3(-0.03, 0.005, -0.05), Vector3(-6, -4, 30), &"whip"],
				[0.8, Vector3(-0.045, 0.04, -0.07), Vector3(8, 10, -24), &"slam"], [0.87, Vector3(0.004, -0.008, 0.012), Vector3(-3, -2, 7), &"whip"], [1.0, Vector3.ZERO, Vector3.ZERO]],
			"swing": [[0.36, Vector3.ZERO, Vector3.ZERO], [0.4, Vector3.RIGHT * 1.12, Vector3.ZERO, &"slam"], [0.44, Vector3.RIGHT * 0.95, Vector3.ZERO, &"whip"], [0.47, Vector3.RIGHT, Vector3.ZERO],
				[0.77, Vector3.RIGHT, Vector3.ZERO], [0.8, Vector3.ZERO, Vector3.ZERO, &"slam"]],
			"spin": [[0.5, Vector3.ZERO, Vector3.ZERO], [0.74, Vector3(2.0, 0.0, 0.0), Vector3.ZERO, &"whip"]],
			"hands": {&"L": [[0.3, 0.4, "", Vector3(-0.1, 0.0, -0.03), &"slap"], [0.4, 0.47, "", Vector3(-0.17, 0.075, -0.03), &"slap"],
				[0.47, 0.56, "", Vector3(-0.17, -0.075, -0.03), &"slap"]]},
		},
	},
}

## The quick melee (docs/decisions/2026-12-19-quick-melee.md), on the share of the time until the next one
## can go (WeaponStats.melee_interval), on top of whatever else the gun does. It hits at once, so each is
## all the way out by about 0.12 s. "gun" and "hands" as above.
const JAB: Dictionary[String, Dictionary] = {
	# The muzzle rammed straight ahead, the gun rolling over as it goes.
	"ar": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.05, Vector3(0.012, -0.012, 0.055), Vector3(3, -6, -12), &"whip"], [0.16, Vector3(-0.06, 0.035, -0.3), Vector3(-1, 8, 40), &"slam"],
			[0.26, Vector3(-0.056, 0.03, -0.26), Vector3(1, 7, 34), &"whip"], [0.5, Vector3(0.004, -0.012, 0.016), Vector3(2, -1, -5)], [0.7, Vector3.ZERO, Vector3.ZERO]],
	},
	# Drawn back to the right, then the barrel swiped across, the gun rolling over with it.
	"shotgun": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.06, Vector3(0.03, 0.02, 0.02), Vector3(8, -24, -24), &"whip"], [0.17, Vector3(-0.06, 0.02, -0.16), Vector3(4, 46, 62), &"slam"],
			[0.28, Vector3(-0.06, 0.016, -0.14), Vector3(3, 42, 56), &"whip"], [0.53, Vector3(0.004, -0.012, 0.014), Vector3(-2, -4, -5)], [0.74, Vector3.ZERO, Vector3.ZERO]],
	},
	# Held slanted across you, the long barrel up to the left, and pushed out.
	"sniper": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.06, Vector3(0.0, -0.02, 0.05), Vector3(14, 12, 4), &"whip"], [0.17, Vector3(-0.06, 0.04, -0.3), Vector3(48, 58, 6), &"slam"],
			[0.28, Vector3(-0.055, 0.035, -0.26), Vector3(45, 54, 5), &"whip"], [0.55, Vector3(0.004, -0.014, 0.014), Vector3(-3, -3, -4)], [0.76, Vector3.ZERO, Vector3.ZERO]],
	},
	# Too heavy to jab: heaved up and dropped on them, barrel first.
	"gl": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.07, Vector3(0.0, 0.05, 0.03), Vector3(26, 3, -8), &"whip"], [0.18, Vector3(-0.05, -0.005, -0.24), Vector3(-24, 7, 16), &"slam"],
			[0.29, Vector3(-0.045, 0.0, -0.21), Vector3(-19, 6, 13), &"whip"], [0.55, Vector3(0.004, -0.014, 0.014), Vector3(4, -1, -4)], [0.76, Vector3.ZERO, Vector3.ZERO]],
	},
	# The handle's end swung up from below, the barrel tipping back behind you.
	"bat": {
		"gun": [[0.0, Vector3.ZERO, Vector3.ZERO], [0.05, Vector3(0.0, -0.05, 0.025), Vector3(-5, 2, 3), &"whip"], [0.18, Vector3(-0.18, 0.255, -0.18), Vector3(58, 4, 6), &"slam"],
			[0.28, Vector3(-0.172, 0.242, -0.16), Vector3(53, 4, 5), &"whip"], [0.55, Vector3(0.006, -0.014, 0.014), Vector3(-4, -1, -2)], [0.76, Vector3.ZERO, Vector3.ZERO]],
	},
}

## What lands when in a gun's handling: [progress, its sound (Sfx; "" none), the view's bump (degrees:
## x up, y roll to the left)], for a whole reload ("full"; on a magazine gun "empty" or "tac", as RELOAD), one round ("round"), the time between shots ("cycle") or a GunShow move. The
## sound, the bump and the move share one clock. A quick melee's are JAB_BEATS, the same for every weapon. Only guns listed here have them; the others still
## play "reload" as one starts. The bump never moves the aim (PlayerCamera.bump).
const BEATS: Dictionary[String, Dictionary] = {
	"bat": {
		&"cycle": [[0.04, "bat_swing", Vector2(-0.5, 1.2)], [0.526, "bat_grip", Vector2(0.3, -0.3)]],
		&"draw": [[0.08, "bat_draw", Vector2.ZERO], [0.45, "bat_smack", Vector2(-0.5, 0.4)]],
		&"inspect": [[0.335, "bat_saw", Vector2(-0.3, 0.3)], [0.85, "bat_grip", Vector2(0.3, -0.3)]],
		&"twirl": [[0.3, "bat_twirl", Vector2.ZERO], [0.78, "bat_smack", Vector2(-0.3, 0.2)]],
	},
	"ar": {
		&"empty": [[0.12, "ar_fling", Vector2(0.4, -0.9)], [0.44, "ar_seat", Vector2(0.5, -0.4)], [0.56, "ar_slap", Vector2(1.2, -0.7)],
			[0.74, "ar_rack", Vector2(0.4, 0.5)], [0.79, "ar_bolt", Vector2(-0.8, 0.7)]],
		&"tac": [[0.14, "ar_grab", Vector2(0.3, -0.5)], [0.25, "ar_rip", Vector2(-0.4, -0.8)], [0.6, "ar_seat", Vector2(1.1, -0.7)], [0.83, "ar_grab", Vector2(-0.4, 0.4)]],
		&"draw": [[0.1, "ar_draw", Vector2.ZERO], [0.54, "ar_grab", Vector2(-0.4, 0.4)]],
		&"inspect": [[0.46, "ar_grab", Vector2(0.0, 0.4)], [0.6, "ar_rack", Vector2.ZERO], [0.772, "ar_bolt", Vector2(-0.5, 0.5)]],
	},
	"shotgun": {
		&"cycle": [[0.42, "sg_pump_back", Vector2(0.3, 0.3)], [0.59, "sg_pump_home", Vector2(-0.5, -0.4)]],
		&"open": [[0.5, "sg_flip", Vector2(0.4, -0.8)]],
		&"round": [[0.33, "sg_shell", Vector2.ZERO], [0.76, "sg_seat", Vector2(0.9, -0.6)]],
		&"close": [[0.58, "sg_grab", Vector2(-0.4, 0.8)]],
		&"full": [[0.05, "sg_flip", Vector2(0.4, -0.9)], [0.1448, "sg_seat", Vector2(0.8, -0.5)],
			[0.2648, "sg_seat", Vector2(0.6, -0.5)],
			[0.3848, "sg_seat", Vector2(0.8, -0.5)],
			[0.5048, "sg_seat", Vector2(0.6, -0.5)],
			[0.6248, "sg_seat", Vector2(0.8, -0.5)],
			[0.7448, "sg_seat", Vector2(0.6, -0.5)],
			[0.85, "sg_grab", Vector2(-0.3, 0.8)], [0.878, "sg_pump_back", Vector2(0.6, 0.4)], [0.932, "sg_pump_home", Vector2(-1.4, -0.7)]],
		&"draw": [[0.1, "sg_draw", Vector2.ZERO], [0.48, "sg_rack", Vector2(0.2, 0.3)], [0.655, "sg_pump_home", Vector2(-0.6, -0.4)]],
		&"inspect": [[0.46, "sg_grab", Vector2(0.0, 0.5)], [0.59, "sg_rack", Vector2.ZERO], [0.772, "sg_pump_home", Vector2(-0.6, 0.5)]],
	},
	"sniper": {
		&"empty": [[0.132, "sn_flip", Vector2(0.4, -0.9)], [0.165, "sn_lift", Vector2(0.3, 0.3)], [0.213, "sn_back", Vector2(1.0, 0.4)], [0.47, "sn_round", Vector2.ZERO],
			[0.548, "sn_press", Vector2(-0.7, 0.3)], [0.688, "sn_home", Vector2(-1.3, -0.7)], [0.75, "sn_lock", Vector2(-1.0, 0.5)], [0.885, "sn_grab", Vector2(-0.5, 0.7)]],
		&"cycle": [[0.255, "sn_lift", Vector2(0.2, 0.2)], [0.33, "sn_back", Vector2(0.6, 0.3)], [0.468, "sn_home", Vector2(-0.9, -0.5)], [0.54, "sn_lock", Vector2(-0.6, 0.3)]],
		&"draw": [[0.1, "sn_draw", Vector2.ZERO], [0.44, "sn_grab", Vector2(-0.3, 0.4)], [0.703, "sn_lock", Vector2(-0.8, 0.4)]],
		&"inspect": [[0.45, "sn_grab", Vector2(0.0, 0.5)], [0.54, "sn_lift", Vector2.ZERO], [0.61, "sn_slide", Vector2.ZERO], [0.77, "sn_home", Vector2(-0.8, 0.4)], [0.818, "sn_lock", Vector2(-0.4, 0.3)]],
	},
	"gl": {
		&"full": [[0.095, "gl_open", Vector2(0.4, -0.9)], [0.2, "gl_dump", Vector2(0.5, 0.0)], [0.35, "gl_thump", Vector2(-1.0, 0.4)],
			[0.51, "gl_rattle", Vector2.ZERO], [0.6, "gl_shove", Vector2(-1.5, 0.9)], [0.825, "gl_close", Vector2(-0.9, 1.4)]],
		&"open": [[0.33, "gl_open", Vector2(0.4, -0.8)], [0.42, "gl_dump", Vector2(0.4, 0.0)], [0.87, "gl_thump", Vector2(-0.7, 0.3)]],
		&"round": [[0.34, "gl_rattle", Vector2.ZERO], [0.52, "gl_shove", Vector2(-1.1, 0.6)], [0.7, "gl_click", Vector2(0.0, -0.3)]],
		&"close": [[0.46, "gl_close", Vector2(-0.9, 1.3)]],
		&"draw": [[0.12, "gl_draw", Vector2.ZERO], [0.56, "gl_click", Vector2(-0.4, 0.4)]],
		&"inspect": [[0.4, "gl_open", Vector2(0.0, -0.5)], [0.5, "gl_spin", Vector2.ZERO], [0.8, "gl_close", Vector2(-0.6, 0.9)]],
	},
}

const JAB_BEATS: Array = [[0.02, "melee_swing", Vector2.ZERO], [0.16, "", Vector2(0.5, -0.8)]]

static var _scenes: Dictionary = {}


## A new model for weapon `id` ("grenade": the launcher's round). An id with no model gets an
## empty node with a Muzzle half a meter out. `own`: the detailed gun in your own view, still in its
## imported materials (ViewModel draws it); otherwise the one others see, in the cartoon shader.
static func build(id: String, own: bool = false) -> Node3D:
	var root: Node3D
	var scene: PackedScene = _scene(id, own)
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
	var can := root.get_node_or_null(^"Can") as MeshInstance3D
	var drum := root.get_node_or_null(^"Drum") as Node3D
	if can != null and drum != null:
		for k: int in CANS:
			var c := MeshInstance3D.new()
			c.name = "Can%d" % k
			c.mesh = can.mesh
			c.set_meta(&"seated", can.mesh)
			root.add_child(c)
		_add_junk(root, own)
		root.remove_child(can)
		can.free()
		_seat_cans(root, drum, chambers(0, 0, 0), -1)
	var mag := root.get_node_or_null(^"Mag") as Node3D
	var rounds := root.get_node_or_null(^"Rounds") as Node3D
	if mag != null and rounds != null:
		root.remove_child(rounds)  # same pivot: they ride in the magazine
		rounds.owner = null
		rounds.position = Vector3.ZERO
		mag.add_child(rounds)
	if mag != null and id == "ar":
		var spare := mag.duplicate() as Node3D  # the new one, in your hand while the old one flies
		spare.name = "Spare"
		root.add_child(spare)
	_no_shadows(root)
	if not own:
		_paint(root)
	var lens := root.get_node_or_null(^"Lens") as MeshInstance3D
	if lens != null:
		lens.material_override = lens_glass()
	for part: Node in root.get_children():
		if part is Node3D:
			part.set_meta(&"rest", (part as Node3D).position)
			part.set_meta(&"rest_rot", (part as Node3D).rotation)
			if StringName(part.name) in RELOAD_ONLY:
				(part as Node3D).visible = false
	return root


## The finds for the launcher's two spare chambers, none of them showing yet.
static func _add_junk(root: Node3D, own: bool) -> void:
	var scene: PackedScene = _scene("junk", own)
	if scene == null:
		return
	for slot: int in SPARES:
		var junk: Node3D = scene.instantiate() as Node3D
		junk.name = "Junk%d" % slot
		junk.visible = false
		root.add_child(junk)


static var _glass: StandardMaterial3D


## A red dot sight's lens as others see it: tinted, see-through, no dot (only your own view draws
## the dot: ViewModel.lens_material). docs/decisions/2026-12-10-ak-red-dot.md
static func lens_glass() -> StandardMaterial3D:
	if _glass == null:
		_glass = StandardMaterial3D.new()
		_glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_glass.albedo_color = Color(0.85, 0.86, 0.87, 0.18)   # clear glass, no tint (keter)
		_glass.metallic_specular = 0.9
		_glass.roughness = 0.08
		_glass.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _glass


## Poses the moving parts and returns the whole gun's offset [position, rotation (radians)] for
## ViewModel to add. `s`: "cycle" (time since the last shot over the time between shots; 1 or more:
## done), "reload" (progress through the reload, or through the round being loaded on the shotgun
## and launcher; -1: not reloading), "empty" (the reload started on an empty gun), "hold" (0..1:
## how far into a round-by-round reload's held tilt; the launcher's drum swings out as far), "full"
## (a full reload from empty: "reload" is its whole progress), "drum"
## (the launcher drum's angle, radians), "missing" (how many of its chambers are still to load), "home" (the drum's angle at rest, its last shot's turn done), "dry" (nothing left to fire),
## "far" (the gun others see, held by a body),
## "spent" (how many of its cans are fired ones that fall out as it opens), "fall" (s since they began to, -1 before), "secs" (how long a full
## reload lasts), "act" / "act_t" / "act_w" (GunAct: a reload being opened or closed),
## "show" / "show_t" / "show_w" (GunShow.add_to: a show move, its progress and weight).
static func pose(model: Node3D, id: String, s: Dictionary) -> Array:
	var pos: Vector3 = Vector3.ZERO
	var rot: Vector3 = Vector3.ZERO
	var tracks: Dictionary = {}
	var t: float = -1.0
	var reload: float = float(s.get("reload", -1.0))
	if reload >= 0.0 and bool(s.get("full", false)) and FULL.has(id):
		tracks = FULL[id]
		t = reload
	elif reload >= 0.0 and ROUND.has(id):
		tracks = ROUND[id]
		t = reload
	elif reload >= 0.0 and RELOAD.has(id):
		tracks = RELOAD[id + ("" if bool(s.get("empty", true)) or not RELOAD.has(id + "_tac") else "_tac")]
		t = reload
	elif CYCLE.has(id):
		tracks = CYCLE[id]
		t = float(s.get("cycle", 1.0))
	var show: Dictionary = {}
	var show_t: float = float(s.get("show_t", 0.0))
	var show_w: float = float(s.get("show_w", 0.0)) if reload < 0.0 else 0.0
	if show_w > 0.0:
		show = (SHOWS[s["show"]] as Dictionary).get(id, {}) as Dictionary
		var moved: Array = _sample(show.get("gun", []) as Array, show_t)
		pos += (moved[0] as Vector3) * show_w
		rot += (moved[1] as Vector3) * show_w
	var act: Dictionary = {}
	var act_t: float = float(s.get("act_t", 0.0))
	var act_w: float = float(s.get("act_w", 0.0))
	if act_w > 0.0:
		act = (SHOWS[s["act"]] as Dictionary).get(id, {}) as Dictionary
		var thrown: Array = _sample(act.get("gun", []) as Array, act_t)
		pos += (thrown[0] as Vector3) * act_w
		rot += (thrown[1] as Vector3) * act_w
	var jab: Dictionary = JAB.get(id, {}) as Dictionary if s.has("jab") else {}
	var jab_t: float = float(s.get("jab", 0.0))
	if not jab.is_empty():
		var out: Array = _sample(jab["gun"] as Array, jab_t)
		var side: float = 1.0 - clampf(float(s.get("aimed", 0.0)), 0.0, 1.0)  # aimed, the gun is in the middle already
		pos += (out[0] as Vector3) * Vector3(side, side, 1.0)
		rot += out[1] as Vector3
	if HOLD.has(id):
		var w: float = clampf(float(s.get("hold", 0.0)), 0.0, 1.0)
		if tracks.has("hold"):  # a whole reload that throws the gun into its held tilt and back itself
			w = (_sample(tracks["hold"] as Array, t)[0] as Vector3).x
		pos += (HOLD[id][0] as Vector3) * w
		rot += (HOLD[id][1] as Vector3) * w
		if HOLD_NARROW.has(id):  # a narrow Weapon FOV draws the gun bigger: the hold shifts to keep the action in view
			var n: float = clampf(float(s.get("narrow", 0.0)), 0.0, 1.0) * w
			pos += (HOLD_NARROW[id][0] as Vector3) * n
			rot += (HOLD_NARROW[id][1] as Vector3) * n
	for part: Node in model.get_children():
		var p := part as Node3D
		if p == null or not p.has_meta(&"rest"):
			continue
		var name: StringName = StringName(p.name)
		var off: Array = _sample(tracks.get(String(name), []) as Array, t)
		if reload >= 0.0 and id in SELF_LOADING:
			off[0] = (off[0] as Vector3) + (_sample((CYCLE[id] as Dictionary).get(String(name), []) as Array, float(s.get("cycle", 1.0)))[0] as Vector3)
		if show.has(String(name)):
			var by: Array = _sample(show[String(name)] as Array, show_t)
			off = [(off[0] as Vector3) + (by[0] as Vector3) * show_w, (off[1] as Vector3) + (by[1] as Vector3) * show_w]
		p.position = (p.get_meta(&"rest") as Vector3) + (off[0] as Vector3)
		p.rotation = (p.get_meta(&"rest_rot") as Vector3) + (off[1] as Vector3) * (PI / 180.0)
		var vis: bool = not name in RELOAD_ONLY
		var shown: Dictionary = tracks.get("show", {}) as Dictionary
		var hide: Dictionary = tracks.get("hide", {}) as Dictionary
		if shown.has(name):
			var windows: Array = shown[name] if shown[name][0] is Array else [shown[name]]
			vis = false
			for win: Array in windows:
				vis = vis or (t >= float(win[0]) and t < float(win[1]))
		if hide.has(name) and t >= float(hide[name][0]) and t < float(hide[name][1]):
			vis = false
		var seen: Dictionary = show.get("show", {}) as Dictionary
		if seen.has(name):
			vis = show_t >= float(seen[name][0]) and show_t < float(seen[name][1])
		p.visible = vis
	var rounds := model.get_node_or_null(^"Mag/Rounds") as Node3D
	if rounds != null:  # an emptied magazine shows none; the new one in your hand does
		rounds.visible = not (bool(s.get("dry", false)) and (reload < 0.0 or t < 0.5))
	if id == "gl":
		var out: float = (_sample(show.get("swing", []) as Array, show_t)[0] as Vector3).x * show_w
		var spin: float = (_sample(show.get("spin", []) as Array, show_t)[0] as Vector3).x * show_w
		var swing: float = DRUM_SWING * maxf(clampf(float(s.get("hold", 0.0)), 0.0, 1.0), out)
		for by: Dictionary in [act, tracks]:
			if by.has("swing"):
				swing = DRUM_SWING * (_sample(by["swing"] as Array, act_t if by == act else t)[0] as Vector3).x
				break
		var missing: int = int(s.get("missing", 0))
		var next: int = int(s.get("next", posmod(roundi(float(s.get("drum", 0.0)) / DRUM_STEP) + missing, MAG)))
		var fill: Array[int] = chambers(next, missing, int(s.get("spent", 0)))
		var drum := model.get_node_or_null(^"Drum") as Node3D
		var hinge := model.get_node_or_null(^"DrumHinge") as Node3D
		if drum != null:
			var center: Vector3 = _swung(drum, hinge, swing)
			drum.position = center
			drum.rotation.z = swing + float(s.get("drum", 0.0)) + TAU * spin
			var crane := model.get_node_or_null(^"Crane") as Node3D  # the arm it turns on swings with it
			if crane != null:
				crane.rotation.z = swing
			var round_node := model.get_node_or_null(^"Round") as Node3D
			if round_node != null and reload >= 0.0:  # hidden too: the hand follows it down for the next one
				var at: Array = _load_round(center, t, bool(s.get("far", false)))
				round_node.position = at[0]
				round_node.rotation = at[1]
			if tracks.has("load"):
				_load_drum(model, drum, t, float(tracks["load"]), bool(s.get("far", false)), swing / DRUM_SWING, s.get("next_junk", Vector2i(-1, -1)) as Vector2i)
			else:
				_seat_cans(model, drum, fill, can_of(load_chamber(next, missing)) if missing > 0 and reload >= CAN_IN else -1)
				_seat_junk(model, drum, _poked(swing / DRUM_SWING), s.get("junk", Vector2i(-1, -1)) as Vector2i)
	var g: Array = _sample(tracks.get("gun", []) as Array, t)
	var turn: Vector3 = (rot + (g[1] as Vector3)) * (PI / 180.0)
	if id == "gl" and model.has_node(^"Can0"):
		var since: float = -1.0
		var falling: float = float(s.get("fall", -1.0))
		if tracks.has("dump"):
			since = (t - float(tracks["dump"])) * float(s.get("secs", 1.0))
		else:
			since = falling
		if tracks.has("dump") or falling >= 0.0 or act.has("dump"):
			# They fall free of the gun: as if it stayed up where they left it ("up"), whatever it does next.
			var from: Dictionary = tracks if tracks.has("dump") else (SHOWS[&"open"] as Dictionary)[id] as Dictionary
			var up: Array = _sample(from["gun"] as Array, float(from["up"]))
			var held: float = 0.0 if tracks.has("dump") else 1.0
			var then := Transform3D(Basis.from_euler(((up[1] as Vector3) + (HOLD[id][1] as Vector3) * held) * (PI / 180.0)), (up[0] as Vector3) + (HOLD[id][0] as Vector3) * held)
			var now := Transform3D(Basis.from_euler(turn), pos + (g[0] as Vector3))
			var left: int = int(s.get("missing", 0))
			var top: int = int(s.get("next", 0))
			var filled: int = can_of(load_chamber(top, left)) if not tracks.has("dump") and t >= CAN_IN else -1  # the new one is in there
			_dump_cans(model, chambers(top, left, int(s.get("spent", 0))), since, then, now.affine_inverse() * then, t, float(tracks.get("load", 9.0)), filled, float(s.get("spill", s.get("drum", 0.0))) - float(s.get("drum", 0.0)), s.get("junk", Vector2i(-1, -1)) as Vector2i)
	var holds: Dictionary = hand_holds(id, show, show_t) if show_w >= 1.0 else hand_holds(id, tracks, t)
	for h: StringName in act.get("hands", {}) as Dictionary:
		for win: Array in act["hands"][h] as Array:
			if act_t >= float(win[0]) and act_t < float(win[1]):
				holds[h] = [win[2], win[3], win[4]]
	for h: StringName in jab.get("hands", {}) as Dictionary:
		for win: Array in jab["hands"][h] as Array:
			if jab_t >= float(win[0]) and jab_t < float(win[1]):
				holds[h] = [win[2], win[3], win[4]]
	return [pos + (g[0] as Vector3), turn, holds]


## Progress through the first round of a round-by-round reload, whose start throws the gun open
## (GunAct's "open"): the round itself then runs in the time left.
static func first_round(id: String, frac: float) -> float:
	if frac < 0.0 or not (SHOWS[&"open"] as Dictionary).has(id):
		return frac
	return frac / FIRST_OPEN * 0.1 if frac < FIRST_OPEN else lerpf(0.1, 1.0, (frac - FIRST_OPEN) / (1.0 - FIRST_OPEN))


## Each hand's hold now (ViewHands): the first of the tracks' "hands" windows `t` is in, else rest.
static func hand_holds(id: String, tracks: Dictionary, t: float) -> Dictionary:
	var rest: Dictionary = HAND_REST.get(id, {}) as Dictionary
	var windows: Dictionary = tracks.get("hands", {}) as Dictionary
	var out: Dictionary = {}
	for h: StringName in [&"R", &"L"]:
		out[h] = rest.get(h, ["", Vector3.ZERO, &"grip_ar"])
		for win: Array in windows.get(h, []) as Array:
			if t >= float(win[0]) and t < float(win[1]):
				out[h] = [win[2], win[3], win[4]]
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


## The launcher's loose can over one round's load, from the near left chamber's mouth (its nose at the rim),
## as track keys: your hand has it from below the screen, swings it up behind the drum, pushes the nose
## in, shifts behind it and shoves it home; then the hand goes down for the next one.
const _CAN_FETCH: Vector3 = Vector3(-0.16, -0.36, 0.1)
const _CAN_FETCH_TURN: Vector3 = Vector3(5.0, -60.0, 0.0)
const CAN_PATH: Array = [
	[0.1, _CAN_FETCH, _CAN_FETCH_TURN], [0.24, Vector3(-0.058, 0.004, 0.02), Vector3(4.0, -52.0, 0.0)],
	[0.3, Vector3(-0.028, 0.002, 0.004), Vector3(2.0, -30.0, 0.0)], [0.38, Vector3(0.0, 0.0, -0.035), Vector3.ZERO], [0.46, Vector3(0.0, 0.0, -0.032), Vector3.ZERO],
	[0.52, Vector3(0.0, 0.0, CAN_SEAT - DRUM_HALF - 0.05), Vector3.ZERO, &"slam"], [0.6, Vector3(0.0, 0.0, CAN_SEAT - DRUM_HALF - 0.05), Vector3.ZERO],
	[0.85, _CAN_FETCH, _CAN_FETCH_TURN],
]
## The loader plate over the whole reload, from its place with the cans home, as track keys.
const LOADER_PATH: Array = [
	[0.36, Vector3(-0.22, -0.36, 0.12), Vector3(-5.0, -30.0, -20.0)], [0.47, Vector3(-0.004, 0.004, 0.105), Vector3(8.0, -8.0, 12.0), &"whip"],
	[0.51, Vector3(0.0, 0.0, 0.058), Vector3.ZERO, &"slam"], [0.565, Vector3(0.0, 0.0, 0.062), Vector3.ZERO],
	[0.6, Vector3.ZERO, Vector3.ZERO, &"slam"], [0.645, Vector3.ZERO, Vector3.ZERO],
	[0.69, Vector3(-0.02, 0.0, 0.07), Vector3(0.0, -15.0, -20.0)], [0.76, Vector3(-0.36, -0.22, 0.02), Vector3(-25.0, -35.0, -15.0)],
]
const LOADER_PATH_FAR: Array = [
	[0.36, Vector3(-0.3, -0.2, -0.22), Vector3(-5.0, -30.0, -20.0)], [0.47, Vector3(-0.004, 0.004, 0.075), Vector3(8.0, -8.0, 12.0), &"whip"],
	[0.51, Vector3(0.0, 0.0, 0.058), Vector3.ZERO, &"slam"], [0.565, Vector3(0.0, 0.0, 0.062), Vector3.ZERO],
	[0.6, Vector3.ZERO, Vector3.ZERO, &"slam"], [0.645, Vector3.ZERO, Vector3.ZERO],
	[0.69, Vector3(-0.03, 0.0, 0.05), Vector3(0.0, -15.0, -20.0)], [0.76, Vector3(-0.4, -0.2, -0.1), Vector3(-25.0, -35.0, -15.0)],
]
## The same on the gun others see, where the body is in the way: up from the left hip, in front of it.
const _CAN_HIP: Vector3 = Vector3(-0.3, -0.2, -0.22)
const CAN_PATH_FAR: Array = [
	[0.1, _CAN_HIP, _CAN_FETCH_TURN], [0.25, Vector3(-0.012, 0.002, 0.0), Vector3(6.0, -8.0, 0.0)],
	[0.36, Vector3(0.0, 0.0, -0.035), Vector3.ZERO], [0.46, Vector3(0.0, 0.0, -0.032), Vector3.ZERO],
	[0.52, Vector3(0.0, 0.0, CAN_SEAT - DRUM_HALF - 0.05), Vector3.ZERO, &"slam"], [0.6, Vector3(0.0, 0.0, CAN_SEAT - DRUM_HALF - 0.05), Vector3.ZERO],
	[0.85, _CAN_HIP, _CAN_FETCH_TURN],
]


static func _load_round(center: Vector3, t: float, far: bool) -> Array:
	var at: Array = _sample(CAN_PATH_FAR if far else CAN_PATH, t)
	return [center + Vector3(cos(LOAD_AT) * CHAMBER_R, sin(LOAD_AT) * CHAMBER_R, DRUM_HALF + 0.05) + (at[0] as Vector3), (at[1] as Vector3) * (PI / 180.0)]


## The launcher's cans and their plate in a reload of the whole drum: on the plate until `load`, then home.
## `out` (how far the drum hangs out, 0..1) and `junk` place the finds that come with them.
static func _load_drum(model: Node3D, drum: Node3D, t: float, load: float, far: bool, out: float, junk: Vector2i) -> void:
	var plate := model.get_node_or_null(^"Loader") as Node3D
	if plate == null:
		return
	var at: Array = _sample(LOADER_PATH_FAR if far else LOADER_PATH, t)
	# The plate and the drum look the same every 60 degrees: the hand brings it the same way up each time,
	# turned so the arm would come from your left.
	var seat := Transform3D(Basis(Vector3.BACK, wrapf(drum.rotation.z, -DRUM_STEP * 0.5, DRUM_STEP * 0.5)), drum.position + Vector3(0.0, 0.0, LOADER_SEAT))
	plate.transform = seat * Transform3D(Basis.from_euler((at[1] as Vector3) * (PI / 180.0)), seat.basis.inverse() * (at[0] as Vector3))
	var fill: Array[int] = chambers(0, 0, 0)
	var round_by: float = drum.rotation.z - seat.basis.get_euler().z  # whole chambers: which one each can will be in
	for k: int in CANS:
		var can := model.get_node("Can%d" % k) as MeshInstance3D
		var a: float = PI / 6.0 + float(k) * DRUM_STEP + round_by
		var on: Vector3 = Vector3(cos(a) * CHAMBER_R, sin(a) * CHAMBER_R, CAN_SEAT - LOADER_SEAT)
		can.transform = (plate.transform if t < load else seat) * Transform3D(Basis.IDENTITY, on)
		can.visible = (plate.visible or t >= load) and fill[k] != SPARE
		if fill[k] == SPARE:
			# Flat under the plate until it lets go of them.
			_show_junk(model, _spare_slot(k), junk if plate.visible or t >= load else Vector2i(-1, -1),
				can.transform * Transform3D(Basis(Vector3.BACK, round_by + _upright(_spare_slot(k))), Vector3.ZERO), _poked(out) * smoothstep(JUNK_POP.x, JUNK_POP.y, t))
		_whole(model, can, t < load)
		can.set_instance_shader_parameter(&"soot", 0.0)


## The fired cans (`fill`, see chambers) pouring out of the launcher's open drum, `since` s after the first let go (before
## that they sit in their chambers; gone after DUMP_TIME). `then`: how the gun was held as they left it; `stay`: from that gun to this one.
## A whole reload throws the finds in the spare chambers (`junk`) out too. `filled`: the can a round has just gone in for (-1: none).
## `spill`: how far the drum has to turn (radians) to where it let them go.
static func _dump_cans(model: Node3D, fill: Array[int], since: float, then: Transform3D, stay: Transform3D, t: float, load: float, filled: int, spill: float, junk: Vector2i) -> void:
	var drum := model.get_node(^"Drum") as Node3D
	var down: Vector3 = then.basis.inverse() * Vector3.DOWN
	if t >= 0.0 and load < 9.0 and since > DUMP_TIME + 0.2:
		return  # the new ones are on their way
	for k: int in CANS:
		var can := model.get_node("Can%d" % k) as MeshInstance3D
		var spare: bool = fill[k] == SPARE and load < 9.0
		if not spare and (fill[k] != FIRED or k == filled):
			continue
		var s: float = since - 0.025 * float((k * 5) % CANS)
		var turned: float = drum.rotation.z + (spill if s > 0.0 else 0.0)
		var a: float = PI / 6.0 + float(k) * DRUM_STEP + turned
		can.visible = s < DUMP_TIME and not spare
		can.position = drum.position + Vector3(cos(a) * CHAMBER_R, sin(a) * CHAMBER_R, CAN_SEAT)
		can.rotation = Vector3(0.0, 0.0, turned)
		_whole(model, can, s > 0.0)
		can.set_instance_shader_parameter(&"soot", 1.0)
		var slot: int = _spare_slot(k)
		var upright := Transform3D(Basis(Vector3.BACK, _upright(slot)), Vector3.ZERO)
		if s <= 0.0:
			if spare:
				_show_junk(model, slot, junk, can.transform * upright, _poked((model.get_node(^"Crane") as Node3D).rotation.z / DRUM_SWING))
			continue
		var slide: float = 0.5 * s + 4.0 * s * s  # along the pipe, then free
		var free: float = maxf(s - 0.1, 0.0)
		can.position += Vector3(0.0, 0.0, minf(slide, 0.09) + 0.5 * free) + down * (4.9 * free * free + 0.7 * free) + Vector3(cos(a), sin(a), 0.0) * 0.12 * free
		can.rotation += Vector3(-9.0 - float(k), 3.0 * cos(a), 0.0) * free
		can.transform = can.transform.interpolate_with(stay * can.transform, smoothstep(0.0, 0.08, free))
		if spare:
			_show_junk(model, slot, junk if s < DUMP_TIME else Vector2i(-1, -1), can.transform * upright, 1.0)


## The can (Can0.., its seat in the drum) of the chamber that fires `chamber`th (0 the first; the last
## SPARES of them never do).
static func can_of(chamber: int) -> int:
	return posmod(1 - chamber, CANS)


## Which of the two finds sits in can `k`'s seat (0 or 1), or -1.
static func _spare_slot(k: int) -> int:
	return maxi(posmod(1 - k, CANS) - MAG, -1)


## How a find is turned in its chamber (radians): its face upright for you when a fresh drum hangs open.
static func _upright(slot: int) -> float:
	return JUNK_TILT[maxi(slot, 0)] - DRUM_STEP * DRUM_SHOWN - DRUM_SWING


## How far the finds stick out (0..1) with the drum hanging `out` (0..1) of the gun; 0: level with its back.
static func _poked(out: float) -> float:
	return smoothstep(JUNK_OUT.x, JUNK_OUT.y, out)


## Puts the finds in the two spare chambers of the drum, `out` of them (_poked).
static func _seat_junk(model: Node3D, drum: Node3D, out: float, junk: Vector2i) -> void:
	for slot: int in SPARES:
		var a: float = PI / 6.0 + float(can_of(MAG + slot)) * DRUM_STEP + drum.rotation.z
		var at: Vector3 = drum.position + Vector3(cos(a) * CHAMBER_R, sin(a) * CHAMBER_R, CAN_SEAT)
		_show_junk(model, slot, junk, Transform3D(Basis(Vector3.BACK, drum.rotation.z + _upright(slot)), at), out)


## Shows the find `junk` has for `slot` at `at` (-1: none), sticking `out` of its chamber (_poked): pushed
## in (0), it is squeezed thin and level with the drum's back.
static func _show_junk(model: Node3D, slot: int, junk: Vector2i, at: Transform3D, out: float) -> void:
	var holder := model.get_node_or_null("Junk%d" % slot) as Node3D
	if holder == null:
		return
	var item: int = junk[slot]
	holder.visible = item >= 0
	for i: int in JUNK.size():
		(holder.get_node(NodePath(JUNK[i])) as Node3D).visible = i == item
	if item < 0:
		return
	var face: float = (holder.get_node(NodePath(JUNK[item])) as MeshInstance3D).get_aabb().end.z
	var thin: float = lerpf(JUNK_SQUEEZE, 1.0, out)
	var deep: float = (DRUM_HALF - CAN_SEAT - face) * (1.0 - out)
	holder.transform = at * Transform3D(Basis.from_scale(Vector3(thin, thin, 1.0)), Vector3(0.0, 0.0, deep))


## A can in the drum is only its two ends (the pipe hides the rest); out of it, the whole can.
static func _whole(model: Node3D, can: MeshInstance3D, whole: bool) -> void:
	var loose := model.get_node_or_null(^"Round") as MeshInstance3D
	var want: Mesh = loose.mesh if whole and loose != null else can.get_meta(&"seated") as Mesh
	if can.mesh != want:
		can.mesh = want


## What is in each of the launcher's chambers, by its can (Can0..): LOADED, FIRED (the can is still
## there, burnt out), EMPTY or SPARE. `next`: the chamber on top, the next to fire. Of the `missing`
## ones behind it the last `spent` fired still hold their can.
static func chambers(next: int, missing: int, spent: int) -> Array[int]:
	var out: Array[int] = []
	for k: int in CANS:
		var chamber: int = posmod(1 - k, CANS)
		var ago: int = MAG - posmod(chamber - next, MAG)  # shots since it fired, if it has (1: the last one)
		if chamber >= MAG:
			out.append(SPARE)
		elif ago <= mini(spent, missing):
			out.append(FIRED)
		elif ago <= missing:
			out.append(EMPTY)
		else:
			out.append(LOADED)
	return out


## The chamber the next grenade goes into: the one fired first of the `missing`, so the drum only ever
## turns one way.
static func load_chamber(next: int, missing: int) -> int:
	return posmod(next - missing, MAG)


## How many chambers the drum turns on from `chamber` to the next that takes a grenade: past the spare two.
static func drum_steps(chamber: int) -> int:
	return 1 + SPARES if chamber == MAG - 1 else 1


## Seats the launcher's cans in their chambers as `fill` (chambers) says. `filled`: the can a round
## has just gone in for (-1: none).
static func _seat_cans(model: Node3D, drum: Node3D, fill: Array[int], filled: int) -> void:
	for k: int in CANS:
		var can := model.get_node_or_null("Can%d" % k) as MeshInstance3D
		if can == null:
			continue
		var a: float = PI / 6.0 + float(k) * DRUM_STEP + drum.rotation.z
		can.position = drum.position + Vector3(cos(a) * CHAMBER_R, sin(a) * CHAMBER_R, CAN_SEAT)
		can.rotation = Vector3(0.0, 0.0, drum.rotation.z)
		var now: int = LOADED if k == filled else fill[k]
		can.visible = now != EMPTY and now != SPARE
		can.set_instance_shader_parameter(&"soot", 1.0 if now == FIRED else 0.0)
		_whole(model, can, false)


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


## Degrees the gun `id` tips nose-down when aimed (0: level).
static func ads_pitch(id: String) -> float:
	return float(ADS_PITCH.get(id, 0.0))


## The vertical FOV the gun `id` is drawn at when aimed (degrees).
static func ads_fov(id: String) -> float:
	return ADS_FOV.get(id, 100.0)


static func has_scope(model: Node3D) -> bool:
	return model != null and model.get_node_or_null(^"ScopeLens") != null


## How far the launcher's drum has turned (radians) for the round being loaded (`frac` into it): `steps`
## chambers on, clicked round once the grenade is in.
static func drum_load_turn(frac: float, steps: int) -> float:
	return DRUM_STEP * steps * smoothstep(0.55, 0.72, frac) if frac >= 0.0 else 0.0


## The drum's turn `cycle` (time since the shot over the time between shots) after a shot: `steps`
## chambers (drum_steps), eased in and out over the downtime so the player sees it go round, a touch
## past and settled home before the next shot can go.
static func drum_shot_turn(cycle: float, steps: int = 1) -> float:
	var whole: float = DRUM_STEP * steps
	if cycle >= DRUM_TURN_HOME:
		return whole
	var past: float = whole + DRUM_STEP * 0.04
	if cycle <= DRUM_TURN_PAST:
		return past * smoothstep(DRUM_TURN_FROM, DRUM_TURN_PAST, cycle)
	return lerpf(past, whole, smoothstep(DRUM_TURN_PAST, DRUM_TURN_HOME, cycle))


## Where the quick melee alone puts the gun at `t` (GunAct's "jab"): [meters, radians].
static func jab_at(id: String, t: float) -> Array:
	var out: Array = _sample((JAB[id] as Dictionary)["gun"] as Array, t)
	return [out[0], (out[1] as Vector3) * (PI / 180.0)]


## [position, rotation degrees] of a track at `t`, eased between keys and held at the first and last
## keys (every track starts and ends at rest, or on a reload-only part that is hidden there). No
## track, or t < 0: rest. A key may name how it is reached: &"slam" speeds up into a dead stop (things
## that hit), &"whip" leaves at full speed and settles (things thrown or bouncing back).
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
			if b.size() > 3:
				var u: float = inverse_lerp(float(a[0]), float(b[0]), t)
				x = u * u * u if b[3] == &"slam" else 1.0 - (1.0 - u) * (1.0 - u) * (1.0 - u)
			return [(a[1] as Vector3).lerp(b[1] as Vector3, x), (a[2] as Vector3).lerp(b[2] as Vector3, x)]
	return [Vector3.ZERO, Vector3.ZERO]


static func _scene(id: String, own: bool) -> PackedScene:
	var path: String = PATH % id
	if not own and ResourceLoader.exists(WORLD_PATH % id):
		path = WORLD_PATH % id
	if not _scenes.has(path):
		_scenes[path] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scenes[path] as PackedScene


static var _paints: Dictionary[Material, ShaderMaterial] = {}


## The cartoon material others see a gun's surface in, with `from`'s look (one per source material).
static func paint(from: Material) -> ShaderMaterial:
	if not _paints.has(from):
		var m := ShaderMaterial.new()
		m.shader = PAINT_SHADER
		copy_look(from as BaseMaterial3D, m)
		_paints[from] = m
	return _paints[from]


## Hands an imported material's color, roughness, metal, glow and painted colors to a gun shader.
static func copy_look(base: BaseMaterial3D, m: ShaderMaterial) -> void:
	if base == null:
		return
	m.set_shader_parameter(&"albedo", base.albedo_color)
	m.set_shader_parameter(&"roughness", base.roughness)
	m.set_shader_parameter(&"metallic", base.metallic)
	m.set_shader_parameter(&"steel", 1.0 if base.metallic > 0.0 else 0.0)
	m.set_shader_parameter(&"vertex_paint", base.vertex_color_use_as_albedo)
	if base.emission_enabled:
		m.set_shader_parameter(&"emission", base.emission)
		m.set_shader_parameter(&"emission_energy", base.emission_energy_multiplier)


static func _paint(n: Node) -> void:
	var mi := n as MeshInstance3D
	if mi != null and mi.mesh != null and mi.name != &"Lens":
		for s: int in mi.mesh.get_surface_count():
			mi.set_surface_override_material(s, paint(mi.mesh.surface_get_material(s)))
	for c: Node in n.get_children():
		_paint(c)


static func _no_shadows(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c: Node in n.get_children():
		_no_shadows(c)
