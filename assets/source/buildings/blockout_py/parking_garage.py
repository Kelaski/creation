# Medium arena: the parking garage (brutalist, 3 storeys): concrete decks joined by long ramps you
# can slide down, ribbon slits instead of windows.
# DETAIL = False rebuilds the blockout (visible -convcol pieces); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (parking_garage_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x -6..18, z 23..43; the car entrance faces west (the x road).
start((6.0, 0.0, 33.0), detail=DETAIL)
T = 0.4
X0, X1, Z0, Z1 = -6.0, 18.0, 23.0, 43.0
H = 12.6
SLITS_S = [(-4.0, 16.0, 5.4, 6.6), (-4.0, 16.0, 9.4, 10.6)]
SLITS_E = [(25.0, 36.0, 5.4, 6.6), (25.0, 36.0, 9.4, 10.6)]
SIDE, GATE = (26.0, 27.7, 0.0, 2.45), (28.0, 32.0, 0.0, 3.2)  # the side door, the car entrance
BAF = (-1.0, -0.6, 25.5, 34.5)  # the baffle wall: x0, x1, z0, z1
HOLE = (12.0, 16.0, 25.0, 29.0)  # caved in deck 2
PIERS = [(x, z) for x in (0.0, 12.0) for z in (27.0, 33.5)]
# Ribbon slits on the south and east only: the west and north sides look at a spawn and a zone,
# so the west side has just the car entrance.
wall_x("WallS", Z0, Z0 + T, X0, X1, 0.0, H, SLITS_S,
       mkey="concrete", top_crest=True, high=Z0)
wall_z("WallE", X1 - T, X1, Z0, Z1, 0.0, H, [SIDE] + SLITS_E,
       mkey="concrete", top_crest=True, high=X1)
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, mkey="concrete", top_crest=True, high=Z1)
wall_z("WallW", X0, X0 + T, Z0, Z1, 0.0, H, [GATE], mkey="concrete", top_crest=True, high=X0)
# A baffle wall inside the entrance: cars (and sightlines) turn round it.
wall_z("WallBaffle", BAF[0], BAF[1], BAF[2], BAF[3], 0.0, 3.6, mkey="concrete")
# Ramps along the north side: deck 1 to 2 heading west, deck 2 to 3 heading back east. 4 m up over
# 12 m (18 degrees): a walk up, a slide down.
R1, R2 = (38.6, 42.6), (34.6, 38.6)
RX0, RX1 = 2.0, 14.0
ramp("FloorRamp1", "x", R1[0], R1[1], RX1, RX0, 0.0, 4.0, mkey="concrete_dk")
ramp("FloorRamp2", "x", R2[0], R2[1], RX0, RX1, 4.0, 8.0, mkey="concrete_dk")
slab("Floor2", X0 + T, X1 - T, Z0 + T, Z1 - T, 4.0, [(RX0, RX1, R1[0], R1[1]), HOLE], mkey="concrete_dk", t=0.4)
slab("Floor3", X0 + T, X1 - T, Z0 + T, Z1 - T, 8.0, [(RX0, RX1, R2[0], R2[1])], mkey="concrete_dk", t=0.4)
slab("Roof", X0 + T, X1 - T, Z0 + T, Z1 - T, 12.0, mkey="concrete_dk", t=0.4)
for (x, z) in PIERS:
    box("WallPier", x - 0.4, x + 0.4, 0.0, 11.6, z - 0.4, z + 0.4, "concrete")
empty("Stair0", (-7.4, 0.0, 30.0))
empty("Stair1", (-4.4, 0.0, 30.0))
empty("Stair2", (-3.0, 0.0, 36.5))
empty("Stair3", (15.8, 0.0, 36.5))
empty("Stair4", (14.6, 0.0, 40.6))
empty("Stair5", (1.4, 4.0, 40.6))
empty("Stair6", (1.4, 4.0, 36.6))
empty("Stair7", (14.6, 8.0, 36.6))
empty("Sign", (X0 - 0.01, 4.3, 30.0), 90.0)
if DETAIL:
    exec(open(PY + "parking_garage_detail.py").read())
    finish_detail("parking_garage")
else:
    ground_floor(X0 + T, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
    # Blockout room lights (the detail pass replaces them with real fixtures).
    for c in ((6.0, 3.5, 27.0), (-2.5, 3.5, 31.0), (15.0, 3.5, 31.5), (6.0, 7.5, 30.0), (6.0, 11.5, 30.0)):
        room_light(c)
    finish("parking_garage")
