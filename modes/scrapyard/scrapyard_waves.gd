class_name ScrapyardWaves
extends Resource
## Scrapyard's wave sizes and mixes (docs/decisions/2026-12-07-scrapyard-mode.md, "Pacing" and the
## build run's "Robots alive at once"): wave 1 has `first` robots for one player, each later wave
## `per_wave` more, and each extra player adds `per_player` of that. Runners join from
## `runner_from` and are a third of each wave from `tricks_from`; heavies join from `heavy_from`, a
## growing share. Later robots are tougher.
## Every number is a starting estimate, to be tuned from playtests.

@export var first: int = 6
@export var per_wave: int = 3
## Each player past the first adds this share of the solo wave.
@export var per_player: float = 0.5
@export var runner_from: int = 2
@export var runner_share: float = 0.15
## From this wave on, runners sneak and sidestep, and are this share of the wave.
@export var tricks_from: int = 3
@export var tricks_share: float = 0.33
@export var heavy_from: int = 3
@export var heavy_share: float = 0.08
@export var heavy_share_max: float = 0.25
## Robot health grows this much per wave past the first (x1.0 in wave 1).
@export var hp_per_wave: float = 0.08


## How many robots wave `wave` has for `players` players.
func size(wave: int, players: int) -> int:
	var solo: int = first + per_wave * maxi(wave - 1, 0)
	return roundi(solo * (1.0 + per_player * maxi(players - 1, 0)))


## Robot health multiplier in wave `wave`.
func hp_mult(wave: int) -> float:
	return 1.0 + hp_per_wave * maxi(wave - 1, 0)


## The kinds in wave `wave` for `players` players, in spawn order, shuffled by `seed_value`.
func mix(wave: int, players: int, seed_value: int) -> Array[StringName]:
	var n: int = size(wave, players)
	var runners: int = 0
	var heavies: int = 0
	if wave >= runner_from:
		runners = roundi(n * (tricks_share if wave >= tricks_from else runner_share))
	if wave >= heavy_from:
		heavies = maxi(roundi(n * minf(heavy_share + 0.03 * (wave - heavy_from), heavy_share_max)), 1)
	var out: Array[StringName] = []
	for i: int in n:
		out.append(&"runner" if i < runners else (&"heavy" if i < runners + heavies else &"standard"))
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash([wave, players, seed_value])
	for i: int in range(out.size() - 1, 0, -1):
		var j: int = rng.randi_range(0, i)
		var t: StringName = out[i]
		out[i] = out[j]
		out[j] = t
	return out
