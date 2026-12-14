class_name KitResupply
extends RefCounted
## Host: gives living players the loadout they picked, where they stand (Scrapyard's breaks, all of
## Training). Each pick is sent once: nothing more goes out until that one has landed.

## Loadouts sent so far (the checks).
var sends: int = 0

var _due: Dictionary[int, int] = {}  ## peer -> the tick a sent loadout lands on


## Notes a loadout sent to `id` some other way (a round's refill), landing on `tick`.
func note_sent(id: int, tick: int) -> void:
	_due[id] = tick


## Every living player whose picked loadout differs from theirs gets it.
func step(combat: Combat) -> void:
	var now: int = int(combat.now_tick.call())
	for id: int in combat.player_ids():
		if _due.has(id) and now <= _due[id] + 1:
			continue
		_due.erase(id)
		var p: Player = combat.player_of(id)
		if p == null or not combat.is_alive(p) or combat.loadout_change_of(id).is_empty():
			continue
		var tick: int = now + Combat.respawn_lead()
		combat.resupply(id, tick, "kit@%d" % tick)
		_due[id] = tick
		sends += 1
