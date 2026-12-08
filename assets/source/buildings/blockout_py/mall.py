# Medium arena anchor: the mall (modern angular, 4 storeys, roof stairs).
# DETAIL = False rebuilds the blockout (visible -convcol pieces); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (mall_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x -6..20, z -43..-13. The north wall stands 1.2 m back
# from the lot line so the canopy and the leaning upper front stay inside the lot.
start((7.0, 0.0, -28.0), detail=DETAIL)
T = 0.3
X0, X1, Z0, ZN = -6.0, 20.0, -43.0, -14.2
H = 16.6  # roof 16 + parapet
CH = 4.0  # the north-east corner is cut off at 45 degrees
XC = X1 - CH
# Shell. North (street): the wide entrance, broken glass above. West: a side door onto the x road.
DOOR, SIDE, BACK = (5.0, 9.0, 0.0, 3.2), (-24.0, -22.0, 0.0, 2.6), (13.0, 14.7, 0.0, 2.45)
N_OPEN, N_SLOT = (-3.5, -1.0, 5.0, 6.6), (12.0, 14.5, 9.0, 10.6)
E_SHOP, E_OPEN, W_OPEN = (-36.0, -32.0, 0.8, 3.0), (-26.0, -23.0, 5.0, 6.6), (-27.0, -25.0, 9.0, 10.6)
wall_x("WallN", ZN - T, ZN, X0, XC, 0.0, H, [DOOR, N_OPEN, N_SLOT],
       mkey="panel", top_crest=True, high=ZN)
wall_z("WallE", X1 - T, X1, Z0, ZN - CH, 0.0, H, [E_SHOP, E_OPEN],
       mkey="panel", top_crest=True, high=X1)
wall_x("WallS", Z0, Z0 + T, X0, X1, 0.0, H, [BACK], mkey="panel", top_crest=True, high=Z0)
wall_z("WallW", X0, X0 + T, Z0, ZN, 0.0, H, [SIDE, W_OPEN],
       mkey="panel", top_crest=True, high=X0)
D = T * 0.7071
hull("WallChamfer", [(XC, y, ZN) for y in (0.0, H)] + [(X1, y, ZN - CH) for y in (0.0, H)]
     + [(XC - D, y, ZN - D) for y in (0.0, H - 0.52)] + [(X1 - D, y, ZN - CH - D) for y in (0.0, H - 0.52)], "glass_bk")
# The angular front: a steep canopy over the entrance and a folded prow on the upper storeys. Both
# tops fall 60 degrees, so neither is a place to stand.
hull("WallCanopy", [(x, y, z) for x in (3.5, 10.5) for (y, z) in ((3.2, ZN), (5.3, ZN), (3.2, ZN + 1.2))], "panel2")
hull("WallProw", [(x, y, z) for x in (-2.0, 14.0) for (y, z) in ((8.0, ZN), (H - 1.74, ZN + 1.0), (H, ZN))], "glass_bk")
# Stair core in the south-west corner: two lanes side by side, four flights up to the roof.
LA, LB = (-5.7, -3.7), (-3.7, -1.7)
SZ0, SZ1 = -41.0, -36.0
HOLE_A, HOLE_B = (LA[0], LA[1], SZ0, SZ1), (LB[0], LB[1], SZ0, SZ1)
ramp("FloorStairs1", "z", LA[0], LA[1], SZ1, SZ0, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], SZ0, SZ1, 4.0, 8.0)
ramp("FloorStairs3", "z", LA[0], LA[1], SZ1, SZ0, 8.0, 12.0)
ramp("FloorStairs4", "z", LB[0], LB[1], SZ0, SZ1, 12.0, 16.0)
# Atrium through every floor, crossed by a walkway on floor 2 (east-west) and floor 3 (north-south).
AX0, AX1, AZ0, AZ1 = 3.0, 11.0, -35.0, -21.0
ATRIUM = {
    4.0: [(AX0, AX1, AZ0, -29.0), (AX0, AX1, -27.0, AZ1)],
    8.0: [(AX0, 6.0, AZ0, AZ1), (8.0, AX1, AZ0, AZ1)],
    12.0: [(AX0, AX1, AZ0, AZ1)],
}
for (k, y) in enumerate((4.0, 8.0, 12.0)):
    stair = HOLE_A if k % 2 == 0 else HOLE_B
    slab("Floor%d" % (k + 2), X0 + T, XC, Z0 + T, ZN - T, y, [stair] + ATRIUM[y])
    slab("Floor%d" % (k + 2), XC, X1 - T, Z0 + T, ZN - CH, y)
    prism("Floor%d" % (k + 2), [(XC, ZN - CH), (X1 - T, ZN - CH), (XC, ZN - T - 0.1)], y - 0.3, y, "floor")
ROOF_HOLE = (13.0, 15.5, -40.0, -37.0)
slab("Roof", X0 + T, XC, Z0 + T, ZN - T, 16.0, [HOLE_B, ROOF_HOLE], mkey="roof")
slab("Roof", XC, X1 - T, Z0 + T, ZN - CH, 16.0, mkey="roof")
prism("Roof", [(XC, ZN - CH), (X1 - T, ZN - CH), (XC, ZN - T - 0.1)], 15.7, 16.0, "roof")
# A dead escalator from the atrium floor up to the floor 2 walkway.
ramp("FloorEscalator", "z", 9.0, 11.0, -22.0, -27.0, 0.0, 4.0, mkey="rubble")
# Shop fronts along the east side of the ground floor.
SHOP_DOORS = [(-38.0, -35.5, 0.0, 2.6), (-32.4, -30.4, 0.0, 2.6), (-23.0, -20.5, 0.0, 2.6)]
wall_z("WallShop", 14.0, 14.3, Z0 + T, -18.5, 0.0, 3.7, SHOP_DOORS, mkey="inner")
for z in (-33.0, -25.5):
    wall_x("WallShop", z, z + 0.3, 14.3, X1 - T, 0.0, 3.7, mkey="inner")
empty("Stair0", (7.0, 0.0, -12.4))
empty("Stair1", (7.0, 0.0, -15.6))
empty("Stair2", (-4.7, 0.0, -35.4))
empty("Stair3", (-4.7, 4.0, -41.8))
empty("Stair4", (-2.7, 4.0, -41.8))
empty("Stair5", (-2.7, 8.0, -35.4))
empty("Stair6", (-4.7, 8.0, -35.4))
empty("Stair7", (-4.7, 12.0, -41.8))
empty("Stair8", (-2.7, 12.0, -41.8))
empty("RoofAccess", (-2.7, 16.0, -35.2))
empty("Sign", (7.0, 6.6, ZN), 180.0)
if DETAIL:
    exec(open(PY + "mall_detail.py").read())
    finish_detail("mall")
else:
    ground_floor(X0 + T, XC, Z0 + T, ZN - T)
    ground_floor(XC, X1 - T, Z0 + T, ZN - CH)
    prism("GroundFloor", [(XC, ZN - CH), (X1 - T, ZN - CH), (XC, ZN - T - 0.1)], 0.0, 0.015, "floor", collide=False)
    # Blockout room lights (the detail pass replaces them with real fixtures).
    for c in ((7.0, 3.6, -17.5), (-2.0, 3.6, -30.0), (17.0, 3.6, -29.3), (17.0, 3.6, -38.0), (7.0, 7.6, -18.0), (-2.0, 7.6, -25.0), (7.0, 11.6, -18.0), (-2.0, 15.6, -25.0)):
        room_light(c)
    finish("mall")
