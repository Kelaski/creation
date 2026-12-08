# Large arena: the courthouse (Roman, 3 storeys): a giant portico on the street, behind it three floors
# of galleries round an open courtyard, with a grand stair rising out of the court.
# DETAIL = False rebuilds the blockout; True dresses it (courthouse_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -14..14, z -16..2.4; the portico faces south (the z road).
start((0.0, 0.0, -7.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.4
X0, X1, Z0, Z1 = -14.0, 14.0, -16.0, 2.4
FZ = -13.0                                        # the front wall, behind the columns
NF, TOP, H, CT = 3, 12.0, 12.8, 11.0
COLS = [-12.9 + 25.8 * k / 7 for k in range(8)]
for x in COLS:
    column("WallColumn", x, -15.2, 0.55, 0.0, CT, "marble")
box("WallPortico", X0, X1, CT, TOP, Z0 + 0.1, FZ, "marble")
crest_box("WallParapet", X0, X1, TOP, H, Z0 + 0.1, Z0 + 0.1 + T, "marble", Z0 + 0.1)
DOOR, BACK, SIDE = (-1.2, 1.2, 0.0, 3.2), (9.0, 10.8, 0.0, 2.6), (-3.4, -1.6, 0.0, 2.6)
YARD = (-5.0, 6.0, -9.4, -1.6)                    # the courtyard, open to the sky
wall_x("WallFront", FZ, FZ + T, X0, X1, 0.0, CT, [DOOR], mkey="stone")
for x in (X0, X1 - T):
    wall_z("WallAnta", x, x + T, Z0 + 1.6, FZ, 0.0, CT, mkey="stone")
    crest_box("WallParapet", x, x + T, TOP, H, Z0 + 0.1 + T, FZ, "stone", X0 if x < 0 else X1)
wall_z("WallW", X0, X0 + T, FZ + T, Z1, 0.0, H, [SIDE], mkey="stone", top_crest=True, high=X0)
wall_z("WallE", X1 - T, X1, FZ + T, Z1, 0.0, H, mkey="stone", top_crest=True, high=X1)
wall_x("WallN", Z1 - T, Z1, X0 + T, X1 - T, 0.0, H, [BACK], mkey="stone", top_crest=True, high=Z1)
# The court's own walls: arches you run through on every floor (open in collision).
W_S = [(-3.4, -0.6), (1.6, 4.4)]
for f in range(NF):
    y = 4.0 * f
    sill = y if f == 0 else y + 1.0
    sp = [(a, b, sill, y + 3.0) for (a, b) in W_S]
    wall_x("WallCourt", YARD[2] - 0.3, YARD[2], YARD[0] - 0.3, YARD[1] + 0.3, y, y + 4.0 - 0.3, sp, mkey="marble")
    wall_x("WallCourt", YARD[3], YARD[3] + 0.3, YARD[0] - 0.3, YARD[1] + 0.3, y, y + 4.0 - 0.3, sp, mkey="marble")
    wz = [(-8.6, -5.8, y, y + 3.0)] if f == 1 else [(-4.6, -2.4, sill, y + 3.0)]
    wall_z("WallCourt", YARD[0] - 0.3, YARD[0], YARD[2], YARD[3], y, y + 3.7, wz, mkey="marble")
    wall_z("WallCourt", YARD[1], YARD[1] + 0.3, YARD[2], YARD[3], y, y + 3.7, [(-6.9, -4.1, sill, y + 3.0)], mkey="marble")
# The grand stair: out of the court, west, onto floor 2; then a flight up the west wall to floor 3.
flight("x", -8.5, -5.9, 1.4, YARD[0] - 0.3 + 0.001, 0.0, 4.0)
flight("z", -13.5, -11.6, -2.4, -7.8, 4.0, 8.0)
H3 = flight_hole("z", -13.5, -11.6, -2.4, -7.8)
CO = (YARD[0] - 0.3, YARD[1] + 0.3, YARD[2] - 0.3, YARD[3] + 0.3)
slab("Floor2", X0 + T, X1 - T, FZ + T, Z1 - T, 4.0, [CO])
slab("Floor3", X0 + T, X1 - T, FZ + T, Z1 - T, 8.0, [CO, H3])
slab("Roof", X0 + T, X1 - T, FZ, Z1 - T, TOP, [CO], mkey="roof")
crest_box("WallRoofRail", CO[0] - 0.0, CO[1], TOP, TOP + 0.7, CO[2] - 0.2, CO[2], "marble", CO[2])
crest_box("WallRoofRail", CO[0] - 0.0, CO[1], TOP, TOP + 0.7, CO[3], CO[3] + 0.2, "marble", CO[3])
# Rooms: the courtroom fills the east wing, two floors of chambers on the west.
for f in range(NF):
    y = 4.0 * f
    if f != 1:
        wall_x("WallRoom", -1.2, -1.0, X0 + T, CO[0], y, y + 3.7, [(-9.4, -8.0, y, y + 2.4)], mkey="inner")
    wall_x("WallRoom", FZ + T + 3.0, FZ + T + 3.2, CO[1], X1 - T, y, y + 3.7, [(9.4, 11.2, y, y + 2.5)], mkey="inner")
route_markers([(0.0, 0.0, -17.4), (0.0, 0.0, -11.2), (3.0, 0.0, -10.4), (3.0, 0.0, -7.2), (-6.4, 4.0, -7.2), (-9.6, 4.0, -2.9), (-12.5, 4.0, -1.6), (-12.5, 8.0, -9.0)])
empty("Sign", (0.0, 11.5, Z0 + 0.09), 0.0)
if DETAIL:
    exec(open(PY + "courthouse_detail.py").read())
    finish_detail("courthouse")
else:
    ground_floor(X0, X1, Z0, Z1 - T, "marble")
    for f in range(NF):
        for (x, z) in ((-9.5, -11.0), (0.0, -11.2), (9.5, -11.0), (-9.5, -5.0), (10.0, -5.0), (0.0, 0.2), (-9.5, 0.6)):
            room_light((x, 4.0 * f + 3.6, z))
    finish("courthouse")
