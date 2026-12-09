# Large arena: the nightclub (brutalist, 2 storeys): a windowless bunker. Its doors open onto a raised
# ring; the dance floor lies a meter lower in the middle, with a gallery over the ring.
# DETAIL = False rebuilds the blockout; True dresses it (nightclub_bunker_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x 26..42, z -46..-28; the door faces north (the z road).
start((34.0, 0.0, -37.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.6
X0, X1, Z0, Z1 = 26.0, 42.0, -46.0, -28.0
H, TOP, F2 = 8.7, 8.0, 4.2
RING = 0.9                                        # the raised ring's height
DOOR, BACK = (35.0, 37.0, 0.0, 2.6), (-44.1, -42.5, 0.0, 2.6)
PIT = (30.4, 38.4, -41.6, -33.0)                  # the dance floor
VOID = PIT
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, [DOOR], mkey="concrete", top_crest=True, high=Z1)
wall_x("WallS", Z0, Z0 + T, X0, X1, 0.0, H, mkey="concrete", top_crest=True, high=Z0)
wall_z("WallE", X1 - T, X1, Z0 + T, Z1 - T, 0.0, H, mkey="concrete", top_crest=True, high=X1)
wall_z("WallW", X0, X0 + T, Z0 + T, Z1 - T, 0.0, H, [BACK], mkey="concrete", top_crest=True, high=X0)
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
# The ring, less the two entrances (level with the street, ramps up from them) and the pit's two ramps down.
ENT, BAK = (33.0, 39.0, -30.5, IZ1), (IX0, 30.4, -44.4, -42.2)
PW, PS = (28.2, 30.4, -36.6, -34.2), (33.2, 35.6, -43.8, -41.6)
slab("FloorRing", IX0, IX1, IZ0, IZ1, RING, [PIT, ENT, BAK, PW, PS], mkey="concrete_dk", t=RING)
ramp("FloorRampDoor", "x", ENT[2], ENT[3], 37.0, 39.0, 0.0, RING, mkey="concrete_dk")
ramp("FloorRampDoor", "x", ENT[2], ENT[3], 35.0, 33.0, 0.0, RING, mkey="concrete_dk")
ramp("FloorRampBack", "x", BAK[2], BAK[3], 28.4, 30.4, 0.0, RING, mkey="concrete_dk")
ramp("FloorRampPit", "x", PW[2], PW[3], PW[1], PW[0], 0.0, RING, mkey="concrete_dk")
ramp("FloorRampPit", "z", PS[0], PS[1], PS[3], PS[2], 0.0, RING, mkey="concrete_dk")
# A baffle inside the door: no line from the street onto the floor.
BAF = (32.6, 39.2, -30.85, -30.5)
box("WallBaffle", BAF[0], BAF[1], 0.0, F2 - 0.3, BAF[2], BAF[3], "concrete_dk")
# Gallery over the ring; its stair runs up the east wall.
LANE = (39.3, 41.2)
slab("Floor2", IX0, IX1, IZ0, IZ1, F2, [VOID, (LANE[0], LANE[1], -39.0, -34.6)], mkey="concrete", t=0.3)
flight("z", LANE[0], LANE[1], -34.6, -39.0, RING, F2)
slab("Roof", IX0, IX1, IZ0, IZ1, TOP, mkey="roof", t=0.4)
PIERS = [(x, z) for x in (30.1, 38.7) for z in (-41.9, -37.3, -32.7)]
for (x, z) in PIERS:
    box("WallPier", x - 0.3, x + 0.3, RING, TOP - 0.4, z - 0.3, z + 0.3, "concrete_dk")
crest_box("WallRail", PIT[0] - 0.2, PIT[0], F2, F2 + 1.0, -41.6, -33.0, "concrete", PIT[0])
crest_box("WallRail", PIT[1], PIT[1] + 0.2, F2, F2 + 1.0, -41.6, -33.0, "concrete", PIT[1])
route_markers([(36.0, 0.0, -26.6), (36.0, 0.0, -29.4), (40.3, RING, -29.5), (40.25, RING, -33.4), (40.25, F2, -40.2)])
empty("Sign", (36.0, 5.4, Z1 + 0.01), 180.0)
if DETAIL:
    exec(open(PY + "nightclub_bunker_detail.py").read())
    finish_detail("nightclub_bunker")
else:
    ground_floor(IX0, IX1, IZ0, IZ1, "concrete_dk")
    for c in ((28.5, 3.8, -37.0), (40.0, 3.8, -31.0), (34.4, 3.8, -44.0), (36.0, 3.8, -29.6), (34.4, 7.5, -37.3), (28.5, 7.5, -31.0)):
        room_light(c)
    finish("nightclub_bunker")
