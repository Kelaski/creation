# Medium arena: the bank (Roman, 2 storeys, columned front, a vault with a blown-out wall).
# DETAIL = False rebuilds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible -convcolonly bodies and dresses it (bank_detail.py). 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x -29..-19, z -39..-27; the portico faces east (the x road).
start((-24.0, 0.0, -33.0), detail=DETAIL)
T = 0.3
X0, X1, Z0, Z1 = -29.0, -19.0, -39.0, -27.0
FX = -21.4  # the front wall, behind the columns
H = 8.6
COLUMNS = (-37.4, -34.6, -31.4, -28.6)
for z in COLUMNS:
    column("WallColumn", -19.9, z, 0.45, 0.0, 7.4, "marble")
box("WallPortico", FX, X1 - 0.2, 7.4, H, Z0, Z1, "marble")
# The portico is closed at both ends (antae).
wall_x("WallAnta", Z0, Z0 + T, FX, X1 - 0.2, 0.0, 7.4, mkey="stone")
wall_x("WallAnta", Z1 - T, Z1, FX, X1 - 0.2, 0.0, 7.4, mkey="stone")
E_OPEN = [(-37.0, -35.5, 5.0, 6.6)]
wall_z("WallE", FX - T, FX, Z0, Z1, 0.0, H, [(-34.0, -32.0, 0.0, 2.8)] + E_OPEN, mkey="stone")
W_BREACH = [(-33.0, -30.0, 0.0, 3.0)]
wall_z("WallW", X0, X0 + T, Z0, Z1, 0.0, H, W_BREACH, mkey="stone", crested=W_BREACH, top_crest=True, high=X0)
wall_x("WallS", Z0, Z0 + T, X0, FX, 0.0, H, mkey="stone", top_crest=True, high=Z0)
N_OPEN = [(-24.5, -23.0, 5.0, 6.6)]
wall_x("WallN", Z1 - T, Z1, X0, FX, 0.0, H, N_OPEN, mkey="stone", top_crest=True, high=Z1)
# Boarded windows (solid: glass behind planks in the detailed model). None on the south wall, over SpawnD.
boards_z(FX, -37.0, -35.5, 1.1, 2.7, 1)
boards_z(FX, -30.5, -29.0, 5.0, 6.6, 1)
boards_z(X0, -30.2, -28.7, 5.2, 6.6, -1)
# Banking hall at the front, open to the roof; a mezzanine over the back half, stair on the south wall.
LANE = (-38.7, -36.7)
slab("Floor2", X0 + T, -25.0, Z0 + T, Z1 - T, 4.0, [(-27.4, -25.0, LANE[0], LANE[1])])
ramp("FloorStairs", "x", LANE[0], LANE[1], -22.4, -27.4, 0.0, 4.0)
box("WallRail", -25.1, -25.0, 4.0, 5.0, LANE[1], Z1 - T, "inner")
# The vault under the mezzanine: its door faces the hall, its outer wall is blown out to the alley.
wall_z("WallVault", -25.3, -25.0, -34.0, Z1 - T, 0.0, 3.7, [(-32.6, -30.9, 0.0, 2.45)], mkey="steel")
wall_x("WallVault", -34.3, -34.0, X0 + T, -25.3, 0.0, 3.7, mkey="steel")
slab("Roof", X0 + T, FX - T, Z0 + T, Z1 - T, 8.0, [(-24.5, -22.5, -31.0, -29.0)], mkey="roof")
empty("Stair0", (-17.8, 0.0, -33.0))
empty("Stair1", (-22.3, 0.0, -33.0))
empty("Stair2", (-22.1, 0.0, -37.7))
empty("Stair3", (-28.0, 4.0, -37.7))
empty("Sign", (X1 - 0.2, 8.0, -33.0), -90.0)
if DETAIL:
    exec(open(PY + "bank_detail.py").read())
    finish_detail("bank")
else:
    ground_floor(X0 + T, X1 - 0.2, Z0, Z1, "marble")
    for c in ((-23.2, 7.6, -33.0), (-27.0, 3.6, -30.5), (-27.0, 7.6, -33.0)):
        room_light(c)
    finish("bank")
