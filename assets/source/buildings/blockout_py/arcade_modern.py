# Medium arena: the arcade (modern angular, 2 storeys): two folded fins on the front and a sloped
# canopy over the door.
# DETAIL = False rebuilds the blockout (visible -convcol pieces); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (arcade_modern_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x 18.6..33.6, z 0..15; the door faces south (the z road).
start((26.1, 0.0, 7.5), detail=DETAIL)
T = 0.3
X0, X1, Z0, Z1 = 18.6, 33.6, 0.0, 15.0
FZ = 2.5  # the front wall, behind the fins and the canopy
H = 8.6
DOOR, BACK = (25.1, 27.1, 0.0, 2.6), (30.0, 31.7, 0.0, 2.45)
SHOW_W, SHOW_E, BIG = (22.4, 24.4, 0.8, 2.6), (27.8, 29.8, 0.8, 2.6), (24.0, 28.2, 5.0, 6.6)
W_OPEN, E_OPEN = (9.0, 11.0, 5.0, 6.6), (5.0, 7.0, 1.0, 2.6)
MZ, HOLE = 8.6, (20.0, 23.0, 4.0, 7.0)  # the upper floor's front edge; the hole in the roof
wall_x("WallS", FZ, FZ + T, X0, X1, 0.0, H, [DOOR, SHOW_W, SHOW_E, BIG],
       mkey="panel2", top_crest=True, high=FZ)
# Fins: upright wedges whose tops fall 60 degrees from the parapet to a point over the sidewalk.
for (xa, xb) in ((X0, 22.0), (X1, 30.2)):
    hull("WallFin", [(xa, 0.0, FZ), (xb, 0.0, FZ), (xa, 0.0, Z0 + 0.2), (xa, 4.6, Z0 + 0.2), (xa, H, FZ), (xb, H, FZ)], "panel")
slope("RoofCanopy", "z", 23.1, 29.1, FZ, 4.4, Z0 + 0.2, 3.2, mkey="panel")
wall_z("WallW", X0, X0 + T, FZ, Z1, 0.0, H, [W_OPEN], mkey="panel2", top_crest=True, high=X0)
wall_z("WallE", X1 - T, X1, FZ, Z1, 0.0, H, [E_OPEN], mkey="panel2", top_crest=True, high=X1)
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, [BACK], mkey="panel2", top_crest=True, high=Z1)
# Split level: the back half is a floor up, reached by one wide ramp straight in from the door.
LANE = (24.1, 28.1)
slab("Floor2", X0 + T, X1 - T, MZ, Z1 - T, 4.0)
ramp("FloorStairs", "z", LANE[0], LANE[1], 3.6, MZ, 0.0, 4.0)
slab("Roof", X0 + T, X1 - T, FZ + T, Z1 - T, 8.0, [HOLE], mkey="roof")
empty("Stair0", (26.1, 0.0, -1.2))
empty("Stair1", (26.1, 0.0, 3.1))
empty("Stair2", (26.1, 0.0, 3.7))
empty("Stair3", (26.1, 4.0, 9.4))
empty("Sign", (26.1, 7.4, FZ - 0.01), 0.0)
if DETAIL:
    exec(open(PY + "arcade_modern_detail.py").read())
    finish_detail("arcade_modern")
else:
    ground_floor(X0 + T, X1 - T, FZ, Z1 - T)
    # Blockout room lights (the detail pass replaces them with real fixtures).
    for c in ((26.1, 7.6, 5.5), (21.5, 3.6, 11.5), (30.7, 3.6, 11.5), (26.1, 7.6, 12.0)):
        room_light(c)
    finish("arcade_modern")
