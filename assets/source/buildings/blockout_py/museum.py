# Large arena: the museum (modern angular, 2 storeys): one long roof slope from the top of the building
# down to a plaza at its west end: walk up it (the roof access) or slide down it.
# DETAIL = False rebuilds the blockout; True dresses it (museum_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -14..14, z 5.5..16; the doors face north (the z road).
start((0.0, 0.0, 11.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
XF, XR, X1, Z0, Z1 = -10.6, 9.4, 14.0, 5.5, 16.0  # the slope's foot and top, the flat roof's end
TOP, H = 8.0, 8.6
PLAZA = -14.0
sl = lambda x: TOP * (x - XF) / (XR - XF)         # the slope's height (21.8 degrees)
slope("RoofSlide", "x", Z0, Z1, XF, 0.0, XR, TOP, mkey="panel2")
DOOR, SDOOR = (1.2, 3.2, 0.0, 2.8), (10.6, 12.3, 0.0, 2.5)
NDOOR = (9.8, 11.4, 4.0, 6.4)
XV = -2.0                                         # west of this the side walls are plain wedges
for (nm, z0, z1, high, ops) in (("WallN", Z1 - T, Z1, Z1, [DOOR]), ("WallS", Z0, Z0 + T, Z0, [SDOOR])):
    wedge(nm, "x", z0, z1, [(XF + 0.75, 0.0), (XV, 0.0), (XV, sl(XV) - 0.3)], "panel")
    wall_x(nm, z0, z1, XV, X1, 0.0, sl(XV) - 0.3, ops, mkey="panel")
    wedge(nm, "x", z0, z1, [(XV, sl(XV) - 0.3), (XR, sl(XV) - 0.3), (XR, TOP - 0.3)], "panel")
    wall_x(nm, z0, z1, XR, X1, sl(XV) - 0.3, H, mkey="panel", top_crest=True, high=high)
wall_z("WallE", X1 - T, X1, Z0 + T, Z1 - T, 0.0, H, mkey="panel", top_crest=True, high=X1)
# The upper gallery over the east end; its stair climbs along the south wall.
MZ = 5.0
flight("x", Z0 + T, Z0 + T + 1.9, -0.4, MZ, 0.0, 4.0)
slab("Floor2", MZ, X1 - T, Z0 + T, Z1 - T, 4.0)
slab("Roof", XR, X1 - T, Z0 + T, Z1 - T, TOP, mkey="roof")
box("WallShow", -3.2, -3.0, 0.0, 2.6, 9.4, 14.0, "inner")  # exhibition walls
box("WallShow", 6.6, 6.8, 0.0, 3.7, 9.2, 13.4, "inner")
route_markers([(-12.4, 0.0, 10.75), (-9.6, 0.4, 10.75), (XR + 0.4, TOP, 10.75)], roof=(12.0, TOP, 10.75))
empty("Sign", (6.2, 4.6, Z1 + 0.01), 180.0)
if DETAIL:
    exec(open(PY + "museum_detail.py").read())
    finish_detail("museum")
else:
    ground_floor(XF, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
    for c in ((0.6, 3.2, 12.4), (9.0, 3.6, 8.0), (9.0, 3.6, 14.2), (11.6, 7.6, 10.8)):
        room_light(c)
    finish("museum")
