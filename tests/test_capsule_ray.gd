@tool
extends McpTestSuite
## CapsuleRay: the ray-versus-capsule maths behind lag compensation.

const R: float = 0.38
const H: float = 1.8


func suite_name() -> String:
	return "capsule_ray"


func _approx(actual: float, expected: float, msg: String, eps: float = 0.001) -> void:
	assert_true(absf(actual - expected) <= eps, "%s: got %f, expected %f" % [msg, actual, expected])


func test_side_hit() -> void:
	_approx(CapsuleRay.hit(Vector3(0, 1, 10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0), 10.0 - R, "side entry")


func test_miss_beside() -> void:
	assert_true(CapsuleRay.hit(Vector3(0.5, 1, 10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0) < 0.0, "passes beside")


func test_max_dist() -> void:
	assert_true(CapsuleRay.hit(Vector3(0, 1, 10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 5.0) < 0.0, "too far")


func test_top_cap() -> void:
	# straight down onto the top: enters at the top of the cap (height 1.8)
	_approx(CapsuleRay.hit(Vector3(0, 5, 0), Vector3.DOWN, Vector3.ZERO, H, R, 50.0), 5.0 - H, "top cap")


func test_above_and_below() -> void:
	assert_true(CapsuleRay.hit(Vector3(0, 2.5, 10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0) < 0.0, "over the head")
	assert_true(CapsuleRay.hit(Vector3(0, -0.2, 10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0) < 0.0, "under the feet")


func test_inside_and_behind() -> void:
	_approx(CapsuleRay.hit(Vector3(0, 1, 0), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0), 0.0, "starts inside")
	assert_true(CapsuleRay.hit(Vector3(0, 1, -10), Vector3(0, 0, -1), Vector3.ZERO, H, R, 50.0) < 0.0, "pointing away")


func test_nearest_point() -> void:
	var p: Vector3 = CapsuleRay.nearest_point(Vector3(5, 1, 0), Vector3.ZERO, H, R)
	_approx(p.x, R, "surface x")
	_approx(p.y, 1.0, "surface y")
