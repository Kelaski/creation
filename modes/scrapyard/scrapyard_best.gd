class_name ScrapyardBest
extends RefCounted
## The best Scrapyard wave reached on this computer (docs/decisions/2026-12-07-scrapyard-mode.md:
## best wave saved locally). Headless games (servers, checks) save nothing: path() is "" there.

const FILE: String = "user://scrapyard.cfg"


## Where the best wave is kept; "" on a headless game.
static func path() -> String:
	return "" if DisplayServer.get_name() == "headless" else FILE


## The best wave so far (0 for none, or headless).
static func best() -> int:
	var f: String = path()
	if f == "":
		return 0
	var cfg: ConfigFile = ConfigFile.new()
	if cfg.load(f) != OK:
		return 0
	return int(cfg.get_value("best", "wave", 0))


## Saves `wave` if it beats the best. True when it is a new best.
static func record(wave: int) -> bool:
	var f: String = path()
	if f == "" or wave <= best():
		return false
	var cfg: ConfigFile = ConfigFile.new()
	cfg.load(f)
	cfg.set_value("best", "wave", wave)
	return cfg.save(f) == OK
