# Large arena: the sports hall (modern angular, 2 storeys): along its street side the roof folds down in
# two short slopes that meet in a valley at the pavement, right in front of the doors: run up either one
# (the roof access), slide down it and up the other.
# DETAIL = False rebuilds the blockout; True dresses it (sports_hall_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -48..-26, z -52..-28; the valley opens east (the x road).
start((-37.0, 0.0, -40.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, XM, X1, Z0, Z1 = -48.0, -33.0, -26.0, -52.0, -28.0
TOP, H = 8.0, 8.6
V0, V1 = -41.6, -38.4                             # the valley's floor
run = (V0 - Z0) - T                               # each slope's run: 8 m up over 10.1 m (38.4 degrees)
DOOR, WDOOR = (-41.0, -39.0, 0.0, 2.7), (-31.6, -29.9, 0.0, 2.5)
SA, SB = (-30.4, -28.7, 0.0, 2.45), (-30.4, -28.7, 0.0, 2.45)
slope("RoofSlide", "z", XM, X1, V0, 0.0, Z0 + T, TOP, mkey="panel2")
slope("RoofSlide", "z", XM, X1, V1, 0.0, Z1 - T, TOP, mkey="panel2")
# The slopes' outer sides, and the ends under their tops (each a store room with its door).
for (a, b) in ((V0 - 0.5, Z0), (V1 + 0.5, Z1)):
    wedge("WallSide", "z", X1 - T, X1, [(a, 0.0), (b, 0.0), (b, TOP - 0.3)], "panel")
wall_x("WallS", Z0, Z0 + T, X0, XM, 0.0, H, mkey="panel", top_crest=True, high=Z0)
wall_x("WallN", Z1 - T, Z1, X0, XM, 0.0, H, mkey="panel", top_crest=True, high=Z1)
wall_x("WallS", Z0, Z0 + T, XM, X1 - T, 0.0, H, [SA], mkey="panel", top_crest=True, high=Z0)
wall_x("WallN", Z1 - T, Z1, XM, X1 - T, 0.0, H, [SB], mkey="panel", top_crest=True, high=Z1)
wall_z("WallW", X0, X0 + T, Z0 + T, Z1 - T, 0.0, H, [WDOOR], mkey="panel", top_crest=True, high=X0)
S1, S2 = (-50.4, -48.8, 0.0, 2.4), (-31.2, -29.6, 0.0, 2.4)
wall_z("WallMid", XM - T, XM, Z0 + T, Z1 - T, 0.0, TOP - 0.3, [DOOR, S1, S2], mkey="panel")
slab("Roof", X0 + T, XM, Z0 + T, Z1 - T, TOP, mkey="roof")
# A spectators' gallery along the west wall and the north end, its stair against the north wall.
GX, GZ = -44.2, -32.2
flight("x", Z1 - T - 2.0, Z1 - T, -34.6, -40.0, 0.0, 4.0)
slab("Floor2", X0 + T, GX, Z0 + T, Z1 - T, 4.0)
slab("Floor2", GX, -33.3, GZ, Z1 - T, 4.0, [(-40.0, -33.3, Z1 - T - 2.0, Z1 - T)])
crest_box("WallRail", GX - 0.2, GX, 4.0, 5.0, Z0 + T, GZ, "panel", GX)
route_markers([(-24.6, 0.0, -40.0), (-29.5, 0.0, -40.0), (-29.5, 0.6, V0 - 0.76), (-29.5, TOP, Z0 + T + 0.2)], roof=(-34.6, TOP, -50.4))
empty("Sign", (XM + 0.01, 4.6, -40.0), -90.0)
if DETAIL:
    exec(open(PY + "sports_hall_detail.py").read())
    finish_detail("sports_hall")
else:
    ground_floor(X0 + T, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
    for c in ((-39.0, 7.6, -46.0), (-39.0, 7.6, -38.0), (-46.0, 3.6, -46.0), (-46.0, 3.6, -36.0), (-39.0, 3.6, -30.6), (-29.6, 3.6, -50.6), (-29.6, 3.6, -29.6), (-46.0, 7.6, -40.0)):
        room_light(c)
    finish("sports_hall")
