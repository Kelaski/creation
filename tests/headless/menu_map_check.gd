extends Node
## The live map behind the menus (MenuMap): its camera path, its fades, that it is off in headless
## runs and around a match, and the picture's fit on any screen shape.
##   tests/tools/run_headless.sh menu_map_check

var _failed: int = 0


func _ready() -> void:
	_path()
	await _main()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _path() -> void:
	var loop: float = MenuMap.SPOT_SECONDS * MenuMap.SPOTS.size()
	var last: Transform3D = MenuMap.pose_at(0.0)
	var t: float = 0.05
	while t < loop * 2.0:
		var now: Transform3D = MenuMap.pose_at(t)
		if now.origin.distance_to(last.origin) > 0.05 or now.basis.z.distance_to(last.basis.z) > 0.05:
			_check(MenuMap.light_at(t) < 0.05, "the camera only jumps in the dark (%.2f s)" % t)
		_check(now.origin.y > 1.5 and Vector2(now.origin.x, now.origin.z).length() < 39.0, "the camera stays in the street (%s)" % now.origin)
		last = now
		t += 0.05
	_check(is_equal_approx(MenuMap.light_at(MenuMap.SPOT_SECONDS * 0.5), 1.0), "fully lit in the middle of a spot")
	for area: Vector2 in [Vector2(1600, 900), Vector2(2867, 1200), Vector2(1200, 900)]:
		var part: Rect2 = MenuBackdrop.cover(Vector2(1920, 1080), area)
		_check(is_equal_approx(part.size.aspect(), area.aspect()) and Rect2(0, 0, 1920, 1080).grow(0.5).encloses(part), "the picture fills %s without stretching (%s)" % [area, part])


func _main() -> void:
	var main := (load("res://ui/main/main.tscn") as PackedScene).instantiate() as Main
	add_child(main)
	for i: int in 5:
		await get_tree().process_frame
	_check(MenuMap.current != null and not MenuMap.current.live() and MenuMap.current.picture() == null, "headless: no map is loaded behind the menus")
	main.free()
	_check(MenuMap.current == null, "it goes with Main")


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
	if not ok or OS.get_environment("CHECK_VERBOSE") == "1":
		print("%s %s" % ["PASS" if ok else "FAIL", what])
