@tool
class_name ReloaderAbility
extends Ability
## Kills reload the gun. (TagRush's Reloader addon.) Its `cd` (Ability.cd, set in the .tres): after
## it refills, the next kill within this long doesn't. 0 since keter's playtest (2026-12-10): every
## kill reloads.


func describe() -> String:
	if cd <= 0.0:
		return "Kills reload your weapon instantly."
	return "Kills reload your weapon instantly. %.0fs cooldown." % cd


## Refills the magazine and cancels any reload or re-chamber, so you can fire again straight away.
func on_kill(slots: AbilitySlots, input: PlayerInput) -> void:
	if slots.weapon == null or slots.weapon.weapon_id == "bat" or slots.passive_cd > 0.0:
		return
	slots.passive_cd = cd
	slots.weapon.refill_on_kill(input.fire_held)
