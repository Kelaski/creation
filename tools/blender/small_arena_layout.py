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
markers("TeamZones", [("TeamZoneA", -24.0, 0.05, 16.5), ("TeamZoneB", 18.0, 0.05, -25.0), ("TeamZoneC", 10.0, 0.05, 12.5), ("TeamZoneD", 24.4, 0.05, -9.6)])
markers("Spawns", [("SpawnA", 30.5, 0.05, -13.5), ("SpawnB", 30.5, 0.05, 13.5), ("SpawnC", 23.5, 0.05, 24.5), ("SpawnD", -10.0, 0.05, -34.5),
                   ("SpawnE", -11.3, 0.05, 23.0), ("SpawnF", -23.5, 0.05, -15.5), ("SpawnG", 7.5, 0.05, 20.0)])

P = "res://props/street/%s.tscn"
# ---- the overgrown town square: the statue on a round island where the streets cross.
node("Square", ".", "Node3D", transform=xf(-2.5, 0, 0))
node("Statue", "Square", inst=P % "statue", transform=xf(0, 0, 0, 20))

node("Streets", ".", "Node3D", script=E("Script", "res://world/city/city_streets.gd"), spec=E("Resource", "res://maps/streets/small_streets.tres"))

# ---- rim: the welcome sign where Main Street comes in from the west, the billboards.
node("Rim", ".", "Node3D")
node("WelcomeSign", "Rim", inst=P % "welcome_sign", transform=xf(-31.0, 0, 15.5, face(-31.0, 15.5)), width="6.7")
BOARDS = [("BillboardLot", 19.0, 0, -27.0, face(19.0, -27.0), "GLORP COLA", "Now with 40% more fizz", "Color(0.72156864, 0.23921569, 0.2, 1)", "Color(1, 0.95686275, 0.8392157, 1)"),
          ("BillboardScrap", -26.5, 0, 20.5, face(-26.5, 20.5), "ACME REALTY", "Your future starts here", "Color(0.16, 0.36, 0.5, 1)", "Color(1, 0.95, 0.84, 1)")]
for (n, x, y, z, yaw, h, s, bc, tc) in BOARDS:
    node(n, "Rim", inst=P % "billboard", transform=xf(x, y, z, yaw), headline=S(h), subline=S(s), board_color=bc, text_color=tc, width="8.0")

# ---- props: wrecks on the street ends (first pass; the rest of the dressing follows).
node("Props", ".", "Node3D")
for (n, s, x, y, z, yaw) in [("BusStop", "bus_stop", 29.5, 0, -7.8, 0)]:
    node(n, "Props", inst=P % s, transform=xf(x, y, z, yaw))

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
