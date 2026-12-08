# Edge blocker: a windowless concrete transformer house built against the fence (brutalist), with
# a steep gable so its roof is no perch. Blockout only so far. 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", False)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# Local frame: the origin is on the fence face, +z points out through the fence, the piece runs
# back into the arena along -z. tools/maps/medium_blockout.py turns and places it.
start((0.0, 0.0, 0.0), detail=DETAIL)
box("WallBlock", -1.5, 1.5, 0.0, 6.0, -4.5, 0.0, "concrete")
hull("WallGable", [(x, 6.0, z) for x in (-1.5, 1.5) for z in (-4.5, 0.0)] + [(0.0, 8.3, z) for z in (-4.5, 0.0)], "concrete_dk")
for z in (-3.6, -2.25, -0.9):
    box("WallRib", -1.7, 1.7, 0.0, 5.6, z - 0.15, z + 0.15, "concrete_dk")
finish("edge_substation")
