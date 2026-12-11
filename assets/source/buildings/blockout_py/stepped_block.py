# Large arena: the stepped housing block (brutalist, 4 storeys): each storey steps back over the one
# under it, so the south side is a stair of roof terraces, with a planter on each to mantle up by.
# DETAIL = False rebuilds the blockout; True dresses it (stepped_block_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -13.6..1.4, z 30.5..45.5; the terraces face south (the z road).
start((-6.1, 0.0, 38.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, X1, Z1 = -13.6, 1.4, 45.5
STEP = 2.5
ZF = [30.5 + STEP * f for f in range(4)]          # each storey's front
NF, TOP, H = 4, 16.0, 16.6
DOOR, SIDE = (-8.0, -6.0, 0.0, 2.6), (39.0, 40.7, 0.0, 2.45)
TERR = [(-3.6, -2.2), (-11.6, -10.2), (-3.6, -2.2)]  # floors 2..4: the doors out to the terrace
holes, route = switchback("x", ((43.2, 45.1), (41.2, 43.0)), -10.0, -4.8, NF - 1)
for f in range(NF):
    y0, y1, z0 = 4.0 * f, 4.0 * f + 4.0, ZF[f]
    top = H if f == NF - 1 else y1 - 0.3
    ops = [DOOR] if f == 0 else [(TERR[f - 1][0], TERR[f - 1][1], y0, y0 + 2.4)]
    crest = dict(top_crest=True) if f == NF - 1 else {}
    wall_x("WallS", z0, z0 + T, X0, X1, y0, top, ops, mkey="concrete", **(dict(crest, high=z0) if crest else {}))
    wall_z("WallW", X0, X0 + T, z0 + T, Z1, y0, top, [SIDE] if f == 0 else [], mkey="concrete", **(dict(crest, high=X0) if crest else {}))
    wall_z("WallE", X1 - T, X1, z0 + T, Z1, y0, top, mkey="concrete", **(dict(crest, high=X1) if crest else {}))
    wall_x("WallN", Z1 - T, Z1, X0 + T, X1 - T, y0, top, mkey="concrete", **(dict(crest, high=Z1) if crest else {}))
    if f:
        slab("Floor%d" % (f + 1), X0, X1, ZF[f - 1], Z1, y0, [holes[f - 1]], mkey="concrete")
        # The terrace: a low parapet along its edge and ends.
        crest_box("WallParapet", X0, X1, y0, y0 + 0.8, ZF[f - 1], ZF[f - 1] + 0.25, "concrete", ZF[f - 1])
        for x in (X0, X1 - 0.25):
            crest_box("WallParapet", x, x + 0.25, y0, y0 + 0.8, ZF[f - 1] + 0.25, z0, "concrete", X0 if x == X0 else X1)
slab("Roof", X0 + T, X1 - T, ZF[3] + T, Z1 - T, TOP, mkey="roof")
# Planters to mantle up by, one per terrace (the top roof has none).
PLANTERS = [(-0.9, 1.1, ZF[0] + 1.2, ZF[1], 4.0), (-13.3, -12.0, ZF[1] + 1.2, ZF[2], 8.0)]
for (a0, a1, b0, b1, y) in PLANTERS:
    box("FloorPlanter", a0, a1, y, y + 2.0, b0, b1, "concrete_dk")
# Inside: one wall across each floor, in front of the stairs.
for f in range(NF):
    y = 4.0 * f
    d = [(-12.9, -11.4, y, y + 2.4), (-3.4, -1.9, y, y + 2.4)]
    wall_x("WallHall", 40.6, 40.8, X0 + T, X1 - T, y, y + 3.7, d, mkey="inner")
    if f < 3:
        xm = -5.4 if f == 0 else -7.0
        dz = 38.0 if f < 2 else 38.4
        wall_z("WallFlat", xm - 0.1, xm + 0.1, ZF[f] + T, 40.6, y, y + 3.7, [(dz, dz + 1.3, y, y + 2.4)], mkey="inner")
route_markers([(-7.0, 0.0, 29.0), (-7.0, 0.0, 32.5), (-12.1, 0.0, 39.4), (-12.1, 0.0, 41.8)] + route)
empty("Sign", (-7.0, 3.3, ZF[0]), 0.0)  # on the wall: no gap behind the sign
if DETAIL:
    exec(open(PY + "stepped_block_detail.py").read())
    finish_detail("stepped_block")
else:
    ground_floor(X0 + T, X1 - T, ZF[0] + T, Z1 - T, "concrete_dk")
    for f in range(NF):
        for x in (-10.0, -2.5):
            room_light((x, 4.0 * f + 3.5, 39.6))
        room_light((-7.0, 4.0 * f + 3.5, 43.1))
    finish("stepped_block")
