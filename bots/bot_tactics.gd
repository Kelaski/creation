class_name BotTactics
extends Resource
## The choices a bot makes that are not human limits (those are BotSkill): the range each weapon
## wants, when to burst, scope, slide and swing, and when each ability is worth pressing
## (docs/decisions/2026-12-10-lobby-bots.md). One set for every level. These are the numbers the
## self-play trainer tunes (tools/bots/train_tactics.py): each has a range it may move in, so
## training can never push a bot outside what a person could choose to do.

## name -> [lowest, highest] the trainer may set (anything not listed is not trained).
const BOUNDS: Dictionary[String, Array] = {
	"range_ar": [6.0, 26.0], "range_shotgun": [2.5, 10.0], "range_sniper": [14.0, 45.0], "range_gl": [7.0, 24.0],
	"hold_far": [1.05, 1.8], "hold_near": [0.3, 0.9], "rush_side": [0.0, 0.8],
	"strafe_min": [0.15, 0.8], "strafe_max": [0.6, 2.0],
	"burst_range": [10.0, 35.0], "burst_min": [2.0, 7.0], "burst_max": [5.0, 14.0],
	"scope_range": [3.0, 14.0], "rifle_ads_range": [10.0, 40.0], "shotgun_max": [8.0, 22.0],
	"bat_swing_range": [2.4, 5.0], "bat_carry": [0.2, 0.6], "bat_pass": [2.5, 8.0], "bat_dash_run": [4.0, 14.0],
	"bat_min_swing_speed": [0.0, 12.0], "bat_reset_range": [3.5, 18.0], "bat_far_dash": [0.5, 1.6],
	"slide_straight": [5.0, 16.0],
	"vs_bat_range": [6.0, 18.0], "vs_shotgun_range": [10.0, 24.0], "vs_sniper_range": [5.0, 16.0],
	"retreat_hp": [0.1, 0.5], "retreat_range": [5.0, 20.0], "suppress_time": [0.3, 1.6],
	"warp_gap_min": [4.0, 10.0], "warp_gap_max": [11.0, 22.0], "warp_travel": [9.0, 20.0],
	"bubble_hurt_window": [0.4, 2.0], "bubble_hp": [0.4, 1.0], "hider_lead_range": [20.0, 60.0],
	"uav_stale": [1.0, 5.0], "rocket_range": [10.0, 35.0],
	"grapple_min": [8.0, 16.0], "grapple_pull_min": [5.0, 12.0], "grapple_pull_max": [16.0, 26.0],
	"phantom_near": [8.0, 22.0], "phantom_detour": [1.3, 3.0],
}

@export_group("Ranges (m)")
@export var range_ar: float = 15.0
@export var range_shotgun: float = 6.0
@export var range_sniper: float = 32.0
@export var range_gl: float = 14.0
## Closes in when further than its range times this; backs off when nearer than its range times hold_near.
@export var hold_far: float = 1.25
@export var hold_near: float = 0.6
## How much of the side-to-side strafe a rushing bot keeps.
@export var rush_side: float = 0.35
## A strafe lasts between these (s), before the skill's evasion scales it.
@export var strafe_min: float = 0.3
@export var strafe_max: float = 1.1

@export_group("Weapons")
## The rifle fires in bursts beyond this (m), of burst_min to burst_max shots.
@export var burst_range: float = 20.0
@export var burst_min: float = 4.0
@export var burst_max: float = 9.0
## The sniper scopes beyond this (m); the rifle aims down its sight beyond rifle_ads_range.
@export var scope_range: float = 7.0
@export var rifle_ads_range: float = 22.0
## The shotgun holds its fire beyond this (m).
@export var shotgun_max: float = 17.0
## The bat swings when the target is this close (m), plus bat_carry s of its speed after the dash.
@export var bat_swing_range: float = 3.4
@export var bat_carry: float = 0.38
## A bat bot this close at speed runs on past its target (m).
@export var bat_pass: float = 4.5
## In a fight the bat holds its swing until it moves this fast (m/s): the swing's dash then lands
## it at hitting speed. 0: swings whenever in range.
@export var bat_min_swing_speed: float = 0.0
## Between swings a bat bot runs out to this far from its target (m) for the run-up back in.
@export var bat_reset_range: float = 3.5
## From far off the bat swings as a dash at a target further than the ground it covers before
## the next swing is ready, times this (1: it arrives just as the swing is ready again).
@export var bat_far_dash: float = 0.8
## A straight of route this long (m) is worth a bat swing's dash.
@export var bat_dash_run: float = 6.0
## A straight of route this long (m) is worth a slide.
@export var slide_straight: float = 9.0

@export_group("Counters")
## Against a bat: stay at least this far (m). Against a shotgun: this far. Against a sniper: get within this.
@export var vs_bat_range: float = 10.0
@export var vs_shotgun_range: float = 16.0
@export var vs_sniper_range: float = 10.0
## Below this share of health a bot that plays the counter backs off, by this much more range (m).
@export var retreat_hp: float = 0.3
@export var retreat_range: float = 12.0
## Seconds it keeps firing at where a lost target went.
@export var suppress_time: float = 0.8

@export_group("Abilities")
@export var warp_gap_min: float = 7.0
@export var warp_gap_max: float = 16.0
@export var warp_travel: float = 13.0
## Bubble: within this long of being hurt (s), in a fight or under this share of health.
@export var bubble_hurt_window: float = 1.2
@export var bubble_hp: float = 0.7
## Hider: cloaks with a lead on an enemy within this (m).
@export var hider_lead_range: float = 45.0
## UAV: scans when its freshest lead is older than this (s).
@export var uav_stale: float = 2.5
## Rocket Jump: out of a fight it is losing within this range (m).
@export var rocket_range: float = 25.0
@export var grapple_min: float = 10.0
## Grapple: hooks a target between these (m) with a close-range weapon.
@export var grapple_pull_min: float = 8.0
@export var grapple_pull_max: float = 24.0
@export var phantom_near: float = 16.0
@export var phantom_detour: float = 1.8


## The range `weapon_id` wants (m).
func want_range(weapon_id: String) -> float:
	match weapon_id:
		"ar":
			return range_ar
		"shotgun":
			return range_shotgun
		"sniper":
			return range_sniper
		"gl":
			return range_gl
		"bat":
			return 0.0
	return 12.0


## These tactics with the values of `over` (name -> number) put in, each kept inside its bounds.
func with_values(over: Dictionary) -> BotTactics:
	var out: BotTactics = duplicate() as BotTactics
	for key: String in over:
		if BOUNDS.has(key):
			out.set(key, clampf(float(over[key]), float(BOUNDS[key][0]), float(BOUNDS[key][1])))
	return out


## Every trained value, by name.
func values() -> Dictionary[String, float]:
	var out: Dictionary[String, float] = {}
	for key: String in BOUNDS:
		out[key] = float(get(key))
	return out
