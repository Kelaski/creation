# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 5) keeps the
# same collision as invisible -convcolonly bodies and dresses it (school_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((9.0, 0.0, 10.0), detail=DETAIL)
T = 0.3
# ---------------- Classroom wing: x -1..19, z 0..10, 3 floors (4/8), roof 12 ----------------
TOP = 12.6  # parapet 0.6 over the roof
# Windows (2026-12-01): every classroom window rolls open (broken, a hole into the room) or boarded
# on its own, about half open, so the sides mix (window_mix.py). WIN_CLOSED holds windows forced
# boarded by the sightline rule (no new long line onto a spawn or zone).
exec(open(PY + "window_mix.py").read())
WIN_SEED = 14
# Forced boarded: each opened a long line onto a spawn or zone (sightline probe, both grids). The
# street sides (south, west) face SpawnD / SpawnE / TagSpotB, so only the two upper south windows at
# x 16.3 stay open there.
WIN_CLOSED = {("S", 0, 6.1), ("S", 1, 6.1), ("S", 2, 6.1), ("S", 1, 11.2), ("S", 2, 11.2), ("S", 0, 16.3),
              ("W", 0), ("W", 2), ("N", 1, 0.6)}
# Forced open (after the roll, towards half open): yard and alley windows that pass the probe.
WIN_OPENED = {("E", 0), ("N", 0, 0.6), ("N", 2, 0.6)}
WIN_SLOTS = ([("S", f, xc) for f in range(3) for xc in (6.1, 11.2, 16.3)]
             + [("N", f, a) for f in range(3) for a in (0.6, 3.6, 6.8) if not (f == 0 and a == 3.6)]
             + [("W", f) for f in range(3)] + [("E", f) for f in range(3)])
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))
YARD_W = {0.6: 2.0, 3.6: 4.7, 6.8: 8.3}
# South wall (street, boarded) with the main door at the stairwell. Q3: the east alley windows on
# floors 1 and 3 are broken open (boards gone, frames empty); the arcade's blank wall faces them.
# (Street windows were tried: their rooms then saw TagSpotB past the library's corner, 36 m;
# 2026-12-01 the probe kept all but the two upper ones at x 16.3 boarded, see WIN_CLOSED.)
S_OPEN = [(xc - 0.8, xc + 0.8, 4 * f + 1.0, 4 * f + 2.4) for (_, f, xc) in [k for k in WIN_SLOTS if k[0] == "S" and k in WIN_OPEN]]
E_OPEN = [(3.5, 5.0, 4 * k[1] + 1.0, 4 * k[1] + 2.4) for k in WIN_SLOTS if k[0] == "E" and k in WIN_OPEN]
W_OPEN = [(3.8, 5.4, 4 * k[1] + 1.0, 4 * k[1] + 2.4) for k in WIN_SLOTS if k[0] == "W" and k in WIN_OPEN]
wall_x("WallS", 0.0, T, -1.0, 19.0, 0.0, TOP, [(-0.5, 1.1, 0.0, 2.4)] + S_OPEN, top_crest=True, high=0.0)  # (final fix wave: tops that saw a spawn are crests)
for f in range(3):
    for xc in (6.1, 11.2, 16.3):
        if ("S", f, xc) not in WIN_OPEN:
            boards_x(0.0, xc - 0.8, xc + 0.8, 4 * f + 1.0, 4 * f + 2.4, -1)
# North wall: yard side (x < 9) broken windows open; gym side (x > 9) a door, an overlook, and
# floor-3 windows out onto the gym roof.
north_open = [(5.0, 6.5, 0.0, 2.4), (12.0, 13.5, 0.0, 2.4)]
for f in range(3):
    y = 4 * f
    for (a, b) in ((0.6, 2.0), (3.6, 4.7), (6.8, 8.3)):
        if f == 0 and a == 3.6:
            continue
        if ("N", f, a) in WIN_OPEN:
            north_open.append((a, b, y + 1.0, y + 2.4))
        else:
            boards_x(10.0, a, b, y + 1.0, y + 2.4, 1)
north_open.append((14.0, 15.5, 5.0, 6.4))  # floor 2 overlook into the gym hall
north_open.append((10.5, 12.0, 8.6, 10.4))  # floor 3 -> gym roof
north_open.append((15.0, 16.5, 8.6, 10.4))
wall_x("WallN", 10.0 - T, 10.0, -1.0, 19.0, 0.0, TOP, north_open, top_crest=True, high=10.0)
# West wall (street, boarded) with a side door into the corridor end.
wall_z("WallW", -1.0, -1.0 + T, 0.0, 10.0, 0.0, TOP, [(7.6, 9.2, 0.0, 2.4)] + W_OPEN, top_crest=True, high=-1.0)
for f in range(3):
    if ("W", f) not in WIN_OPEN:
        boards_z(-1.0, 3.8, 5.4, 4 * f + 1.0, 4 * f + 2.4, -1)
# East wall (boarded).
wall_z("WallE", 19.0 - T, 19.0, 0.0, 10.0, 0.0, TOP, E_OPEN)
for f in range(3):
    if ("E", f) not in WIN_OPEN:
        boards_z(19.0, 3.5, 5.0, 4 * f + 1.0, 4 * f + 2.4, 1)
# Slabs. Stairwell lanes: A x -0.7..1.3 (flights 1 and 3, north), B x 1.3..3.3 (flight 2, south).
LA = (-0.7, 1.3)
LB = (1.3, 3.3)
S0, S1 = 2.3, 7.3  # flight run along z
slab("Floor2", -0.7, 18.7, 0.3, 9.7, 4.0, [(LA[0], LA[1], S0, S1)])
slab("Floor3", -0.7, 18.7, 0.3, 9.7, 8.0, [(LB[0], LB[1], S0, S1), (14.6, 17.8, 1.2, 5.6)])
slab("Roof", -0.7, 18.7, 0.3, 9.7, 12.0, [(LA[0], LA[1], S0, S1)], mkey="roof")
ramp("FloorStairs1", "z", LA[0], LA[1], S0, S1, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], S1, S0, 4.0, 8.0)
ramp("FloorStairs3", "z", LA[0], LA[1], S0, S1, 8.0, 12.0)
# Balustrades between each flight and the open stairwell beside it.
box("WallRail", 1.25, 1.35, 4.0, 5.0, S0, S1, "inner")
box("WallRail", 1.25, 1.35, 8.0, 9.0, S0, S1, "inner")
box("WallRail", 1.25, 1.35, 12.0, 13.0, S0, S1, "inner")
# Interior walls per floor: stairwell east wall, corridor wall with classroom doors, partitions.
# The floor-3 stair link (task CC): flight 2 tops out in the stairwell's south pocket (lane B,
# z < S0); a door gap in WallStair (z, y) opens it into ClassA2 and on through its corridor door, so
# floor 3 is walked to, not dropped from. 2.3 m clear (headroom >= 2.2), 1.2 m wide; the pocket
# (z 0.3..2.3) is its landing.
LINK = (0.55, 1.75, 8.0, 10.3)
# The floor-2 link: the same gap one storey down opens floor 2's pocket (under the floor-3 landing,
# walled in by WallStair, flight 2's wedge and flight 1's hole) into ClassA1, level on Floor2.
LINK2 = (0.55, 1.75, 4.0, 6.3)
for f in range(3):
    y0, y1 = 4 * f, 4 * f + 3.7
    wall_z("WallStair", 3.3, 3.6, 0.3, 7.0, y0, y1, {1: [LINK2], 2: [LINK]}.get(f, ()), mkey="inner")
    wall_x("WallCorridor", 7.0, 7.3, 3.3, 18.7, y0, y1,
           [(5.5, 6.7, y0, y0 + 2.2), (10.6, 11.8, y0, y0 + 2.2), (15.6, 16.8, y0, y0 + 2.2)], mkey="inner")
    wall_z("WallClass", 8.6, 8.9, 0.3, 7.0, y0, y1, mkey="inner")
    wall_z("WallClass", 13.6, 13.9, 0.3, 7.0, y0, y1, mkey="inner")
# ---------------- Gym wing: x 9..19, z 10..20, one 8 m hall ----------------
GT = 8.6
wall_z("WallGymE", 19.0 - T, 19.0, 10.0, 20.0, 0.0, GT, top_crest=True, high=19.0)
wall_x("WallGymN", 20.0 - T, 20.0, 9.0, 19.0, 0.0, GT, [(15.0, 16.6, 0.0, 2.6)], top_crest=True, high=20.0)
# West wall onto the yard, blown out (a stepped hole).
wall_z("WallGymW", 9.0, 9.0 + T, 10.0, 20.0, 0.0, GT, [(12.0, 16.0, 0.0, 2.8), (12.8, 15.2, 2.8, 3.6)], top_crest=True, high=9.0)
for (za, zb) in ((11.0, 13.0), (14.5, 16.5), (17.5, 19.5)):
    boards_z(19.0, za, zb, 5.0, 6.5, 1)
for (xa, xb) in ((10.5, 12.5), (13.5, 15.5), (16.8, 18.5)):
    boards_x(20.0, xa, xb, 5.0, 6.5, 1)
boards_z(9.0, 17.0, 19.0, 5.0, 6.5, -1)
slab("RoofGym", 9.0 + T, 19.0 - T, 10.0, 20.0 - T, 8.0, mkey="roof")
# ---------------- Schoolyard: x -1..9, z 10..20, walled court ----------------
YH = 2.2
wall_z("WallYardW", -1.0, -1.0 + T, 10.0, 20.0, 0.0, YH, [(13.0, 16.0, 0.0, YH)], mkey="yard", top_crest=True)
wall_x("WallYardN", 20.0 - T, 20.0, -1.0, 9.0, 0.0, YH, [(3.0, 6.0, 0.0, YH)], mkey="yard", top_crest=True)
box("YardCover", 1.5, 4.5, 0.0, 1.2, 13.0, 13.6, "yard")
# (Final fix wave: its flat 2.5 m top saw SpawnA. It is an A-frame now, the ridge along z at the
# old top, the eaves 1.3 m: 50-degree slopes, no stand.)
SHED_EAVE = 1.3
hull("YardShed", [(x, y, z) for x in (5.6, 7.6) for y in (0.0, SHED_EAVE) for z in (16.4, 18.4)] + [(6.6, 2.5, z) for z in (16.4, 18.4)], "yard")
# ---------------- Markers ----------------
empty("Stair0", (0.3, 0.0, -1.0))
empty("Stair1", (0.3, 0.0, 1.3))
empty("Stair2", (0.3, 4.0, 8.3))
empty("Stair3", (2.3, 4.0, 8.3))
empty("Stair4", (2.3, 8.0, 1.3))
empty("Stair5", (0.3, 8.0, 1.3))
empty("RoofAccess", (0.3, 12.0, 8.3))
# Sign carrier: a brick monument on the street-side lawn by the main entrance, at x 7.6 so the
# street lamp at x 6 (z -4.2) stands clear of the line from the street to the text
# (sign_legibility_check).
empty("Sign", (7.6, 0.0, -1.55), 0.0)
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): no wall runs inside them.
# Tops 0.6 over the roof: the stair up to the roof hatch is still indoors; on the roof you stand clear.
room(-0.7, 18.7, 0.0, 12.6, 0.3, 9.7)  # classroom wing, all three floors
room(9.3, 18.7, 0.0, 8.0, 10.0, 19.7)  # gym
if DETAIL:
    exec(open(PY + "school_detail.py").read())
    finish_detail("school")
else:
    finish("school")
