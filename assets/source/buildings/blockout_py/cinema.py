# THE RIALTO, the small map's small-town cinema (docs/decisions/2026-12-10-small-map-redesign.md).
# Footprint x 0..11.2, z 0..13.6, the street front at z 0 with a marquee over the doors
# (z -1.4..0) and a vertical bulb sign on the east corner. Inside: the lobby (z 0.3..4.2, the
# sealed projection booth over it) and the auditorium (z 4.5..13.3, 8 m high), its screen on
# the back wall.
# Route through it (plan v5): in by a street door, through the lobby and an auditorium door,
# out by the blown east wall of the auditorium (or the west fire exit). The roof has caved in
# over the middle seats; the screen is torn in two. A slide-only hole in the back wall comes
# out behind the screen. No stair: the roof is no direct roof access, and the marquee's top is a
# 52 degree pent nobody can stand on.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (cinema_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((5.6, 0.0, 6.8), detail=DETAIL)
T = 0.3
X1, Z1 = 11.2, 13.6
LZ = 4.2     # the lobby / auditorium wall's front face (0.3 thick)
ROOF = 8.0
TOP = 8.6    # parapet 0.6 over the roof
MARQ = (2.4, 8.8, -1.4, 0.0)         # the marquee's plan
MARQ_Y = (3.0, 3.7)                  # soffit, the letter board's top
MARQ_TOP = MARQ_Y[1] + (MARQ[3] - MARQ[2]) * math.tan(math.radians(52))

exec(open(PY + "window_mix.py").read())
WIN_SEED = 43
WIN_W = 0.6
# Slots: (side, floor, center along the wall): the lobby and the booth over it, each side.
WIN_SLOTS = [("W", 0, 2.2), ("W", 1, 2.2), ("E", 0, 2.2), ("E", 1, 2.2)]
WIN_CLOSED = set()  # forced boarded by the sightline probe once the cinema stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _win(side):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            fn(face, c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4, out)


# ---------------- Openings ----------------
DOOR_L = (3.0, 4.4, 0.0, 2.4)            # the street doors, either side of the box office
DOOR_R = (6.8, 8.2, 0.0, 2.4)
AUD_L = (1.0, 2.4, 0.0, 2.4)             # lobby to the auditorium
AUD_R = (8.8, 10.2, 0.0, 2.4)
EXIT_W = (9.8, 11.0, 0.0, 2.3)           # the auditorium's fire exit, west wall (along z; working)
BLOWN_E = [(6.6, 9.6, 0.0, 3.0), (7.2, 9.0, 3.0, 3.6)]   # the auditorium's east wall, blown out (along z)
SLIDE_HOLE = (2.0, 3.2, 0.0, 1.25)       # back wall, alley side, behind the screen: slide-only
CAVE = (3.9, 7.3, 7.0, 10.0)             # the roof caved in over the middle seats
W_OPEN, E_OPEN = _win("W"), _win("E")

# ---------------- Walls and slabs ----------------
wall_x("WallFront", 0.0, T, 0.0, X1, 0.0, TOP, [DOOR_L, DOOR_R], top_crest=True, high=0.0)
wall_x("WallBack", Z1 - T, Z1, 0.0, X1, 0.0, TOP, [SLIDE_HOLE], top_crest=True, high=Z1)
wall_z("WallWest", 0.0, T, 0.0, Z1, 0.0, TOP, [EXIT_W] + W_OPEN, top_crest=True, high=0.0)
_boards("W", boards_z, 0.0, -1)
wall_z("WallEast", X1 - T, X1, 0.0, Z1, 0.0, TOP, BLOWN_E + E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)
wall_x("WallLobby", LZ, LZ + T, T, X1 - T, 0.0, ROOF - 0.3, [AUD_L, AUD_R], mkey="inner")
slab("Floor2", T, X1 - T, T, LZ, 4.0)
slab("Roof", T, X1 - T, T, Z1 - T, ROOF, [CAVE], mkey="roof")

# ---------------- The marquee ----------------
# One convex body: the soffit, the letter board's face, a pent top falling 52 degrees from the wall.
hull("RoofMarquee", [(x, MARQ_Y[0], z) for x in MARQ[:2] for z in MARQ[2:]] + [(x, MARQ_Y[1], MARQ[2]) for x in MARQ[:2]]
     + [(x, MARQ_TOP, MARQ[3]) for x in MARQ[:2]], "roof")

# ---------------- Markers ----------------
# The sign hangs high on the front, over the marquee.
empty("Sign", (5.0, 6.95, -0.006), 0.0)      # its frame clear of the marquee's panels
# The way in (no stair: the roof is no direct roof access).
empty("Stair0", (3.7, 0.0, -1.0))
empty("Stair1", (3.7, 0.0, 1.6))
room(T, X1 - T, 0.0, ROOF, T, Z1 - T)
if DETAIL:
    exec(open(PY + "cinema_detail.py").read())
    hand_flush()
    finish_detail("cinema")
else:
    ground_floor(T, X1 - T, T, Z1 - T)
    finish("cinema")
