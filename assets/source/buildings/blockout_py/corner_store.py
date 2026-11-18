exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
start((-22.0, 0.0, -22.0))
T = 0.3
H = 4.4  # roof 4 + parapet
# Storefront (north and east road faces) shattered; the back stockroom wall (west) blown out.
wall_x("WallN", -17.0 - T, -17.0, -27.0, -17.0, 0.0, H,
       [(-21.0, -19.4, 0.0, 2.5), (-26.4, -21.6, 0.7, 2.6), (-19.0, -17.6, 0.7, 2.6)], mkey="wall6")
wall_z("WallE", -17.0 - T, -17.0, -27.0, -17.0, 0.0, H,
       [(-23.2, -21.8, 0.0, 2.5), (-26.4, -23.6, 0.7, 2.6), (-21.4, -17.6, 0.7, 2.6)], mkey="wall6")
wall_z("WallW", -27.0, -27.0 + T, -27.0, -17.0, 0.0, H, [(-24.5, -20.5, 0.0, 2.8), (-23.8, -21.2, 2.8, 3.3)], mkey="wall6")
wall_x("WallS", -27.0, -27.0 + T, -27.0, -17.0, 0.0, H, mkey="wall6")
for (a, b) in ((-25.5, -23.5), (-20.5, -18.5)):
    boards_x(-27.0, a, b, 0.9, 2.3, -1)
# Stockroom partition with a doorway.
wall_z("WallStock", -24.3, -24.0, -27.0 + T, -17.0 - T, 0.0, 3.7, [(-21.0, -19.8, 0.0, 2.2)], mkey="inner")
slab("Roof", -27.0 + T, -17.0 - T, -27.0 + T, -17.0 - T, 4.0, mkey="roof")
# Awnings on both road faces, low enough to mantle, posts at the outer edge.
box("RoofAwningN", -27.0, -14.4, 2.6, 2.8, -17.0, -14.4, "awning")
box("RoofAwningE", -17.0, -14.4, 2.6, 2.8, -27.0, -17.0, "awning")
for (x, z) in ((-14.6, -14.6), (-14.6, -20.0), (-14.6, -26.8), (-22.4, -14.6), (-26.8, -14.6)):
    box("WallPost", x - 0.1, x + 0.1, 0.0, 2.6, z - 0.1, z + 0.1, "wall6")
empty("Stair0", (-20.2, 0.0, -16.0))
empty("Stair1", (-20.2, 0.0, -18.5))
empty("Sign", (-22.0, 3.4, -16.95), 180.0)
finish("corner_store")
