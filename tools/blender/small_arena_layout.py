# Writes maps/arena_small_01.tscn for the small-map redesign (plan v5). Run from the worktree root.
import math, re, sys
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
node("Floor", ".", "CSGCylinder3D", transform=xf(0, -0.5, 0), use_collision="true", collision_layer="16", radius="39.0", height="1.0", sides="24", material=GROUND)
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
# (small_streets.tres: ring road 6.8 m, island 2.9 m), the founder's statue in its rough grass.
node("Square", ".", "Node3D", transform=xf(-2.5, 0, 0))
node("Island", "Square", inst=P % "square_island", transform=xf(0, 0, 0, 0))
node("Statue", "Square", inst=P % "statue", transform=xf(0, 0.23, 0, 20))

node("Streets", ".", "Node3D", script=E("Script", "res://world/city/city_streets.gd"), spec=E("Resource", "res://maps/streets/small_streets.tres"))

# ---- rim: the welcome sign where Main Street comes in from the west, the billboards (two on the
# ground in the lots, two on roofs: the cinema's and the garage's).
node("Rim", ".", "Node3D")
node("WelcomeSign", "Rim", inst=P % "welcome_sign", transform=xf(-31.0, 0, 15.5, face(-31.0, 15.5)), width="6.7")
BOARDS = [("BillboardLot", 19.0, 0, -27.0, face(19.0, -27.0), 8.0, "GLORP COLA", "Now with 40% more fizz", "Color(0.72156864, 0.23921569, 0.2, 1)", "Color(1, 0.95686275, 0.8392157, 1)"),
          ("BillboardScrap", -26.5, 0, 20.5, face(-26.5, 20.5), 8.0, "ACME REALTY", "Your future starts here", "Color(0.16, 0.36, 0.5, 1)", "Color(1, 0.95, 0.84, 1)"),
          ("BillboardCinema", 18.2, 8.0, -12.4, face(18.2, -12.4), 6.0, "ZAP! BARS", "Tastes like lightning", "Color(0.95, 0.78, 0.12, 1)", "Color(0.13, 0.13, 0.16, 1)"),
          ("BillboardGarage", -13.8, 4.0, 18.6, face(-13.8, 18.6), 5.0, "HONEST AL'S TIRES", "Mostly honest", "Color(0.2, 0.42, 0.3, 1)", "Color(1, 0.95, 0.84, 1)")]
for (n, x, y, z, yaw, w, h, sub, bc, tc) in BOARDS:
    node(n, "Rim", inst=P % "billboard", transform=xf(x, y, z, yaw), headline=S(h), subline=S(sub), board_color=bc, text_color=tc, width="%.1f" % w)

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
    ("CarCurbMain", "car_c", 10.5, 0, 1.9, 90), ("CarCurbFire", "car_wreck_dead", -14.5, 0, -1.9, 90),
    ("CarCurbMillN", "car_a", -0.6, 0, -14.0, 0), ("CarCurbMillS", "car_b", -4.4, 0, 13.5, 180),
    # the shelter set back on the paving between the laundromat and the cinema (the sidewalk stays
    # clear), benches and news boxes on the sidewalks (fronts to the road)
    ("BusStop", "bus_stop", 13.0, 0, -6.95, 0),
    ("BenchMainN", "bench", -12.6, 0, -5.2, 180), ("BenchMainS", "bench", 6.5, 0, 5.2, 0), ("BenchMainW", "bench", -18.0, 0, 5.2, 0),
    ("BenchMillN", "bench", -7.7, 0, -10.0, -90), ("BenchMillS", "bench", 2.7, 0, 9.5, 90),
    ("NewsBoxA", "news_box", 2.75, 0, -9.6, 90), ("NewsBoxB", "news_box", -7.75, 0, 9.8, -90), ("NewsBoxC", "news_box", 17.2, 0, -5.25, 180),
    ("YieldE", "yield_sign", 4.5, 0, -3.8, -90), ("YieldW", "yield_sign", -9.5, 0, 3.8, 90),
    ("YieldS", "yield_sign", 1.3, 0, 7.0, 180), ("YieldN", "yield_sign", -6.3, 0, -7.0, 0),   # on each entry's right, before the ring
    ("HydrantA", "hydrant", -11.0, 0, -3.9, 180), ("HydrantB", "hydrant", 13.6, 0, 3.9, 0), ("HydrantC", "hydrant", 21.0, 0, 3.9, 0), ("HydrantD", "hydrant", -21.0, 0, -3.9, 180),
    ("TrashA", "trash_can", 3.0, 0, -5.2, 0), ("TrashB", "trash_can", -8.0, 0, 5.2, 0), ("TrashC", "trash_can", 15.4, 0, 5.2, 0), ("TrashD", "trash_can", -15.0, 0, -5.2, 0),
    # the drill yard behind the fire station: a concrete drill pad along the back wall with the two
    # practice hydrants (outlets to the yard) and the station's dumpster square to the wall; the
    # burn car out on the dirt past the pad
    ("CarDrill", "car_wreck_dead", -22.5, 0, -27.0, 20), ("DumpsterDrill", "dumpster", -15.2, 0, -19.15, 0), ("HydrantDrillA", "hydrant", -19.5, 0, -21.8, 0),
    ("HydrantDrillB", "hydrant", -23.5, 0, -21.8, 0), ("TreeDrill", "tree", -13.0, 0, -23.0, 40), ("CarNorth", "car_b", -14.6, 0, -30.2, 62),
    ("RockNorth", "rock", -10.6, 0, -30.8, 30), ("TreeNorth", "tree", -15.0, 0, -33.0, 200),
    # the alley behind the laundromat and the cinema, the overgrown lot
    ("DumpsterLaundry", "dumpster", 3.9, 0, -22.95, 0), ("CarAlley", "car_wreck_dead", 7.4, 0, -22.6, 80), ("DumpsterCinema", "dumpster", 22.9, 0, -22.95, 0),
    ("TreeLotA", "tree", 13.6, 0, -28.0, 0), ("TreeLotB", "tree", 23.6, 0, -27.6, 130), ("TreeLotC", "tree", 29.0, 0, -22.6, 250),
    ("BushLotA", "bush", 16.4, 0, -30.2, 0), ("BushLotB", "bush", 27.0, 0, -26.2, 90), ("RockLot", "rock", 21.4, 0, -29.6, 70), ("ShrubLot", "shrub", 30.5, 0, -19.5, 0),
    # the scrap lot behind the diner, the dumpster by the garage
    ("ScrapA", "scrap_pile", -34.0, 0, 8.4, 5), ("ScrapB", "scrap_pile", -29.0, 0, 15.6, 95), ("CarScrap", "car_wreck_dead", -22.8, 0, 25.8, 130),
    ("DumpsterGarage", "dumpster", -20.5, 0, 21.6, 90), ("TreeScrap", "tree", -34.6, 0, 14.2, 300),
    # the motel: the dry pool in its court, dumpsters behind it, the south-east corner
    ("PoolDry", "pool_dry", POOL[0], 0, POOL[1], 0), ("DumpsterMotelA", "dumpster", 9.5, 0, 25.0, 180), ("DumpsterMotelB", "dumpster", 12.1, 0, 25.3, 172),
    ("CarMotel", "car_c", 27.4, 0, 20.6, 150), ("TreeMotel", "tree", 19.5, 0, 29.0, 80), ("BushMotel", "bush", 30.0, 0, 21.0, 0), ("TreeEast", "tree", 32.5, 0, 8.0, 160),
    ("TreeSouth", "tree", -9.5, 0, 31.5, 20), ("BushSouth", "bush", 5.5, 0, 33.0, 0), ("RockSouth", "rock", -14.0, 0, 30.5, 110),
]
# Street furniture stands on the sidewalk's flat top (0.15 m: the band 3.45 .. 5.55 m from a road's
# center line, clear of both curb bevels), never sunk to the Floor (street_pads_check).
FURNITURE = ("bench", "news_box", "hydrant", "trash_can", "bus_stop", "yield_sign")
def walk_y(x, z):
    dx, dz = abs(x + 2.5), abs(z)
    if dx < 3.0 or dz < 3.0 or math.hypot(dx, dz) < 6.8:   # a road, or the roundabout's ring
        return 0.0
    return 0.15 if (3.45 <= dx <= 5.55 or 3.45 <= dz <= 5.55) else 0.01   # off the walk: on a paved lot
PROPS = [(n, s_, x, (walk_y(x, z) if s_ in FURNITURE else y), z, yaw) for (n, s_, x, y, z, yaw) in PROPS]
_skip = __import__("os").environ.get("LAYOUT_SKIP", "")   # debugging aid: a regex of Props names to leave out
for (n, s_, x, y, z, yaw) in PROPS:
    if _skip and re.search(_skip, n):
        continue
    node(n, "Props", inst=P % s_, transform=xf(x, y, z, yaw))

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
