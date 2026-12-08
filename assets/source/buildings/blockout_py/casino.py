# Large arena: the casino (Roman, 4 storeys): a palace front of giant columns; behind it the gaming
# floor runs up through three galleries to a dome. The stairs are in the back of house.
# DETAIL = False rebuilds the blockout; True dresses it (casino_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -14..14, z -60..-28; the palace front faces north (the z road).
start((0.0, 0.0, -44.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.4
X0, X1, Z0, Z1 = -14.0, 14.0, -60.0, -28.0
FZ = -31.2                                        # the front wall, behind the columns
NF, TOP, H, CT = 4, 16.0, 16.8, 14.8
COLS = [-12.8, -8.8, -4.4, 4.4, 8.8, 12.8]
for x in COLS:
    column("WallColumn", x, -28.9, 0.65, 0.0, CT, "marble")
box("WallPortico", X0, X1, CT, TOP, FZ, Z1 - 0.1, "marble")
crest_box("WallParapet", X0, X1, TOP, H, Z1 - 0.1 - T, Z1 - 0.1, "marble", Z1 - 0.1)
DOOR, EAST, WEST = (-1.5, 1.5, 0.0, 3.2), (-56.6, -54.9, 0.0, 2.6), (-41.0, -39.0, 0.0, 2.6)
wall_x("WallFront", FZ - T, FZ, X0, X1, 0.0, CT, [DOOR], mkey="stone")
for x in (X0, X1 - T):
    wall_z("WallAnta", x, x + T, FZ, Z1 - 1.6, 0.0, CT, mkey="stone")
    crest_box("WallParapet", x, x + T, TOP, H, FZ, Z1 - 0.1 - T, "stone", X0 if x < 0 else X1)
wall_z("WallW", X0, X0 + T, Z0, FZ - T, 0.0, H, [WEST], mkey="stone", top_crest=True, high=X0)
wall_z("WallE", X1 - T, X1, Z0, FZ - T, 0.0, H, [EAST], mkey="stone", top_crest=True, high=X1)
wall_x("WallS", Z0, Z0 + T, X0 + T, X1 - T, 0.0, H, mkey="stone", top_crest=True, high=Z0)
BK = -53.0                                        # back of house is south of this
holes, route = switchback("x", ((-59.4, -57.5), (-57.3, -55.4)), -4.0, 1.4, NF - 1)
VOID = (-7.0, 7.0, -49.0, -35.0)                  # the gaming floor's atrium, up to the dome
for f in range(1, NF):
    slab("Floor%d" % (f + 1), X0 + T, X1 - T, Z0 + T, FZ - T, 4.0 * f, [holes[f - 1], VOID])
    y = 4.0 * f
    for (x, hi) in ((VOID[0] - 0.2, VOID[0]), (VOID[1], VOID[1])):
        crest_box("WallRail", x, x + 0.2, y, y + 1.0, VOID[2], VOID[3], "marble", hi)
slab("Roof", X0 + T, X1 - T, Z0 + T, FZ, TOP, mkey="roof", t=0.4)
for (x, z) in ((-7.6, -49.6), (7.6, -49.6), (-7.6, -34.4), (7.6, -34.4), (-7.6, -42.0), (7.6, -42.0)):
    column("WallPillar", x, z, 0.42, 0.0, TOP - 0.4, "marble")
# The dome over the gaming floor: a drum and a steep shell (no place to stand on it).
DC, DR = (0.0, -42.0), 7.0
hull("WallDrum", cyl_pts(DC[0], DC[1], DR, TOP, TOP + 1.2, 24), "marble")
DOME = [(1.2, 6.6), (4.2, 5.4), (7.0, 3.3), (9.4, 0.15)]
hull("WallDome", [p for (y, r_) in DOME for p in cyl_pts(DC[0], DC[1], r_, TOP + y, TOP + y + 0.001, 24)], "dome")
for f in range(NF):
    y = 4.0 * f
    d = [(-9.8, -8.2, y, y + 2.5), (7.4, 9.0, y, y + 2.5)]
    wall_x("WallBack", BK - 0.2, BK, X0 + T, X1 - T, y, y + 3.7, d, mkey="inner")
    wall_z("WallOffice", 4.9, 5.1, Z0 + T, BK - 0.2, y, y + 3.7, [(-55.0, -53.6, y, y + 2.4)], mkey="inner")
route_markers([(0.0, 0.0, -26.6), (0.0, 0.0, -33.0), (-9.0, 0.0, -33.6), (-9.0, 0.0, -51.6), (-9.0, 0.0, -54.4), (-5.2, 0.0, -58.45)] + route[1:])
empty("Sign", (0.0, 15.5, Z1 - 0.09), 180.0)
if DETAIL:
    exec(open(PY + "casino_detail.py").read())
    finish_detail("casino")
else:
    ground_floor(X0, X1, Z0 + T, Z1, "marble")
    for f in range(NF):
        for (x, z) in ((-10.5, -42.0), (10.5, -42.0), (0.0, -33.0), (0.0, -51.0), (-10.0, -56.5), (9.0, -56.5)):
            room_light((x, 4.0 * f + 3.6, z))
    finish("casino")
