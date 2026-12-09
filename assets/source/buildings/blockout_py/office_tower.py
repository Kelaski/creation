# Large arena: the office tower (brutalist, 7 storeys, the anchor): a ground floor and a shaft set back
# under two cantilevered storeys; their top is a ledge right round the tower. One stair core to the roof.
# DETAIL = False rebuilds the blockout; True dresses it (office_tower_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x 26..56, z -16..18; the lobby faces west (the x road).
start((41.0, 0.0, 1.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.4
X0, X1, Z0, Z1 = 29.0, 53.0, -13.0, 15.0     # the ground floor and the shaft
C0, C1, D0, D1 = 26.2, 55.8, -15.8, 17.8     # the two cantilevered storeys
NF, TOP, H = 7, 28.0, 28.7
LEDGE = 12.0
DOOR_W, DOOR_E, DOOR_N = (0.0, 2.0, 0.0, 2.8), (-9.0, -7.3, 0.0, 2.5), (33.0, 34.7, 0.0, 2.5)
# Out on the ledge from floor 4 (one door west, one east).
LEDGE_W, LEDGE_E = (6.0, 7.5, LEDGE, LEDGE + 2.4), (-5.0, -3.5, LEDGE, LEDGE + 2.4)
for (nm, z0, z1, high) in (("WallS", Z0, Z0 + T, Z0), ("WallN", Z1 - T, Z1, Z1)):
    wall_x(nm, z0, z1, X0, X1, 0.0, 4.0, [DOOR_N] if nm == "WallN" else [], mkey="concrete")
    wall_x(nm, z0, z1, X0, X1, LEDGE - 0.4, H, mkey="concrete", top_crest=True, high=high)
for (nm, x0, x1, high, lo, up) in (("WallW", X0, X0 + T, X0, DOOR_W, LEDGE_W), ("WallE", X1 - T, X1, X1, DOOR_E, LEDGE_E)):
    wall_z(nm, x0, x1, Z0 + T, Z1 - T, 0.0, 4.0, [lo], mkey="concrete")
    wall_z(nm, x0, x1, Z0 + T, Z1 - T, LEDGE - 0.4, H, [up], mkey="concrete", top_crest=True, high=high)
for (nm, z0, z1) in (("WallCantS", D0, D0 + T), ("WallCantN", D1 - T, D1)):
    wall_x(nm, z0, z1, C0, C1, 3.6, LEDGE - 0.4, mkey="concrete")
for (nm, x0, x1) in (("WallCantW", C0, C0 + T), ("WallCantE", C1 - T, C1)):
    wall_z(nm, x0, x1, D0 + T, D1 - T, 3.6, LEDGE - 0.4, mkey="concrete")
# Raked piers carry the cantilever.
PIERS = [(x, z) for x in (27.6, 54.4) for z in (-14.4, -5.0, 7.0, 16.4)] + [(x, z) for x in (36.0, 46.0) for z in (-14.4, 16.4)]
for (x, z) in PIERS:
    box("WallPier", x - 0.45, x + 0.45, 0.0, 3.6, z - 0.45, z + 0.45, "concrete_dk")
# The core: two lanes along z in the middle of the plan, closed east and west.
LANES = ((39.0, 41.0), (41.3, 43.3))
holes, route = switchback("z", LANES, -2.6, 2.8, NF)
KX0, KX1, KZ0, KZ1 = 38.6, 43.7, -4.8, 5.0
for f in range(NF):
    y0, y1 = 4.0 * f, 4.0 * f + 3.6
    wall_z("WallCore", KX0, KX0 + 0.3, KZ0, KZ1, y0, y1, [(KZ0 + 0.35, KZ0 + 1.75, y0, y0 + 2.4)], mkey="inner")
    wall_z("WallCore", KX1 - 0.3, KX1, KZ0, KZ1, y0, y1, [(KZ1 - 1.75, KZ1 - 0.35, y0, y0 + 2.4)], mkey="inner")
    wall_x("WallCore", KZ0 - 0.3, KZ0, KX0, KX1, y0, y1, mkey="inner")
    wall_x("WallCore", KZ1, KZ1 + 0.3, KX0, KX1, y0, y1, mkey="inner")
for f in range(1, NF):  # floors 2 and 3 are the cantilever's
    (a0, a1, b0, b1) = (C0 + T, C1 - T, D0 + T, D1 - T) if f in (1, 2) else ((C0, C1, D0, D1) if f == 3 else (X0 + T, X1 - T, Z0 + T, Z1 - T))
    slab("Floor%d" % (f + 1), a0, a1, b0, b1, 4.0 * f, [holes[f - 1]], mkey="concrete", t=0.4)
slab("Roof", X0 + T, X1 - T, Z0 + T, Z1 - T, TOP, [holes[-1]], mkey="roof", t=0.4)
# A partition or two per floor (open office round them): PART[f] = walls (axis, plane, a0, a1, doors).
PART = {
    0: [("z", 35.0, -12.6, -4.0, [(-9.0, -7.6)]), ("z", 47.0, 5.5, 14.6, [(8.0, 9.4)])],
    1: [("x", 8.5, 26.6, 38.6, [(31.0, 32.4)]), ("x", -8.5, 43.7, 55.4, [(48.0, 49.4)])],
    2: [("z", 34.0, -15.4, -5.1, [(-11.0, -9.6)]), ("z", 48.5, 5.3, 17.4, [(10.0, 11.4)])],
    3: [("x", -6.5, 29.4, 38.6, [(33.0, 34.4)]), ("x", 7.0, 43.7, 52.6, [(47.5, 48.9)])],
    4: [("x", 7.5, 29.4, 38.6, [(33.5, 34.9)]), ("z", 47.5, -12.6, -3.0, [(-8.0, -6.6)])],
    5: [("x", -7.0, 43.7, 52.6, [(47.5, 48.9)]), ("z", 34.5, 4.0, 14.6, [(8.0, 9.4)])],
    6: [("x", 6.0, 43.7, 52.6, [(46.0, 47.8)]), ("x", -6.5, 29.4, 38.6, [(33.0, 34.4)])],
}
for (f, walls) in PART.items():
    y = 4.0 * f
    for (ax, p, a0, a1, doors) in walls:
        ops = [(d0, d1, y, y + 2.4) for (d0, d1) in doors]
        (wall_x if ax == "x" else wall_z)("WallPart", p - 0.1, p + 0.1, a0, a1, y, y + 3.6, ops, mkey="inner")
MID = (0.0 + 2.0) / 2
route_markers([(27.6, 0.0, MID), (31.0, 0.0, MID), (36.6, 0.0, -3.7), (39.6, 0.0, -3.9)] + route[1:], roof=(route[-1][0], TOP, route[-1][2] + 2.6))
empty("Sign", (C0 - 0.01, 7.6, 1.0), 90.0)
if DETAIL:
    exec(open(PY + "office_tower_detail.py").read())
    finish_detail("office_tower")
else:
    ground_floor(X0 + T, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
    for f in range(NF):
        for (x, z) in ((33.0, 1.0), (49.0, 1.0), (41.0, -9.0), (41.0, 10.0)):
            room_light((x, 4.0 * f + 3.5, z))
    for (x, z) in ((33.0, -14.4), (49.0, -14.4), (33.0, 16.4), (49.0, 16.4)):  # under the cantilever
        room_light((x, 3.5, z))
    finish("office_tower")
