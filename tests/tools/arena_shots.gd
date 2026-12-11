extends Node
## Screenshots of an arena from fixed cameras, for showing a map pass (needs a real renderer: run
## it on a PC with a GPU, not headless).
##   godot --path . res://tests/tools/arena_shots.tscn -- arena=medium out=C:/some/folder
## only=bank (or only=bank,mall) keeps the shots whose names start with one of those; tod=night picks a time-of-day preset.
## cycle=0,420,620 shoots each shot at those day/night cycle times (seconds into the loop from
## day), as <arena>_<shot>_t<seconds>.jpg, and prints how long each cycle update took.
## Writes <out>/<arena>_<shot>.jpg for every camera in SHOTS[arena] and quits.

const ARENAS: Dictionary = {"small": "res://maps/arena_small_01.tscn", "medium": "res://maps/arena_medium_01.tscn", "large": "res://maps/arena_large_01.tscn"}
## Per arena: shot name -> [camera position, look-at target, fov].
const SHOTS: Dictionary = {
	"large": {
		"overview_south": [Vector3(0, 95, -125), Vector3(0, 0, -5), 55.0],
		"overview_north": [Vector3(0, 95, 125), Vector3(0, 0, 5), 55.0],
		"overview_east": [Vector3(120, 85, 10), Vector3(0, 0, 0), 55.0],
		"top": [Vector3(0, 205, 0.1), Vector3(0, 0, 0), 42.0],
		"office": [Vector3(12, 2, -21), Vector3(40, 13, 0), 80.0],
		"office_west": [Vector3(14, 2, 8), Vector3(36, 11, 0), 85.0],
		"office_north": [Vector3(24, 2, 27), Vector3(42, 11, 10), 85.0],
		"office_east": [Vector3(66, 2, -14), Vector3(50, 12, 2), 85.0],
		"office_under": [Vector3(27.2, 1.7, -12), Vector3(29, 2.4, 8), 90.0],
		"office_lobby": [Vector3(30.2, 1.7, -1), Vector3(40, 1.8, 4), 90.0],
		"office_lifts": [Vector3(36, 1.7, 9.5), Vector3(42, 1.8, 5), 85.0],
		"office_two": [Vector3(28, 5.7, 16), Vector3(34, 5, -6), 90.0],
		"office_two_e": [Vector3(45.4, 5.7, -6.5), Vector3(53, 5, 12), 90.0],
		"office_three": [Vector3(28, 9.7, -14), Vector3(36, 9, 8), 90.0],
		"office_four": [Vector3(30.2, 13.7, 13.8), Vector3(36, 13, -4), 90.0],
		"office_five": [Vector3(52, 17.7, -2), Vector3(44, 17, 13), 90.0],
		"office_seven": [Vector3(45, 25.7, 6.8), Vector3(51, 25, 14), 90.0],
		"office_boss": [Vector3(30.2, 25.7, -7.2), Vector3(36, 25, -12), 90.0],
		"office_stair": [Vector3(39.6, 1.7, -4.1), Vector3(41, 3, 3), 95.0],
		"office_ledge": [Vector3(27.4, 13.7, -14.4), Vector3(28, 12.8, 10), 85.0],
		"office_roof": [Vector3(14, 42, -28), Vector3(41, 24, 1), 60.0],
		"slab_east": [Vector3(22, 2, 32), Vector3(13, 9, 46), 85.0],
		"slab_north": [Vector3(17, 2, 64), Vector3(9, 9, 55), 85.0],
		"slab_gallery": [Vector3(12.8, 9.7, 31.5), Vector3(12.8, 9, 50), 85.0],
		"slab_flat": [Vector3(10.8, 1.7, 34.4), Vector3(5, 1.2, 31), 90.0],
		"slab_flat2": [Vector3(5.2, 5.7, 39.8), Vector3(10.6, 5.2, 36.5), 90.0],
		"slab_stair": [Vector3(12.8, 1.7, 42.2), Vector3(6, 2.6, 43), 90.0],
		"slab_west": [Vector3(2.6, 2, 52), Vector3(4, 10, 40), 90.0],
		"stepped": [Vector3(-14, 2, 21), Vector3(-5, 7, 34), 80.0],
		"stepped_front": [Vector3(-6, 2, 20), Vector3(-6, 8, 34), 80.0],
		"stepped_terrace": [Vector3(-12.6, 5.7, 31.6), Vector3(0, 5, 33), 85.0],
		"stepped_flat": [Vector3(-1.2, 1.7, 39.6), Vector3(-5, 1.4, 32), 90.0],
		"stepped_flat2": [Vector3(-12.6, 5.7, 39.8), Vector3(-8, 5, 34), 90.0],
		"stepped_hall": [Vector3(-13, 1.7, 42), Vector3(-4, 2.5, 44), 90.0],
		"stepped_top": [Vector3(-12.8, 13.7, 39.8), Vector3(0, 13, 39), 90.0],
		"stepped_alley": [Vector3(-16, 1.7, 47), Vector3(0, 2.5, 47), 80.0],
		"school": [Vector3(-16, 2, 26), Vector3(-28, 6, 38), 80.0],
		"school_east": [Vector3(-14, 2, 44), Vector3(-28, 6, 42), 85.0],
		"school_breeze": [Vector3(-27, 1.7, 42.5), Vector3(-44, 2.6, 42.5), 85.0],
		"school_class": [Vector3(-34.6, 1.7, 31), Vector3(-27, 1.4, 36), 90.0],
		"school_corridor": [Vector3(-27, 1.7, 38.6), Vector3(-41, 1.7, 38.6), 85.0],
		"school_gym": [Vector3(-26.8, 1.7, 53), Vector3(-32.4, 1.5, 46), 90.0],
		"school_bridge": [Vector3(-36, 5.7, 40), Vector3(-36, 5, 46), 85.0],
		"school_class3": [Vector3(-45, 9.7, 53), Vector3(-39.5, 9, 45.5), 90.0],
		"school_stair": [Vector3(-40.6, 1.7, 31), Vector3(-44, 2.6, 36), 90.0],
		"school_south": [Vector3(-40, 2, 21), Vector3(-36, 6, 31), 85.0],
		"club_front": [Vector3(30, 2, -19), Vector3(36, 4, -28), 85.0],
		"club_west": [Vector3(16, 2, -34), Vector3(26, 4, -38), 85.0],
		"club_ring": [Vector3(27.2, 2.6, -31), Vector3(36, 1.4, -40), 90.0],
		"club_floor": [Vector3(36.5, 1.7, -40.5), Vector3(33, 3, -34), 95.0],
		"club_bar": [Vector3(29, 2.6, -44.6), Vector3(40, 1.8, -44), 85.0],
		"club_gallery": [Vector3(39.8, 5.9, -44.4), Vector3(30, 5, -32), 90.0],
		"club_up": [Vector3(34.4, 1.7, -39), Vector3(34.8, 8, -35), 95.0],
		"club_door": [Vector3(34.2, 1.7, -29.6), Vector3(40.4, 2.2, -29.4), 90.0],
		"casino": [Vector3(-16, 2, -18), Vector3(0, 8, -30), 85.0],
		"casino_front": [Vector3(0, 2, -15), Vector3(0, 9, -30), 85.0],
		"casino_portico": [Vector3(-12, 1.7, -29.6), Vector3(8, 4, -29.8), 85.0],
		"casino_floor": [Vector3(0, 1.7, -33), Vector3(0, 4, -46), 95.0],
		"casino_floor2": [Vector3(-11.5, 1.7, -50), Vector3(4, 2.5, -38), 90.0],
		"casino_up": [Vector3(0, 1.7, -42.2), Vector3(0, 16, -41.8), 95.0],
		"casino_gallery": [Vector3(-12.4, 5.7, -33), Vector3(2, 4.6, -46), 90.0],
		"casino_gallery3": [Vector3(11.8, 9.7, -51), Vector3(-2, 8.6, -38), 90.0],
		"casino_back": [Vector3(-8.6, 1.7, -54), Vector3(0, 2, -58), 90.0],
		"casino_four": [Vector3(-12, 13.7, -51.6), Vector3(4, 13, -36), 90.0],
		"casino_west": [Vector3(-24, 2, -54), Vector3(-14, 8, -44), 85.0],
		"casino_roof": [Vector3(-28, 34, -18), Vector3(0, 16, -42), 60.0],
		"court": [Vector3(-12, 2, -25), Vector3(0, 6, -13), 85.0],
		"court_front": [Vector3(0, 2, -27), Vector3(0, 7, -13), 80.0],
		"court_portico": [Vector3(-12.6, 1.7, -14.6), Vector3(6, 3, -14), 85.0],
		"court_yard": [Vector3(4.8, 1.7, -8.4), Vector3(-5, 4, -4), 95.0],
		"court_yard_up": [Vector3(-3, 1.7, -3), Vector3(3, 12, -6), 95.0],
		"court_room": [Vector3(12.8, 1.7, -0.2), Vector3(8.5, 1.6, -9), 90.0],
		"court_hall": [Vector3(0, 1.7, -11.8), Vector3(8, 1.8, -11), 90.0],
		"court_two": [Vector3(-12.6, 5.7, -11.8), Vector3(-6, 5.2, -2), 90.0],
		"court_three": [Vector3(8, 9.7, 1.4), Vector3(12, 9, -9), 90.0],
		"court_roof": [Vector3(20, 28, -30), Vector3(0, 10, -6), 60.0],
		"museum": [Vector3(-16, 2, 24), Vector3(2, 4, 14), 80.0],
		"museum_slide": [Vector3(-16, 2, 11), Vector3(4, 5, 10.8), 80.0],
		"museum_north": [Vector3(12, 2, 23), Vector3(4, 4, 15), 85.0],
		"museum_hall": [Vector3(-1.6, 1.7, 14.6), Vector3(8, 2, 8), 90.0],
		"museum_upper": [Vector3(12.8, 5.7, 14.8), Vector3(4, 4.6, 7), 90.0],
		"museum_top": [Vector3(12.8, 9.7, 7), Vector3(-8, 2, 12), 80.0],
		"museum_room": [Vector3(-2.6, 1.7, 7.2), Vector3(1.6, 1.8, 14.6), 90.0],
		"museum_east": [Vector3(18, 2, 4), Vector3(13, 4, 11), 85.0],
		"hall": [Vector3(-15, 2, -26), Vector3(-30, 4, -40), 80.0],
		"hall_valley": [Vector3(-18, 2, -40), Vector3(-32, 4, -40), 90.0],
		"hall_gym": [Vector3(-34, 1.7, -51), Vector3(-44, 3, -34), 95.0],
		"hall_gym2": [Vector3(-42, 1.7, -33.2), Vector3(-36, 3, -50), 95.0],
		"hall_gallery": [Vector3(-46.6, 5.7, -51), Vector3(-42, 4.4, -34), 90.0],
		"hall_roof": [Vector3(-34, 9.7, -50), Vector3(-28, 2, -36), 85.0],
		"hall_west": [Vector3(-58, 2, -28), Vector3(-48, 4, -40), 85.0],
		"hall_store": [Vector3(-27, 1.7, -50.8), Vector3(-32, 1.8, -48.6), 90.0],
		"library": [Vector3(20, 2, 24), Vector3(30, 5, 34), 85.0],
		"library_west": [Vector3(17, 2, 42), Vector3(28, 4.5, 39), 85.0],
		"library_portico": [Vector3(27.8, 1.7, 45), Vector3(28, 3, 31), 85.0],
		"library_hall": [Vector3(30, 1.7, 38.4), Vector3(38, 2.2, 35), 90.0],
		"library_stacks": [Vector3(38.2, 1.7, 42.2), Vector3(31, 1.8, 41.4), 90.0],
		"library_upper": [Vector3(39, 5.7, 33.8), Vector3(31, 5, 40), 90.0],
		"library_roof": [Vector3(16, 18, 24), Vector3(33, 7, 39), 60.0],
		"arcade": [Vector3(-22, 2, 50), Vector3(-12, 4, 56), 85.0],
		"arcade_front": [Vector3(-21, 2, 58), Vector3(-12, 4, 56), 85.0],
		"arcade_hall": [Vector3(-11.2, 1.7, 50), Vector3(-3, 1.8, 60), 95.0],
		"arcade_back": [Vector3(0.6, 1.7, 50), Vector3(-9, 2.2, 58), 95.0],
		"arcade_room": [Vector3(0.8, 1.7, 62.8), Vector3(-2, 1.5, 58), 95.0],
		"arcade_top": [Vector3(-26, 14, 66), Vector3(-6, 4, 56), 65.0],
		"street_center": [Vector3(-20, 1.8, -22), Vector3(20, 8, 6), 80.0],
		"street_north": [Vector3(20, 1.8, 24), Vector3(-10, 7, 44), 80.0],
		"street_east": [Vector3(20, 1.8, 24), Vector3(38, 10, 0), 85.0],
		"park": [Vector3(-52, 1.8, -10), Vector3(-10, 8, 8), 80.0],
	},
	"small": {
		"overview_south": [Vector3(0, 42, -52), Vector3(0, 0, -4), 55.0],
		"overview_north": [Vector3(0, 42, 52), Vector3(0, 0, 4), 55.0],
		"top": [Vector3(0, 112, 0.1), Vector3(0, 0, 0), 42.0],
		"square": [Vector3(5.5, 3.0, 8.5), Vector3(-2.5, 1.5, 0), 70.0],
		"statue": [Vector3(-4.0, 1.9, -4.1), Vector3(-2.5, 2.35, 0), 55.0],
		"statue_near": [Vector3(-3.35, 2.7, -2.3), Vector3(-2.5, 3.35, 0), 45.0],
		"statue_back": [Vector3(-0.6, 2.0, 4.8), Vector3(-2.5, 2.3, 0), 60.0],
		"main_street_east": [Vector3(17, 2.6, 4.6), Vector3(28, 1.4, 0), 75.0],
		"main_street_west": [Vector3(-19, 2.6, 4.6), Vector3(-30, 1.0, 0), 75.0],
		"mill_road_north": [Vector3(-2.5, 1.8, -33), Vector3(-2.5, 2.5, 0), 70.0],
		"mill_road_south": [Vector3(-2.5, 1.8, 33), Vector3(-2.5, 2.5, 0), 70.0],
		"fire_station": [Vector3(-12, 1.8, 3), Vector3(-19.7, 6, -9), 80.0],
		"drill_yard": [Vector3(-12, 2.2, -30), Vector3(-20, 3, -20), 75.0],
		"laundromat": [Vector3(3, 1.8, -3), Vector3(8, 4, -11), 80.0],
		"cinema": [Vector3(15, 1.8, -2), Vector3(20.8, 5, -8), 80.0],
		"overgrown_lot": [Vector3(9, 2.2, -31), Vector3(19, 2.5, -24), 75.0],
		"motel": [Vector3(4, 1.8, 3.5), Vector3(14, 4, 12), 80.0],
		"motel_court": [Vector3(4.6, 3.4, 5.6), Vector3(10, -0.5, 10.5), 80.0],
		"cinema_booth": [Vector3(22.6, 1.7, -4.6), Vector3(20.8, 1.6, -7.3), 70.0],
		"cinema_sign": [Vector3(24.5, 4.0, -1.5), Vector3(21.6, 6.6, -7.4), 60.0],
		"cinema_sign_side": [Vector3(27.5, 7.2, -6.2), Vector3(22.0, 7.0, -7.5), 50.0],
		"cinema_up": [Vector3(20.8, 0.4, -6.2), Vector3(20.8, 6.0, -7.4), 90.0],
		"pole_up": [Vector3(-19.3, 1.3, -15.5), Vector3(-20.0, 4.3, -16.2), 80.0],
		"pole_down": [Vector3(-18.6, 6.3, -14.9), Vector3(-20.0, 4.0, -16.2), 75.0],
		"tub": [Vector3(8.6, 1.5, -12.3), Vector3(10.7, 0.4, -13.8), 70.0],
		"wash_hall": [Vector3(9.5, 1.7, -11.8), Vector3(4.6, 0.8, -15.0), 75.0],
		"ring_east": [Vector3(6.5, 1.5, -1.4), Vector3(-2.5, 0.9, 0.0), 70.0],
		"ring_south": [Vector3(-1.1, 1.5, 9.0), Vector3(-2.5, 0.9, 0.0), 70.0],
		"ring_corner": [Vector3(4.6, 1.7, 7.4), Vector3(-0.5, 0.2, 3.0), 80.0],
		"gnd_main_east": [Vector3(8.5, 2.2, 1.8), Vector3(18.0, 0.0, -0.6), 75.0],
		"gnd_main_west": [Vector3(-11.5, 2.2, -1.6), Vector3(-22.0, 0.0, 1.0), 75.0],
		"gnd_mill_south": [Vector3(-0.6, 2.4, 12.5), Vector3(-2.4, 0.0, 22.0), 75.0],
		"gnd_alley": [Vector3(27.0, 2.0, -23.6), Vector3(15.0, 0.4, -22.3), 75.0],
		"gnd_lot": [Vector3(13.0, 2.6, -25.5), Vector3(23.0, 0.0, -29.5), 80.0],
		"gnd_drill": [Vector3(-11.5, 2.6, -24.5), Vector3(-21.0, 0.0, -27.5), 80.0],
		"gnd_scrap": [Vector3(-27.5, 2.6, 21.5), Vector3(-32.5, 0.0, 12.0), 80.0],
		"gnd_motel_back": [Vector3(18.5, 2.4, 28.5), Vector3(10.0, 0.2, 26.5), 80.0],
		"gnd_south": [Vector3(13.5, 2.6, 28.5), Vector3(0.0, 0.0, 32.0), 80.0],
		"gnd_walk": [Vector3(-19.0, 1.8, 4.6), Vector3(-26.0, 0.3, 4.6), 75.0],
		# the inside of the perimeter wall, looking along it, eight stretches clockwise from north-north-east
		"edge_0": [Vector3(1.1, 4.5, -30.5), Vector3(23.1, 0.5, -25.6), 75.0],
		"edge_1": [Vector3(22.3, 4.5, -20.8), Vector3(34.5, 0.5, -1.8), 75.0],
		"edge_2": [Vector3(30.5, 4.5, 1.1), Vector3(25.6, 0.5, 23.1), 75.0],
		"edge_3": [Vector3(20.8, 4.5, 22.3), Vector3(1.8, 0.5, 34.5), 75.0],
		"edge_4": [Vector3(-1.1, 4.5, 30.5), Vector3(-23.1, 0.5, 25.6), 75.0],
		"edge_5": [Vector3(-22.3, 4.5, 20.8), Vector3(-34.5, 0.5, 1.8), 75.0],
		"edge_6": [Vector3(-30.5, 4.5, -1.1), Vector3(-25.6, 0.5, -23.1), 75.0],
		"edge_7": [Vector3(-20.8, 4.5, -22.3), Vector3(-1.8, 0.5, -34.5), 75.0],
		# the caved roofs, looking down through the break from the roof beside it
		"cave_motel": [Vector3(14.6, 10.8, 22.6), Vector3(11.4, 7.4, 20.4), 75.0],
		"cave_motel_low": [Vector3(13.9, 8.8, 20.4), Vector3(10.6, 7.7, 20.4), 70.0],
		"cave_cinema": [Vector3(23.9, 10.6, -12.6), Vector3(20.75, 7.6, -15.75), 75.0],
		# the rooftop billboards: from the street they face, and close from the roof behind
		"bb_cinema": [Vector3(1.5, 1.7, -4.0), Vector3(16.5, 10.5, -11.0), 70.0],
		"bb_cinema_roof": [Vector3(23.5, 11.0, -6.0), Vector3(17.0, 10.0, -11.0), 70.0],
		"bb_cinema_near": [Vector3(11.5, 10.5, -15.5), Vector3(16.3, 9.6, -11.0), 70.0],
		"bb_garage": [Vector3(-2.0, 1.7, 4.0), Vector3(-11.5, 6.5, 18.9), 70.0],
		"bb_garage_road": [Vector3(-1.0, 1.7, 13.0), Vector3(-11.5, 6.5, 18.9), 70.0],
		"bb_garage_roof": [Vector3(-16.5, 6.8, 22.8), Vector3(-11.5, 5.8, 19.2), 70.0],
		"bb_garage_near": [Vector3(-6.5, 6.8, 13.5), Vector3(-11.3, 5.9, 18.6), 70.0],
		"fire_bay": [Vector3(-14.5, 1.7, -9.5), Vector3(-24.0, 1.2, -16.0), 80.0],
		"fire_bay_back": [Vector3(-25.0, 1.7, -17.0), Vector3(-15.0, 1.2, -9.5), 80.0],
		"fire_two": [Vector3(-14.5, 5.7, -9.5), Vector3(-24.0, 5.0, -16.0), 80.0],
		"fire_three": [Vector3(-14.5, 9.4, -9.5), Vector3(-24.0, 8.8, -16.0), 80.0],
		"cinema_lobby": [Vector3(25.5, 1.7, -7.8), Vector3(16.0, 1.2, -13.0), 80.0],
		"cinema_hall": [Vector3(25.3, 2.4, -20.5), Vector3(15.0, 1.5, -14.0), 80.0],
		"diner_in": [Vector3(-22.0, 1.6, 6.0), Vector3(-30.0, 1.0, 11.5), 80.0],
		"diner_in_back": [Vector3(-30.5, 1.6, 11.5), Vector3(-22.0, 1.0, 6.0), 80.0],
		"gas_shop": [Vector3(-9.5, 1.6, 18.5), Vector3(-18.0, 1.0, 24.5), 80.0],
		"gas_shop_back": [Vector3(-18.3, 1.6, 24.8), Vector3(-9.5, 1.0, 18.0), 80.0],
		"motel_room": [Vector3(6.0, 1.6, 19.5), Vector3(20.0, 1.0, 23.5), 80.0],
		"motel_up": [Vector3(6.0, 4.9, 19.5), Vector3(20.0, 4.3, 23.5), 80.0],
		"motel_east": [Vector3(22.3, 1.6, 7.5), Vector3(19.5, 1.0, 16.0), 80.0],
		"wash_wall": [Vector3(8.6, 1.6, -13.0), Vector3(10.6, 1.4, -16.6), 70.0],
		"tub_top": [Vector3(10.2, 2.3, -12.6), Vector3(10.7, 0.3, -13.8), 70.0],
		"pool_in": [Vector3(7.4, 0.8, 10.3), Vector3(12.5, -0.6, 10.5), 85.0],
		"diner": [Vector3(-19, 1.8, 2.5), Vector3(-25.6, 3, 7), 80.0],
		"gas_station": [Vector3(-7, 1.8, 3.5), Vector3(-13.6, 3, 12), 80.0],
		"scrap_lot": [Vector3(-21.5, 3.4, 22.5), Vector3(-30, 0.8, 13), 80.0],
		"rim_water_tower": [Vector3(-20, 2.0, -24), Vector3(-39.5, 14, -39.5), 70.0],
		"rim_silo": [Vector3(24, 2.0, 6), Vector3(50, 9, 25), 70.0],
		"rim_overpass": [Vector3(-2.5, 2.0, 24), Vector3(-4, 7, 55), 75.0],
	},

	"medium": {
		"overview_south": [Vector3(0, 75, -95), Vector3(0, 0, -5), 55.0],
		"overview_north": [Vector3(0, 75, 95), Vector3(0, 0, 5), 55.0],
		"top": [Vector3(0, 150, 0.1), Vector3(0, 0, 0), 40.0],
		"theater": [Vector3(-2, 1.8, -9), Vector3(6, 5, 3), 75.0],
		"theater_front": [Vector3(5, 2, -8), Vector3(5, 5, 1), 80.0],
		"theater_portico": [Vector3(-4.9, 1.7, 2.1), Vector3(5, 3, 2.6), 85.0],
		"theater_east": [Vector3(17.2, 1.8, 2.5), Vector3(16, 2.6, 10), 85.0],
		"theater_west": [Vector3(-9.5, 2, 20), Vector3(-6, 4, 11), 85.0],
		"theater_back": [Vector3(6, 1.8, 21), Vector3(15, 2.6, 20.2), 85.0],
		"theater_lobby": [Vector3(5, 1.7, 3.9), Vector3(6.5, 1.7, 10), 90.0],
		"theater_booth": [Vector3(5.2, 1.7, 6.4), Vector3(8.4, 1.4, 4.7), 75.0],
		"theater_stair": [Vector3(1.5, 1.7, 8.8), Vector3(-5, 2.2, 7), 85.0],
		"theater_hall": [Vector3(5, 1.7, 9.2), Vector3(5, 3.6, 16), 90.0],
		"theater_stage": [Vector3(5, 2.9, 17.5), Vector3(5, 3.2, 11), 90.0],
		"theater_backdrop": [Vector3(1.5, 1.8, 14), Vector3(6, 3.2, 19.7), 85.0],
		"theater_balcony": [Vector3(3.5, 5.7, 6.2), Vector3(6, 4.6, 16), 90.0],
		"theater_upstairs": [Vector3(12.5, 5.7, 10), Vector3(3, 5, 4), 85.0],
		"theater_roof": [Vector3(-10, 16, -8), Vector3(5, 7, 9), 60.0],
		"mall": [Vector3(-4, 1.8, -4), Vector3(6, 7, -14), 80.0],
		"mall_front": [Vector3(7, 2, -7), Vector3(7, 6, -14), 90.0],
		"mall_corner": [Vector3(26, 2, -7), Vector3(17, 6, -16), 80.0],
		"mall_door": [Vector3(1.5, 1.7, -12), Vector3(8, 2.6, -14), 85.0],
		"mall_west": [Vector3(-13, 2, -20), Vector3(-6, 7, -31), 85.0],
		"mall_east": [Vector3(23.5, 2, -42), Vector3(20, 4.5, -34), 90.0],
		"mall_back": [Vector3(8, 1.8, -48), Vector3(13, 4, -43), 90.0],
		"mall_lobby": [Vector3(7, 1.7, -15.5), Vector3(7, 3.2, -28), 90.0],
		"mall_atrium": [Vector3(2, 1.7, -35.5), Vector3(8, 6, -26), 95.0],
		"mall_up": [Vector3(7, 1.7, -25), Vector3(7.5, 15, -29), 95.0],
		"mall_shops": [Vector3(11.8, 1.7, -33), Vector3(14.2, 2.2, -27), 95.0],
		"mall_shopa": [Vector3(14.9, 1.7, -34), Vector3(18, 1.2, -41), 85.0],
		"mall_shopb": [Vector3(15.2, 1.7, -26), Vector3(19, 1.5, -31.5), 85.0],
		"mall_shopc": [Vector3(15, 1.7, -19.2), Vector3(18, 1.4, -24.5), 85.0],
		"mall_food": [Vector3(11.8, 1.7, -35.8), Vector3(5, 2, -42.5), 90.0],
		"mall_stair": [Vector3(0, 1.7, -34), Vector3(-5, 2.5, -39), 85.0],
		"mall_two": [Vector3(-3, 5.7, -17), Vector3(12, 5, -33), 90.0],
		"mall_two_s": [Vector3(12.5, 5.7, -28), Vector3(4, 5.2, -42), 90.0],
		"mall_three": [Vector3(1, 9.7, -17), Vector3(10, 9, -35), 90.0],
		"mall_three_e": [Vector3(12, 9.7, -31), Vector3(19, 9.2, -38), 90.0],
		"mall_four": [Vector3(1, 13.7, -18), Vector3(11, 13.4, -36), 90.0],
		"mall_four_s": [Vector3(8, 13.7, -36.5), Vector3(15, 13, -41.5), 90.0],
		"mall_roof": [Vector3(-14, 24, -5), Vector3(7, 14, -28), 65.0],
		"mall_skylight": [Vector3(2, 17.7, -19), Vector3(8, 15.5, -29), 80.0],
		"nightclub_front": [Vector3(33, 2, -4.5), Vector3(34, 4.5, -12), 85.0],
		"nightclub_west": [Vector3(16.5, 2, -10), Vector3(27, 4.5, -19), 85.0],
		"nightclub_fin": [Vector3(21.2, 1.7, -35), Vector3(23, 3.8, -22), 85.0],
		"nightclub_back": [Vector3(31, 1.8, -34.5), Vector3(33, 4, -28), 90.0],
		"nightclub_east": [Vector3(41.3, 1.7, -30.5), Vector3(40.7, 3.6, -20), 85.0],
		"nightclub_door": [Vector3(31, 1.7, -9.5), Vector3(35, 2, -12), 80.0],
		"nightclub_hall": [Vector3(34.6, 1.7, -13.2), Vector3(34.3, 2.2, -25), 90.0],
		"nightclub_floor": [Vector3(37.6, 1.7, -25.2), Vector3(33, 2.4, -17), 95.0],
		"nightclub_bar": [Vector3(34.6, 1.7, -17.4), Vector3(29.5, 1.7, -21), 85.0],
		"nightclub_dj": [Vector3(34.6, 1.7, -19.5), Vector3(33, 1.8, -27), 85.0],
		"nightclub_up": [Vector3(32.6, 1.7, -23.4), Vector3(34.8, 7.2, -18.5), 95.0],
		"nightclub_booths": [Vector3(36.6, 1.7, -20.6), Vector3(40, 1.2, -25), 85.0],
		"nightclub_stairs": [Vector3(36.2, 1.7, -13.2), Vector3(39.5, 3, -18.5), 85.0],
		"nightclub_mezz": [Vector3(30, 5.7, -13.2), Vector3(35, 5, -25), 90.0],
		"nightclub_mezz_s": [Vector3(39, 5.7, -21), Vector3(33, 5.2, -27.5), 90.0],
		"nightclub_mezz_n": [Vector3(30, 5.7, -26.5), Vector3(35, 5.5, -13), 90.0],
		"nightclub_staff": [Vector3(27.6, 1.7, -26.8), Vector3(24.5, 1.5, -18.5), 90.0],
		"nightclub_top": [Vector3(18, 15, -4), Vector3(31, 5, -21), 65.0],
		"nightclub_slide": [Vector3(20, 1.8, -5), Vector3(27, 4, -22), 75.0],
		"nightclub_roof": [Vector3(30.5, 9.7, -26.5), Vector3(25, 2, -8), 80.0],
		"library": [Vector3(33.5, 1.8, 37.5), Vector3(28, 4.5, 31), 80.0],
		"library_front": [Vector3(23.2, 1.8, 36.8), Vector3(27.6, 4.8, 31.5), 90.0],
		"library_portico": [Vector3(32.8, 1.7, 30.3), Vector3(27.2, 2.6, 29.8), 85.0],
		"library_east": [Vector3(38.4, 1.8, 18.2), Vector3(36.6, 4, 25), 85.0],
		"library_west": [Vector3(18.6, 1.8, 32.5), Vector3(20.6, 4, 25), 90.0],
		"library_back": [Vector3(21.5, 1.8, 15.2), Vector3(28.6, 3.6, 18), 90.0],
		"library_hall": [Vector3(28.6, 1.7, 28.7), Vector3(28.6, 3, 22), 85.0],
		"library_stacks": [Vector3(32.6, 1.7, 18.8), Vector3(35.2, 1.4, 25), 85.0],
		"library_tables": [Vector3(28, 1.7, 19.4), Vector3(30.2, 0.9, 24), 80.0],
		"library_desk": [Vector3(27.3, 1.7, 25.8), Vector3(23.7, 1.5, 28.8), 80.0],
		"library_stair": [Vector3(24.6, 1.7, 19.1), Vector3(21.7, 2.2, 25), 85.0],
		"library_gallery": [Vector3(32.2, 5.7, 28.6), Vector3(27.7, 4.6, 21.5), 85.0],
		"library_upstairs": [Vector3(32.3, 5.7, 19.2), Vector3(35.2, 5, 26), 85.0],
		"library_roof": [Vector3(15, 15, 38), Vector3(28.6, 8, 25), 60.0],
		"bank": [Vector3(-9, 1.8, -27), Vector3(-21, 4.5, -33), 75.0],
		"bank_front": [Vector3(-12.5, 2.2, -33), Vector3(-21, 4.6, -33), 75.0],
		"bank_portico": [Vector3(-20.4, 1.7, -28.2), Vector3(-21.2, 2.6, -34.0), 85.0],
		"bank_alley": [Vector3(-31.0, 1.7, -35.2), Vector3(-29.0, 2.2, -31.0), 85.0],
		"bank_north": [Vector3(-18, 2.0, -22.5), Vector3(-25, 4.0, -27), 75.0],
		"bank_south": [Vector3(-18.5, 2.0, -43.5), Vector3(-25, 4.0, -39), 75.0],
		"bank_hall": [Vector3(-22.3, 1.7, -35.8), Vector3(-24.0, 2.6, -28.0), 85.0],
		"bank_stair": [Vector3(-22.4, 1.7, -30.2), Vector3(-25.0, 3.0, -38.0), 85.0],
		"bank_teller": [Vector3(-22.6, 1.7, -31.2), Vector3(-24.0, 1.3, -28.6), 75.0],
		"bank_vault": [Vector3(-25.7, 1.7, -33.3), Vector3(-28.0, 1.3, -28.0), 85.0],
		"bank_vault_out": [Vector3(-25.8, 1.7, -28.2), Vector3(-28.6, 1.4, -32.6), 85.0],
		"bank_corner": [Vector3(-23.8, 1.7, -36.2), Vector3(-28.0, 1.4, -34.8), 80.0],
		"bank_mezzanine": [Vector3(-25.8, 5.7, -36.0), Vector3(-27.3, 5.0, -28.5), 85.0],
		"bank_roof": [Vector3(-14, 15, -24), Vector3(-25, 7.5, -33), 60.0],
		"arcade": [Vector3(21, 1.8, -8), Vector3(26, 4.5, 2), 75.0],
		"arcade_front": [Vector3(26.1, 2, -7), Vector3(26.1, 4, 2.5), 80.0],
		"arcade_west": [Vector3(16.9, 2, -5), Vector3(20, 4, 5), 85.0],
		"arcade_east": [Vector3(37, 2, -4), Vector3(32, 4, 5), 85.0],
		"arcade_flank_w": [Vector3(17.6, 1.8, 14), Vector3(18.6, 4.2, 5), 95.0],
		"arcade_flank_e": [Vector3(37.5, 2, 12), Vector3(33.6, 4, 8), 90.0],
		"arcade_back": [Vector3(32.8, 1.7, 17.0), Vector3(24, 4, 15), 95.0],
		"arcade_door": [Vector3(26.1, 1.7, 1.0), Vector3(26.1, 3.2, 8), 90.0],
		"arcade_hall_w": [Vector3(23.4, 1.7, 3.3), Vector3(19.6, 2, 7.5), 95.0],
		"arcade_hall_e": [Vector3(28.6, 1.7, 8.2), Vector3(32, 3.4, 3.2), 95.0],
		"arcade_back_w": [Vector3(28.2, 1.7, 11.7), Vector3(19.5, 1.7, 11.2), 90.0],
		"arcade_back_e": [Vector3(22.4, 1.7, 11.7), Vector3(33, 1.6, 11.5), 90.0],
		"arcade_prizes": [Vector3(22.6, 1.7, 11.3), Vector3(19, 1.9, 11), 85.0],
		"arcade_stair": [Vector3(23.2, 1.7, 3.4), Vector3(26, 2.4, 8.6), 90.0],
		"arcade_upper": [Vector3(19.6, 5.7, 9.2), Vector3(32, 4.8, 13.5), 90.0],
		"arcade_upper_w": [Vector3(32.6, 5.7, 8.95), Vector3(22, 4.9, 13), 90.0],
		"arcade_over": [Vector3(26.1, 5.7, 9.4), Vector3(26.1, 4.0, 2.5), 100.0],
		"arcade_top": [Vector3(12, 15, -6), Vector3(27, 4, 7), 65.0],
		"garage_west": [Vector3(-15, 2, 30), Vector3(-6, 5.5, 33), 85.0],
		"garage_north": [Vector3(-13, 2, 47), Vector3(0, 6, 42), 80.0],
		"garage_south": [Vector3(20, 2, 17), Vector3(8, 6, 24), 85.0],
		"garage_east": [Vector3(24.5, 2, 38), Vector3(18, 5, 32), 90.0],
		"garage_gate": [Vector3(-9, 1.7, 29.2), Vector3(-2, 1.9, 30.6), 85.0],
		"garage_inside": [Vector3(-5.2, 1.7, 36.2), Vector3(-1.5, 1.8, 28.5), 95.0],
		"garage_core": [Vector3(-1.8, 1.7, 37.2), Vector3(-5.6, 1.7, 39.2), 90.0],
		"garage_deck1": [Vector3(16.6, 1.7, 35.8), Vector3(2, 1.3, 27), 90.0],
		"garage_deck1_w": [Vector3(0.8, 1.7, 31.5), Vector3(14, 1.4, 30), 90.0],
		"garage_ramp1": [Vector3(16.8, 1.7, 40.6), Vector3(4, 2.6, 40.4), 80.0],
		"garage_hole": [Vector3(10.6, 1.7, 30.6), Vector3(14.4, 3.4, 26.8), 85.0],
		"garage_deck2": [Vector3(16.6, 5.7, 32.8), Vector3(-3, 5, 28), 90.0],
		"garage_deck2_w": [Vector3(-2.6, 5.7, 35.6), Vector3(10, 5.2, 33), 95.0],
		"garage_deck3": [Vector3(16.4, 9.7, 40.8), Vector3(-3, 8.8, 29), 90.0],
		"garage_deck3_w": [Vector3(-1.2, 9.7, 24.6), Vector3(8, 8.8, 38), 95.0],
		"garage_top": [Vector3(-20, 19, 20), Vector3(5, 5, 33), 65.0],
		"garage": [Vector3(-13, 1.8, 26), Vector3(0, 5, 32), 75.0],
		"garage_ramp": [Vector3(15.5, 1.7, 37.5), Vector3(2, 3.5, 40.6), 80.0],
	},
}
const SETTLE_FRAMES: int = 20


func _ready() -> void:
	var which: String = "medium"
	var out: String = "user://arena_shots"
	var only: String = ""
	var tod: String = ""
	var times: PackedFloat32Array = []
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("arena="):
			which = a.trim_prefix("arena=")
		elif a.begins_with("out="):
			out = a.trim_prefix("out=")
		elif a.begins_with("only="):
			only = a.trim_prefix("only=")
		elif a.begins_with("tod="):
			tod = a.trim_prefix("tod=")
		elif a.begins_with("cycle="):
			for part: String in a.trim_prefix("cycle=").split(","):
				times.append(float(part))
	DirAccess.make_dir_recursive_absolute(out)
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = (load(String(ARENAS[which])) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock: ArenaTimeOfDay = arena.get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	if tod != "" and clock != null:
		clock.use_preset(tod)
	var cam: Camera3D = Camera3D.new()
	cam.far = 600.0
	add_child(cam)
	cam.make_current()
	var shots: Dictionary = SHOTS.get(which, {}) as Dictionary
	var now: Array[float] = [0.0]
	if not times.is_empty() and clock != null:
		clock.use_cycle("day", 0)
		clock.cycle_clock = func() -> float: return now[0]
		clock.set_process(false)  # only the shots' times
	var stamps: Array = [-1.0] if times.is_empty() else Array(times)
	for shot: String in shots:
		if only != "" and not Array(only.split(",")).any(func(f: String) -> bool: return shot.begins_with(f)):
			continue
		var spec: Array = shots[shot] as Array
		cam.fov = float(spec[2])
		cam.look_at_from_position(spec[0] as Vector3, spec[1] as Vector3, Vector3.UP)
		for stamp: float in stamps:
			var suffix: String = ""
			if stamp >= 0.0:
				now[0] = stamp
				var t0: int = Time.get_ticks_usec()
				clock.update_cycle()
				print("cycle update at %.0f s (%s): %d us" % [stamp, clock.preset_name, Time.get_ticks_usec() - t0])
				suffix = "_t%d" % int(stamp)
			for i: int in SETTLE_FRAMES:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			var path: String = "%s/%s_%s%s.jpg" % [out, which, shot, suffix]
			img.save_jpg(path, 0.88)
			print("wrote ", path)
	get_tree().quit()
