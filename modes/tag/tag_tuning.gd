@tool
class_name TagTuning
extends Resource
## Tag mode's numbers (TagRush's, from its game_state.gd and game_damage.gd). The values in use
## are in res://modes/tag/tag_tuning.tres: open it in Godot and edit them in the Inspector.

@export_group("Round")
## Seconds on the clock when the tag is first picked up. Pickup bonuses never raise it above this.
@export var round_time: float = 120.0
## Round wins that take the match.
@export var rounds_to_win: int = 3
## The countdown before a round, in seconds. Players are frozen for it.
@export var preround_time: float = 3.0
## Seconds between a round win and the next round.
@export var round_end_time: float = 6.0
## Seconds between a match win and the next match.
@export var match_end_time: float = 10.0

@export_group("Respawn")
## Seconds dead before respawning.
@export var respawn_time: float = 6.0
## Extra seconds for the team whose player is carrying the tag.
@export var holder_respawn_penalty: float = 1.0

## No respawn lands within this many meters of the tag, held or on the ground, when the map
## leaves anywhere else (docs/decisions/2026-12-10-spawn-anywhere.md).
@export var respawn_tag_clear: float = 40.0

@export_group("Tag pickup")
## How close (m, flat distance) a player must be to pick the tag up.
@export var pickup_radius: float = 1.7
## How far above or below the tag (m) a player can be and still pick it up.
@export var pickup_height: float = 2.2
## Seconds added to the clock when the other team picks up a dropped tag.
@export var enemy_pickup_bonus: float = 10.0
## Seconds added to the clock when the team that dropped the tag picks it back up.
@export var team_pickup_bonus: float = 15.0
## Seconds taken off the clock when the runner gets a kill.
@export var runner_kill_reward: float = 5.0

@export_group("Runner highlight")
## In the last this many seconds of a held tag, the runner shows through walls to everyone.
@export var highlight_time: float = 15.0

@export_group("Round spawns")
## The two teams' zones may differ by this much (m) in distance to the tag.
@export var even_distance_tolerance: float = 10.0
## How many zone/spot picks to try before taking the best so far.
@export var spawn_tries: int = 300
