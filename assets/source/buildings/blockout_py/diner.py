# ROSIE'S DINER, the small map's diner (docs/decisions/2026-12-10-small-map-redesign.md): one
# floor, a dining room with booths under the front windows and a long counter, a kitchen at the
# east end behind a serving hatch. Footprint x 0..8.6, z 0..6.2, the street front at z 0.
# Route through it (plan v5): in by the blown west end wall, across the dining room, out by the
# front door, or on through the kitchen and out its back door. The roof has caved in over the
# back corner by the blast. No stair: the roof is no direct roof access.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (diner_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((4.3, 0.0, 3.1), detail=DETAIL)
T = 0.3
X1, Z1 = 8.6, 6.2
KX = 5.6    # the kitchen partition's west face (0.3 thick)
ROOF = 4.0
TOP = 4.6   # parapet 0.6 over the roof

exec(open(PY + "window_mix.py").read())
WIN_SEED = 31
WIN_W = 0.75  # half a window's width; sills at 1.0, heads at 2.6 (tall diner windows)
WIN_Y = (1.0, 2.6)
# Slots: (side, floor, center along the wall). F the street front, E the kitchen's end wall.
WIN_SLOTS = [("F", 0, 1.4), ("F", 0, 3.35), ("F", 0, 7.1), ("E", 0, 4.9)]
WIN_CLOSED = set()  # forced boarded by the sightline probe once the diner stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _win(side):
    return [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            fn(face, c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1], out)


# ---------------- Openings ----------------
DOOR_FRONT = (4.45, 5.55, 0.0, 2.4)     # the street door, its glass door hanging off
DOOR_BACK = (7.0, 8.1, 0.0, 2.3)        # the kitchen's back door (working)
BLOWN_W = [(1.7, 4.6, 0.0, 2.9), (2.3, 4.0, 2.9, 3.4)]  # the west end wall, blown in (along z)
DOOR_KITCHEN = (4.0, 5.2, 0.0, 2.3)     # partition: the swing doors' frame, doors gone (along z)
HATCH = (1.5, 3.3, 1.1, 2.1)            # partition: the serving hatch (along z)
CAVE = (T, 2.6, 4.0, Z1 - T)            # the roof gone over the back corner
F_OPEN, E_OPEN = _win("F"), _win("E")

# ---------------- Walls ----------------
wall_x("WallFront", 0.0, T, 0.0, X1, 0.0, TOP, [DOOR_FRONT] + F_OPEN, top_crest=True, high=0.0)
_boards("F", boards_x, 0.0, -1)
# The signboard pediment over the front: the sign hangs on it.
PED = (0.8, 7.8, 5.8)
wall_x("WallPediment", 0.0, T, PED[0], PED[1], TOP, PED[2], [], top_crest=True, high=0.0)
wall_x("WallBack", Z1 - T, Z1, 0.0, X1, 0.0, TOP, [DOOR_BACK], top_crest=True, high=Z1)
wall_z("WallWest", 0.0, T, 0.0, Z1, 0.0, TOP, BLOWN_W, top_crest=True, high=0.0)
wall_z("WallEast", X1 - T, X1, 0.0, Z1, 0.0, TOP, E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)
wall_z("WallKitchen", KX, KX + T, T, Z1 - T, 0.0, ROOF - 0.3, [DOOR_KITCHEN, HATCH], mkey="inner")
slab("Roof", T, X1 - T, T, Z1 - T, ROOF, [CAVE], mkey="roof")

# ---------------- Markers ----------------
# The sign hangs on the pediment over the door.
empty("Sign", (4.3, 4.05, 0.0), 0.0)
# The way in (no stair: the roof is no direct roof access).
empty("Stair0", (5.0, 0.0, -1.0))
empty("Stair1", (5.0, 0.0, 1.5))
room(T, X1 - T, 0.0, ROOF, T, Z1 - T)
if DETAIL:
    exec(open(PY + "diner_detail.py").read())
    hand_flush()
    finish_detail("diner")
else:
    ground_floor(T, X1 - T, T, Z1 - T)
    finish("diner")
