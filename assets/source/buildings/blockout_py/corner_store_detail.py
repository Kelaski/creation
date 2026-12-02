# STINKY'S CORNER MART, detail pass (Task 6). Run from corner_store.py after the blockout pieces
# exist (start(..., detail=True)): the collision is final; this paints the shells and adds
# visual-only detail. Godot world coordinates (lib.py). Looted: storefront glass smashed, shelves
# picked over and one knocked down (corner_store.tscn: a kit shelf on its face, its collision
# with it), stock strewn over the floor, the stockroom's back wall blown out to the lot.
# Names from corner_store.py: T, H.
CITY.update({
    "plaster_yellow": ("plaster", 0.5, (1.0, 0.90, 0.58)),
    "tile_cream": ("plaster", 1.0, (1.0, 0.96, 0.86)),
})
COLORS.update({
    "store_ceiling": (0.84, 0.83, 0.77), "tbar": (0.70, 0.70, 0.68), "awning_green": (0.16, 0.45, 0.22),
    "awning_under": (0.10, 0.28, 0.14), "tile_green": (0.22, 0.45, 0.33), "tile_white": (0.92, 0.92, 0.88),
    "tag_pink": (0.95, 0.30, 0.65), "tag_blue": (0.20, 0.50, 0.95), "tag_black": (0.08, 0.08, 0.09),
    "ghost": (0.82, 0.30, 0.22), "basket": (0.85, 0.15, 0.12), "cereal": (0.92, 0.70, 0.25),
})

IX0, IX1, IZ0, IZ1 = -26.5 + T, -17.0 - T, -26.5 + T, -17.0 - T
CEIL = 3.7
PART = (-24.3, -24.0)


def _inside(p):
    return IX0 < p.x < IX1 and IZ0 < p.z < IZ1 and p.y < 4.0


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base.startswith("WallPost"):
        return "green_paint"
    if shell == "awning":
        if n.y > 0.9:
            return "awning_green"
        return "awning_under" if n.y < -0.9 else "white"
    if shell in ("wall6", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "inner" or _inside(c + n * 0.05):
            return "tile_white" if c.y < 1.2 else "city_plaster_cream"
        return "city_brick" if c.y < 0.6 else "city_plaster_yellow"
    if shell == "roof":
        if n.y > 0.9:
            return "city_roof_tar"
        return "store_ceiling" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall6", "inner")]
cut_levels(_walls, (0.6, 1.2, 4.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("corner_store")

WN = WF("x", -17.0, 1)
WE = WF("z", -17.0, 1)
WW = WF("z", -26.5, -1)
WS = WF("x", -26.5, -1)
DOOR_N = (-21.0, -19.4, 0.0, 2.5)
DOOR_E = (-23.2, -21.8, 0.0, 2.5)
GLASS_N = [(-25.9, -21.6, 0.7, 2.6), (-19.0, -17.6, 0.7, 2.6)]
GLASS_E = [(-21.4, -17.6, 0.7, 2.6)]  # (Q3: the south pane went with the fallen corner)
HOLE = [(-20.5, -17.6, 0.0, 2.8), (-19.9, -18.2, 2.8, 3.3)]


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


SPOTS_T = [(x, y, z, r + 0.5) for (x, y, z, r) in SPOTS]
# ---------------------------------------------------------------- floor: cream tiles, a green checker
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, IZ1, "city_tile_cream", collide=False)
for i in range(int((IX1 - PART[1]) / 0.5)):
    for k in range(int((IZ1 - IZ0) / 0.5)):
        if (i + k) % 2:
            continue
        x0, z0 = PART[1] + i * 0.5, IZ0 + k * 0.5
        if not clear_of(SPOTS_T, x0 + 0.25, 0.0, z0 + 0.25):
            continue  # none under the kit pieces' feet (they stand on the plate)
        box("Tile", x0 + 0.01, x0 + 0.49, 0.015, 0.019, z0 + 0.01, z0 + 0.49, "tile_green", collide=False)

# ---------------------------------------------------------------- storefronts
for (W, a0, a1, door, glass) in ((WN, -26.5, -17.0, DOOR_N, GLASS_N), (WE, -26.5, -17.0, DOOR_E, GLASS_E)):
    brk = _grow(BREACH_E, 0.4) if W is WE else []
    band(W, a0, a1, 0.0, 0.5, 0.04, "city_brick", _grow([door]) + brk)
    band(W, a0, a1, 0.5, 0.58, 0.06, "city_concrete", _grow([door] + glass) + brk)
    cornice(W, a0 if W is WN else -22.15, a1, H, T, "city_concrete", grow=0.05, ridge=W is WN)
    for i, (g0, g1, y0, y1) in enumerate(glass):
        window_open(W, g0, g1, y0, y1, T, 700 + i + (10 if W is WE else 0), frame="green_paint")
    doorway(W, door[0], door[1], 2.5, T, mk="green_paint", step=0.5, state="broken")
    # A transom bar across the door head and the push bar of the leaf hanging off one hinge.
    W.box("Transom", door[0], door[1], 2.2, 2.28, -T * 0.6, -T * 0.4, "green_paint")
# (Q3: broken off at the fallen corner and where the parapet crumbled away.)
cornice(WW, -26.5, PARAPET_W[0] - 0.15, H, T, "city_concrete", ridge=True)
cornice(WW, PARAPET_W[1] + 0.15, -17.0, H, T, "city_concrete", ridge=True)
cornice(WS, -26.5, PARAPET_S[0] - 0.15, H, T, "city_concrete", ridge=True)
cornice(WS, PARAPET_S[1] + 0.15, -21.75, H, T, "city_concrete", ridge=True)
r = rnd(749)
for (W, (g0, g1, _y0, _y1)) in ((WW, PARAPET_W), (WS, PARAPET_S)):  # lumps of it on the roof's edge
    for k in range(3):
        blob("ParapetLump", W.P(g0 + (k + 0.5) * (g1 - g0) / 3 + r.uniform(-0.08, 0.08), 4.0, -T / 2), 0.15,
             r.choice(("brick", "concrete", "plaster_scar")), 749 + k + int(abs(g0) * 10), squash=0.5)
    blob("ParapetLump", W.P((g0 + g1) / 2, 4.0, -T - 0.5), 0.17, "concrete", 748 + int(abs(g1) * 10), squash=0.5)
# The door leaves: the north one hanging off its top hinge, the east one flat on the sidewalk.
with clutter("DoorHanging", col=("hull", ("DoorHanging",)), separate=False):  # solid (Q1 solid_look)
    # GPF: swung right back against the shop window east of the door (it hung across the doorway:
    # door_clearance_check), still dropped off its lower hinge.
    obox("DoorHanging", (-18.66, 1.1, -16.86), (0.72, 1.1, 0.025), "green_paint", yaw=-8, roll=6)
    obox("DoorHangingPane", (-18.66, 1.25, -16.86), (0.6, 0.85, 0.008), "city_glass", yaw=-8, roll=6)
obox("DoorFlat", (-16.3, 0.045, -22.4), (0.7, 0.025, 1.2), "green_paint", yaw=12)
# Ghost sign on the south wall (a faded cola panel), tags and posters on the walls.
WS.box("Ghost", -25.8, -21.75, 2.6, 3.6, 0.0, 0.008, "ghost")  # (Q3: its east end came down with the corner)
# Fronts 8 mm apart (panel 0.8, band 1.6, peel 2.6 cm): 4 mm steps were inside the zf plane.
WS.box("GhostBand", -25.6, -21.95, 2.95, 3.25, 0.008, 0.016, "white")
WS.decal("GhostPeel", -23.9, -22.3, 2.6, 3.4, "city_grime", d=0.024)
r = rnd(701)
# One colour per wall, in one 2 to 2.3 cm band: two colours' strokes crossing at the same depth
# fight, and stacked per tag they climbed into the door architraves (3 cm). The band clears the
# flyers (8 mm), the ghost sign (kept below its 2.6 m foot) and the architraves by 7 mm or more.
for (W, a0, a1, y0, y1) in ((WS, -26.0, -22.2, 0.7, 2.2), (WW, -26.0, -22.0, 0.6, 2.5), (WN, -21.5, -21.0, 0.7, 2.3)):
    mk = r.choice(("tag_pink", "tag_blue", "tag_black"))
    for k in range(r.randint(2, 4)):  # spray-paint tags: a few fat strokes
        a, y = r.uniform(a0, a1), r.uniform(y0, y1)
        for s in range(4):
            W.obox("Tag", a + s * 0.12, y + r.uniform(-0.12, 0.12), 0.02 + 0.001 * s, r.uniform(0.08, 0.2), 0.02, 0.001, mk, tilt=r.uniform(-70, 70))
for (W, a, mk) in ((WN, -21.3, "poster3"), (WE, -23.4, "poster1"), (WE, -21.6, "poster2")):
    W.box("Flyer", a - 0.1, a + 0.1, 1.2, 1.5, 0.006, 0.008, mk)
# Boarded back windows.
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    window_boarded(W, a0, a1, y0, y1, T, 720 + i, frame="green_paint", board=False)
# Downpipes, vines, weeds, streaks.
downpipe(WS, -22.0, H - 0.55)  # (Q3: moved off the fallen corner)
downpipe(WW, -26.1, H - 0.55)
vine(WS, -22.0, 0.1, 3.5, 702, spread=1.0)
vine(WW, -23.5, 0.1, 3.0, 703, spread=0.8)
for (W, a0, a1, s) in ((WS, -26.5, -17.0, 704), (WW, -26.5, -21.0, 705), (WN, -26.5, -17.0, 706), (WE, -26.5, -17.0, 707)):
    weeds_along(W, a0, a1, s)
r = rnd(708)
for (W, a0, a1) in ((WS, -26.5, -22.4), (WW, -26.5, -21.0)):
    a = a0 + 0.4
    while a < a1 - 0.6:
        w = r.uniform(0.3, 0.8)
        lo = H - 0.55 - r.uniform(0.8, 2.0)
        g = PARAPET_W if W is WW else PARAPET_S
        # (Q3: under a crumbled parapet gap the streak runs on the wall from its broken top: 7 cm
        # out it hung from the cornice, which is gone there.)
        broken = a < g[1] + 0.2 and a + w > g[0] - 0.2
        streak(W, a, a + w, lo, 3.9 if broken else H - 0.56, 0.008 if broken else 0.07)
        a += w + r.uniform(0.8, 2.0)

# ---------------------------------------------------------------- awnings
# Canvas stripes over the green (7 mm proud: walked on to mantle the roof), a scalloped valance
# along the east awning's front (the north one carries the sign fascia), a torn flap, post caps.
for (x0, x1, z0, z1, along) in ((-26.5, -14.4, -17.0, -14.4, "x"), (-17.0, -14.4, -26.5, -17.0, "z")):
    if along == "x":
        a = x0 + 0.2
        while a < x1 - 0.2:
            box("AwningStripe", a, a + 0.3, 2.8, 2.807, z0 + 0.02, z1 - 0.02, "white", collide=False)
            a += 0.6
    else:
        a = z0 + 0.2
        while a < z1 - 0.2:
            box("AwningStripe", x0 + 0.02, x1 - 0.02, 2.8, 2.807, a, a + 0.3, "white", collide=False)
            a += 0.6
WV = WF("z", -14.4, 1)
r = rnd(709)
a = -26.4
k = 0
while a < -17.2:
    if k not in (5, 9):
        pts = []
        for j in range(7):
            t = math.pi * j / 6
            pts.append((a + 0.3 + 0.3 * math.cos(t), 2.45 - 0.12 * math.sin(t), 0.02 + 0.01 * (k % 2)))
        pts += [(a, 2.6, 0.02 + 0.01 * (k % 2)), (a + 0.6, 2.6, 0.02 + 0.01 * (k % 2))]
        pts += [(p[0], p[1], p[2] + 0.015) for p in pts]
        WV.pts("Valance", pts, "awning_green" if k % 2 else "white")
    a += 0.6
    k += 1
WV.obox("ValanceTorn", -21.9, 2.3, 0.04, 0.28, 0.3, 0.008, "awning_green", tilt=25)  # its tip over head height (Q1)
for (x, z) in ((-14.6, -14.6), (-14.6, -20.0), (-14.6, -26.3), (-22.4, -14.6), (-26.3, -14.6)):
    box("PostBase", x - 0.15, x + 0.15, 0.0, 0.12, z - 0.15, z + 0.15, "city_concrete", collide=False)
    box("PostCap", x - 0.13, x + 0.13, 2.5, 2.6, z - 0.13, z + 0.13, "steel_dk", collide=False)
# Glass on the sidewalk under the smashed fronts.
r = rnd(710)
for k in range(26):
    if r.random() < 0.5:
        x, z = r.uniform(-25.8, -17.3), r.uniform(-16.9, -15.8)
    else:
        x, z = r.uniform(-16.9, -15.8), r.uniform(-25.8, -17.4)
    obox("Glass", (x, 0.012, z), (r.uniform(0.03, 0.09), 0.003, r.uniform(0.02, 0.06)), "glass", yaw=r.uniform(0, 180))

# ---------------------------------------------------------------- the blown-out stockroom wall
# A ragged margin of exposed brick round the hole on both faces (the plaster torn off course by
# course, a broken lip of it along the edge, loose bricks), then broken bricks jutting from the rim
# -- all on the wall round the opening, none in it (the collision opening is unchanged).
for (V, lip, sd) in ((WW, "city_plaster_yellow", 714), (WW.inner(T), "city_plaster_cream", 715)):
    ragged_breach(V, ragged_rects(HOLE, sd), sd + 10, "brick", lip)
r = rnd(711)
for k in range(22):
    side = r.choice(("l", "r", "t"))
    if side == "t":
        a, y = r.uniform(-19.9, -18.2), 3.3 + r.uniform(0.05, 0.12)
    elif side == "l":
        a, y = -20.5 - r.uniform(0.04, 0.12), r.uniform(0.3, 2.7)
    else:
        a, y = -17.6 + r.uniform(0.04, 0.12), r.uniform(0.3, 2.7)
    # (In the outer half: reaching through to the inner face they shoved its plaster off.)
    WW.obox("BrokenBrick", a, y, r.uniform(-0.12, 0.02), r.uniform(0.08, 0.13), r.uniform(0.03, 0.05), r.uniform(0.05, 0.07),
            r.choice(("brick", "brick_dk")), tilt=r.uniform(-20, 20))
for k in range(5):
    a = r.uniform(-19.8, -18.3)
    WW.tube("Rebar", (a, 3.3, -0.15), (a + r.uniform(-0.1, 0.1), 3.3 - r.uniform(0.2, 0.4), -0.15 + r.uniform(-0.1, 0.1)), 0.012, "rust", sides=4)
rubble((-27.4, 0.0, -19.0), 1.1, 712, n=12, h=0.28, name="RubbleLot", separate=True)
rubble((-25.6, 0.015, -18.9), 0.7, 713, n=7, h=0.22)
for (a, y, w, h) in ((-22.2, 1.4, 1.2, 1.6), (-19.0, 4.15, 1.4, 0.5)):  # clear of the ragged margin
    WW.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks")
    WW.inner(T).decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks")

# ---------------------------------------------------------------- the fallen corner (Q3)
# The south-east corner has come down: both walls stepped down to 1.2 m at the corner, the roof
# slab over it broken off and lying in the shop by the till, the east glass and the south window
# gone with it. The stockroom roof has caved as well. Round the breaks the plaster is torn back to
# the brick course by course, bricks jut from the edges, rebar from the slab's broken edges, and the
# wreck lies inside (low walkable heaps) and spills out onto the pavement (loose, walk-through).


def _clip(rects, lo, hi, skip_y=None):
    out = []
    for (a0, a1, y0, y1, ol, orr) in rects:
        if skip_y and y0 < skip_y[1] and y1 > skip_y[0]:
            continue  # the awning's edge on the face (its stripes' ends sat 4 mm off the strips)
        b0, b1 = max(a0, lo), min(a1, hi)
        if b1 - b0 > 0.03:
            out.append((b0, b1, y0, y1, ol and b0 == a0, orr and b1 == a1))
    return out


for (W, br, lo, hi, sd) in ((WE, BREACH_E + [(-25.9, -23.6, 0.7, 2.6)], -26.48, -17.02, 740), (WS, BREACH_S, -26.48, -17.02, 745)):
    ragged_breach(W, _clip(ragged_rects(br, sd, ext=(0.12, 0.4), top_rows=(0, 0), y_from=0.85), lo, hi,
                           (2.5, 2.9) if W is WE else None), sd, "brick", "city_plaster_yellow")
    ragged_breach(W.inner(T), _clip(ragged_rects(br, sd + 1, ext=(0.1, 0.3), top_rows=(0, 0), y_from=0.85), lo + T, hi - T), sd + 1,
                  "brick", "city_plaster_cream")
r = rnd(750)
for (W, steps) in ((WE, [(-26.5, -25.9, 1.2), (-25.9, -23.6, 0.7), (-23.6, -22.6, 3.4)]),  # the stub tops (the
                   (WS, [(-18.6, -17.0, 1.2), (-20.5, -18.6, 0.9), (-21.2, -20.5, 3.5)])):  # old glass/window sills)
    for (a0, a1, y) in steps:  # broken brick lumps along each stepped top
        n = max(1, int((a1 - a0) / 0.4))
        for k in range(n):
            a = a0 + (k + 0.5) * (a1 - a0) / n + r.uniform(-0.08, 0.08)
            blob("BrokenTop", W.P(a, y, -T / 2), 0.17, r.choice(("brick", "brick_dk", "plaster_scar")), 751 + k + int(y * 10), squash=0.5)
# The slab's broken edges round both holes: rebar bent down, chunks hanging on by the steel.
for (hx0, hx1, hz0, hz1) in ROOF_HOLES:
    for k in range(6):
        if k % 2:
            x, z = r.uniform(hx0 + 0.1, hx1 - 0.1), (hz1 if r.random() < 0.6 else hz0)
            if z == hz0 and hz0 < IZ0 + 0.01:
                z = hz1
            tube("Rebar", (x, 3.85, z), (x + r.uniform(-0.1, 0.1), 3.85 - r.uniform(0.25, 0.5), z + (-0.15 if z == hz1 else 0.15)), 0.012, "rust", 4)
        else:
            x, z = (hx0 if hx0 > IX0 + 0.01 else hx1), r.uniform(hz0 + 0.1, hz1 - 0.1)
            if x > IX1 - 0.01:
                x = hx0
            tube("Rebar", (x, 3.85, z), (x + (0.15 if x == hx0 else -0.15), 3.85 - r.uniform(0.25, 0.5), z + r.uniform(-0.1, 0.1)), 0.012, "rust", 4)
    for k in range(3):  # lumps along the hole's edge on the roof
        x, z = r.uniform(hx0, hx1), (hz1 if hz1 < IZ1 - 0.01 else hz0)
        blob("BrokenEdge", (x, 4.0, z), 0.16, "concrete", 760 + k + int(abs(hx0)), squash=0.5)
# A chunk of the corner slab hanging off its rebar into the shop (its foot 3 m up: overhead).
obox("SlabHang", (-19.85, 3.35, -25.3), (0.4, 0.1, 0.7), "concrete", roll=-48, pivot=(-19.45, 3.85, -25.3))
# The wreck in the shop by the till and in the stockroom: low heaps of slab chunks and brick (solid,
# walkable), fallen T-bars and ceiling tiles round them (flat, walk-through).
with clutter("Rubble", col=("mound", ("Rubble",), 0.015), separate=False):
    _rubble((-17.95, 0.015, -25.3), 0.5, 752, 7, 0.28, "concrete", 4)
    obox("Rubble", (-18.1, 0.13, -25.6), (0.35, 0.06, 0.28), "concrete", yaw=20, roll=12)
rubble((-25.25, 0.015, -21.65), 0.45, 753, n=7, h=0.26, mk="concrete", bricks=3)
for (x, z) in ((-19.0, -23.3), (-18.1, -23.9), (-17.75, -22.95)):  # 0.9 m apart: none lies on another
    obox("TileFallen", (x, 0.022, z), (0.29, 0.006, 0.29), "store_ceiling", yaw=r.uniform(0, 90))
for k in range(3):
    x = r.uniform(-19.2, -17.6)
    obox("TBarFallen", (x, 0.03 + 0.012 * k, -24.5 + r.uniform(-0.6, 0.6)), (0.012, 0.012, r.uniform(0.6, 1.0)), "tbar", yaw=r.uniform(-60, 60))
# Spilt out onto the pavement: loose bricks and plaster lumps (walk-through, no heap).
_rubble((-16.6, 0.0, -25.6), 0.7, 754, 6, 0.14, "brick_dk", 8)
_rubble((-18.0, 0.0, -27.0), 0.6, 755, 5, 0.12, "brick_dk", 6)
WS.decal("Cracks", -23.6, -22.0, 1.0, 2.3, "city_cracks", d=0.03)
WE.decal("Cracks", -22.4, -21.5, 2.8, 3.7, "city_cracks", d=0.03)

# ---------------------------------------------------------------- roof
for (x, z) in ((-26.0, -26.0), (-17.5, -17.5)):
    box("Drain", x - 0.15, x + 0.15, 4.0, 4.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
# (Q3: the dish stood on the corner that fell in; it is on the roof's middle now.)
box("Puddle", -23.5, -21.6, 4.008, 4.01, -24.5, -23.2, "city_grime", collide=False)
with clutter("RoofAC", col=("box", ("RoofAC", "RoofACGrille", "RoofACFan"))):  # solid (task CC); the pipe not
    box("RoofAC", -25.4, -24.0, 4.0, 4.85, -25.6, -24.6, "ac", collide=False)
    box("RoofACGrille", -25.25, -24.15, 4.12, 4.72, -24.6, -24.58, "steel_dk", collide=False)
    tube("RoofACFan", (-24.7, 4.85, -25.1), (-24.7, 4.88, -25.1), 0.38, "steel_dk", 12)
    tube("RoofACPipe", (-24.0, 4.3, -25.4), (-23.4, 4.3, -25.4), 0.03, "steel_dk", 5)
for (x, z) in ((-20.0, -24.5), (-22.5, -19.5)):
    with clutter("RoofVent"):
        tube("Vent", (x, 4.0, z), (x, 4.32, z), 0.09, "steel", 8)
        obox("VentCap", (x, 4.36, z), (0.18, 0.045, 0.18), "steel", yaw=15)
with clutter("RoofDish", col=("hull", ("Dish", "DishArm"))):  # the dish solid, its thin pole not
    DX, DZ = -21.4, -25.6
    tube("DishPole", (DX, 4.0, DZ), (DX, 4.7, DZ), 0.03, "steel", 6)
    obox("DishBase", (DX, 4.03, DZ), (0.2, 0.03, 0.2), "steel_dk")
    obox("Dish", (DX + 0.15, 4.85, DZ + 0.15), (0.38, 0.38, 0.03), "white", yaw=-45, pitch=35)
    tube("DishArm", (DX + 0.15, 4.85, DZ + 0.15), (DX + 0.35, 4.95, DZ + 0.35), 0.012, "steel", 4)
    # The mount from the pole top into the dish's back (Q1 grounding: the dish hung 23 cm off it).
    tube("DishMount", (DX, 4.66, DZ), (DX + 0.15, 4.85, DZ + 0.15), 0.025, "steel", 6)

# ---------------------------------------------------------------- inside: ceiling
# A drop ceiling: T-bar grid under the slab, tiles missing (dark holes), one hanging down, the
# tube fittings (one flickers: corner_store.tscn), wiring dangling.
for x in [IX0 + 0.6 * i for i in range(1, int((IX1 - IX0) / 0.6) + 1)]:
    if x < IX1 - 0.05:
        # (Q3: broken off round the roof holes, the grid came down with them.)
        z0 = -24.25 if x > ROOF_HOLES[0][0] - 0.15 else IZ0
        spans = [(z0, IZ1)]
        if ROOF_HOLES[1][0] - 0.15 < x < ROOF_HOLES[1][1] + 0.15:
            spans = [(z0, ROOF_HOLES[1][2] - 0.15), (ROOF_HOLES[1][3] + 0.15, IZ1)]
        for (za, zb) in spans:
            box("TBar", x - 0.012, x + 0.012, CEIL - 0.03, CEIL - 0.005, za, zb, "tbar", collide=False)
r = rnd(714)
for (x0, z0) in ((-22.2, -21.0), (-19.8, -24.6), (-23.4, -18.6), (-18.6, -19.8)):
    # (V2: no black void: the bare slab shows through the missing tiles.)
    box("TileHole", x0 + 0.02, x0 + 0.58, CEIL - 0.004, CEIL - 0.002, z0 + 0.02, z0 + 0.58, "city_concrete", collide=False)
# Hanging by its east edge off the T-bar (Q1 grounding: the old centre, 32 cm under the pivot,
# swung it 17 cm clear of the bar).
obox("TileHanging", (-21.89, CEIL - 0.02, -20.7), (0.29, 0.008, 0.29), "store_ceiling", roll=60, pivot=(-21.6, CEIL - 0.02, -20.7))
for (x, z, dead, hang) in ((-21.0, -21.5, False, 0), (-21.0, -24.5, True, 0), (-19.0, -18.8, False, 20), (-25.2, -19.2, True, 0)):
    # (Q3: their tops 1.2 cm under the slab: at 3 cm, the grounding check's margin, two came out
    # "floating" on a rebuild.)
    tube_light((x, CEIL - 0.012, z), 1.2, "z", int(abs(x * z)), dead=dead, hang=hang)
# V2: the loose tube by the door blinks, on by day too (the shop's; the till's tube is FlickerTube
# in corner_store.tscn).
fixture_light("tube", (-19.0, CEIL - 0.3, -18.8), "blink", shop=True, rng=5.0)
tube("Wire", (-19.0, CEIL - 0.03, -19.4), (-18.8, 2.9, -19.6), 0.01, "black", 4)
# Walls inside: price signs, a security mirror, a camera with its cable cut, cigarette rack.
Wsi = WF("x", IZ0, 1)
Wei = WF("z", IX1, -1)
Wni = WF("x", IZ1, -1)
Wpi = WF("z", PART[1], 1)
for (a, mk) in ((-22.6, "sign_red"), (-21.55, "yellow")):  # (Q3: the third came down with the corner)
    Wsi.box("PriceSign", a - 0.35, a + 0.35, 2.5, 2.9, 0.0, 0.015, mk)
    Wsi.box("PriceText", a - 0.25, a + 0.25, 2.62, 2.75, 0.015, 0.02, "white")
ball("Mirror", Wni.P(-18.0, 3.2, 0.25), 0.22, "chrome", rings=3, sides=10)  # (Q3: off the fallen corner, on the north wall)
Wni.box("MirrorArm", -18.05, -17.95, 3.15, 3.25, 0.0, 0.2, "steel_dk")
Wpi.box("CamMount", -26.0, -25.8, 3.2, 3.4, 0.0, 0.08, "steel_dk")
obox("Camera", Wpi.P(-25.9, 3.15, 0.2), (0.07, 0.07, 0.15), "white", yaw=-30, pitch=-25)
tube("CamCable", Wpi.P(-25.9, 3.1, 0.12), Wpi.P(-25.7, 2.7, 0.15), 0.008, "black", 4)
Wsi.box("CigRack", -23.6, -22.7, 1.5, 2.3, 0.0, 0.18, "city_walnut")  # (Q3: off the fallen corner)
for k in range(3):
    Wsi.box("CigShelf", -23.55, -22.75, 1.6 + k * 0.25, 1.62 + k * 0.25, 0.0, 0.17, "steel_dk")
    for j in range(r.randint(1, 4)):
        a = r.uniform(-23.5, -22.85)
        Wsi.box("CigPack", a - 0.03, a + 0.03, 1.62 + k * 0.25, 1.72 + k * 0.25, 0.04, 0.09, r.choice(("red", "white", "yellow")))
Wni.box("HoursSign", -24.0, -23.4, 2.75, 3.05, 0.0, 0.012, "white")
# Stockroom: a doorway frame, a strip curtain torn back to its ends, boxes, a mop bucket.
doorway(WF("z", PART[1], 1), -21.0, -19.8, 2.2, PART[1] - PART[0], mk="city_wood_dark")
for z in (-20.95, -20.85, -19.95, -19.85):
    box("Strip", PART[1] + 0.02, PART[1] + 0.025, 0.6, 2.18, z - 0.04, z + 0.04, "glass", collide=False)
r = rnd(715)
for (x, z, s) in ((-25.75, -25.75, 0.22), (-25.25, -25.8, 0.2), (-25.6, -25.25, 0.18), (-24.8, -17.75, 0.2)):
    obox("Box", (x, 0.015 + s, z), (s * 1.2, s, s), "cardboard", yaw=r.uniform(-20, 20))
obox("BoxTop", (-25.55, 0.015 + 0.44 + 0.17, -25.7), (0.2, 0.17, 0.19), "cardboard", yaw=8)
tube("Bucket", (-24.65, 0.015, -24.6), (-24.65, 0.32, -24.6), 0.16, "yellow", 10)
tube("MopHandle", (-24.65, 0.2, -24.6), (-24.55, 1.5, -24.3), 0.015, "city_wood", 5)

# ---------------------------------------------------------------- looted shop floor
# Stock strewn round the aisles: cans, cereal boxes, a basket, a tipped cart, spilt cereal.
r = rnd(716)
n = 0
while n < 60:
    x, z = r.uniform(PART[1] + 0.3, IX1 - 0.3), r.uniform(IZ0 + 0.3, IZ1 - 0.3)
    if not clear_of(SPOTS, x, 0.0, z):
        continue
    n += 1
    k = r.random()
    if k < 0.4:
        cyl("Can", x, 0.02, 0.02 + 0.07, z, 0.035, r.choice(("red", "green", "blue", "orange")), 8) if r.random() < 0.5 else \
            obox("Can", (x, 0.055, z), (0.055, 0.035, 0.035), r.choice(("red", "green", "blue")), yaw=r.uniform(0, 180))
    elif k < 0.7:
        obox("Cereal", (x, 0.04, z), (0.12, 0.025, 0.17), r.choice(("cereal", "red", "blue")), yaw=r.uniform(0, 180))
    elif k < 0.9:
        blob("Spill", (x, 0.019, z), r.uniform(0.08, 0.16), r.choice(("cereal", "cream")), r.randint(0, 9999), squash=0.15)
    else:
        obox("Wrapper", (x, 0.03, z), (0.06, 0.002, 0.09), r.choice(("paper", "yellow", "pink")), yaw=r.uniform(0, 180))
# The basket and a cart on its side by the door. (GPF: the basket off the door's walk line, west of
# it: door_clearance_check.)
for (x, z) in ((-21.45, -18.2),):
    box("Basket", x - 0.22, x + 0.22, 0.02, 0.26, z - 0.15, z + 0.15, "basket", collide=False)
    tube("BasketHandle", (x - 0.15, 0.26, z), (x + 0.15, 0.38, z), 0.01, "black", 4)
cx, cz = -22.6, -18.4
obox("CartBasket", (cx, 0.32, cz), (0.45, 0.28, 0.27), "chrome", yaw=25, roll=88)
for (dx, dz) in ((-0.35, -0.2), (0.35, -0.2)):
    tube("CartWheelArm", (cx + dx, 0.08, cz + dz), (cx + dx, 0.08, cz + dz - 0.45), 0.015, "steel_dk", 4)
    ball("CartWheel", (cx + dx, 0.08, cz + dz - 0.5), 0.06, "rubber", rings=3, sides=8)
# Exit sign over the north door.
WN.inner(T).box("ExitSign", -20.5, -19.9, 2.6, 2.82, 0.0, 0.08, "exit")
