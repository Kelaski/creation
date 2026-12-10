@tool
class_name RifleStats
extends WeaponStats

## Body damage.
@export var body: float = 0.0
## Head damage.
@export var head: float = 0.0
## Past this distance (m) the far damage below applies.
@export var falloff: float = 0.0
@export var body_far: float = 0.0
@export var head_far: float = 0.0
## Kick (like `kick`) added while fully aimed in; negative steadies the aim. Keep `kick + ads_kick` under `kick`: aiming never kicks more than the hip.
@export var ads_kick: float = 0.0

## Recoil pattern (docs/decisions/2026-12-09-recoil-pattern.md): shot n of a spray kicks the aim by
## pattern[n] * kick * 0.35 degrees (x: sideways, + right; y: up), the last point holding past the end.
## Empty: every shot kicks straight up by `kick`, as other guns do.
@export var pattern: PackedVector2Array = PackedVector2Array()
## Seconds without a shot after which the spray restarts at its first point.
@export var pattern_reset: float = 0.4
## Seconds the camera takes to move through a shot's kick (0 = it jumps there). Keep it under the
## time between shots, so each kick has landed before the next one fires.
@export var pattern_smooth: float = 0.06
## The share of a spray's climb that comes back once it ends.
@export var pattern_return: float = 0.1


func damage_text() -> String:
	return "%.0f body, %.0f head" % [body, head]
