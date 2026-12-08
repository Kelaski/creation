# Large arena: the library (Roman, 2 storeys, roof stairs): a long colonnade down two sides, reading
# rooms behind it, one stair on to the roof.
# DETAIL = False rebuilds the blockout; True dresses it (library_grand_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x 26..40, z 30..46; colonnades on the west (x road) and south (z road).
start((33.0, 0.0, 38.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, X1, Z0, Z1 = 26.2, 40.0, 30.2, 46.0
WX, WZ = 28.8, 32.8                               # the walls behind the columns
TOP, H, CT = 8.0, 8.7, 7.4                        # roof, parapets, the columns' tops
COLS_W = [30.9 + 2.85 * k for k in range(6)]
COLS_S = [26.9 + 2.5 * k for k in range(1, 6)]
for z in COLS_W:
    column("WallColumn", 26.9, z, 0.42, 0.0, CT, "marble")
for x in COLS_S:
    column("WallColumn", x, 30.9, 0.42, 0.0, CT, "marble")
# The entablature over the columns, and the colonnade's ceiling.
box("WallPortico", X0, WX, CT, TOP, Z0, Z1, "marble")
box("WallPortico", WX, X1, CT, TOP, Z0, WZ, "marble")
crest_box("WallParapet", X0, X0 + T, TOP, H, Z0, Z1, "marble", X0)
crest_box("WallParapet", X0 + T, X1, TOP, H, Z0, Z0 + T, "marble", Z0)
DOOR, SDOOR = (37.4, 39.4, 0.0, 2.8), (34.85, 36.45, 0.0, 2.5)  # each between two columns
wall_x("WallAnta", Z1 - T, Z1, X0, WX, 0.0, CT, mkey="stone")
wall_z("WallAnta", X1 - T, X1, Z0, WZ, 0.0, CT, mkey="stone")
wall_z("WallW", WX, WX + T, WZ, Z1, 0.0, TOP - 0.3, [DOOR], mkey="stone")
wall_x("WallS", WZ, WZ + T, WX + T, X1, 0.0, TOP - 0.3, [SDOOR], mkey="stone")
wall_z("WallE", X1 - T, X1, WZ + T, Z1, 0.0, H, mkey="stone", top_crest=True, high=X1)
wall_x("WallN", Z1 - T, Z1, WX + T, X1 - T, 0.0, H, mkey="stone", top_crest=True, high=Z1)
crest_box("WallParapet", X0 + T, WX + T, TOP, H, Z1 - T, Z1, "stone", Z1)
# Two flights along the north wall, the second on to the roof.
holes, route = switchback("x", ((43.8, 45.6), (41.8, 43.6)), 31.2, 36.6, 2)
slab("Floor2", WX + T, X1 - T, WZ + T, Z1 - T, 4.0, [holes[0], (32.6, 36.4, 35.4, 38.8)])
slab("Roof", WX, X1 - T, WZ, Z1 - T, TOP, [holes[1]], mkey="roof")
box("WallStair", 31.2, 36.6, 4.0, 5.0, 41.55, 41.7, "inner")
wall_x("WallStacks", 41.0, 41.2, WX + T + 1.8, X1 - T, 0.0, 3.7, [(37.6, 39.0, 0.0, 2.4)], mkey="inner")
route_markers([(24.8, 0.0, 38.4), (30.2, 0.0, 38.4), (30.0, 0.0, 44.7)] + route[1:], roof=(31.0 - 1.1, TOP, 39.4))
empty("Sign", (X0 - 0.01, 7.9, 38.0), 90.0)
if DETAIL:
    exec(open(PY + "library_grand_detail.py").read())
    finish_detail("library_grand")
else:
    ground_floor(X0, X1, Z0, Z1, "marble")
    for c in ((31.5, 3.6, 36.0), (37.5, 3.6, 36.0), (31.5, 7.6, 36.0), (37.5, 7.6, 36.0), (33.5, 7.6, 44.0), (38.4, 3.6, 43.6)):
        room_light(c)
    finish("library_grand")
