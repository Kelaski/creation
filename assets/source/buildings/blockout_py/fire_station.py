# ENGINE CO. 9, the small map's fire station (docs/decisions/2026-12-10-small-map-redesign.md):
# the anchor, three floors, a hose tower on the front corner, a stair to the roof (one of the
# small map's two direct roof accesses). Footprint x 0..13.4, z 0..10, front (street) at z 0.
# Route through it (plan v5): in by the blown-out west engine bay, through the gear room door,
# out by the blown hole in the back wall, never straight across. A slide-only hole in the east
# wall, a fire pole hole from the bunk room, a caved floor and a destroyed back corner.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (fire_station_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((6.7, 0.0, 5.0), detail=DETAIL)
T = 0.3
X1, Z1 = 13.4, 10.0
TOP = 12.6  # parapet 0.6 over the roof
TW = 3.8  # the hose tower's side (front west corner), 12..16 over the roof, a steep cap on top
TOWER_TOP = 16.0
exec(open(PY + "window_mix.py").read())
WIN_SEED = 9
WIN_W = 0.8  # half a window's width; sills 1.0 over each floor, heads at 2.4
# Slots: (side, floor, center along the wall). The ground front is the bays and the door.
WIN_SLOTS = ([("S", f, xc) for f in (1, 2) for xc in (1.9, 5.15, 7.05, 10.0, 12.0)]
             + [("N", 0, 7.6)] + [("N", 1, xc) for xc in (5.0, 7.4, 11.4)] + [("N", 2, xc) for xc in (5.0, 7.4)]
             + [("W", f, zc) for f in (0, 1, 2) for zc in (8.5,)] + [("W", f, 1.3) for f in (1, 2)]
             + [("E", 0, 7.9)] + [("E", f, zc) for f in (1, 2) for zc in (2.5, 5.4)])
WIN_CLOSED = set()  # forced boarded by the sightline probe once the station stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _win(side):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            fn(face, c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4, out)


# ---------------- Outer walls ----------------
DOOR_S = (0.7, 1.9, 0.0, 2.4)  # the watch-room door into the stair hall
BAY_W = [(4.4, 8.2, 0.0, 3.4), (5.0, 7.6, 3.4, 3.8)]  # the west engine bay, door and pier blown out
BAY_E = (9.0, 12.4, 0.0, 3.4)  # the east engine door: shut, its shutter jammed (no opening)
BACK_HOLE = [(9.2, 12.4, 0.0, 2.8), (9.9, 11.7, 2.8, 3.5)]  # blown through the back wall
SLIDE_HOLE = (3.0, 4.2, 0.0, 1.25)  # east wall, alley side: slide-only (crouch height 1.01)
CORNER_N = [(10.6, X1, 9.0, TOP), (9.8, 10.6, 10.2, TOP)]  # the destroyed back corner, floor 3 up
CORNER_E = [(7.4, Z1, 9.0, TOP), (6.6, 7.4, 10.2, TOP)]
S_OPEN = _win("S")
N_OPEN = [o for o in _win("N")]
W_OPEN = _win("W")
E_OPEN = _win("E")
# South (street): the tower's stretch stops at the roof (the tower stands on it), the rest
# carries the parapet.
wall_x("WallS", 0.0, T, 0.0, TW, 0.0, 12.0, [DOOR_S] + [o for o in S_OPEN if o[1] <= TW])
wall_x("WallS", 0.0, T, TW, X1, 0.0, TOP, BAY_W + [o for o in S_OPEN if o[0] >= TW], top_crest=True, high=0.0)
_boards("S", boards_x, 0.0, -1)
wall_x("WallN", Z1 - T, Z1, 0.0, X1, 0.0, TOP, BACK_HOLE + CORNER_N + N_OPEN, top_crest=True, high=Z1)
_boards("N", boards_x, Z1, 1)
wall_z("WallW", 0.0, T, 0.0, TW, 0.0, 12.0, [o for o in W_OPEN if o[1] <= TW])
wall_z("WallW", 0.0, T, TW, Z1, 0.0, TOP, [o for o in W_OPEN if o[0] >= TW], top_crest=True, high=0.0)
_boards("W", boards_z, 0.0, -1)
wall_z("WallE", X1 - T, X1, 0.0, Z1, 0.0, TOP, [SLIDE_HOLE] + CORNER_E + E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)
# ---------------- Hose tower ----------------
box("Tower", 0.0, TW, 12.0, TOWER_TOP, 0.0, TW, "wall")
hull("TowerCap", [(x, TOWER_TOP, z) for x in (-0.15, TW + 0.15) for z in (-0.15, TW + 0.15)] + [(TW / 2, TOWER_TOP + 3.2, TW / 2)], "roof")
# ---------------- Slabs and the stair ----------------
# Lanes: A x 0.3..1.9 (flights 1 and 3, running north), B x 1.9..3.5 (flight 2, running south).
LA = (0.3, 1.9)
LB = (1.9, 3.5)
S0, S1 = 2.3, 7.3
POLE = (6.4, 7.6, 7.4, 8.6)  # the fire pole's hole, bunk room down into the gear room
CAVE = (9.6, 12.0, 2.0, 4.6)  # floor 3 caved into the day room
CORNER = (10.4, X1 - T, 7.2, Z1 - T)  # the roof gone over the destroyed corner
slab("Floor2", T, X1 - T, T, Z1 - T, 4.0, [(LA[0], LA[1], S0, S1), POLE])
slab("Floor3", T, X1 - T, T, Z1 - T, 8.0, [(LB[0], LB[1], S0, S1), CAVE])
slab("Roof", T, X1 - T, T, Z1 - T, 12.0, [(LA[0], LA[1], TW, S1), CORNER], mkey="roof")
ramp("FloorStairs1", "z", LA[0], LA[1], S0, S1, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], S1, S0, 4.0, 8.0)
ramp("FloorStairs3", "z", LA[0], LA[1], S0, S1, 8.0, 12.0)
GUARDS = ((1.78, S0, S1, 0.0), (2.02, S1, S0, 4.0), (1.78, S0, S1, 8.0))      # guardrails up each flight's open side
for _g in GUARDS:
    stair_guard_col(*_g)
box("WallRail", 1.85, 1.95, 4.0, 5.0, S0, S1, "inner")
box("WallRail", 1.85, 1.95, 8.0, 9.0, S0, S1, "inner")
box("WallRail", 1.85, 1.95, 12.0, 13.0, TW, S1, "inner")
# ---------------- Interior walls ----------------
# The stair hall's east wall on every floor, a door gap at the south pocket (the link between
# the flights and the rooms); north of z 7 the landing is open to the rooms.
for f in range(3):
    y0, y1 = 4 * f, 4 * f + 3.7
    wall_z("WallCore", 3.5, 3.8, T, 7.0, y0, y1, [(0.55, 1.75, y0, y0 + 2.3)], mkey="inner")
# Ground: the engine bays in front, the gear room behind (its door at the west end: the route in
# by the blown bay and out by the back hole turns twice).
GEAR_DOOR = (4.4, 5.6, 0.0, 2.3)
wall_x("WallGear", 6.0, 6.3, 3.8, X1 - T, 0.0, 3.7, [GEAR_DOOR], mkey="inner")
# Floor 2: bunk room (west) and day room (east). Floor 3: the chief's office and the store.
wall_z("WallBunk", 8.5, 8.8, T, Z1 - T, 4.0, 7.7, [(4.4, 5.6, 4.0, 6.3)], mkey="inner")
wall_z("WallOffice", 8.5, 8.8, T, Z1 - T, 8.0, 11.7, [(6.0, 7.2, 8.0, 10.3)], mkey="inner")
# ---------------- Markers ----------------
empty("Stair0", (1.3, 0.0, -1.0))
empty("Stair1", (1.1, 0.0, 1.3))
empty("Stair2", (1.1, 4.0, 8.3))
empty("Stair3", (2.7, 4.0, 8.3))
empty("Stair4", (2.7, 8.0, 1.3))
empty("Stair5", (1.1, 8.0, 1.3))
empty("RoofAccess", (1.1, 12.0, 8.3))
# The sign hangs on the fascia over the engine doors.
empty("Sign", (8.4, 4.5, 0.0), 0.0)
# Labeled room (docs/decisions/2026-12-09-labeled-rooms-windows.md): the whole inside; its top
# 0.6 over the roof, so the stair up to the hatch is still indoors.
room(T, X1 - T, 0.0, 12.6, T, Z1 - T)
if DETAIL:
    exec(open(PY + "fire_station_detail.py").read())
    hand_flush()
    finish_detail("fire_station")
else:
    ground_floor(T, X1 - T, T, Z1 - T)
    finish("fire_station")
