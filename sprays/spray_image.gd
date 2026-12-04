class_name SprayImage
extends RefCounted
## A spray picture (docs/decisions/2026-12-03-sprays.md): any image the player picks, center-cropped
## to a square, scaled to SIZE x SIZE and kept as lossy WebP under MAX_BYTES, in `save_path()`.
## Everything that arrives over the network goes through `decode`, which refuses anything else.

const SIZE: int = 256
const MAX_BYTES: int = 65536
const SAVE_PATH: String = "user://spray.webp"
const QUALITIES: Array[float] = [0.8, 0.6, 0.4, 0.25]

## Checks point this somewhere of their own; "" means the default.
static var path_override: String = ""


## Where the player's spray is kept: SAVE_PATH, or "" (nowhere) in headless runs.
static func save_path() -> String:
	if path_override != "":
		return path_override
	return "" if DisplayServer.get_name() == "headless" else SAVE_PATH


## `src` center-cropped to a square and scaled to SIZE x SIZE, RGBA8.
static func prepare(src: Image) -> Image:
	var img: Image = src.duplicate() as Image
	if img.is_compressed():
		img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	var side: int = mini(img.get_width(), img.get_height())
	var crop: Image = img.get_region(Rect2i((img.get_width() - side) / 2, (img.get_height() - side) / 2, side, side))
	crop.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
	return crop


## WebP bytes of a prepared image, at the best quality that fits MAX_BYTES (empty if none does).
static func encode(img: Image) -> PackedByteArray:
	for q: float in QUALITIES:
		var b: PackedByteArray = img.save_webp_to_buffer(true, q)
		if not b.is_empty() and b.size() <= MAX_BYTES:
			return b
	return PackedByteArray()


## The image in `bytes`, or null unless it is a WebP of exactly SIZE x SIZE under MAX_BYTES.
static func decode(bytes: PackedByteArray) -> Image:
	if bytes.is_empty() or bytes.size() > MAX_BYTES:
		return null
	var img := Image.new()
	if img.load_webp_from_buffer(bytes) != OK or img.get_width() != SIZE or img.get_height() != SIZE:
		return null
	return img


## Reads an image file the player picked, prepares it and saves it as the spray. OK, or the error.
static func import_file(file_path: String) -> Error:
	var src: Image = Image.load_from_file(file_path)
	if src == null or src.is_empty():
		return ERR_FILE_UNRECOGNIZED
	var bytes: PackedByteArray = encode(prepare(src))
	if bytes.is_empty():
		return ERR_OUT_OF_MEMORY
	return save_bytes(bytes)


static func save_bytes(bytes: PackedByteArray) -> Error:
	var path: String = save_path()
	if path == "":
		return ERR_UNAVAILABLE
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return FileAccess.get_open_error()
	f.store_buffer(bytes)
	return OK


## The saved spray's bytes, or empty when there is none (or it is not a valid spray).
static func load_saved() -> PackedByteArray:
	var path: String = save_path()
	if path == "" or not FileAccess.file_exists(path):
		return PackedByteArray()
	var bytes: PackedByteArray = FileAccess.get_file_as_bytes(path)
	return bytes if decode(bytes) != null else PackedByteArray()


## A texture for a decoded spray, with mipmaps so it stays clean at a distance.
static func texture(img: Image) -> ImageTexture:
	var copy: Image = img.duplicate() as Image
	copy.generate_mipmaps()
	return ImageTexture.create_from_image(copy)
