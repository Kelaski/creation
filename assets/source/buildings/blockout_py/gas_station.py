# AL'S GAS & REPAIR, the small map's gas station (docs/decisions/2026-12-10-small-map-redesign.md):
# a steep A-frame pump canopy on two columns in front (z 0.6..5.0), a repair garage behind it
# (z 7..15): two service bays (x 0.3..6.5) and the office (x 6.8..9.7). Footprint x 0..10,
# z 0..15, the street at z 0.
# Route through it (plan v5): in by the open bay door, through bay A, out by the blown back
# wall. Bay B's roll door is down; the roof has caved in behind the car in bay B. A slide-only
# hole in the west wall. No stair: the roof is no direct roof access, and the canopy's top is a
# 52 degree ridge nobody can stand on.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (gas_station_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((5.0, 0.0, 7.5), detail=DETAIL)
T = 0.3
X1 = 10.0
GZ0, GZ1 = 7.0, 15.0   # the garage's front and back
PX = 6.5               # the office partition's west face (0.3 thick)
ROOF = 4.0
TOP = 4.6              # parapet 0.6 over the roof
CAN = (0.5, 9.5, 0.6, 5.0)                 # the canopy's plan
CAN_Y = (3.5, 3.7)                         # soffit, eaves
CAN_RIDGE = CAN_Y[1] + (CAN[3] - CAN[2]) / 2 * math.tan(math.radians(52))
COLS = (2.25, 7.75)                        # the canopy columns' x (0.5 square, on the canopy's middle)
CAN_ZC = (CAN[2] + CAN[3]) / 2

exec(open(PY + "window_mix.py").read())
WIN_SEED = 37
WIN_W = 0.5
WIN_Y = (1.2, 2.4)
# Slots: (side, floor, center along the wall). F the garage front, S its back, W and E its ends.
WIN_SLOTS = [("F", 0, 9.1), ("S", 0, 8.2), ("W", 0, 9.6), ("E", 0, 9.0), ("E", 0, 13.0)]
WIN_CLOSED = set()  # forced boarded by the sightline probe once the station stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _win(side):
    return [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            fn(face, c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1], out)


# ---------------- Openings ----------------
BAY_A = (0.9, 3.3, 0.0, 3.2)             # bay A's door, its roll door jammed up
BAY_B = (3.9, 6.3, 0.0, 3.2)             # bay B's door: down and dented (no opening)
DOOR_OFFICE = (7.2, 8.4, 0.0, 2.3)       # the office's street door (working)
DOOR_PART = (10.2, 11.4, 0.0, 2.3)       # partition: bay to office (along z)
BLOWN_BACK = [(1.6, 4.4, 0.0, 2.9), (2.2, 3.8, 2.9, 3.4)]  # bay A's back wall, blown out
SLIDE_HOLE = (12.4, 13.6, 0.0, 1.25)     # west wall, alley side: slide-only (crouch height 1.01)
CAVE = (4.4, 6.4, 12.2, GZ1 - T)         # the roof caved in behind bay B's car
F_OPEN, S_OPEN, W_OPEN, E_OPEN = _win("F"), _win("S"), _win("W"), _win("E")

# ---------------- The garage ----------------
wall_x("WallFront", GZ0, GZ0 + T, 0.0, X1, 0.0, TOP, [BAY_A, DOOR_OFFICE] + F_OPEN, top_crest=True, high=GZ0)
_boards("F", boards_x, GZ0, -1)
wall_x("WallBack", GZ1 - T, GZ1, 0.0, X1, 0.0, TOP, BLOWN_BACK + S_OPEN, top_crest=True, high=GZ1)
_boards("S", boards_x, GZ1, 1)
wall_z("WallWest", 0.0, T, GZ0, GZ1, 0.0, TOP, [SLIDE_HOLE] + W_OPEN, top_crest=True, high=0.0)
_boards("W", boards_z, 0.0, -1)
wall_z("WallEast", X1 - T, X1, GZ0, GZ1, 0.0, TOP, E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)
wall_z("WallOffice", PX, PX + T, GZ0 + T, GZ1 - T, 0.0, ROOF - 0.3, [DOOR_PART], mkey="inner")
slab("Roof", T, X1 - T, GZ0 + T, GZ1 - T, ROOF, [CAVE], mkey="roof")

# ---------------- The canopy ----------------
# One convex body: the soffit rectangle, the eaves, the ridge along x. Its slopes fall 52 degrees.
hull("RoofCanopy", [(x, y, z) for x in (CAN[0], CAN[1]) for z in (CAN[2], CAN[3]) for y in CAN_Y]
     + [(x, CAN_RIDGE, CAN_ZC) for x in (CAN[0], CAN[1])], "roof")
for x in COLS:
    box("Post", x - 0.25, x + 0.25, 0.0, CAN_Y[0], CAN_ZC - 0.25, CAN_ZC + 0.25, "wall")
# The pump island: a low curb between the columns.
ISLAND = (2.9, 7.1, CAN_ZC - 0.45, CAN_ZC + 0.45)
box("FloorIsland", ISLAND[0], ISLAND[1], 0.0, 0.15, ISLAND[2], ISLAND[3], "floor")

# ---------------- Markers ----------------
# The sign hangs over the bay doors.
# The canopy's false front: an upright sign band on its street edge, pent like every top.
wall_x("WallCanopy", CAN[2], CAN[2] + 0.2, 1.5, 8.5, CAN_Y[1] - 0.1, 5.05, [], top_crest=True, high=CAN[2])
empty("Sign", (5.0, 4.32, CAN[2]), 0.0)   # on that band, where the street reads it
# The way in: under the canopy, through bay A (no stair: the roof is no direct roof access).
empty("Stair0", (2.1, 0.0, 6.8))
empty("Stair1", (2.1, 0.0, 8.6))
room(T, X1 - T, 0.0, ROOF, GZ0 + T, GZ1 - T)
if DETAIL:
    exec(open(PY + "gas_station_detail.py").read())
    hand_flush()
    finish_detail("gas_station")
else:
    ground_floor(T, X1 - T, GZ0 + T, GZ1 - T)
    finish("gas_station")
