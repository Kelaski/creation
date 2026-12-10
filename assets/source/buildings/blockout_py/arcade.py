# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 6) keeps the
# same collision as invisible -convcolonly bodies and dresses it (arcade_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((28.0, 0.0, 6.0), detail=DETAIL)
T = 0.3
H = 8.6  # roof 8 + parapet
# Front (south, street): shattered glass either side of the door; the upper front boarded.
wall_x("WallS", -1.0, -1.0 + T, 22.0, 34.0, 0.0, H,
       [(27.0, 29.0, 0.0, 2.6), (22.6, 26.6, 0.8, 2.6), (29.4, 33.4, 0.8, 2.6)], mkey="wall5", top_crest=True, high=-1.0)
for (a, b) in ((23.0, 26.0), (30.0, 33.0)):
    boards_x(-1.0, a, b, 5.0, 6.5, -1)
# Sides and back boarded, a back door to the north. Q3: two of the west windows are broken open,
# the parapet's north-east corner has crumbled off (stepped down to the roof) and a chunk of the
# roof over the east balcony has caved in.
W_OPEN = [(5.0, 7.0, 1.0, 2.5), (9.0, 11.0, 5.0, 6.5)]
PARAPET_N = [(32.6, 34.0, 8.0, H), (31.6, 32.6, 8.3, H)]
PARAPET_E = [(11.4, 13.0, 8.0, H), (10.4, 11.4, 8.3, H)]
wall_z("WallW", 22.0, 22.0 + T, -1.0, 13.0, 0.0, H, W_OPEN, mkey="wall5")
wall_z("WallE", 34.0 - T, 34.0, -1.0, 13.0, 0.0, H, PARAPET_E, mkey="wall5", crested=PARAPET_E, top_crest=True, high=34.0)
wall_x("WallN", 13.0 - T, 13.0, 22.0, 34.0, 0.0, H, [(31.0, 32.4, 0.0, 2.4)] + PARAPET_N, mkey="wall5", crested=PARAPET_N)
for (za, zb) in ((1.0, 3.0), (5.0, 7.0), (9.0, 11.0)):
    if za != 5.0:
        boards_z(22.0, za, zb, 1.0, 2.5, -1)
    boards_z(34.0, za, zb, 1.0, 2.5, 1)
    if za != 9.0:
        boards_z(22.0, za, zb, 5.0, 6.5, -1)
    boards_z(34.0, za, zb, 5.0, 6.5, 1)
# Balcony ring at 4 m round the hall's void, a ramp up to its west side, rails on the void edge.
VX0, VX1, VZ0, VZ1 = 24.8, 31.2, 1.8, 10.2
slab("Floor2", 22.0 + T, 34.0 - T, -1.0 + T, 13.0 - T, 4.0, [(VX0, VX1, VZ0, VZ1)])
RX0, RX1 = 29.0, VX1  # ramp lane along the void's east side, up north onto the north balcony
ramp("FloorStairs", "z", RX0, RX1, 5.2, VZ1, 0.0, 4.0)
hull("WallRailRamp", [(x, y, z) for x in (RX0 - 0.1, RX0) for (z, y) in ((5.2, 0.0), (5.2, 1.0), (VZ1, 0.0), (VZ1, 5.0))], "inner")
box("WallRail", VX0, VX1, 4.0, 5.0, VZ0 - 0.1, VZ0, "inner")
box("WallRail", VX1, VX1 + 0.1, 4.0, 5.0, VZ0, VZ1, "inner")
box("WallRail", VX0, RX0 - 0.1, 4.0, 5.0, VZ1, VZ1 + 0.1, "inner")
box("WallRail", VX0 - 0.1, VX0, 4.0, 5.0, VZ0, VZ1, "inner")
# Roof with the caved-in skylight over the hall.
ROOF_CAVE = (30.8, 33.4, 2.8, 4.6)
slab("Roof", 22.0 + T, 34.0 - T, -1.0 + T, 13.0 - T, 8.0, [(26.0, 30.0, 4.0, 8.0), ROOF_CAVE], mkey="roof")
empty("Stair0", (28.0, 0.0, -1.6))
empty("Stair1", (28.0, 0.0, 0.8))
empty("Stair2", (30.1, 0.0, 4.2))
empty("Stair3", (30.1, 4.0, 11.2))
# Sign carrier: a neon blade on the front (south-west) corner, reading towards the intersection.
empty("Sign", (22.7, 5.4, -1.0), 0.0)
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): no wall runs inside them.
room(22.0 + T, 34.0 - T, 0.0, 8.0, -1.0 + T, 13.0 - T)
if DETAIL:
    exec(open(PY + "arcade_detail.py").read())
    finish_detail("arcade")
else:
    finish("arcade")
