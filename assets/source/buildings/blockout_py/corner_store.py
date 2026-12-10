# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 6) keeps the
# same collision as invisible -convcolonly bodies and dresses it (corner_store_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((-22.0, 0.0, -22.0), detail=DETAIL)
T = 0.3
H = 4.4  # roof 4 + parapet
# Storefront (north and east road faces) shattered; the back stockroom wall (west) blown out
# where it faces the parking lot (LotW, z -20..-14).
wall_x("WallN", -17.0 - T, -17.0, -26.5, -17.0, 0.0, H,
       [(-21.0, -19.4, 0.0, 2.5), (-25.9, -21.6, 0.7, 2.6), (-19.0, -17.6, 0.7, 2.6)], mkey="wall6", top_crest=True, high=-17.0)
# Q3 damage: the south-east corner has come down (both walls stepped down to 1.2 m at the corner,
# the roof over it fallen in), taking in the east glass and the south shop window; the roof over
# the stockroom has caved too. The stockroom partition still blocks every line west through them.
BREACH_E = [(-26.5, -25.2, 1.2, H), (-25.2, -23.6, 2.6, H), (-23.6, -22.6, 3.4, H)]
BREACH_S = [(-18.6, -17.0, 1.2, H), (-20.5, -18.6, 2.3, H), (-21.2, -20.5, 3.5, H), (-20.5, -18.5, 0.9, 2.3)]
wall_z("WallE", -17.0 - T, -17.0, -26.5, -17.0, 0.0, H,
       [(-23.2, -21.8, 0.0, 2.5), (-25.9, -23.6, 0.7, 2.6), (-21.4, -17.6, 0.7, 2.6)] + BREACH_E, mkey="wall6", crested=BREACH_E)
# The parapet has crumbled away in two places (down to the roof).
PARAPET_W = (-24.4, -22.8, 4.0, H)
PARAPET_S = (-25.4, -24.2, 4.0, H)
wall_z("WallW", -26.5, -26.5 + T, -26.5, -17.0, 0.0, H, [(-20.5, -17.6, 0.0, 2.8), (-19.9, -18.2, 2.8, 3.3), PARAPET_W], mkey="wall6", crested=[PARAPET_W], top_crest=True, high=-26.5)
wall_x("WallS", -26.5, -26.5 + T, -26.5, -17.0, 0.0, H, BREACH_S + [PARAPET_S], mkey="wall6", crested=BREACH_S + [PARAPET_S], top_crest=True, high=-26.5)
boards_x(-26.5, -25.5, -23.5, 0.9, 2.3, -1)
# Stockroom partition with a doorway.
wall_z("WallStock", -24.3, -24.0, -26.5 + T, -17.0 - T, 0.0, 3.7, [(-21.0, -19.8, 0.0, 2.2)], mkey="inner")
ROOF_HOLES = [(-19.4, -17.0 - T, -26.5 + T, -24.4), (-26.0, -24.6, -22.6, -20.6)]
slab("Roof", -26.5 + T, -17.0 - T, -26.5 + T, -17.0 - T, 4.0, ROOF_HOLES, mkey="roof")
# Awnings on both road faces, low enough to mantle, posts at the outer edge.
box("RoofAwningN", -26.5, -14.4, 2.6, 2.8, -17.0, -14.4, "awning")
box("RoofAwningE", -17.0, -14.4, 2.6, 2.8, -26.5, -17.0, "awning")
for (x, z) in ((-14.6, -14.6), (-14.6, -20.0), (-14.6, -26.3), (-22.4, -14.6), (-26.3, -14.6)):
    box("WallPost", x - 0.1, x + 0.1, 0.0, 2.6, z - 0.1, z + 0.1, "wall6")
empty("Stair0", (-20.2, 0.0, -16.0))
empty("Stair1", (-20.2, 0.0, -18.5))
# Sign carrier: the fascia on the north awning's front edge (its underside, y 2.6).
empty("Sign", (-20.45, 2.6, -14.4), 180.0)
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): no wall runs inside them.
# The awnings outside are outdoors.
room(-26.5 + T, -17.0 - T, 0.0, 4.0, -26.5 + T, -17.0 - T)
if DETAIL:
    exec(open(PY + "corner_store_detail.py").read())
    finish_detail("corner_store")
else:
    finish("corner_store")
