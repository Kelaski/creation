# Medium arena: the theater (Roman, 2 storeys, columned portico).
# DETAIL = False rebuilds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (theater_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x -6..16, z 0..20; the portico faces south (the z road).
start((5.0, 0.0, 10.0), detail=DETAIL)
T = 0.3
X0, X1, Z0, Z1 = -6.0, 16.0, 0.0, 20.0
FZ = 3.0  # the front wall, behind the colonnade
H = 8.6
# Portico: six tall columns to weave and wall-run between, a heavy beam and a low pediment.
COLUMNS = (-4.6, -0.76, 3.08, 6.92, 10.76, 14.6)
for x in COLUMNS:
    column("WallColumn", x, 1.0, 0.55, 0.0, 7.4, "marble")
box("WallPortico", X0, X1, 7.4, H, Z0 + 0.2, FZ, "marble")
hull("WallPediment", [(x, y, z) for z in (Z0 + 0.2, FZ) for (x, y) in ((X0, H), (X1, H), (5.0, H + 1.5))], "marble")
# The portico is closed at both ends (antae): open to the street only, not across the corner.
wall_z("WallAnta", X0, X0 + T, Z0 + 0.2, FZ, 0.0, 7.4, mkey="stone")
wall_z("WallAnta", X1 - T, X1, Z0 + 0.2, FZ, 0.0, 7.4, mkey="stone")
DOOR, SIDE, BACK = (3.5, 6.5, 0.0, 3.0), (12.0, 13.7, 0.0, 2.45), (13.6, 15.3, 0.0, 2.45)
S_OPEN = [(-3.5, -1.5, 0.8, 2.8), (11.5, 13.5, 0.8, 2.8)]
E_OPEN, W_OPEN = [(5.0, 6.5, 5.0, 6.6)], [(15.5, 17.0, 5.0, 6.6)]
wall_x("WallS", FZ, FZ + T, X0, X1, 0.0, H, [DOOR] + S_OPEN, mkey="stone")
E_BREACH = [(8.0, 12.0, 0.0, 3.4)]
wall_z("WallE", X1 - T, X1, FZ, Z1, 0.0, H, E_BREACH + E_OPEN, mkey="stone", crested=E_BREACH, top_crest=True, high=X1)
wall_z("WallW", X0, X0 + T, FZ, Z1, 0.0, H, [SIDE] + W_OPEN, mkey="stone", top_crest=True, high=X0)
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, [BACK], mkey="stone", top_crest=True, high=Z1)
# Lobby balcony at 4 m looking down on the hall; the stair runs up the west wall.
LANE = (-5.7, -3.7)
slab("Floor2", X0 + T, X1 - T, FZ + T, 11.0, 4.0, [(LANE[0], LANE[1], 4.8, 9.8)])
ramp("FloorStairs", "z", LANE[0], LANE[1], 9.8, 4.8, 0.0, 4.0)
box("WallRail", -3.6, X1 - T, 4.0, 5.0, 10.9, 11.0, "inner")
# The stage (a mantle up) with wings either side; the back door is in the east wing.
box("FloorStage", -3.0, 13.0, 0.0, 1.2, 15.5, Z1 - T, "floor")
ROOF_HOLE = (6.0, 9.0, 12.0, 15.0)
slab("Roof", X0 + T, X1 - T, FZ + T, Z1 - T, 8.0, [ROOF_HOLE], mkey="roof")
empty("Stair0", (5.0, 0.0, -1.0))
empty("Stair1", (5.0, 0.0, 4.4))
empty("Stair2", (-4.7, 0.0, 10.4))
empty("Stair3", (-4.7, 4.0, 4.1))
empty("Sign", (5.0, 8.0, Z0 + 0.2), 0.0)
if DETAIL:
    exec(open(PY + "theater_detail.py").read())
    finish_detail("theater")
else:
    ground_floor(X0, X1, Z0 + 0.2, Z1 - T, "marble")
    for c in ((5.0, 3.6, 5.5), (5.0, 7.6, 13.0), (5.0, 7.6, 17.5)):
        room_light(c)
    finish("theater")
