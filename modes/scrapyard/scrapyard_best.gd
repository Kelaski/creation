class_name ScrapyardBest
extends RefCounted
## The best Scrapyard wave reached on this computer (docs/decisions/2026-12-07-scrapyard-mode.md:
## best wave saved locally), one per difficulty (2026-12-12-scrapyard-training.md). Headless games (servers, checks) save nothing: path() is "" there.

const FILE: String = "user://scrapyard.cfg"


## Where the best wave is kept; "" on a headless game.
static func path() -> String:
	return "" if DisplayServer.get_name() == "headless" else FILE


## The key a level's best is kept under: Normal's is the one from before there were levels.
static func _key(level: String) -> String:
	return "wave" if level == ScrapyardLevel.DEFAULT else "wave_" + level


## The best wave so far on `level` (0 for none, or headless).
static func best(level: String = ScrapyardLevel.DEFAULT, file: String = path()) -> int:
	var f: String = file
	if f == "":
		return 0
	var cfg: ConfigFile = ConfigFile.new()
	if cfg.load(f) != OK:
		return 0
	return int(cfg.get_value("best", _key(level), 0))


## Saves `wave` if it beats the level's best. True when it is a new best.
static func record(wave: int, level: String = ScrapyardLevel.DEFAULT, file: String = path()) -> bool:
	var f: String = file
	if f == "" or wave <= best(level, f):
		return false
	var cfg: ConfigFile = ConfigFile.new()
	cfg.load(f)
	cfg.set_value("best", _key(level), wave)
	return cfg.save(f) == OK
