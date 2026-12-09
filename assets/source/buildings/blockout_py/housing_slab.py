# Large arena: the housing slab (brutalist, 5 storeys): four flats a floor, reached along an open
# gallery on the east side: five long balconies to run. The stair core stands in the middle.
# DETAIL = False rebuilds the blockout; True dresses it (housing_slab_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x 4..14, z 30..57; the galleries face east (the x road).
start((9.0, 0.0, 43.5), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, XG, X1, Z0, Z1 = 4.0, 11.6, 14.0, 30.0, 57.0  # XG: the flats' front wall, behind the galleries
NF, TOP, H = 5, 20.0, 20.6
K0, K1 = 41.0, 46.0                               # the stair core
FLATS = ((30.3, 35.5), (35.7, 40.8), (46.2, 51.2), (51.4, 56.7))
DOORS = (34.1, 37.1, 49.8, 52.8)                  # each flat's front door (its low z)
PAR = 1.0                                         # the galleries' parapet
holes, route = switchback("x", ((41.3, 43.1), (43.3, 45.1)), 10.2, 5.6, NF - 1, land=0.65)
wall_z("WallW", X0, X0 + T, Z0, Z1, 0.0, H, mkey="concrete", top_crest=True, high=X0)
wall_x("WallS", Z0, Z0 + T, X0, X1, 0.0, H, mkey="concrete", top_crest=True, high=Z0)
wall_x("WallN", Z1 - T, Z1, X0, X1, 0.0, H, mkey="concrete", top_crest=True, high=Z1)
fronts = []
for f in range(NF):
    y = 4.0 * f
    fronts += [(d, d + 1.3, y, y + 2.4) for d in DOORS] + [(K0 + 0.4, K1 - 0.5, y, y + 2.8)]
wall_z("WallFront", XG - T, XG, Z0 + T, Z1 - T, 0.0, TOP - 0.3, fronts, mkey="concrete")
wall_z("WallEaves", X1 - T, X1, Z0 + T, Z1 - T, TOP - 0.3, H, mkey="concrete", top_crest=True, high=X1)
for f in range(1, NF):
    slab("Floor%d" % (f + 1), X0 + T, X1, Z0 + T, Z1 - T, 4.0 * f, [holes[f - 1]], mkey="concrete")
    crest_box("WallGallery", X1 - 0.2, X1, 4.0 * f, 4.0 * f + PAR, Z0 + T, Z1 - T, "concrete", X1)
slab("Roof", X0 + T, X1 - T, Z0 + T, Z1 - T, TOP, mkey="roof")
for f in range(NF):
    y = 4.0 * f
    for z in (K0, K1):
        wall_x("WallCore", z - 0.1, z + 0.1, X0 + T, XG - T, y, y + 3.7, mkey="inner")
    for z in (35.6, 51.3):
        # Neighbors knocked a way through on every second floor.
        gap = [(5.2, 6.8, y, y + 2.3)] if f % 2 == 1 else []
        wall_x("WallParty", z - 0.1, z + 0.1, X0 + T, XG - T, y, y + 3.7, gap, mkey="inner")
# Fins between the gallery's bays, at the edge (you run inside them).
FINS = (36.0, 41.0, 46.2, 51.2)
for z in FINS:
    box("WallFin", X1 - 0.5, X1, 0.0, 3.7, z - 0.2, z + 0.2, "concrete_dk")
route_markers([(15.4, 0.0, 42.2), (12.4, 0.0, 42.2)] + route)
empty("Sign", (X1 + 0.01, 4.45, 43.5), -90.0)
if DETAIL:
    exec(open(PY + "housing_slab_detail.py").read())
    finish_detail("housing_slab")
else:
    ground_floor(X0 + T, X1, Z0 + T, Z1 - T, "concrete_dk")
    for f in range(NF):
        for (a, b) in FLATS:
            room_light((8.0, 4.0 * f + 3.5, (a + b) / 2))
    finish("housing_slab")
