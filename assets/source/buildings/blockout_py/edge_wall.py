# Edge blocker: a half-fallen brick wall standing out from the fence. It blocks the lane along the
# fence and ends a wall-run on it; its stepped tops are pent, so none is a ledge. Blockout only so
# far. 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", False)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# Local frame: the origin is on the fence face, +z points out through the fence, the piece runs
# back into the arena along -z. tools/maps/medium_blockout.py turns and places it.
start((0.0, 0.0, 0.0), detail=DETAIL)
for (za, zb, top) in ((-1.8, 0.0, 8.5), (-3.2, -1.8, 6.4), (-4.5, -3.2, 3.6)):
    crest_box("WallRuin", -0.25, 0.25, 0.0, top, za, zb, "brick", 0.25)
finish("edge_wall")
