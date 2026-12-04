class_name Avatars
extends RefCounted
## Players' Steam profile pictures for the top bar's tiles, by Steam id. texture_for() asks Steam
## once and returns null until the picture arrives (Steam.avatar_loaded), then emits `loaded`.
## Off Steam (local ENet runs, the headless checks) nothing is ever asked: tiles show a coloured
## letter instead (fallback_color, initial). docs/decisions/2026-12-03-ffa-match-flow.md.

## A picture arrived; texture_for(steam_id) has it now.
signal loaded(steam_id: int)

const StartTrace := preload("res://net/start_trace.gd")

## The palette fallback tiles pick from, by peer id.
const FALLBACK_COLORS: Array[Color] = [
	Color("#d9534f"), Color("#f0ad4e"), Color("#5cb85c"), Color("#5bc0de"),
	Color("#428bca"), Color("#9b59b6"), Color("#e67e22"), Color("#1abc9c"),
]

var _fetch: Callable  ## asks Steam for steam_id's picture; null: no Steam
var _textures: Dictionary[int, Texture2D] = {}
var _asked: Dictionary[int, bool] = {}


## `fetch(steam_id)` asks for a picture, answered through on_avatar_loaded. Callable(): never.
func _init(fetch: Callable) -> void:
	_fetch = fetch


## The real one: Steam's medium (64 px) pictures, or one that never asks when Steam isn't up.
static func for_steam(steam: SteamLobbies) -> Avatars:
	if steam == null or not steam.available():
		return Avatars.new(Callable())
	var av := Avatars.new(func(sid: int) -> void: Steam.getPlayerAvatar(Steam.AVATAR_MEDIUM, sid))
	Steam.avatar_loaded.connect(av.on_avatar_loaded)
	return av


## steam_id's picture, or null (none yet, or no Steam). The first call asks Steam for it.
func texture_for(steam_id: int) -> Texture2D:
	if steam_id <= 0:
		return null
	if _textures.has(steam_id):
		return _textures[steam_id]
	if _fetch.is_valid() and not _asked.has(steam_id):
		_asked[steam_id] = true
		StartTrace.mark("asking Steam for an avatar")
		_fetch.call(steam_id)
		StartTrace.mark("asked")
	return null


## Steam.avatar_loaded: `size` px square, RGBA8 `data`. Data that doesn't fit is dropped.
func on_avatar_loaded(steam_id: int, size: int, data: PackedByteArray) -> void:
	if size <= 0 or data.size() != size * size * 4:
		return
	var img := Image.create_from_data(size, size, false, Image.FORMAT_RGBA8, data)
	_textures[steam_id] = ImageTexture.create_from_image(img)
	StartTrace.mark("an avatar arrived")
	loaded.emit(steam_id)


## A fallback tile's colour: the same for a peer id every time.
static func fallback_color(id: int) -> Color:
	return FALLBACK_COLORS[absi(id) % FALLBACK_COLORS.size()]


## A fallback tile's letter: the name's first letter, upper case; "?" for no name.
static func initial(player_name: String) -> String:
	var n: String = player_name.strip_edges()
	return n.left(1).to_upper() if n != "" else "?"
