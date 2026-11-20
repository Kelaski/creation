# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 6) keeps the
# same collision as invisible -convcolonly bodies and dresses it (bungalow_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = "~/Documents/creation/assets/source/buildings/blockout_py/"
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((22.5, 0.0, -20.0), detail=DETAIL)
T = 0.3
EAVE = 3.0  # wall top = eave: mantle-reachable from a jump (apex ~1.28 + mantle_max 1.9 = 3.18)
RIDGE = EAVE + 4.5 * 0.4663  # 25 deg
wall_x("WallN", -15.0 - T, -15.0, 18.0, 27.0, 0.0, EAVE, [(21.0, 22.4, 0.0, 2.3), (24.0, 25.4, 1.0, 2.4)], mkey="wall4")
boards_x(-15.0, 19.0, 20.4, 1.0, 2.4, 1)
wall_z("WallW", 18.0, 18.0 + T, -25.0, -15.0, 0.0, EAVE, [(-20.0, -18.6, 1.0, 2.4)], mkey="wall4")
boards_z(18.0, -23.5, -22.1, 1.0, 2.4, -1)
wall_z("WallE", 27.0 - T, 27.0, -25.0, -15.0, 0.0, EAVE, mkey="wall4")
boards_z(27.0, -19.0, -17.6, 1.0, 2.4, 1)
boards_z(27.0, -23.0, -21.6, 1.0, 2.4, 1)
# Back (south) wall blown out.
wall_x("WallS", -25.0, -25.0 + T, 18.0, 27.0, 0.0, EAVE, [(23.0, 26.0, 0.0, 2.6), (23.6, 25.4, 2.6, 2.85)], mkey="wall4")
# Gable ends north and south; roof ridge along z at x 22.5 (25 deg). The roof slabs stop flush
# with the long walls (no overhang to hit your head on), their top edge at the wall top.
for (z0, z1) in ((-15.0 - T, -15.0), (-25.0, -25.0 + T)):
    hull("WallGable", [(x, y, z) for z in (z0, z1) for (x, y) in ((18.0, EAVE - 0.1), (27.0, EAVE - 0.1), (22.5, RIDGE - 0.3))], "wall4")
k = 0.4663
for (xa, xb, nm) in ((18.0, 22.5, "RoofW"), (22.5, 27.0, "RoofE")):
    pts = []
    for z in (-25.3, -14.7):
        for x in (xa, xb):
            # The eave edge stands 2 cm proud of the wall face (never flush with it: z-fighting,
            # ruling R17), far too little to hit your head on.
            xo = x - 0.02 if x == 18.0 else (x + 0.02 if x == 27.0 else x)
            top = RIDGE - abs(x - 22.5) * k
            pts += [(xo, top, z), (xo, top - 0.25, z)]
    hull(nm, pts, "roof")
# Partitions: living room north; bedroom (west) and kitchen (east) south.
wall_x("WallPart", -20.8, -20.5, 18.0 + T, 27.0 - T, 0.0, EAVE, [(19.5, 20.7, 0.0, 2.2), (23.5, 24.7, 0.0, 2.2)], mkey="inner")
wall_z("WallPart", 22.0, 22.3, -25.0 + T, -20.8, 0.0, EAVE, [(-23.5, -22.5, 0.0, 2.2)], mkey="inner")
empty("Stair0", (21.7, 0.0, -14.5))
empty("Stair1", (21.7, 0.0, -16.5))
# Sign carrier: a realtor yard sign on the front lawn, east of the path.
empty("Sign", (24.6, 0.0, -14.5), 180.0)
if DETAIL:
    exec(open(PY + "bungalow_detail.py").read())
    finish_detail("bungalow")
else:
    finish("bungalow")
