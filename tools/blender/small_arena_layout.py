# Writes maps/arena_small_01.tscn for the small-map redesign (plan v5). Run from the worktree root.
import math, os, re, sys
OUT = "maps/arena_small_01.tscn"
ext = []      # (type, path, id)
def res(typ, path):
    for (t, p, i) in ext:
        if p == path: return i
    i = "r%d" % (len(ext) + 1); ext.append((typ, path, i)); return i
def uid_of(path):
    try:
        if path.endswith(".tscn") or path.endswith(".tres"):
            m = re.search(r'uid="(uid://[a-z0-9]+)"', open(path.replace("res://", ""), encoding="utf-8").readline())
        else:
            m = re.search(r'uid="(uid://[a-z0-9]+)"', open(path.replace("res://", "") + (".uid" if path.endswith(".gd") else ".import"), encoding="utf-8").read()) if not path.endswith(".gd") else re.search(r'(uid://[a-z0-9]+)', open(path.replace("res://", "") + ".uid", encoding="utf-8").read())
        return m.group(1) if m else None
    except OSError:
        return None
def xf(x, y, z, yaw=0.0):
    t = math.radians(yaw); c, s = math.cos(t), math.sin(t)
    f = lambda v: "%g" % (0.0 if abs(v) < 1e-9 else round(v, 6))
    return "Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (f(c), f(s), f(-s), f(c), f(x), f(y), f(z))
nodes = []
def face(x, z):
    """Yaw that turns a board's face (its local +z) to the arena center."""
    return math.degrees(math.atan2(x, z))
def node(name, parent, typ=None, inst=None, **props):
    h = '[node name="%s"' % name
    if typ: h += ' type="%s"' % typ
    if parent is not None: h += ' parent="%s"' % parent
    if inst: h += ' instance=ExtResource("%s")' % res("PackedScene", inst)
    nodes.append(h + "]\n" + "".join("%s = %s\n" % (k, v) for k, v in props.items()))
def S(s): return '"%s"' % s
def E(typ, path): return 'ExtResource("%s")' % res(typ, path)

GROUND = E("Material", "res://maps/ground/arena_small_01_ground.tres")
node("ArenaSmall", None, "Node3D", script=E("Script", "res://maps/arena.gd"), min_zone_dist="12.0")
node("Floor", ".", "CSGCylinder3D", transform=xf(0, -0.5, 0), use_collision="true", collision_layer="16", radius="39.0", height="1.0", sides="96", material=GROUND)   # 96 sides like the Border: with 24 the floor stopped 0.33 m short of the wall mid-side and a robot walked off it (robot_reach_check)
# The motel pool is sunk in the ground: its basin (pool_dry: 6.4 x 3.0 m inside, 0.15 m walls) is
# cut out of the floor in the middle of the motel court, long side along the motel's wing.
POOL = (10.0, 10.3)
node("PoolHole", "Floor", "CSGBox3D", transform=xf(POOL[0], 0, POOL[1]), operation="2", size="Vector3(6.68, 2.2, 3.28)", material=GROUND)
node("SkyBarrier", ".", "StaticBody3D", collision_layer="64", collision_mask="0")
node("Ceiling", "SkyBarrier", "CollisionShape3D", transform=xf(0, 54.1, 0), shape='SubResource("sky")')

# ---- buildings: (node, scene, center x, z, yaw). Fronts: local -z; yaw 180 turns a front south.
B = "res://props/buildings/%s.tscn"
BUILDINGS = [("FireStation", "fire_station", -19.7, -13.2, 180), ("Motel", "motel", 14.1, 15.2, 0), ("Diner", "diner", -25.6, 9.1, 0),
             ("GasStation", "gas_station", -13.6, 16.5, 0), ("Laundromat", "laundromat", 8.1, -15.5, 180), ("Cinema", "cinema", 20.8, -14.2, 180)]
node("Buildings", ".", "Node3D")
for (n, s, x, z, yaw) in BUILDINGS:
    node(n, "Buildings", inst=B % s, transform=xf(x, 0, z, yaw))

def markers(group, items):
    node(group, ".", "Node3D")
    for (n, x, y, z) in items:
        node(n, group, "Marker3D", transform=xf(x, y, z))
markers("TagSpots", [("TagSpot0", -20.5, 12.2, -12.2), ("TagSpotA", -20.0, 0.05, -23.5), ("TagSpotB", -13.6, 0.05, 7.6), ("TagSpotC", 9.4, 0.05, -11.8)])
markers("TeamZones", [("TeamZoneA", -24.0, 0.05, 16.5), ("TeamZoneB", 18.0, 0.05, -25.0), ("TeamZoneC", 15.6, 0.05, 8.0), ("TeamZoneD", 24.4, 0.05, -9.6)])
markers("Spawns", [("SpawnA", 30.5, 0.05, -13.5), ("SpawnB", 30.5, 0.05, 13.5), ("SpawnC", 23.5, 0.05, 24.5), ("SpawnD", -10.0, 0.05, -34.5),
                   ("SpawnE", -11.3, 0.05, 23.0), ("SpawnF", -23.5, 0.05, -15.5), ("SpawnG", 7.7, 0.05, 18.5)])

P = "res://props/street/%s.tscn"
# ---- the overgrown town square: the center island of the roundabout where the streets cross
# (small_streets.tres: ring road 6.8 m, island 2.9 m), the selfie statue in its rough grass.
node("Square", ".", "Node3D", transform=xf(-2.5, 0, 0))
node("Island", "Square", inst=P % "square_island", transform=xf(0, 0, 0, 0))
node("Statue", "Square", inst=P % "selfie_statue", transform=xf(0, 0.23, 0, 20))

node("Streets", ".", "Node3D", script=E("Script", "res://world/city/city_streets.gd"), spec=E("Resource", "res://maps/streets/small_streets.tres"))

# ---- rim: the welcome sign where Main Street comes in from the west, the billboards (one on the
# ground in the cinema lot, two on roofs: the cinema's and the garage's).
node("Rim", ".", "Node3D")
node("WelcomeSign", "Rim", inst=P % "welcome_sign", transform=xf(-31.0, 0, 15.5, face(-31.0, 15.5)), width="6.7")
BOARDS = [("BillboardLot", 19.0, 0, -27.0, face(19.0, -27.0), 8.0, "GLORP COLA", "Now with 40% more fizz", "Color(0.72156864, 0.23921569, 0.2, 1)", "Color(1, 0.95686275, 0.8392157, 1)"),
          # (No board in the scrap lot: it stood right beside the welcome sign and crowded it.)
          # The two rooftop boards are the rooftop model (a steel frame on skids, no masonry base),
          # set by their building's walls and at the roof's edge over the street they sell to: the
          # cinema's square over its west wall; the gas station's across its north-east roof
          # corner, where Mill Road and the roundabout see it past the pump canopy (square over
          # the forecourt, the canopy's ridge hid it). (y: the flat roof.)
          ("BillboardCinema", 16.45, 8.0, -10.9, 90.0, 5.8, "ZAP! BARS", "Tastes like lightning", "Color(0.95, 0.78, 0.12, 1)", "Color(0.13, 0.13, 0.16, 1)"),
          ("BillboardGarage", -11.5, 4.0, 18.9, -45.0, 5.8, "HONEST AL'S TIRES", "Mostly honest", "Color(0.2, 0.42, 0.3, 1)", "Color(1, 0.95, 0.84, 1)")]
for (n, x, y, z, yaw, w, h, sub, bc, tc) in BOARDS:
    node(n, "Rim", inst=P % ("billboard_roof" if y > 2.0 else "billboard"), transform=xf(x, y, z, yaw), headline=S(h), subline=S(sub), board_color=bc, text_color=tc, width="%.1f" % w)

# ---- the three landmarks outside the fence: the leaning water tower, the grain elevator, the
# overpass that came down across the road out of town.
node("Landmarks", ".", "Node3D")
for (n, s_, x, z, yaw) in [("WaterTower", "water_tower", -39.5, -39.5, 30), ("GrainSilo", "grain_silo", 50.0, 25.0, 64), ("FallenOverpass", "fallen_overpass", -4.0, 47.5, 0)]:
    node(n, "Landmarks", inst=P % s_, transform=xf(x, 0, z, yaw))

# ---- props. Names starting with Car are the painted-glass cars; the Wreck* / BusWreck / TankerWreck
# / FallenTree pieces lie on the roads on purpose (plan v5: wrecks on the street ends).
node("Props", ".", "Node3D")
PROPS = [
    # street ends: Main Street east (bus), west (pile-up); Mill Road north (tree), south (tanker)
    ("BusWreck", "bus_wreck", 27.5, 0, 0.3, 72), ("CarWreckEast", "car_a", 21.6, 0, -1.3, 28),
    ("CarWreckWestA", "car_wreck", -29.5, 0, -0.8, 105), ("CarWreckWestB", "car_b", -26.0, 0, 1.6, 60), ("CarWreckWestC", "car_c", -32.4, 0, 3.4, 168),
    ("TankerWreck", "tanker_wreck", -5.6, 0, -27.3, 98), ("FallenTree", "fallen_tree", -2.5, 0, 28.5, 90),
    # parked at the curb
    ("CarCurbMain", "car_c", 10.5, 0, 1.9, 90), ("CarCurbFire", "car_wreck_b", -14.5, 0, -1.9, 90),
    ("CarCurbMillN", "car_a", -0.6, 0, -14.0, 0), ("CarCurbMillS", "car_b", -4.4, 0, 13.5, 180),
    # the shelter set back on the paving between the laundromat and the cinema (the sidewalk stays
    # clear), benches and news boxes on the sidewalks (fronts to the road)
    ("BusStop", "bus_stop", 13.0, 0, -6.95, 0),
    ("BenchMainN", "bench", -12.6, 0, -5.2, 180), ("BenchMainS", "bench_b", 6.5, 0, 5.2, 0), ("BenchMainW", "bench", -18.0, 0, 5.2, 0),
    ("BenchMillN", "bench_b", -7.7, 0, -10.0, -90), ("BenchMillS", "bench", 2.7, 0, 9.5, 90),
    ("NewsBoxA", "news_box", 2.75, 0, -9.6, 90), ("NewsBoxB", "news_box", -7.75, 0, 9.8, -90), ("NewsBoxC", "news_box", 17.2, 0, -5.25, 180),
    ("YieldE", "yield_sign", 4.5, 0, -3.8, -90), ("YieldW", "yield_sign", -9.5, 0, 3.8, 90),
    ("YieldS", "yield_sign", 1.3, 0, 7.0, 180), ("YieldN", "yield_sign", -6.3, 0, -7.0, 0),   # on each entry's right, before the ring
    ("HydrantA", "hydrant_b", -11.0, 0, -3.9, 180), ("HydrantB", "hydrant", 13.6, 0, 3.9, 0), ("HydrantC", "hydrant_b", 21.0, 0, 3.9, 0), ("HydrantD", "hydrant", -21.0, 0, -3.9, 180),
    ("TrashA", "trash_can", 3.0, 0, -5.2, 0), ("TrashB", "trash_can", -8.0, 0, 5.2, 0), ("TrashC", "trash_can", 15.4, 0, 5.2, 0), ("TrashD", "trash_can", -15.0, 0, -5.2, 0),
    # the drill yard behind the fire station: a concrete drill pad along the back wall with the two
    # practice hydrants (outlets to the yard) and the station's dumpster square to the wall; the
    # burn car out on the dirt past the pad
    ("CarDrill", "car_wreck_c", -22.5, 0, -27.0, 20), ("DumpsterDrill", "dumpster_c", -15.2, 0, -19.15, 0), ("HydrantDrillA", "hydrant", -19.5, 0, -21.8, 0),
    ("HydrantDrillB", "hydrant", -23.5, 0, -21.8, 0), ("TreeDrill", "tree", -13.0, 0, -23.0, 40), ("CarNorth", "car_b", -14.6, 0, -30.2, 62),
    ("RockNorth", "rock", -10.6, 0, -30.8, 30), ("TreeNorth", "tree_b", -15.0, 0, -33.0, 200),
    # the alley behind the laundromat and the cinema, the overgrown lot
    ("DumpsterLaundry", "dumpster_b", 3.9, 0, -22.95, 0), ("CarAlley", "car_wreck_dead", 7.4, 0, -22.6, 80), ("DumpsterCinema", "dumpster", 22.9, 0, -22.95, 0),
    ("TreeLotA", "tree", 13.6, 0, -28.0, 0), ("TreeLotB", "tree_c", 23.6, 0, -27.6, 130), ("TreeLotC", "tree_b", 29.0, 0, -22.6, 250),
    ("BushLotA", "bush", 16.4, 0, -30.2, 0), ("BushLotB", "bush", 27.0, 0, -26.2, 90), ("RockLot", "rock", 21.4, 0, -29.6, 70), ("ShrubLot", "shrub", 30.5, 0, -19.5, 0),
    # the scrap lot behind the diner, the dumpster by the garage
    ("ScrapA", "scrap_pile", -34.0, 0, 8.4, 5), ("ScrapB", "scrap_pile", -29.0, 0, 15.6, 95), ("CarScrap", "car_wreck_b", -22.8, 0, 25.8, 130),
    ("DumpsterGarage", "dumpster_c", -20.5, 0, 21.6, 90), ("TreeScrap", "tree_c", -34.6, 0, 14.2, 300),
    # the motel: the dry pool in its court, dumpsters behind it, the south-east corner
    ("PoolDry", "pool_dry", POOL[0], 0, POOL[1], 0), ("DumpsterMotelA", "dumpster", 9.5, 0, 25.0, 180), ("DumpsterMotelB", "dumpster_b", 12.1, 0, 25.3, 172),
    ("CarMotel", "car_c", 27.4, 0, 20.6, 150), ("TreeMotel", "tree_b", 19.5, 0, 29.0, 80), ("BushMotel", "bush", 30.0, 0, 21.0, 0), ("TreeEast", "tree", 32.5, 0, 8.0, 160),
    ("TreeSouth", "tree_c", -9.5, 0, 31.5, 20), ("BushSouth", "bush", 5.5, 0, 33.0, 0), ("RockSouth", "rock", -14.0, 0, 30.5, 110),
]
# ---- the wall's inner edge (keter 2026-12-11: "the inner edge around the small map needs some
# more stuff as it feels quite empty"). The town's back lots run along the inside of the wall
# (inner face 39.0 m out; nothing solid within 1.2 m of it, the border run's lane: arena_contract_check): the old power line on its poles all the way round, and behind each
# building what its people kept there. Nothing here is a perch (pointed posts, roofs over 50
# degrees), nothing stands within 5 m of a spawn or on a street's sidewalk at the gates, and a
# piece only ever blocks a line of sight. Angles run clockwise from north.
def rim(name, scene, ang, r, turn=0.0):
    """A piece `r` m out at `ang` degrees, its back (local +z) to the wall, then turned by `turn`."""
    a = math.radians(ang); x, z = r * math.sin(a), -r * math.cos(a)
    return (name, scene, round(x, 2), 0, round(z, 2), round(math.degrees(math.atan2(x, z)) + turn, 1))
PROPS += [rim("Pole%d" % k, "utility_pole", ang, 36.6) for (k, ang) in enumerate((25, 72, 118, 163, 207, 232, 289, 327))]
PROPS += [
    # north, behind the laundromat: its wash line, and a vegetable bed by the gate
    rim("WashLineLaundry", "clothesline", 17, 34.8), rim("GardenNorth", "garden_plot", 10, 36.7),
    # east: a wood store by the wall with its barrels, brush north of the gate (a bed there was a
    # step up that saw over the wrecks to a zone); south of the gate
    # somebody camps under the tree, their crates beside the tent
    rim("WoodStoreEast", "wall_lean_to", 58, 37.0), rim("BarrelsEast", "barrel_group", 64, 36.4, 20), rim("BushEast", "bush", 78, 36.4), rim("ShrubEast", "shrub", 74, 37.0),
    rim("CampEast", "camp_tent", 107, 36.0, 90), rim("CratesCamp", "crate_pile", 102, 36.5, 15),
    # south-east, behind the motel: its wash line, a wood store and pallets, a bed
    rim("WoodStoreMotel", "wall_lean_to", 142, 37.0), rim("PalletsMotel", "pallet_stack", 148, 36.4, 10), rim("WashLineMotel", "clothesline", 156, 35.6),
    rim("GardenMotel", "garden_plot", 170, 36.7),
    # south-west, behind the gas station: a wood store with a stump beside it, a bed by the scrap lot
    rim("WoodStoreSouth", "wall_lean_to", 199, 37.0), rim("StumpSouth", "stump", 193, 36.6), rim("GardenSouth", "garden_plot", 214, 36.7),
    # north-west, beside the fire station: a wood store by the gate, the crew's wash line
    rim("WoodStoreWest", "wall_lean_to", 283, 37.0), rim("WashLineStation", "clothesline", 311, 34.9), rim("ShrubWest", "shrub", 304, 36.8),
    rim("BarrelsWest", "barrel_group", 295, 36.6, -15),
]
# Street furniture stands on the sidewalk's flat top (0.15 m: the band 3.45 .. 5.55 m from a road's
# center line, clear of both curb bevels), never sunk to the Floor (street_pads_check).
FURNITURE = ("bench", "bench_b", "news_box", "hydrant", "hydrant_b", "trash_can", "bus_stop", "yield_sign")
def walk_y(x, z):
    dx, dz = abs(x + 2.5), abs(z)
    if dx < 3.0 or dz < 3.0 or math.hypot(dx, dz) < 6.8:   # a road, or the roundabout's ring
        return 0.0
    return 0.15 if (3.45 <= dx <= 5.55 or 3.45 <= dz <= 5.55) else 0.01   # off the walk: on a paved lot
# ---- ground dressing (docs/decisions/2026-12-10-small-map-ground.md). Flat pieces lie on whatever
# is under them (ground_y); every one has a reason to be where it is:
# - the streets took the shelling: two blast holes and smaller ones, the cracks that run from them,
#   old tar repairs, a manhole and a curb drain on each arm (drains at the curb, grate to the road);
# - sidewalks: stretches heaved by roots, a dead street tree in its pit on each side of Main Street,
#   planter boxes at the building line by the south-side fronts;
# - yards and the alley: what each building threw out the back (bags, boxes, pallets, crates,
#   drums), where its back door or dumpster is;
# - lots: tall grass, flowers, stumps and logs where the meadow came back, puddles where the
#   ground is packed (gravel, the alley, the gutter by the pile-up), leaves under the trees.
PADS = [tuple(float(v) for v in m) for m in re.findall(r"Rect2\(([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+)\)",
        "".join(l for l in open("maps/streets/small_streets.tres", encoding="utf-8") if "_pads" in l))]
def ground_y(x, z):
    dx, dz = abs(x + 2.5), abs(z)
    if dx < 3.0 or dz < 3.0 or math.hypot(dx, dz) < 6.8:
        return 0.02   # on the road paint's level (StreetMeshes.PAINT_Y), so a piece covers the lines it lies across
    if 3.45 <= dx <= 5.55 or 3.45 <= dz <= 5.55:
        return 0.15
    return 0.01 if any(px <= x <= px + w and pz <= z <= pz + d for (px, pz, w, d) in PADS) else 0.0
GROUND_PROPS = [
    # Main Street, west arm
    ("RoadCracksW", "road_cracks", -18.5, 0.6, 4), ("ManholeW", "manhole", -14.2, 1.3, 0), ("DrainW", "storm_drain", -17.0, -2.72, 0),
    ("TarW", "tar_patch", -24.0, -1.2, 0), ("BlowoutSmallW", "road_blowout_small", -35.5, -0.8, 40), ("PuddleGutterW", "puddle", -27.6, 2.2, 4),
    # Main Street, east arm
    ("ManholeE", "manhole", 9.0, -1.3, 60), ("BlowoutMain", "road_blowout", 15.8, -0.4, 30), ("TarE", "tar_patch", 23.5, 1.3, 180),
    ("DrainE", "storm_drain", 19.5, 2.72, 180), ("RoadCracksE", "road_cracks", 33.0, -0.9, -6),
    # Mill Road, north arm
    ("RoadCracksN", "road_cracks", -2.9, -18.5, 86), ("TarN", "tar_patch", -3.6, -11.0, 90), ("DrainN", "storm_drain", -5.22, -21.5, 90),
    ("ManholeN", "manhole", -1.4, -20.5, 130), ("BlowoutSmallN", "road_blowout_small", -1.2, -33.0, 200),
    # Mill Road, south arm
    ("BlowoutSouth", "road_blowout", -2.1, 20.5, 110), ("RoadCracksS", "road_cracks", -2.2, 11.0, 94), ("DrainS", "storm_drain", 0.22, 15.5, -90),
    ("TarS", "tar_patch", -1.4, 25.0, 90), ("ManholeS", "manhole", -3.4, 33.0, 250),
    # paved lots: the gas station forecourt and the drill pad took a hit each
    ("BlowoutGas", "road_blowout_small", -11.0, 9.2, 80), ("BlowoutDrill", "road_blowout_small", -24.6, -20.2, 150),
    # sidewalks
    ("WalkBreakA", "walk_break", -24.0, 4.5, 0), ("WalkBreakB", "walk_break", 9.5, -4.5, 180), ("WalkBreakC", "walk_break", 2.0, 17.0, 90),
    ("WalkBreakD", "walk_break", -7.0, -17.0, 90), ("WalkBreakE", "walk_break", 26.5, 4.5, 0),
    ("TreePitA", "tree_pit", -15.0, 4.3, 0), ("TreePitB", "tree_pit", 10.0, 4.3, 90), ("TreePitC", "tree_pit", -25.5, -4.3, 180), ("TreePitD", "tree_pit", 25.6, -4.3, 270),
    ("PlanterDiner", "planter_box", -27.5, 5.15, 0), ("PlanterGas", "planter_box", -11.5, 5.15, 0), ("PlanterMotel", "planter_box", 18.2, 5.15, 0),   # none on the north walk: standing on one there (laundromat, cinema) saw TeamZoneA across the crossing
    # the alley behind the laundromat and the cinema
    ("CardboardAlley", "cardboard_pile", 13.3, -22.0, 0), ("PalletsAlley", "pallet_stack", 17.0, -22.0, 0), ("CratesAlley", "crate_pile", 19.8, -22.05, 180),
    ("TrashBagsAlley", "trash_bags", 25.2, -22.5, 10), ("LeavesAlley", "leaf_litter", 5.6, -21.7, 180), ("PuddleAlley", "puddle", 16.5, -23.8, 8),
    # the drill yard
    ("BarrelsDrill", "barrel_group", -25.6, -25.6, 20), ("PalletsDrill", "pallet_stack", -16.5, -26.2, 15), ("PuddleDrill", "puddle", -20.0, -29.6, -12),
    ("LeavesDrill", "leaf_litter", -13.4, -22.1, 40),
    # the scrap lot, the garage's back, the diner's kitchen side (toward the forecourt)
    ("PalletsScrap", "pallet_stack", -30.6, 19.2, 30), ("BarrelsGarage", "barrel_group", -20.4, 24.3, 100), ("CratesDiner", "crate_pile", -20.7, 12.6, 92),
    ("PuddleScrap", "puddle", -33.4, 15.8, 70), ("StumpScrap", "stump", -33.2, 18.6, 0), ("GrassScrap", "grass_patch", -34.2, 11.5, 0),
    # behind the motel
    ("TrashBagsMotel", "trash_bags", 13.9, 26.8, 185), ("CardboardMotel", "cardboard_pile", 7.9, 26.6, 170), ("PuddleMotel", "puddle", 10.6, 28.2, -5),
    # the overgrown lot (north-east)
    ("StumpLot", "stump", 17.6, -27.4, 50), ("FlowersLotA", "wildflowers", 25.2, -30.2, 20), ("FlowersLotB", "wildflowers", 19.4, -31.0, -15),
    ("GrassLotA", "grass_patch", 28.2, -24.8, 0), ("GrassLotB", "grass_patch", 15.0, -26.0, 90), ("LeavesLot", "leaf_litter", 12.4, -28.4, 0),
    # the south meadow and the hardpan by the fallen tree
    ("LogSouth", "log_fallen", 6.6, 30.4, 20), ("FlowersSouth", "wildflowers", 6.0, 33.8, 5), ("GrassSouthA", "grass_patch", 10.6, 32.2, 0),
    ("GrassSouthB", "grass_patch", -12.6, 33.0, 60), ("LeavesSouth", "leaf_litter", -9.0, 30.6, 200), ("LeavesMotel", "leaf_litter", 19.2, 28.2, 90),
    # the west and east verges
    ("LogWest", "log_fallen", -32.0, -15.2, 82), ("FlowersWest", "wildflowers", -32.4, -9.4, 80), ("GrassWest", "grass_patch", -30.6, -17.6, 0),
    ("StumpEast", "stump", 33.2, 12.2, 200), ("FlowersEast", "wildflowers", 34.2, 7.8, 95), ("GrassEast", "grass_patch", 35.2, 10.4, 30),
    ("LeavesEast", "leaf_litter", 32.0, 7.2, 300), ("GrassMotel", "grass_patch", 29.4, 24.2, 45), ("GrassSign", "grass_patch", -33.0, 21.0, 0),
]
PROPS = PROPS + [(n, s_, x, 0, z, yaw) for (n, s_, x, z, yaw) in GROUND_PROPS]
GROUND_SET = {s_ for (_, s_, _, _, _) in GROUND_PROPS}
PROPS = [(n, s_, x, (walk_y(x, z) if s_ in FURNITURE else ground_y(x, z) if s_ in GROUND_SET else y), z, yaw) for (n, s_, x, y, z, yaw) in PROPS]
_skip = __import__("os").environ.get("LAYOUT_SKIP", "")   # debugging aid: a regex of Props names to leave out
for (n, s_, x, y, z, yaw) in PROPS:
    if _skip and re.search(_skip, n):
        continue
    node(n, "Props", inst=P % s_, transform=xf(x, y, z, yaw))

# ---- ground zones: where the lawn gives way to another ground (baked into the zone mask by
# tests/tools/ground_wear_bake; rerun it after changing these). (name, x, z, half x, half z, yaw).
# Gravel where vehicles were kept (scrap lot, drill yard, the motel's service strip), hardpan
# where nothing grows back (the south end by the fallen tree, the corner past the motel, the
# north end), meadow where nobody has mown (the overgrown lot, the south, west and east verges).
ZONES = [("GravelScrap", -32.0, 12.5, 3.6, 6.5, 0), ("GravelDrill", -19.5, -28.0, 8.0, 3.2, 0), ("GravelMotel", 11.0, 26.2, 6.0, 2.2, -4),
         ("HardpanSouth", -9.0, 31.0, 6.5, 3.5, 10), ("HardpanEast", 31.5, 18.0, 3.5, 5.0, 0), ("HardpanNorth", -9.5, -34.0, 5.0, 2.6, 0),
         ("MeadowLot", 22.0, -29.0, 10.0, 4.6, -8), ("MeadowSouth", 6.0, 32.6, 8.0, 3.2, -6), ("MeadowWest", -32.0, -12.5, 3.4, 7.0, 0),
         ("MeadowEast", 33.6, 6.5, 3.0, 5.5, 0)]
node("GroundZones", ".", "Node3D")
for (n, x, z, hx, hz, yaw) in ZONES:
    t = math.radians(yaw); c_, s2 = math.cos(t), math.sin(t)
    f = lambda v: "%g" % (0.0 if abs(v) < 1e-9 else round(v, 6))
    node(n, "GroundZones", "Node3D", transform="Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)" % (f(c_ * hx), f(-s2 * hx), f(s2 * hz), f(c_ * hz), f(x), f(z)))

node("Border", ".", "Node3D", script=E("Script", "res://world/arena/arena_border.gd"))
node("TimeOfDay", ".", inst="res://world/time_of_day/arena_time_of_day.tscn")
node("Doors", ".", "Node", script=E("Script", "res://world/doors/door_system.gd"))

lines = ['[gd_scene format=3 uid="uid://dfbs5rawyje81"]', ""]
for (t, p, i) in ext:
    u = uid_of(p)
    lines.append('[ext_resource type="%s"%s path="%s" id="%s"]' % (t, (' uid="%s"' % u) if u else "", p, i))
lines += ["", '[sub_resource type="CylinderShape3D" id="sky"]', "height = 1.0", "radius = 41.29798", ""]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n" + "\n".join(nodes))
print("wrote", OUT, len(nodes), "nodes")
