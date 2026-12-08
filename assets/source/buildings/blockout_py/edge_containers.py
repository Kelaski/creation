# Edge blocker: two stacked shipping containers end-on to the fence, a third collapsed into a
# steep ridge on top (nowhere to stand). Blockout only so far. 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", False)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# Local frame: the origin is on the fence face, +z points out through the fence, the piece runs
# back into the arena along -z. tools/maps/medium_blockout.py turns and places it.
start((0.0, 0.0, 0.0), detail=DETAIL)
box("WallContainer", -1.2, 1.2, 0.0, 2.9, -6.05, 0.0, "panel2")
box("WallContainer", -1.0, 1.4, 2.9, 5.8, -5.8, 0.0, "panel")
hull("WallContainerRidge", [(x, 5.8, z) for x in (-1.0, 1.4) for z in (-5.8, 0.0)] + [(0.2, 8.0, z) for z in (-5.8, 0.0)], "rust")
finish("edge_containers")
