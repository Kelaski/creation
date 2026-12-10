# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 5) keeps the
# same collision as invisible -convcolonly bodies and dresses it (library_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: the library stands at (7, 0, -27.2) in maps/arena_small_01.tscn (x -1..15, z -34.2..-20.2).
start((7.0, 0.0, -27.2), detail=DETAIL)
T = 0.3
H = 8.6
wall_x("WallN", -20.2 - T, -20.2, -1.0, 15.0, 0.0, H,
       [(6.0, 8.0, 0.0, 2.6), (1.5, 3.0, 1.0, 2.4), (11.0, 12.5, 1.0, 2.4)], mkey="wall2")
for (a, b) in ((2.0, 3.5), (10.5, 12.0)):
    boards_x(-20.2, a, b, 5.0, 6.4, 1)
wall_z("WallW", -1.0, -1.0 + T, -34.2, -20.2, 0.0, H, mkey="wall2")
for y in (1.0, 5.0):
    boards_z(-1.0, -26.2, -24.7, y, y + 1.4, -1)
    boards_z(-1.0, -31.2, -29.7, y, y + 1.4, -1)
# Q3: the two outer upper windows on the back are broken open (boards gone, frames empty); every
# reading-room spot they show is within 19 m of TeamZoneC, the one marker out there.
S_OPEN = [(2.0, 3.5, 5.0, 6.4), (12.0, 13.5, 5.0, 6.4)]
wall_x("WallS", -34.2, -34.2 + T, -1.0, 15.0, 0.0, H, S_OPEN, mkey="wall2")
for a in (2.0, 7.0, 12.0):
    boards_x(-34.2, a, a + 1.5, 1.0, 2.4, -1)
    if a == 7.0:
        boards_x(-34.2, a, a + 1.5, 5.0, 6.4, -1)
wall_z("WallE", 15.0 - T, 15.0, -34.2, -20.2, 0.0, H, [(-29.2, -27.7, 5.0, 6.4)], mkey="wall2")
boards_z(15.0, -23.2, -21.7, 1.0, 2.4, 1)
boards_z(15.0, -32.2, -30.7, 1.0, 2.4, 1)
# Floor 2 round the atrium; main stairs on the west side (lane A up to floor 2, lane B to the roof).
LA, LB = (-0.7, 1.3), (1.3, 3.3)
SZ0, SZ1 = -28.2, -23.2  # flight run along z
AX0, AX1, AZ0, AZ1 = 5.0, 10.0, -30.2, -24.2
slab("Floor2", -1.0 + T, 15.0 - T, -34.2 + T, -20.2 - T, 4.0, [(LA[0], LA[1], SZ0, SZ1), (AX0, AX1, AZ0, AZ1)])
ramp("FloorStairs1", "z", LA[0], LA[1], SZ1, SZ0, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], SZ0, SZ1, 4.0, 8.0)
box("WallRail", 1.25, 1.35, 4.0, 5.0, SZ0, SZ1, "inner")
box("WallRail", 1.25, 1.35, 8.0, 9.0, SZ0, SZ1, "inner")
box("WallRail", 3.25, 3.35, 8.0, 9.0, SZ0, SZ1, "inner")
# Toppled bookcase: a ramp from the atrium floor up to the north balcony.
ramp("FloorBookcase", "z", 8.5, 9.7, AZ0, AZ1, 0.0, 4.0, mkey="rubble")
box("WallRail", AX0, AX1, 4.0, 5.0, AZ0 - 0.1, AZ0, "inner")
box("WallRail", AX0 - 0.1, AX0, 4.0, 5.0, AZ0, AZ1, "inner")
box("WallRail", AX1, AX1 + 0.1, 4.0, 5.0, AZ0, AZ1, "inner")
box("WallRail", AX0, 8.5, 4.0, 5.0, AZ1, AZ1 + 0.1, "inner")
# Roof: the stair hole over lane B, and a caved-in patch over the east balcony.
slab("Roof", -1.0 + T, 15.0 - T, -34.2 + T, -20.2 - T, 8.0, [(LB[0], LB[1], SZ0, SZ1), (10.5, 13.0, -32.7, -30.2)], mkey="roof")
empty("Stair0", (7.0, 0.0, -19.2))
empty("Stair1", (7.0, 0.0, -21.7))
empty("Stair2", (0.3, 0.0, -22.5))
empty("Stair3", (0.3, 4.0, -29.2))
empty("Stair4", (2.8, 4.0, -30.4))
empty("RoofAccess", (2.3, 8.0, -22.2))
# Sign carrier: a carved stone panel on the facade over the main entrance.
empty("Sign", (7.0, 3.6, -20.2), 180.0)
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): no wall runs inside them.
room(-0.7, 14.7, 0.0, 8.6, -33.9, -20.5)  # 0.6 over the roof: the stair to the roof hatch is indoors
if DETAIL:
    exec(open(PY + "library_detail.py").read())
    finish_detail("library")
else:
    finish("library")
