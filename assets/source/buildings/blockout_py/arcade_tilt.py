# Large arena: the arcade (modern angular, 1 storey): a box tipped forward, its roof falling from front
# to back, with a ramp canopy over the door to bounce off.
# DETAIL = False rebuilds the blockout; True dresses it (arcade_tilt_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_large_01.tscn, lot x -13.6..1.4, z 48.5..63.5; the front faces west (the x road).
start((-6.1, 0.0, 56.0), detail=DETAIL)
exec(open(PY + "large_lib.py").read())
T = 0.3
X0, X1, Z0, Z1 = -12.0, 1.4, 48.5, 63.5
YF, YB = 6.0, 4.2                                 # the roof's height at the front and the back
rf = lambda x: YF + (YB - YF) * (x - X0) / (X1 - X0)
DOOR, BACK, SIDE = (55.0, 57.0, 0.0, 2.7), (61.2, 62.9, 0.0, 2.45), (-6.0, -4.3, 0.0, 2.45)
LOW = 3.6
wall_z("WallW", X0, X0 + T, Z0, Z1, 0.0, YF + 0.5, [DOOR], mkey="panel", top_crest=True, high=X0)
wall_z("WallE", X1 - T, X1, Z0, Z1, 0.0, YB + 0.5, [BACK], mkey="panel", top_crest=True, high=X1)
for (nm, z0, z1, ops) in (("WallS", Z0, Z0 + T, [SIDE]), ("WallN", Z1 - T, Z1, [])):
    wall_x(nm, z0, z1, X0 + T, X1 - T, 0.0, LOW, ops, mkey="panel")
    wedge(nm, "x", z0, z1, [(X0 + T, LOW), (X1 - T, LOW), (X1 - T, rf(X1 - T) - 0.3), (X0 + T, rf(X0 + T) - 0.3)], "panel")
slope("Roof", "x", Z0, Z1, X0 + T, rf(X0 + T), X1 - T, rf(X1 - T), mkey="roof")
# The front leans out over the pavement (over your head), the canopy ramps up from it.
hull("WallLean", [(x, y, z) for z in (Z0, Z1) for (x, y) in ((X0, 3.4), (X0, YF + 0.4), (X0 - 1.4, YF + 0.4))], "panel2")
slope("RoofCanopy", "x", 53.6, 58.4, -13.6, 2.75, X0, 3.35, mkey="panel2", t=0.2)
box("WallBack", -2.4, -2.2, 0.0, 3.9, 57.6, Z1 - T, "inner")
wall_x("WallBack", 57.4, 57.6, -2.4, X1 - T, 0.0, 3.9, [(-1.0, 0.4, 0.0, 2.4)], mkey="inner")
route_markers([(-15.0, 0.0, 56.0), (-10.2, 0.0, 56.0), (-4.6, 0.0, 53.6)])
# On the leaning front, in its plane: the lean is 1.4 m out over 3 m up (3.4 .. YF + 0.4).
empty("Sign", (X0 - 1.4 * (5.0 - 3.4) / (YF - 3.0), 5.0, 56.0), 90.0, lean_deg=math.degrees(math.atan2(1.4, YF - 3.0)))
if DETAIL:
    exec(open(PY + "arcade_tilt_detail.py").read())
    finish_detail("arcade_tilt")
else:
    ground_floor(X0 + T, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
    for (x, z) in ((-9.0, 51.5), (-9.0, 60.5), (-4.0, 53.0), (-0.6, 60.8)):
        room_light((x, rf(x) - 0.5, z))
    finish("arcade_tilt")
