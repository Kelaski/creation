# DETAIL = False rebuilds the Task 3 blockout (visible -convcol boxes); True (Task 6) keeps the
# same collision as invisible -convcolonly bodies and dresses it (house_north_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
if not DETAIL:
    exec(open(ROOT + "assets/source/style/use_kit.py").read())  # roles() for the garage's colors
start((4.0, 0.0, 29.0), detail=DETAIL)
T = 0.3
EAVE = 8.0
# V2: the rot holes on the street (south) and west faces go right through the wall: no more dark
# void 4 cm behind the cladding, you see (and shoot) into the rooms. Each hole is a ragged stack of
# 24 cm rows of two boards (whole-board steps); the collision opening is exactly those rows
# (crested: no stub top or step in them is a foothold), and the studs left standing in the hole are
# solid (5 x 10 cm, at most 0.4 m apart: nobody fits through, crouched or not -- crouch is 0.76 m wide).
# (The west face's south holes moved, as the sightline probe asked: at z 24.4-25.9 the stairs saw
# TeamZoneA through one, and the round bun's roof TagSpotA in through the fallen corner and out of
# the other; at z 27-27.9 the upper hall saw SpawnD. One went up over the north window, one round
# to the south face.)
HOLES_S = [(1.3, 3.1, 2.6, 4.4), (6.2, 7.45, 0.8, 2.4), (2.3, 4.2, 5.9, 7.4), (4.7, 5.9, 2.75, 3.8)]
HOLES_W = [(28.6, 29.8, 3.0, 4.5), (28.0, 29.6, 6.85, 7.7)]
STUD_W, STUD_D, STUD_GAP = 0.05, 0.1, 0.4


def cavity_rows(a0, a1, y0, y1, seed):
    """The hole's board rows (l, r, ya, yb), bottom up: a ragged, not an oval, outline."""
    r = random.Random(seed)
    rows = []
    y = y0
    k = 0
    jl = jr = 0.0
    while y < y1 - 0.06:
        h = min(0.24, y1 - y)  # two 12 cm boards a step (half the collision pieces of one)
        t = abs((y + h / 2 - (y0 + y1) / 2) / ((y1 - y0) / 2))
        ins = round((a1 - a0) * 0.2 * t ** 1.5 / 0.1) * 0.1  # whole-board (10 cm) steps
        jl, jr = r.choice((0.0, 0.1, 0.1, 0.2, 0.3)), r.choice((0.0, 0.1, 0.1, 0.2, 0.3))
        if a1 - ins - jr - (a0 + ins + jl) > 0.3:
            rows.append((round(a0 + ins + jl, 3), round(a1 - ins - jr, 3), round(y, 3), round(y + h, 3)))
        y += h
        k += 1
    return rows


def merged(rows):
    """Consecutive rows of the same span as one opening rect (fewer collision pieces)."""
    out = []
    for (l, rr, ya, yb) in rows:
        if out and out[-1][0] == l and out[-1][1] == rr and abs(out[-1][3] - ya) < 1e-6:
            out[-1] = (l, rr, out[-1][2], yb)
        else:
            out.append((l, rr, ya, yb))
    return out


def stud_runs(rows):
    """Studs every STUD_GAP along the wall standing in the hole: [(a, ya, yb)], one per run of
    consecutive rows that each reach past the stud (5 cm clear of their ends)."""
    out = []
    if not rows:
        return out
    lo, hi = min(q[0] for q in rows), max(q[1] for q in rows)
    for k in range(int(math.ceil(lo / STUD_GAP)), int(hi / STUD_GAP) + 1):
        a = k * STUD_GAP
        cur = None
        for (l, rr, ya, yb) in rows:
            if l < a - STUD_W / 2 - 0.05 and rr > a + STUD_W / 2 + 0.05:
                cur = (a, cur[1] if cur else ya, yb)
            elif cur:
                out.append(cur)
                cur = None
        if cur:
            out.append(cur)
    return out


CAV_S = [cavity_rows(*h, 1900 + j) for j, h in enumerate(HOLES_S)]
CAV_W = [cavity_rows(*h, 1910 + j) for j, h in enumerate(HOLES_W)]
CUT_S = [q for rows in CAV_S for q in merged(rows)]
CUT_W = [q for rows in CAV_W for q in merged(rows)]
# House x 0..8, z 24..30, two floors; gable roof, ridge along x at z 27 (25 deg).
wall_z("WallW", 0.0, T, 24.0, 30.0, 0.0, EAVE,
       [(28.0, 29.4, 0.0, 2.3), (25.0, 26.4, 1.0, 2.4), (28.2, 29.4, 5.0, 6.4)] + CUT_W, mkey="wall3", crested=CUT_W)
boards_z(0.0, 25.0, 26.4, 5.0, 6.4, -1)
# Q3 damage: the north-east corner of the upper storey has fallen in over the garage wreck (both
# walls stepped down to 4.6-5.2 m, over floor 2, the north slope over it and the east gable's
# north half gone with it); the blown-out route window stays the gap's floor-level part. The
# planetarium and the arcade hide every far marker east of it; SpawnA (5 m) is the only one it sees.
# (The east stub stands to 5.2 m: at 4.6 the garage heap's top saw SpawnA through the gap.)
BREACH_E = [(28.4, 30.0, 5.2, EAVE), (27.6, 28.4, 6.2, EAVE), (26.8, 27.6, 7.3, EAVE)]
BREACH_N = [(6.0, 8.0, 4.6, EAVE), (5.2, 6.0, 6.0, EAVE)]
wall_z("WallE", 8.0 - T, 8.0, 24.0, 30.0, 0.0, EAVE, BREACH_E, mkey="wall3", crested=BREACH_E)
boards_z(8.0, 25.0, 26.4, 1.0, 2.4, 1)
boards_z(8.0, 25.0, 26.4, 5.0, 6.4, 1)
wall_x("WallS", 24.0, 24.0 + T, 0.0, 8.0, 0.0, EAVE, [(5.0, 6.4, 5.0, 6.4)] + CUT_S, mkey="wall3", crested=CUT_S)
# The studs standing in the holes (V2), mid-wall.
for rows in CAV_S:
    for (a, ya, yb) in stud_runs(rows):
        box("WallStud", a - STUD_W / 2, a + STUD_W / 2, ya, yb, 24.0 + (T - STUD_D) / 2, 24.0 + (T + STUD_D) / 2, "stud")
for rows in CAV_W:
    for (a, ya, yb) in stud_runs(rows):
        box("WallStud", (T - STUD_D) / 2, (T + STUD_D) / 2, ya, yb, a - STUD_W / 2, a + STUD_W / 2, "stud")
boards_x(24.0, 3.0, 4.4, 1.0, 2.4, -1)
# North: the floor-2 window the garage rubble route walks in through, blown out down to the floor.
wall_x("WallN", 30.0 - T, 30.0, 0.0, 8.0, 0.0, EAVE, [(6.0, 7.5, 4.0, 6.4)] + BREACH_N, mkey="wall3", crested=BREACH_N)
# Gable ends (triangles under the roof); the east one lost its north half with the corner (Q3).
hull("WallGable", [(x, y, z) for x in (0.0, T) for (y, z) in ((EAVE - 0.1, 24.0), (EAVE - 0.1, 30.0), (9.3, 27.0))], "wall3")
hull("WallGable", [(x, y, z) for x in (8.0 - T, 8.0) for (y, z) in ((EAVE - 0.1, 24.0), (EAVE - 0.1, 26.8), (9.3, 27.0),
                                                                   (9.3 - 0.2 * 1.4 / 3.0, 26.8))], "wall3")
# Roof slabs: top surface y = 9.55 - |z - 27| * tan(25 deg), 0.25 thick, 0.3 overhang. Q3: the north
# slope is gone over the fallen corner, a chunk of it over the stairwell has caved in, and one of
# the south slope by the tarp.
k = 0.4663
ROOF_HOLES = {"RoofS": [(5.4, 6.6, 24.3, 25.4)], "RoofN": [(5.6, 8.3, 28.2, 30.3), (1.2, 2.6, 27.8, 29.0)]}
for (za, zb, nm) in ((23.7, 27.0, "RoofS"), (27.0, 30.3, "RoofN")):
    roof_pieces(nm, -0.3, 8.3, za, zb, ROOF_HOLES[nm], lambda x, z: 9.55 - abs(z - 27.0) * k, 0.25, "roof")
# Floor 2 with the stairwell along the north wall; flight x 1.3 -> 6.3; a rail beside its hole.
slab("Floor2", T, 8.0 - T, 24.0 + T, 30.0 - T, 4.0, [(1.3, 6.3, 27.7, 30.0 - T)])
ramp("FloorStairs", "x", 27.7, 30.0 - T, 1.3, 6.3, 0.0, 4.0)
box("WallRail", 1.3, 6.3, 4.0, 5.0, 27.6, 27.7, "inner")
# Interior partitions (ground and floor 2), open to the stair hall at the north.
wall_z("WallPart", 3.2, 3.5, 24.0 + T, 26.6, 0.0, 3.7, mkey="inner")
wall_z("WallPart", 3.2, 3.5, 24.0 + T, 26.6, 4.0, EAVE, mkey="inner")
# Porch on the west (street) side: a roof on two posts.
# (Q3 fix round 2: the porch roof has broken over the screen door and sags into a V, its south
# half 2.8 m at the post down to 2.45 m at the break, the north half stepped 5 cm up from there.)
PORCH_SAG = ((24.5, 2.8, 27.0, 2.45), (27.0, 2.5, 29.5, 2.8))
for (za, ya, zb, yb) in PORCH_SAG:
    hull("RoofPorch", [(x, y, z) for x in (-1.2, 0.0) for (z, yt) in ((za, ya), (zb, yb)) for y in (yt, yt - 0.2)], "roof")
box("WallPost", -1.1, -0.9, 0.0, 2.6, 24.6, 24.8, "wall3")
box("WallPost", -1.1, -0.9, 0.0, 2.6, 29.2, 29.4, "wall3")
# ---------------- Collapsed garage north of the house (x 0..8, z 30..34) ----------------
# Its roof broke off the house wall and slumped west into the doorway: the slab is the ramp (Floor,
# walkable, 33 deg), a rubble heap under its high end tops out level with floor 2 (y 4), and the
# floor-2 window above is blown out to the floor, so the route walks straight in. The east wall
# stays standing where it meets the house, 7.6 m (out of a jump-and-mantle's reach from the heap,
# 4 + 1.28 + 1.9 = 7.18), so the heap never looks out over SpawnA; its north end is a steep break.
COLORS.update(roles({
    "slab": "steel_dk", "shingle": "roof", "door": "chrome", "glass": "sky",
    "plaster_scar": "wall_terracotta",
}))
LANE0, LANE1 = 30.1, 32.5   # the ramp lane, across (z)
FOOT, TOPX, F2 = -0.6, 5.6, 4.0
ramp("FloorRubble", "x", LANE0, LANE1, FOOT, TOPX, 0.0, F2, mkey="rubble")
box("FloorRubbleTop", TOPX, 7.7, F2 - 0.4, F2, 30.0, 32.2, "rubble")
hull("WallRubble", [(x, 0.0, z) for x in (5.2, 7.7) for z in (30.0, 33.4)] + [(x, F2 - 0.4, z) for x in (TOPX, 7.7) for z in (30.0, 32.2)], "rubble")
# Walls: the tall east stub, the jagged north stub, the street-side door jamb.
# (Final fix wave: the stubs' tops saw SpawnA and SpawnD; each is a crest, lib.CREST.)
_gf = 0.3 * PENT_TAN  # a pent: full height on the east face, 60 degrees down to the west face
hull("WallGarageE", [(x, y, z) for x in (7.7, 8.0) for (y, z) in ((0.0, 30.0), (0.0, 33.7), (7.6 - _gf, 30.0), (7.6 - _gf, 32.2), (2.8, 33.7))]
     + [(8.0, 7.6, z) for z in (30.0, 32.2)], "wall3")
for (x0, x1, h) in ((0.0, 1.5, 0.7), (1.5, 3.2, 1.5), (3.2, 5.2, 2.2), (5.2, 7.7, 2.8)):
    crest_box("WallGarageN", x0, x1, 0.0, h, 33.7, 34.0, "wall3", 34.0)
crest_box("WallGarageJamb", 0.0, 0.3, 0.0, 2.4, 33.3, 33.7, "wall3", 0.0)
# The slumped slab on the ramp (a hair above it), its shingles, its torn north edge, rafters.
run = math.hypot(TOPX - FOOT, F2)
pitch = math.degrees(math.atan2(F2, TOPX - FOOT))
mid = ((FOOT + TOPX) * 0.5, F2 * 0.5, (LANE0 + LANE1) * 0.5)
nrm = Vector((-math.sin(math.radians(pitch)), math.cos(math.radians(pitch)), 0.0))
along = Vector((math.cos(math.radians(pitch)), math.sin(math.radians(pitch)), 0.0))
c = Vector(mid) + nrm * 0.07
obox("Slab", tuple(c), (run * 0.5, 0.07, 1.35), "slab", roll=pitch)
for i in range(13):
    q = c + along * (-run * 0.5 + 0.35 + i * 0.55) + nrm * 0.08
    obox("Shingles", tuple(q), (0.2, 0.02, 1.3 - 0.1 * (i % 3 == 2)), "shingle", roll=pitch + 3.0)
for i in range(6):
    q = c + along * (-run * 0.5 + 0.6 + i * 1.2) + Vector((0.0, 0.0, 1.38))
    obox("SlabBroken", tuple(q), (0.32, 0.06, 0.1), "slab", roll=pitch + 12.0 * (1 if i % 2 else -1), yaw=8.0 * i)
for i, l in enumerate((0.9, 0.5, 1.1, 0.35, 0.8)):
    q = c + along * (-run * 0.5 + 1.0 + i * 1.3) - nrm * 0.18 + Vector((0.0, 0.0, 1.35 + l * 0.5))
    obox("Rafter", tuple(q), (0.05, 0.08, l * 0.5), "boards", roll=pitch, yaw=6.0 * (i - 2))
# The gutter that ran along the slab's high end, torn loose and hanging off the heap.
tube("Gutter", (TOPX + 0.1, F2 + 0.15, LANE0 + 0.2), (TOPX + 0.2, F2 + 0.05, LANE1 + 0.5), 0.07, "steel")
tube("Gutter", (TOPX + 0.2, F2 + 0.05, LANE1 + 0.5), (TOPX + 0.6, 1.2, 33.3), 0.07, "steel")
# The scar on the house wall where the garage roof was: a torn ledger board, raw plaster.
obox("Ledger", (2.9, 4.35, 30.06), (2.9, 0.1, 0.05), "boards", roll=2.0)
hull("Scar", [(x, y, 30.01) for (x, y) in ((0.0, 3.2), (0.0, 4.7), (5.8, 4.8), (5.8, 4.1))] + [(x, y, 30.03) for (x, y) in ((0.0, 3.2), (5.8, 4.1))], "plaster_scar", collide=False)
# (Q3: what was left of the window, its split jambs, sagging header and glass teeth, came down with
# the north-east corner; house_north_detail.py dresses the break.)
# The garage door: crushed, both halves flat in the dirt north of the ramp lane, ribs up; its
# broken header hangs off the north jamb. (Q1: the half leaning on the north stub read as solid
# with no collision, and with collision its top was a perch that saw SpawnD.)
obox("Door", (4.3, 0.06, 33.1), (1.0, 0.55, 0.03), "door", yaw=-6.0, pitch=90.0)
obox("Door", (2.6, 0.06, 32.95), (0.9, 0.04, 0.6), "door", yaw=15.0, roll=3.0)
_R = _rot(-6.0, 90.0, 0.0)
for s in (-0.4, -0.13, 0.13, 0.4):  # on the door's upturned face, in its own frame
    obox("DoorRib", tuple(Vector((4.3, 0.06, 33.1)) + _R @ Vector((0.0, s, -0.05))), (0.95, 0.03, 0.02), "peel", yaw=-6.0, pitch=90.0)
obox("DoorHeader", (0.15, 2.28, 32.4), (0.12, 0.12, 0.95), "boards", pitch=24.0, pivot=(0.15, 2.4, 33.3))  # its end in the jamb's top (Q1)
# Rubble, bricks and weeds round the foot of the heap and the ramp.
for i, (x, z, r) in enumerate(((4.9, 33.1, 0.35), (5.6, 33.5, 0.25), (6.9, 33.3, 0.4), (-0.9, 32.7, 0.25),
                               (0.4, 33.0, 0.3), (-1.0, 30.2, 0.2), (3.8, 33.2, 0.22), (7.3, 32.6, 0.3))):
    blob("Rubble", (x, 0.0, z), r, "rubble", 30 + i)
for i, (x, y, z) in enumerate(((1.2, 0.7, 33.93), (2.8, 1.5, 33.93), (4.6, 2.2, 33.93), (6.1, 2.8, 33.93))):  # on the pent tops' high (north) edge
    blob("BrokenTop", (x, y, z), 0.25, "wall3", 40 + i, squash=0.5)
for i, (x, z) in enumerate(((-0.9, 31.6), (-0.4, 33.3), (2.0, 33.55), (5.0, 33.5), (7.4, 33.5), (-1.1, 30.4))):
    tuft("Weeds", (x, 0.0, z), 0.4, 50 + i)
empty("Stair0", (-1.6, 0.0, 28.7))
empty("Stair1", (0.9, 0.0, 28.7))
empty("Stair2", (7.0, 4.0, 28.7))
# Sign carrier: a mailbox on a post at the front path by the sidewalk, its door (local -Z) to the
# street at -X (Q1 named bug: at -90 the door faced the porch), 0.3 m further from the porch so
# the turned box stays outside the footprint.
empty("Sign", (-2.15, 0.0, 27.3), 90.0)
# Decay route (building_route_check): sidewalk at the ramp foot -> rubble top -> floor 2.
empty("Rubble0", (-3.0, 0.15, 31.2))
empty("Rubble1", (6.6, 4.0, 31.0))
empty("Rubble2", (6.9, 4.0, 28.4))
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): no wall runs inside them.
# The house, both floors, up to the eaves; the roofless garage ruin to the north and the porch are outdoors.
room(T, 8.0 - T, 0.0, EAVE, 24.0 + T, 30.0 - T)
if DETAIL:
    exec(open(PY + "house_north_detail.py").read())
    finish_detail("house_north")
else:
    finish("house_north")
