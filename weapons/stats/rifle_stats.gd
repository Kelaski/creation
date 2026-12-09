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


func damage_text() -> String:
	return "%.0f body, %.0f head" % [body, head]
