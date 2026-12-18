class_name AbilityIcon
extends RefCounted
## The active abilities' stencil icons, one drawn by hand each (docs/decisions/2026-12-13-hud-ui-direction.md):
## white SVGs in assets/ui/icons/, tinted when drawn.

const ICONS: Dictionary[String, Texture2D] = {
	"bubble": preload("res://assets/ui/icons/bubble.svg"),
	"grapple": preload("res://assets/ui/icons/grapple.svg"),
	"hider": preload("res://assets/ui/icons/hider.svg"),
	"interlink": preload("res://assets/ui/icons/interlink.svg"),
	"magnet": preload("res://assets/ui/icons/magnet.svg"),
	"phantom": preload("res://assets/ui/icons/phantom.svg"),
	"rocket_jump": preload("res://assets/ui/icons/rocket_jump.svg"),
	"uav": preload("res://assets/ui/icons/uav.svg"),
	"warp": preload("res://assets/ui/icons/warp.svg"),
}


## The icon of an ability id (its .tres file name), or null.
static func of(id: String) -> Texture2D:
	return ICONS.get(id, null)
