# ROSIE'S DINER, detail pass. Run from diner.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (booths, counter and stools, back bar, range, rubble). Godot world coordinates
# (lib.py). Names used from diner.py: T, X1, Z1, KX, ROOF, TOP, the openings and WIN_* tables.


exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())
exec(open(ROOT + "assets/source/buildings/hand_py/diner.py", encoding="utf-8").read())
exec(open(ROOT + "assets/source/buildings/hand_py/diner_inside.py", encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            if any(0.01 < q < T - 0.01 for q in (c.x, X1 - c.x)) and abs(n.z) > 0.9 and T < c.z < Z1 - T:
                return "city_wood_dark" if c.x < T else "n_st"      # the blown end's torn edge; a window's reveal
            if any(0.01 < q < T - 0.01 for q in (c.z, Z1 - c.z)) and abs(n.x) > 0.9:
                return "n_st"
            return "city_wood"      # the planks under the sheets
        if KX + 0.01 < c.x < KX + T - 0.01:
            return "n_st"           # the hatch's and the kitchen doorway's reveals
        if c.x > KX + 0.2:
            return "n_gy" if c.y < 1.97 else "n_cr"     # the kitchen: mortar behind its tiles
        return "n_tn"               # hardboard behind the car's lining
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar"
        return "n_gy" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.97,))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("diner")

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)
WF_B = WF("x", Z1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


F_HOLES = [DOOR_FRONT] + [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == "F"]
E_HOLES = [(c - WIN_W, c + WIN_W, WIN_Y[0], WIN_Y[1]) for (s, f, c) in WIN_SLOTS if s == "E"]
for (W, a0, a1, holes, m) in ((WF_F, 0.0, X1, F_HOLES, 0.09), (WF_B, 0.0, X1, [DOOR_BACK], 0.09), (WF_E, 0.0, Z1, E_HOLES, 0.09), (WF_W, 0.0, Z1, BLOWN_W, 0.55)):
    dn_wall(W, a0, a1, _grow(holes, m), W is WF_F)
dn_pediment()
dn_eave()
dn_signs()

# ---------------------------------------------------------------- windows and doors
BOXY = ("Sill", "Lintel", "Keystone", "Frame", "Architrave", "Step")
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    swapped(BOXY, window_boarded, WF(ax, face, out), a0, a1, y0, y1, T, 5200 + i, lit=(i == 0), inside=True, frame="n_ch")
    dn_window(WF(ax, face, out), a0, a1, y0, y1, False)
i = 0
for (W, opens) in ((WF_F, F_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        swapped(BOXY, window_open, W, a0, a1, y0, y1, T, 5300 + i, frame="n_st")
        dn_window(W, a0, a1, y0, y1, True)
        i += 1
swapped(BOXY, doorway, WF_F, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, T, step=0.6, state="empty")
swapped(BOXY, doorway, WF_B, DOOR_BACK[0], DOOR_BACK[1], 2.3, T, step=0.5, state="working", paint="paintwood_red")
dn_doors()
WK = WF("z", KX, -1)        # the partition, dining side
WKi = WF("z", KX + T, 1)    # the partition, kitchen side
swapped(BOXY, doorway, WK, DOOR_KITCHEN[0], DOOR_KITCHEN[1], 2.3, T, state="empty")

# ---------------------------------------------------------------- the blown end wall, the caved roof
ragged_breach(WF_W, ragged_rects(BLOWN_W, 5501), 5502, "lath", "city_wood_dark")
for _q in BLOWN_W:
    glass_record(WF_W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_W.inner(T), ragged_rects(BLOWN_W, 5503), 5504, "lath", "city_wood_dark")
rubble((-0.8, 0.0, 3.2), 1.1, 5511, n=12, h=0.3, bricks=0)
rubble((1.0, 0.0, 3.3), 0.7, 5512, n=8, h=0.22, bricks=0)
rubble((1.5, 0.0, 5.2), 0.68, 5513, n=14, h=0.3, bricks=0)   # all of it under the fallen roof: no spot to stand on
r = rnd(5521)
x0, x1, z0, z1 = CAVE
for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("z", x1, z0, z1, 1)):
    u = u0 + 0.1
    while u < u1 - 0.1:
        L = r.uniform(0.25, 0.6)
        jut = r.uniform(0.04, 0.2)
        mid = u + L / 2
        c = (mid, ROOF - 0.14, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, ROOF - 0.14, mid)
        h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
        tip = r.uniform(8, 26) * (1 if s < 0 else -1)
        # a broken piece of the slab itself: its concrete with the slab's own finish still on top
        pit, rol = (tip if ax == "x" else 0), (-tip if ax == "z" else 0)
        obox("SlabEdge", (c[0], c[1] - 0.025, c[2]), (h[0], 0.095, h[2]), "city_concrete", pitch=pit, roll=rol, pivot=c)
        obox("SlabEdgeTop", (c[0], c[1] + 0.095, c[2]), (h[0] + 0.004, 0.025, h[2] + 0.004), "city_roof_tar", pitch=pit, roll=rol, pivot=c)
        if r.random() < 0.6:
            p = (mid, ROOF - 0.2, e) if ax == "x" else (e, ROOF - 0.2, mid)
            q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), p[1] - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
            tube("Rebar", p, q, 0.012, "rust", 4)
        u += L

# ---------------------------------------------------------------- inside (hand_py/diner_inside.py)
dn_floor()
_in = lambda holes, m=0.07: _grow(holes, m)
dn_lining(WF_F.inner(T), T, KX, _in(F_HOLES), 8201, lost=(5,))
dn_lining(WF_B.inner(T), T, KX, [], 8202, lost=(1,), loose=(2,), quilt=(2.87, 5.39, 0.9, 2.152))
dn_lining(WF_W.inner(T), T, Z1 - T, _grow(BLOWN_W, 0.49), 8203)
dn_lining(WK, T, Z1 - T, _in([DOOR_KITCHEN, HATCH]) + [(T - 0.1, T + 0.052, 0.0, 2.54)], 8204, loose=(6,))
dn_vault()
dn_kitchen_walls()
dn_openings()
dn_booths()
dn_counter()
dn_backbar()
dn_clock()
dn_kitchen()
dn_lamps()
dn_wreck()
r = rnd(5601)
for p in range(10):
    px, pz, yaw = r.uniform(0.6, 5.3), r.uniform(1.7, 2.6), r.uniform(0, 180)
    obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)
for p in range(5):
    px, pz, yaw = r.uniform(6.7, 7.5), r.uniform(1.4, 4.6), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz):
        obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- pipes, weeds, grime, the roof
dn_back()
dn_ac()
dn_roof()
vine(WF_B, 1.35, 0.1, 3.0, 5902, spread=0.6)
for (W, a0, a1, s) in ((WF_B, 0.0, 6.8, 5911), (WF_E, 0.0, Z1, 5912), (WF_F, 0.0, 4.2, 5913), (WF_F, 5.9, X1, 5914), (WF_W, 0.0, 1.4, 5915)):
    weeds_along(W, a0, a1, s)
box("Puddle", 3.0, 4.8, ROOF + 0.008, ROOF + 0.01, 1.2, 2.2, "city_grime", collide=False)
