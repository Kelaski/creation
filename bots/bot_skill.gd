class_name BotSkill
extends Resource
## One difficulty level's human limits (docs/decisions/2026-12-10-lobby-bots.md): the same brain
## plays every level, held back by these. "Hard" is tuned to the player's own clips
## (tools/bots/clip_stats.json): it never turns faster or reacts sooner than a strong person.

@export_group("Seeing")
## Seconds an enemy must be in view before the bot reacts to it (less when it is close and
## dead ahead, more at the edge of view).
@export var reaction_time: float = 0.3
## Half the bot's field of view across, in degrees. Enemies outside it are only noticed up close,
## by sound, or when they hurt the bot.
@export var view_half_deg: float = 60.0
## How far it hears gunfire (m).
@export var hearing: float = 35.0
## Seconds it remembers where a lost enemy was.
@export var memory: float = 4.0
## A cloaked (Hider) enemy is made out at most this far away, at full opacity scale (m per 10%
## opacity): at 10% opacity that is this distance, at 5% half of it.
@export var cloak_sight: float = 5.0

@export_group("Aim")
## What the bot aims at is the target as it was this long ago (s), extrapolated by `lead`.
@export var aim_delay: float = 0.13
## How well it leads a moving target across that delay (0 none .. 1 fully).
@export var lead: float = 0.7
## Flick durations are the clips' (0.05 s + 0.0037 s per degree) times this.
@export var flick_scale: float = 1.3
## Tracking smoothing time (s): lower follows tighter.
@export var track_time: float = 0.09
## Fastest turn, degrees per second (the clips' flick peaks: p90 815, p99 1680).
@export var max_turn: float = 700.0
## Aim wander around the target, degrees (one standard deviation, slow drift, not jitter).
@export var wander_deg: float = 1.6
## Extra wander per 100 degrees/second of the target's motion across the view.
@export var wander_per_speed: float = 0.6
## A flick lands off by this share of its size, then corrects.
@export var flick_error: float = 0.08
## Share of shots aimed at the head rather than the chest.
@export var head_share: float = 0.3

@export_group("Shooting")
## Fires when the aim is within this many target-widths of the target (1: on the body).
@export var fire_window: float = 1.2
## Seconds between deciding to fire and the trigger going down (and to stop).
@export var trigger_delay: float = 0.09

@export_group("Movement")
## How much it strafes, jumps and slides in a fight (0 stands and shoots .. 1 always moving).
@export var evasion: float = 0.6
## Chance per second to jump while fighting.
@export var fight_jump_rate: float = 0.25
## Uses slides and slide hops to travel.
@export var slides: bool = true

@export_group("Abilities")
## Chance it uses its ability when the moment for it comes (per decision, about twice a second).
@export var ability_use: float = 0.6
## Chance it plays the known counter to what the enemy is doing (Bubble, Hider, a sniper...).
@export var counter_use: float = 0.6
