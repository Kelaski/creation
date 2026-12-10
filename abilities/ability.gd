@tool
class_name Ability
extends Resource
## One ability: its numbers and what it does, ported from TagRush's Addon (scripts/addons/addon.gd),
## keeping only the movement hooks. Each ability is a script in abilities/ and a .tres to edit in
## the Inspector. Abilities hold no state of their own: anything that changes during a match
## lives in AbilitySlots or Motor, which netfox saves and rewinds.

@export var display_name: String = ""
## Active abilities have a key (Use Ability); passive ones are always on.
@export var is_active: bool = false
## Cooldown after use, in seconds (active abilities).
@export var cd: float = 0.0


## Text for the loadout screen, built from the numbers.
func describe() -> String:
	return ""


# ---- Active abilities

## The key was pressed while off cooldown. True if the ability did something.
func use(_slots: AbilitySlots, _motor: Motor) -> bool:
	return false


## The key was pressed while it's running: true if that switched it off.
func switch_off(_slots: AbilitySlots, _motor: Motor) -> bool:
	return false


## Runs every tick, after the slots' cooldowns count down.
func tick(_slots: AbilitySlots, _motor: Motor, _input: PlayerInput, _delta: float) -> void:
	pass


## True while the ability is running and its cooldown only starts when it ends
## (AbilitySlots.start_cooldown).
func cools_after(_slots: AbilitySlots) -> bool:
	return false


## How far through its duration a running ability is (0 just used .. 1 about to end), or -1 when
## it isn't running or has no duration. The HUD fills the slot with it; the cooldown starts after.
func duration_fraction(_slots: AbilitySlots) -> float:
	return -1.0


## Upward speed for a jump: v unless the ability changes it (Rocket Jump).
func jump_speed(v: float, _slots: AbilitySlots, _motor: Motor) -> float:
	return v


# ---- Passive abilities

func speed_mult(_motor: Motor) -> float:
	return 1.0


func gravity_mult() -> float:
	return 1.0


## Air control below running speed (steering with A and D).
func air_accel_mult() -> float:
	return 1.0


## Air strafing while turning the camera.
func air_strafe_mult() -> float:
	return 1.0


func speed_cap_bonus() -> float:
	return 0.0


func extra_wall_jumps() -> int:
	return 0


## Reload time multiplier for a weapon (TagRush Addon.reload_mult, which is given the player; here the slots).
func reload_mult(_slots: AbilitySlots, _weapon_id: String) -> float:
	return 1.0


## Re-chamber time multiplier for a weapon in Weapons.RECHAMBER (TagRush Addon.rechamber_mult).
func rechamber_mult(_weapon_id: String) -> float:
	return 1.0


## The player with this ability got a kill. Runs inside the killer's tick (rewound state only), when
## the host's kill bonus request comes due; `input` is that tick's. (TagRush Addon.on_kill.)
func on_kill(_slots: AbilitySlots, _input: PlayerInput) -> void:
	pass


## Extra max health (TagRush Addon.bonus_hp, Juggernaut).
func bonus_hp() -> float:
	return 0.0


## Headshot damage multiplier (TagRush Addon.head_mult).
func head_mult() -> float:
	return 1.0


## Damage taken from blasts multiplier (TagRush Addon.blast_mult).
func blast_mult() -> float:
	return 1.0


## Extra seconds before health regenerates, given kills this life (TagRush Addon.regen_delay).
func regen_delay(_kills: int) -> float:
	return 0.0


## A jump pressed in the air with no wall or coyote time: true if this used it (Double Jump).
func try_air_jump(_slots: AbilitySlots, _motor: Motor) -> bool:
	return false


## Support abilities (TagRush Addons.ACTIVE.Support: UAV, Magnet, Interlink) keep their cooldown
## through death; it only counts down while alive.
func is_support() -> bool:
	return false


## True if using this ability ends spawn protection (TagRush: Grapple and Warp move you).
func use_ends_protection() -> bool:
	return false


## The living teammate nearest `me`'s crosshair, within `cone_deg` of it, `reach` of the eye and
## in sight, or null (TagRush _aimed_teammate: Magnet and Interlink).
static func aimed_teammate(me: Player, motor: Motor, reach: float, cone_deg: float) -> Player:
	var best: Player = null
	var best_angle: float = deg_to_rad(cone_deg)
	var eye: Vector3 = motor.eye_position()
	var aim: Vector3 = motor.aim_dir()
	for node: Node in me.get_tree().get_nodes_in_group(Player.GROUP):
		var p := node as Player
		if p == null or p == me or p.team != me.team or not p.life.alive:
			continue
		var to: Vector3 = p.global_position + Vector3(0, 1.1, 0) - eye
		var angle: float = aim.angle_to(to)
		if to.length() <= reach and angle < best_angle and not motor.probe().ray_hits(eye, to):
			best = p
			best_angle = angle
	return best
