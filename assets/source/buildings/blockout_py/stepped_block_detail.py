# STOOL STEPS APARTMENTS, detail pass. Run from stepped_block.py after the blockout pieces exist. Brutalist:
# four storeys stepping back over each other, every terrace planted and overgrown.
# Shared parts: large_detail.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [4.0 * f for f in range(NF)]
ROOMS = [(X0 + T, X1 - T, 4.0 * f - 0.1, 4.0 * f + 3.75, ZF[f] + T, Z1 - T) for f in range(NF)]
PAINT = [("city_plaster_cream", "city_plaster_blue"), ("city_plaster_green", "city_plaster_orange"), ("city_plaster_rose", "city_plaster_yellow"), ("city_plaster_lime", "city_plaster_lime")]
LAY = ("city_tile_cream", "city_wood", "city_carpet_blue", "city_wood")
ACC = ("city_panel_teal", "city_panel_teal", "city_panel_yellow", "city_panel_orange")
SLABS = tuple("Floor%d" % (f + 1) for f in range(1, NF))
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))
for f in range(1, NF):
    for z in (ZF[f], ZF[f] + T, ZF[f - 1] + T):
        cut_shells(shells("Floor%d" % (f + 1)), (0, 0, z), (0, 0, 1))
for x in (X0 + T, X1 - T):
    cut_shells(shells(SLABS), (x, 0, 0), (1, 0, 0))
cut_shells(shells(("WallW", "WallE") + SLABS), (0, 0, 40.7), (0, 0, 1))
for x in (-5.4, -7.0):
    cut_shells(shells(("WallS", "WallHall")), (x, 0, 0), (1, 0, 0))
paint_shells(shell_rule(ROOMS, lambda q: "city_plaster" if q.z > 40.7 else PAINT[fl(q)][0 if q.x < (-5.4 if fl(q) == 0 else -7.0) else 1],
                        lambda q: "city_concrete" if q.z > 40.7 else LAY[fl(q)], "city_ceiling_tile",
                        special=lambda b, c, n: None if n.y < 0.9 or not b.startswith("Floor") else "city_dirt" if b == "FloorPlanter" else "city_paving" if not in_boxes(c + n * 0.06, ROOMS) else None))
settle_shells()
SPOTS = furniture_spots("stepped_block")

# ---------------------------------------------------------------- windows
SOUTH = [WF("x", ZF[f], -1) for f in range(NF)]
W_, E_, N_ = WF("z", X0, -1), WF("z", X1, 1), WF("x", Z1, 1)
for f in range(NF):
    y = 4.0 * f
    win_row(SOUTH[f], T, X0 + 0.4, X1 - 0.4, 5, 2.1, y + 1.0, y + 2.7, 7000 + 60 * f, nx=3, hood=0.36, boarded=0.1 if f else 0.3, curtain_=("red", "teal", "orange", "blue")[f])
    for (i, W) in enumerate((W_, E_)):
        win_row(W, T, ZF[f] + 0.4, 40.4, (3, 3, 2, 1)[f], 1.4, y + 1.0, y + 2.6, 7300 + 60 * f + 20 * i, nx=2, hood=0.34, boarded=0.12)
    win_row(N_, T, X0 + 0.4, X1 - 0.4, 5, 1.3, y + 1.5, y + 2.8, 7500 + 60 * f, nx=2, hood=0.34, boarded=0.1)

# ---------------------------------------------------------------- the cast skin, storey by storey
on = lambda W: [(a0, a1, y0, y1) for (V, a0, a1, y0, y1) in S["windows"] if V is W]
for f in range(NF):
    y, top = 4.0 * f, (H - 0.45 if f == NF - 1 else 4.0 * f + 3.66)
    S_ = SOUTH[f]
    door = [DOOR] if f == 0 else [(TERR[f - 1][0], TERR[f - 1][1], y, y + 2.4)]
    plant = [(p[0], p[1], p[4], p[4] + 2.05) for p in PLANTERS if abs(p[3] - ZF[f]) < 0.01]
    sg = [(-11.0, -3.0, 2.75, 3.7)] if f == 0 else []
    skin(S_, X0, X1, y, top, on(S_) + door + sg + plant, 7601 + f, t=T, top=H if f == NF - 1 else None, stain=f > 0)
    for (i, (W, hs)) in enumerate(((W_, on(W_) + ([SIDE] if f == 0 else [])), (E_, on(E_)))):
        skin(W, ZF[f], Z1, y, top, hs, 7611 + 4 * f + i, plinth=STONE if f == 0 else None, t=T, top=H if f == NF - 1 else None, stain=False)
    if f:  # the slab's edge and the parapet, in the floor's own color
        P_ = WF("x", ZF[f - 1], -1)
        n = 10
        w = (X1 - X0) / n
        band(P_, X0, X1, y - 0.28, y - 0.03, 0.07, GRAY)
        for k in range(n):
            P_.box("ParapetPanel", X0 + k * w + 0.03, X0 + (k + 1) * w - 0.03, y + 0.05, y + 0.64, 0.0, 0.045, ACC[f] if (k * 3 + f) % 5 else WHITE)
        for W in (W_, E_):
            W.box("ParapetPanel", ZF[f - 1] + 0.03, ZF[f] - 0.03, y + 0.05, y + 0.64, 0.0, 0.045, ACC[f])
            band(W, ZF[f - 1], Z1, y - 0.28, y - 0.03, 0.07, GRAY)
        laundry(P_, X0 + 1.0, X1 - 1.0, y + 0.72, 7650 + f, d=0.05)
skin(N_, X0, X1, 0.0, H - 0.45, on(N_), 7690, t=T, top=H, bands=[(4.0 * f - 0.2, 4.0 * f - 0.05, ACC[f]) for f in range(1, NF)])

# ---------------------------------------------------------------- the terraces: planters, pots, lamps
r = rnd(7700)
for (k, (a0, a1, b0, b1, y)) in enumerate(PLANTERS):
    for (W, c0, c1) in ((WF("x", b0, -1), a0, a1), (WF("z", a0, -1), b0, b1), (WF("z", a1, 1), b0, b1)):
        W.box("PlanterRim", c0, c1, y + 1.84, y + 1.98, 0.0, 0.04, GRAY)
        W.box("PlanterBand", c0, c1, y + 0.3, y + 0.5, 0.0, 0.03, ACC[k + 1])
    for _i in range(7):
        blob("Moss", (r.uniform(a0 + 0.2, a1 - 0.2), y + 2.0, r.uniform(b0 + 0.2, b1 - 0.15)), 0.13, r.choice(("leaf", "leaf2")), r.randint(0, 9999), 0.3)
for f in range(1, NF):
    y = 4.0 * f
    d = TERR[f - 1]
    wall_lamp(SOUTH[f], (d[0] + d[1]) / 2, y + 2.65)
    for a in (d[0] - 0.75, d[1] + 0.75):
        if not any(p[0] - 0.4 < a < p[1] + 0.4 and abs(p[4] - y) < 0.1 for p in PLANTERS):
            lathe("Pot", a, ZF[f] - 0.4, [(y, 0.14), (y + 0.3, 0.2), (y + 0.34, 0.2)], "orange", 12)
            for i in range(5):
                t = 2 * math.pi * i / 5
                ball("PotPlant", (a + 0.1 * math.cos(t), y + 0.42 + 0.05 * (i % 2), ZF[f] - 0.4 + 0.1 * math.sin(t)), 0.1, ("leaf", "leaf2")[i % 2], 4, 8)
    for k in range(3):
        vine(WF("x", ZF[f - 1], -1), X0 + 2.2 + 4.6 * k + 1.1 * (f % 2), y - 1.0, 1.5, 7720 + 10 * f + k, spread=0.5)
wall_lamp(SOUTH[0], -5.5, 2.5)
wall_lamp(W_, 39.85, 2.65)

# ---------------------------------------------------------------- the rooms
plate(X0 + T, X1 - T, ZF[0] + T, 40.6, "city_tile_cream")
plate(X0 + T, X1 - T, 40.8, Z1 - T, "city_lino")
dress(lv, ROOMS, skirt="city_wood_dark", frame="frame", outer_frame=GRAY, outer_paint="doorpaint_red")
for f in range(NF):
    y, top, b = 4.0 * f, 4.0 * f + 3.7, 0.015 if f == 0 else 0.0
    xm = -5.4 if f == 0 else -7.0
    m = 38.9 if f == 3 else (ZF[f] + 41.0) / 2
    for (x0, x1) in ((X0 + T, xm), (xm, X1 - T)):
        room_lamps(x0, x1, ZF[f] + T, 40.6, top, f, dead=0.05)
        c = (x0 + x1) / 2
        rug(c - 1.5, c + 1.5, m - 0.9, m + 0.9, y + b, ("red_dk", "navy", "green_dk", "red_dk")[f], "paper")
    for x in (-11.9, -3.0):
        lamp(x, top, 43.1, "z", 1.4, f, dead=0.0)
    litter(y + b, [(X0 + 1, X1 - 1, ZF[f] + 0.5, m - 1.2)] if f < 3 else [(-12.5, -11.0, 41.2, 44.8)], 7800 + f, 10, SPOTS)
exit_sign(WF("x", ZF[0] + T, 1), -7.0, 2.95, right_of(WF("x", ZF[0] + T, 1)))
board(WF("x", 40.6, -1), -8.6, 1.9, 1.7, 1.2, ("STOOL STEPS", "RENT IS DUE", "SO ARE YOU"))
vents(TOP, ((-10.0, 43.0), (-2.0, 43.0)))
weeds_along(SOUTH[0], X0 + 0.5, X1 - 0.5, 7901, n=6)
weeds_along(N_, X0 + 0.5, X1 - 0.5, 7902, n=7)
vine(E_, 44.0, 0.1, 6.0, 7903, spread=0.8)
wall_art(lv, ROOMS, lambda W, y: (extinguisher, notice_, poster, radiator) if W.axis == "x" and W.plane > 40.7 else (picture, poster, wall_clock, shelf_wall, radiator), 7950, step=1.8)
