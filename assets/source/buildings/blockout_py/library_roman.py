# Medium arena: the library (Roman, 2 storeys, roof stairs, a rotunda reading room).
# DETAIL = False rebuilds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (library_roman_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x 20.6..36.6, z 18..32. Built facing south; the arena turns it 180 degrees
# so the portico faces the open ground to the north.
start((28.6, 0.0, 25.0), detail=DETAIL)
T = 0.3
X0, X1, Z0, Z1 = 20.6, 36.6, 18.0, 32.0
FZ = 20.6
H = 8.6
COLUMNS = (22.4, 26.5, 30.7, 34.8)
for x in COLUMNS:
    column("WallColumn", x, 19.0, 0.5, 0.0, 7.4, "marble")
box("WallPortico", X0, X1, 7.4, H, Z0 + 0.2, FZ, "marble")
hull("WallPediment", [(x, y, z) for z in (Z0 + 0.2, FZ) for (x, y) in ((X0, H), (X1, H), (28.6, H + 1.1))], "marble")
# The portico is closed at both ends (antae): open to the street only, not across the corner.
wall_z("WallAnta", X0, X0 + T, Z0 + 0.2, FZ, 0.0, 7.4, mkey="stone")
wall_z("WallAnta", X1 - T, X1, Z0 + 0.2, FZ, 0.0, 7.4, mkey="stone")
DOOR, BACK = (27.6, 29.6, 0.0, 2.8), (27.8, 29.5, 0.0, 2.45)
S_OPEN = [(23.0, 24.5, 5.0, 6.6)]
W_OPEN = [(24.0, 25.5, 1.0, 2.6), (27.5, 29.0, 5.0, 6.6)]
wall_x("WallS", FZ, FZ + T, X0, X1, 0.0, H, [DOOR] + S_OPEN, mkey="stone")
wall_z("WallW", X0, X0 + T, FZ, Z1, 0.0, H, W_OPEN, mkey="stone", top_crest=True, high=X0)
wall_z("WallE", X1 - T, X1, FZ, Z1, 0.0, H, mkey="stone", top_crest=True, high=X1)
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, [BACK], mkey="stone", top_crest=True, high=Z1)
# Boarded windows (solid: glass behind planks in the detailed model). None on the front or the west wall:
# in the arena those two face spawns E and C.
for (y0, y1) in ((1.1, 2.7), (5.0, 6.6)):
    boards_z(X1, 21.6, 23.1, y0, y1, 1)
for x in (22.3, 32.6):
    boards_x(Z1, x, x + 1.5, 5.0, 6.6, 1)
# Rotunda: a square well through floor 2 with a column at each corner; stairs on the east wall
# (lane A up to floor 2, lane B on to the roof).
LA, LB = (34.3, 36.3), (32.3, 34.3)
SZ0, SZ1 = 24.5, 29.5
WELL = (25.6, 31.6, 23.5, 29.5)
slab("Floor2", X0 + T, X1 - T, FZ + T, Z1 - T, 4.0, [(LA[0], LA[1], SZ0, SZ1), WELL])
ROTUNDA = ((25.4, 23.3), (31.8, 23.3), (25.4, 29.7), (31.8, 29.7))
for (x, z) in ROTUNDA:
    column("WallColumn", x, z, 0.35, 0.0, 7.7, "marble")
ramp("FloorStairs1", "z", LA[0], LA[1], SZ1, SZ0, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], SZ0, SZ1, 4.0, 8.0)
ROOF_HOLE = (22.0, 24.5, 27.0, 29.5)
slab("Roof", X0 + T, X1 - T, FZ + T, Z1 - T, 8.0, [(LB[0], LB[1], SZ0, SZ1), ROOF_HOLE], mkey="roof")
empty("Stair0", (28.6, 0.0, 17.0))
empty("Stair1", (28.6, 0.0, 21.6))
empty("Stair2", (35.3, 0.0, 30.2))
empty("Stair3", (35.3, 4.0, 23.8))
empty("Stair4", (33.3, 4.0, 23.8))
empty("RoofAccess", (33.3, 8.0, 30.3))
empty("Sign", (28.6, 8.0, Z0 + 0.2), 0.0)
if DETAIL:
    exec(open(PY + "library_roman_detail.py").read())
    finish_detail("library_roman")
else:
    ground_floor(X0, X1, Z0 + 0.2, Z1 - T, "marble")
    for c in ((28.6, 3.6, 22.0), (23.0, 3.6, 26.5), (34.0, 3.6, 22.5), (23.0, 7.6, 24.0)):
        room_light(c)
    finish("library_roman")
