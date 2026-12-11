extends Node
## Crosshair pictures: the middle of the HUD at 720p, 1080p, 1440p and 4K, each cropped to the same
## share of the screen and blown up to the same size without smoothing, so every pixel shows. One
## sheet per crosshair: four screens side by side. Needs a picture (not --headless):
##   tools/run_background.sh res://tests/tools/crosshair_shots.tscn -- --out=<dir>

const SCREENS: Array[Vector2i] = [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(2560, 1440), Vector2i(3840, 2160)]
const CROP_SHARE: float = 0.1  ## of the screen's height
const TILE: int = 432
const LOOKS: Dictionary = {
	"default": {},
	"cross_dot": {&"crosshair_dot": true, &"crosshair_gap": 3.0, &"crosshair_thickness": 1.5},
	"quad": {&"crosshair_style": Crosshair.Style.STATIC_QUAD, &"crosshair_thickness": 2.5},
	"square_faint": {&"crosshair_style": Crosshair.Style.STATIC_SQUARE, &"crosshair_opacity": 0.5},
	"circle_faint": {&"crosshair_style": Crosshair.Style.STATIC_CIRCLE, &"crosshair_dot": true, &"crosshair_opacity": 0.5},
	"ring": {&"crosshair_ring": true},
	"ring_custom": {&"crosshair_ring": true, &"crosshair_ring_gap": 3.0, &"crosshair_ring_width": 5.0, &"crosshair_ring_empties": true,
			&"crosshair_ring_own_color": true, &"crosshair_ring_color": Color(1, 0.6, 0.1), &"crosshair_ring_opacity": 0.7},
}

var _out: String = "user://crosshair_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	for look: String in LOOKS:
		GameSettings.reset_crosshair()
		for setting: StringName in LOOKS[look]:
			GameSettings.set_value(setting, LOOKS[look][setting])
		var sheet := Image.create_empty((TILE + 8) * SCREENS.size() - 8, TILE, false, Image.FORMAT_RGBA8)
		for i: int in SCREENS.size():
			var img: Image = await _screen(SCREENS[i])
			var side: int = roundi(SCREENS[i].y * CROP_SHARE * 0.5) * 2
			var crop: Image = img.get_region(Rect2i(SCREENS[i] / 2 - Vector2i.ONE * (side / 2), Vector2i.ONE * side))
			crop.convert(Image.FORMAT_RGBA8)
			crop.resize(TILE, TILE, Image.INTERPOLATE_NEAREST)
			sheet.blit_rect(crop, Rect2i(0, 0, TILE, TILE), Vector2i((TILE + 8) * i, 0))
		sheet.save_png(_out.path_join(look + ".png"))
		print("SAVED ", look)
	print("RESULT: PASS")
	get_tree().quit()


## The crosshair (and its ring, when on) on a screen of this size, with the UI scaled as in the game.
func _screen(screen: Vector2i) -> Image:
	var vp := SubViewport.new()
	vp.size = screen
	vp.size_2d_override = Vector2i((Vector2(screen) / GameSettings.ui_scale_for(Vector2(screen), 1.0)).round())
	vp.size_2d_override_stretch = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var bg := ColorRect.new()
	bg.color = Color(0.55, 0.6, 0.66)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	vp.add_child(bg)
	var x := Crosshair.new()
	x.set_anchors_preset(Control.PRESET_FULL_RECT)
	vp.add_child(x)
	var ring := ReloadRing.new()
	ring.crosshair = x
	vp.add_child(ring)
	ring.progress = 0.65
	ring.visible = GameSettings.crosshair_ring
	for i: int in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img: Image = vp.get_texture().get_image()
	vp.free()
	return img
