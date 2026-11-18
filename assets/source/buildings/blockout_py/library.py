exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
start((7.0, 0.0, -25.0))
T = 0.3
H = 8.6
wall_x("WallN", -18.0 - T, -18.0, -1.0, 15.0, 0.0, H,
       [(6.0, 8.0, 0.0, 2.6), (1.5, 3.0, 1.0, 2.4), (11.0, 12.5, 1.0, 2.4)], mkey="wall2")
for (a, b) in ((2.0, 3.5), (10.5, 12.0)):
    boards_x(-18.0, a, b, 5.0, 6.4, 1)
wall_z("WallW", -1.0, -1.0 + T, -32.0, -18.0, 0.0, H, mkey="wall2")
for y in (1.0, 5.0):
    boards_z(-1.0, -24.0, -22.5, y, y + 1.4, -1)
    boards_z(-1.0, -29.0, -27.5, y, y + 1.4, -1)
wall_x("WallS", -32.0, -32.0 + T, -1.0, 15.0, 0.0, H, mkey="wall2")
for a in (2.0, 7.0, 12.0):
    boards_x(-32.0, a, a + 1.5, 1.0, 2.4, -1)
    boards_x(-32.0, a, a + 1.5, 5.0, 6.4, -1)
wall_z("WallE", 15.0 - T, 15.0, -32.0, -18.0, 0.0, H, [(-27.0, -25.5, 5.0, 6.4)], mkey="wall2")
boards_z(15.0, -21.0, -19.5, 1.0, 2.4, 1)
boards_z(15.0, -30.0, -28.5, 1.0, 2.4, 1)
# Floor 2 round the atrium; main stairs on the west side (lane A up to floor 2, lane B to the roof).
LA, LB = (-0.7, 1.3), (1.3, 3.3)
AX0, AX1, AZ0, AZ1 = 5.0, 10.0, -28.0, -22.0
slab("Floor2", -1.0 + T, 15.0 - T, -32.0 + T, -18.0 - T, 4.0, [(LA[0], LA[1], -26.0, -21.0), (AX0, AX1, AZ0, AZ1)])
ramp("FloorStairs1", "z", LA[0], LA[1], -21.0, -26.0, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], -26.0, -21.0, 4.0, 8.0)
box("WallRail", 1.25, 1.35, 4.0, 5.0, -26.0, -21.0, "inner")
box("WallRail", 1.25, 1.35, 8.0, 9.0, -26.0, -21.0, "inner")
box("WallRail", 3.25, 3.35, 8.0, 9.0, -26.0, -21.0, "inner")
# Toppled bookcase: a ramp from the atrium floor up to the north balcony.
ramp("FloorBookcase", "z", 8.5, 9.7, AZ0, AZ1, 0.0, 4.0, mkey="rubble")
box("WallRail", AX0, AX1, 4.0, 5.0, AZ0 - 0.1, AZ0, "inner")
box("WallRail", AX0 - 0.1, AX0, 4.0, 5.0, AZ0, AZ1, "inner")
box("WallRail", AX1, AX1 + 0.1, 4.0, 5.0, AZ0, AZ1, "inner")
box("WallRail", AX0, 8.5, 4.0, 5.0, AZ1, AZ1 + 0.1, "inner")
# Roof: the stair hole over lane B, and a caved-in patch over the east balcony.
slab("Roof", -1.0 + T, 15.0 - T, -32.0 + T, -18.0 - T, 8.0, [(LB[0], LB[1], -26.0, -21.0), (10.5, 13.0, -30.5, -28.0)], mkey="roof")
empty("Stair0", (7.0, 0.0, -17.0))
empty("Stair1", (7.0, 0.0, -19.5))
empty("Stair2", (0.3, 0.0, -20.3))
empty("Stair3", (0.3, 4.0, -27.0))
empty("Stair4", (2.8, 4.0, -28.2))
empty("RoofAccess", (2.3, 8.0, -20.0))
empty("Sign", (7.0, 3.4, -17.85), 180.0)
finish("library")
