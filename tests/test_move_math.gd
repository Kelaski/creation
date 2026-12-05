@tool
extends McpTestSuite
## MoveMath: TagRush's movement formulas, checked against values worked out by hand.

const DT: float = 1.0 / 60.0

var _t: MoveTuning


func suite_name() -> String:
	return "move_math"


func setup() -> void:
	_t = MoveTuning.new()


func _approx(actual: float, expected: float, msg: String, eps: float = 0.001) -> void:
	assert_true(absf(actual - expected) <= eps, "%s: got %f, expected %f" % [msg, actual, expected])


func test_tuning_keeps_tagrush_values() -> void:
	_approx(_t.walk, 5.0, "walk")
	_approx(_t.sprint, 7.4, "sprint")
	_approx(_t.air_accel, 19.2, "air_accel")
	_approx(_t.air_strafe_accel, 40.0, "air_strafe_accel")
	_approx(_t.speed_cap, 30.0, "speed_cap")
	_approx(_t.jump_v, 6.4, "jump_v")
	_approx(_t.gravity, 16.0, "gravity")
	_approx(_t.wallrun_speed, 10.5, "wallrun_speed")
	_approx(_t.slide_boost, 3.6, "slide_boost")
	_approx(_t.door_slam_speed, 4.0, "door_slam_speed")
	_approx(_t.radius, 0.334, "radius")
	_approx(_t.stand_h, 1.584, "stand_h")
	_approx(_t.bounce_v(), 6.4 * 1.4142, "bounce_v")
	assert_eq(_t.walljump_free, 3, "walljump_free")
	assert_eq(_t.mantle_reach.size(), 2, "mantle_reach size")


func test_air_strafe_below_run_speed_accelerates() -> void:
	var out: Vector3 = MoveMath.air_strafe(Vector3.ZERO, Vector3.FORWARD, Vector3.ZERO, 7.4, 1.0, 1.0, 1.0, _t, DT)
	_approx(out.length(), 19.2 / 60.0, "speed after one tick")


func test_air_strafe_straight_on_adds_nothing() -> void:
	var hvel := Vector3(0, 0, -10)
	var out: Vector3 = MoveMath.air_strafe(hvel, Vector3(0, 0, -1), Vector3.ZERO, 7.4, 1.0, 1.0, 1.0, _t, DT)
	assert_eq(out, hvel, "pushing straight on above run speed")


func test_air_strafe_sideways_gains_speed() -> void:
	var hvel := Vector3(10, 0, 0)
	var side := Vector3(0, 0, -1)
	var out: Vector3 = MoveMath.air_strafe(hvel, side, side, 7.4, 1.0, 1.0, 1.0, _t, DT)
	assert_gt(out.length(), 10.0, "strafing gains speed")


func test_air_strafe_capped_at_limit() -> void:
	var side := Vector3(0, 0, -1)
	var out: Vector3 = MoveMath.air_strafe(Vector3(17, 0, 0), side, side, 7.4, 1.0, 1.0, 1.0, _t, DT)
	assert_true(out.length() <= 17.0001, "capped at AIR_SPEED_LIMIT, got %f" % out.length())


func test_landing_bonus() -> void:
	_approx(MoveMath.landing_bonus(7.0, _t), 0.0, "at the threshold")
	_approx(MoveMath.landing_bonus(11.0, _t), 1.8, "4 m/s over x 0.45")


func test_wall_fatigue() -> void:
	for jumps: int in [0, 1, 2, 3]:
		_approx(MoveMath.wall_fatigue(jumps, 3, _t), 1.0, "free kick %d" % jumps)
	_approx(MoveMath.wall_fatigue(4, 3, _t), 0.75, "4th")
	_approx(MoveMath.wall_fatigue(5, 3, _t), 0.5625, "5th")


func test_fatigue_gravity() -> void:
	_approx(MoveMath.fatigue_gravity(3, 3, _t), 1.0, "free")
	_approx(MoveMath.fatigue_gravity(4, 3, _t), 1.5, "one extra")
	_approx(MoveMath.fatigue_gravity(50, 3, _t), 6.0, "capped")


func test_slide_boost_never_slows() -> void:
	_approx(MoveMath.slide_boosted_speed(25.0, 1.0, 0.0, _t), 25.0, "fast entry kept")
	_approx(MoveMath.slide_boosted_speed(6.0, 1.0, 0.0, _t), 9.6, "boosted")
	_approx(MoveMath.slide_boosted_speed(18.0, 1.0, 0.0, _t), 20.0, "boost tops out at max slide speed")
