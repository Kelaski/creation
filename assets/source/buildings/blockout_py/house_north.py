exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
start((4.0, 0.0, 29.0))
T = 0.3
EAVE = 8.0
# House x 0..8, z 24..30, two floors; gable roof, ridge along x at z 27 (25 deg).
wall_z("WallW", 0.0, T, 24.0, 30.0, 0.0, EAVE,
       [(28.0, 29.4, 0.0, 2.3), (25.0, 26.4, 1.0, 2.4), (28.2, 29.4, 5.0, 6.4)], mkey="wall3")
boards_z(0.0, 25.0, 26.4, 5.0, 6.4, -1)
wall_z("WallE", 8.0 - T, 8.0, 24.0, 30.0, 0.0, EAVE, mkey="wall3")
boards_z(8.0, 25.0, 26.4, 1.0, 2.4, 1)
boards_z(8.0, 25.0, 26.4, 5.0, 6.4, 1)
wall_x("WallS", 24.0, 24.0 + T, 0.0, 8.0, 0.0, EAVE, [(5.0, 6.4, 5.0, 6.4)], mkey="wall3")
boards_x(24.0, 3.0, 4.4, 1.0, 2.4, -1)
# North: the floor-2 window the garage rubble ramp leads up to.
wall_x("WallN", 30.0 - T, 30.0, 0.0, 8.0, 0.0, EAVE, [(6.1, 7.5, 4.5, 6.3)], mkey="wall3")
boards_x(30.0, 3.0, 4.4, 1.0, 2.4, 1)
# Gable ends (triangles under the roof).
for (x0, x1) in ((0.0, T), (8.0 - T, 8.0)):
    hull("WallGable", [(x, y, z) for x in (x0, x1) for (y, z) in ((EAVE - 0.1, 24.0), (EAVE - 0.1, 30.0), (9.3, 27.0))], "wall3")
# Roof slabs: top surface y = 9.55 - |z - 27| * tan(25 deg), 0.25 thick, 0.3 overhang.
k = 0.4663
for (za, zb, nm) in ((23.7, 27.0, "RoofS"), (27.0, 30.3, "RoofN")):
    pts = []
    for x in (-0.3, 8.3):
        for z in (za, zb):
            top = 9.55 - abs(z - 27.0) * k
            pts += [(x, top, z), (x, top - 0.25, z)]
    hull(nm, pts, "roof")
# Floor 2 with the stairwell along the north wall; flight x 1.3 -> 6.3; a rail beside its hole.
slab("Floor2", T, 8.0 - T, 24.0 + T, 30.0 - T, 4.0, [(1.3, 6.3, 27.7, 30.0 - T)])
ramp("FloorStairs", "x", 27.7, 30.0 - T, 1.3, 6.3, 0.0, 4.0)
box("WallRail", 1.3, 6.3, 4.0, 5.0, 27.6, 27.7, "inner")
# Interior partitions (ground and floor 2), open to the stair hall at the north.
wall_z("WallPart", 3.2, 3.5, 24.0 + T, 26.6, 0.0, 3.7, mkey="inner")
wall_z("WallPart", 3.2, 3.5, 24.0 + T, 26.6, 4.0, EAVE, mkey="inner")
# Porch on the west (street) side: a roof on two posts.
box("RoofPorch", -1.2, 0.0, 2.6, 2.8, 24.5, 29.5, "roof")
box("WallPost", -1.1, -0.9, 0.0, 2.6, 24.6, 24.8, "wall3")
box("WallPost", -1.1, -0.9, 0.0, 2.6, 29.2, 29.4, "wall3")
# Collapsed garage north of the house: rubble ramp up to the floor-2 window, broken wall stubs.
ramp("FloorRubble", "x", 30.0, 32.6, 1.0, 7.0, 0.0, 3.5, mkey="rubble")
box("WallGarage", 0.0, 8.0, 0.0, 1.4, 33.7, 34.0, "wall3")
box("WallGarage", 7.7, 8.0, 0.0, 2.5, 30.0, 33.7, "wall3")
box("WallGarage", 0.0, 0.3, 0.0, 1.0, 31.5, 33.7, "wall3")
empty("Stair0", (-1.6, 0.0, 28.7))
empty("Stair1", (0.9, 0.0, 28.7))
empty("Stair2", (7.0, 4.0, 28.7))
empty("Sign", (-1.25, 3.2, 27.0), 90.0)
finish("house_north")
