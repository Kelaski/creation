# Large arena: the school (brutalist, 3 storeys): two classroom blocks with an open breezeway between
# them, joined over it by raised walkways on both upper floors.
# DETAIL = False rebuilds the blockout; True dresses it (school_brutal_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -46..-26, z 30..54; the breezeway opens east (the x road).
start((-36.0, 0.0, 42.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, X1 = -46.0, -26.0
A0, A1, B0, B1 = 30.0, 40.5, 44.5, 54.0           # the two blocks; the breezeway is between them
NF, TOP, H = 3, 12.0, 12.6
BR = (-38.0, -34.0)                               # the walkways across (x)
DA, DB, DS = (-37.0, -35.0, 0.0, 2.6), (-37.0, -35.0, 0.0, 2.6), (-30.4, -28.4, 0.0, 2.6)
brd = [(BR[0] + 0.8, BR[1] - 0.8, y, y + 2.5) for y in (4.0, 8.0)]
holes, route = switchback("z", ((-45.5, -43.6), (-43.4, -41.5)), 32.0, 37.2, NF - 1)
wall_x("WallS", A0, A0 + T, X0, X1, 0.0, H, [DS], mkey="concrete", top_crest=True, high=A0)
wall_x("WallA", A1 - T, A1, X0, X1, 0.0, H, [DA] + brd, mkey="concrete", top_crest=True, high=A1)
wall_x("WallB", B0, B0 + T, X0, X1, 0.0, H, [DB] + brd, mkey="concrete", top_crest=True, high=B0)
wall_x("WallN", B1 - T, B1, X0, X1, 0.0, H, mkey="concrete", top_crest=True, high=B1)
for (z0, z1) in ((A0 + T, A1 - T), (B0 + T, B1 - T)):
    wall_z("WallW", X0, X0 + T, z0, z1, 0.0, H, mkey="concrete", top_crest=True, high=X0)
    wall_z("WallE", X1 - T, X1, z0, z1, 0.0, H, mkey="concrete", top_crest=True, high=X1)
for f in (1, 2):
    y = 4.0 * f
    slab("Floor%d" % (f + 1), X0 + T, X1 - T, A0 + T, A1 - T, y, [holes[f - 1]], mkey="concrete")
    slab("Floor%d" % (f + 1), X0 + T, X1 - T, B0 + T, B1 - T, y, mkey="concrete")
    box("FloorBridge", BR[0], BR[1], y - 0.4, y, A1, B0, "concrete_dk")
    for (x, hi) in ((BR[0], BR[0]), (BR[1] - 0.2, BR[1])):
        crest_box("WallBridge", x, x + 0.2, y, y + 1.1, A1, B0, "concrete", hi)
slab("Roof", X0 + T, X1 - T, A0 + T, A1 - T, TOP, mkey="roof")
slab("Roof", X0 + T, X1 - T, B0 + T, B1 - T, TOP, mkey="roof")
# The breezeway's two blade walls: you weave between them, and nobody sees through it.
box("WallBlade", -42.2, -41.8, 0.0, 3.4, A1, A1 + 2.3, "concrete_dk")
box("WallBlade", -31.2, -30.8, 0.0, 3.4, B0 - 2.3, B0, "concrete_dk")
# Classrooms: block A has a corridor along the breezeway side, block B is two rooms a floor.
COR = 36.9
for f in range(NF):
    y = 4.0 * f
    rooms = [(-34.6, -33.2, y, y + 2.4), (-28.6, -27.2, y, y + 2.4)]
    lob = [(-40.6, -35.8, y, y + 3.0)] if f == 0 else [(-39.8, -38.4, y, y + 2.4)]
    wall_x("WallCorridor", COR, COR + 0.2, -41.3, X1 - T, y, y + 3.7, rooms + lob, mkey="inner")
    wall_z("WallStair", -41.5, -41.3, 31.6, COR + 0.2, y, y + 3.7, mkey="inner")
    wall_z("WallClass", -35.3, -35.1, A0 + T, COR, y, y + 3.7, mkey="inner")
    wall_z("WallClass", -36.1 - 2.6, -36.1 - 2.4, B0 + T, B1 - T, y, y + 3.7, [(46.2, 47.6, y, y + 2.4)], mkey="inner")
    wall_z("WallClass", -33.2, -33.0, B0 + T, B1 - T, y, y + 3.7, [(46.2, 47.6, y, y + 2.4)], mkey="inner")
route_markers([(-36.0, 0.0, 42.4), (-36.0, 0.0, 38.8), (-40.2, 0.0, 38.6), (-40.4, 0.0, 31.0), (-44.5, 0.0, 31.0)] + route[1:])
empty("Sign", (X1 + 0.01, 10.6, 35.2), -90.0)
if DETAIL:
    exec(open(PY + "school_brutal_detail.py").read())
    finish_detail("school_brutal")
else:
    ground_floor(X0 + T, X1 - T, A0 + T, A1 - T, "concrete_dk")
    ground_floor(X0 + T, X1 - T, B0 + T, B1 - T, "concrete_dk")
    for f in range(NF):
        for (x, z) in ((-43.0, 34.5), (-38.4, 34.0), (-30.6, 33.6), (-34.0, 38.6), (-42.0, 49.5), (-36.0, 49.5), (-29.8, 49.5)):
            room_light((x, 4.0 * f + 3.5, z))
    finish("school_brutal")
