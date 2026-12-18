class_name Bots
extends RefCounted
## Lobby bots (docs/decisions/2026-12-10-lobby-bots.md): a bot is a normal Player on the host whose
## PlayerInput a BotBrain fills each tick. This is the shared vocabulary: the ids bots take, and
## the difficulty levels.

## Bot ids: a small reserved range that is never a real peer (ENet and Steam peer ids are random
## 31-bit numbers; the host is 1). is_bot() is the same on every game, with no roster needed.
const FIRST_ID: int = 101
const MAX_BOTS: int = 15
## Difficulty levels, in the order the lobby shows them.
const LEVELS: Array[String] = ["easy", "medium", "hard"]
const DEFAULT_LEVEL: String = "medium"
const SKILL_DIR: String = "res://bots/skills/"
const NAMES: Array[String] = [
	"Rusty", "Bolt", "Scrap", "Diesel", "Gasket", "Sprocket", "Rivet", "Piston",
	"Clutch", "Socket", "Crank", "Axle", "Flint", "Tinker", "Wrench",
]


static func is_bot(id: int) -> bool:
	return id >= FIRST_ID and id < FIRST_ID + MAX_BOTS


## The name bot `id` goes by ("Rusty", ...).
static func name_of(id: int) -> String:
	return NAMES[(id - FIRST_ID) % NAMES.size()] if is_bot(id) else ""


## The tactics every bot plays by (trained by self-play: tools/bots/train_tactics.py).
const TACTICS_PATH: String = "res://bots/tactics.tres"


static func tactics() -> BotTactics:
	var t: BotTactics = load(TACTICS_PATH) as BotTactics if ResourceLoader.exists(TACTICS_PATH) else null
	return t if t != null else BotTactics.new()


## How every bot fights Scrapyard's robots (trained: tools/bots/train_scrapyard.py).
const ROBOT_TACTICS_PATH: String = "res://bots/robot_tactics.tres"


static func robot_tactics() -> BotRobotTactics:
	var t: BotRobotTactics = load(ROBOT_TACTICS_PATH) as BotRobotTactics if ResourceLoader.exists(ROBOT_TACTICS_PATH) else null
	return t if t != null else BotRobotTactics.new()


static func valid_level(level: String) -> bool:
	return level in LEVELS


## The skill numbers of a level (DEFAULT_LEVEL's for one that doesn't exist).
static func skill(level: String) -> BotSkill:
	var path: String = SKILL_DIR + (level if valid_level(level) else DEFAULT_LEVEL) + ".tres"
	return load(path) as BotSkill
