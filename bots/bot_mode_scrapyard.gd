class_name BotModeScrapyard
extends BotMode
## Scrapyard for bots: the enemies are the swarm's robots, everyone else is a teammate
## (docs/decisions/2026-12-12-scrapyard-training.md). Host only.

var swarm: RobotSwarm


func _init(with_swarm: RobotSwarm) -> void:
	swarm = with_swarm


func robots() -> Array[Robot]:
	return swarm.robots() if swarm != null and is_instance_valid(swarm) else ([] as Array[Robot])
