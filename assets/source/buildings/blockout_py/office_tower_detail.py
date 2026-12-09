# NUMBER TWO TOWER, detail pass. Run from office_tower.py after the blockout pieces exist. Brutalist: cast
# panels and fins, two heavy cantilevered storeys on raked piers, rows of deep hooded windows; inside, a
# marble lobby with dead elevators, five floors of offices in their own colors and a boardroom on top.
# Shared parts: large_detail.py. Furniture: props/buildings/office_tower.tscn (tools/maps/large_furniture.py).
exec(open(PY + "large_detail.py").read())
TINT = ["city_plaster_cream", "city_plaster_orange", "city_plaster_green", "city_plaster_blue", "city_plaster_yellow", "city_plaster_rose", "city_walnut"]
ACC = ["city_panel_orange", "city_panel_orange", "city_panel_teal", "city_panel_blue", "city_panel_yellow", "city_panel_pink", "city_panel_dark"]
lv = [4.0 * f for f in range(NF)]
ROOMS = [(X0 + T, X1 - T, -0.1, 3.6, Z0 + T, Z1 - T), (C0 + T, C1 - T, 3.9, 11.6, D0 + T, D1 - T), (X0 + T, X1 - T, 11.9, TOP - 0.4, Z0 + T, Z1 - T)]
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))
KORE = lambda q: KX0 + 0.05 < q.x < KX1 - 0.05 and KZ0 - 0.05 < q.z < KZ1 + 0.05
CUT = [o for o in shells() if o["base"].startswith("Wall")]
cut_levels([o for o in CUT if o["base"] in ("WallS", "WallN", "WallW", "WallE", "WallCantS", "WallCantN", "WallCantW", "WallCantE")], [4.0 * f for f in range(1, NF)])
for (pt, n) in (((X0, 0, 0), (1, 0, 0)), ((X1, 0, 0), (1, 0, 0)), ((0, 0, Z0), (0, 0, 1)), ((0, 0, Z1), (0, 0, 1))):
    cut_shells(shells(("Floor2", "Floor4")), pt, n)
paint_shells(shell_rule(ROOMS, lambda q: "city_plaster_cream" if KORE(q) else TINT[fl(q)],
                        lambda q: "city_concrete" if KORE(q) else ("city_carpet_blue" if fl(q) % 2 else "city_lino") if fl(q) < 6 else "city_wood",
                        "city_ceiling_tile", special=lambda b, c, n: CON if b == "WallPier" else None))
settle_shells()
SPOTS = furniture_spots("office_tower")

# ---------------------------------------------------------------- windows: deep units, five or six to a side
r = rnd(5001)
SIDES = (("S", "x", Z0, -1, X0, X1), ("N", "x", Z1, 1, X0, X1), ("W", "z", X0, -1, Z0, Z1), ("E", "z", X1, 1, Z0, Z1))
CANT = (("S", "x", D0, -1, C0, C1), ("N", "x", D1, 1, C0, C1), ("W", "z", C0, -1, D0, D1), ("E", "z", C1, 1, D0, D1))
HOLES = {}
for (nm, ax, pl, o, a0, a1) in SIDES:
    W = WF(ax, pl, o)
    n = 5 if ax == "x" else 6
    w = (a1 - a0 - 1.6) / n
    HOLES[nm] = []
    doors = {"W": [DOOR_W, LEDGE_W], "E": [DOOR_E, LEDGE_E], "N": [DOOR_N], "S": []}[nm]
    for f in (0, 3, 4, 5, 6):
        for k in range(n):
            c = a0 + 0.8 + (k + 0.5) * w
            y = 4.0 * f
            h = (c - w / 2 + 0.55, c + w / 2 - 0.55, y + 1.0, y + 2.9 if f else y + 2.7)
            if any(d[0] - 0.75 < h[1] and d[1] + 0.75 > h[0] and abs(d[2] - y) < 1 for d in doors):
                continue
            hit = [p for (pax, p, b0, b1, _d) in PART[f] if pax != ax and h[0] - 0.25 < p < h[1] + 0.25 and min(abs(b0 - pl), abs(b1 - pl)) < 0.7]
            if hit:
                continue
            deep_window(W, *h, T, 5100 + int(abs(c) * 37) + f * 7, nx=2, hood=0.46, boarded=0.14 if f else 0.3, frame=DARK)
            HOLES[nm].append(h)
    HOLES[nm] += doors
for (nm, ax, pl, o, a0, a1) in CANT:
    W = WF(ax, pl, o)
    n = 4
    w = (a1 - a0 - 1.2) / n
    HOLES["C" + nm] = []
    for f in (1, 2):
        for k in range(n):
            c, y = a0 + 0.6 + (k + 0.5) * w, 4.0 * f
            h = (c - w / 2 + 0.5, c + w / 2 - 0.5, y + 1.0, y + 2.7)
            if [p for (pax, p, b0, b1, _d) in PART[f] if pax != ax and h[0] - 0.25 < p < h[1] + 0.25 and min(abs(b0 - pl), abs(b1 - pl)) < 0.7]:
                h = (h[0], c - 0.3, h[2], h[3]) if c > a0 else h
                continue
            if nm == "W" and f == 1 and abs(c - 1.0) < 4.4:
                h = (h[0], h[1], y + 1.0, y + 2.2)
            deep_window(W, *h, T, 5400 + int(abs(c) * 31) + f * 7, nx=4, hood=0.5, boarded=0.1, frame=DARK)
            HOLES["C" + nm].append(h)

# ---------------------------------------------------------------- the cast skin
for (i, (nm, ax, pl, o, a0, a1)) in enumerate(SIDES):
    W = WF(ax, pl, o)
    g = _g(HOLES[nm], 0.22)
    cast(W, a0, a1, 0.3, 3.55, g, 5201 + i, pw=2.4, ph=1.08)
    cast(W, a0, a1, 12.05, H - 0.45, g, 5211 + i, pw=2.4, ph=1.33)
    band(W, a0, a1, 0.0, 0.28, 0.08, STONE, _g([d for d in HOLES[nm] if d[2] < 0.1], 0.14))
    n = 5 if ax == "x" else 6
    w = (a1 - a0 - 1.6) / n
    for k in range(n + 1):
        a = a0 + 0.8 + k * w
        if not any(d[0] - 0.4 < a < d[1] + 0.4 and d[2] > 11 for d in HOLES[nm]):
            fin(W, min(max(a, a0 + 0.2), a1 - 0.2), 12.4, H - 0.6, d=0.5, w=0.2)
    saddle(W, a0, a1, H, -T - 0.02, 0.12, 0.0, GRAY)
    for f in (4, 5, 6):
        band(W, a0, a1, 4.0 * f - 0.22, 4.0 * f - 0.1, 0.085, "city_panel_orange" if f == 6 else GRAY, [(p - 0.22, p + 0.22, 0, 99) for p in [a0 + 0.8 + k * w for k in range(n + 1)]])
    stains(W, a0 + 0.5, a1 - 0.5, H - 0.5, 5221 + i)
for (i, (nm, ax, pl, o, a0, a1)) in enumerate(CANT):
    W = WF(ax, pl, o)
    sg = [(-3.6, 5.6, 6.7, 8.6)] if nm == "W" else []
    cast(W, a0, a1, 3.62, LEDGE - 0.35, _g(HOLES["C" + nm], 0.22) + sg, 5231 + i, pw=2.46, ph=1.33)
    band(W, a0, a1, LEDGE - 0.34, LEDGE - 0.06, 0.13, GRAY)
    band(W, a0, a1, 3.62, 3.8, 0.09, "city_panel_orange")
    stains(W, a0 + 0.5, a1 - 0.5, LEDGE - 0.4, 5241 + i)
for (x, z) in PIERS:  # raked flanks on the piers
    for (W, c) in ((WF("x", z - 0.45, -1), x), (WF("x", z + 0.45, 1), x), (WF("z", x - 0.45, -1), z), (WF("z", x + 0.45, 1), z)):
        W.pts("PierRake", [(c + s * p, y, d) for s in (-1, 1) for (p, y, d) in ((0.36, 0.3, 0.0), (0.36, 3.6, 0.0), (0.4, 3.6, 0.3), (0.4, 3.3, 0.3), (0.3, 1.4, 0.05))], CON)
        W.box("PierFoot", c - 0.45, c + 0.45, 0.0, 0.26, 0.0, 0.06, STONE)

# Under the cantilever: coffers and downlights.
for (x0, x1, z0, z1) in ((C0, C1, D0, Z0), (C0, C1, Z1, D1), (C0, X0, Z0, Z1), (X1, C1, Z0, Z1)):
    along = x1 - x0 > z1 - z0
    L = (x1 - x0) if along else (z1 - z0)
    n = int(L / 2.4)
    for k in range(n + 1):
        s = (x0 if along else z0) + 0.2 + (L - 0.4) * k / n
        if along:
            box("SoffitRib", s - 0.08, s + 0.08, 3.46, 3.6, z0 + 0.1, z1 - 0.1, CON, collide=False)
        else:
            box("SoffitRib", x0 + 0.1, x1 - 0.1, 3.46, 3.6, s - 0.08, s + 0.08, CON, collide=False)
        if k < n:
            c = s + (L - 0.4) / n / 2
            p = (c, (z0 + z1) / 2) if along else ((x0 + x1) / 2, c)
            live = k % 4 != 2
            downlight(p[0], 3.6, p[1], live)
            if k % 4 == 1:
                fixture_light("bulb", (p[0], 3.45, p[1]), energy=1.5, rng=7.5)
ledge = [(C0, C1, D0, Z0 - 0.0), (C0, C1, Z1, D1), (C0, X0, Z0, Z1), (X1, C1, Z0, Z1)]
for (x0, x1, z0, z1) in ledge:  # paving on the ledge
    along = x1 - x0 > z1 - z0
    n = int((x1 - x0 if along else z1 - z0) / 1.2)
    for k in range(n):
        s = (x0 if along else z0) + 0.1 + ((x1 - x0 if along else z1 - z0) - 0.2) * k / n
        e = s + ((x1 - x0 if along else z1 - z0) - 0.2) / n - 0.04
        mk = "concrete" if (k * 7) % 5 else "stone_dk"
        if along:
            box("LedgePaver", s, e, LEDGE - 0.01, LEDGE + 0.012, z0 + 0.12, z1 - 0.12, mk, collide=False)
        else:
            box("LedgePaver", x0 + 0.12, x1 - 0.12, LEDGE - 0.01, LEDGE + 0.012, s, e, mk, collide=False)

# ---------------------------------------------------------------- the rooms
plate(X0 + T, X1 - T, Z0 + T, Z1 - T, MARBLE)
plate(C0, C1, D0, D1, "city_paving", [(X0, X1, Z0, Z1)])
for k in range(9):  # green bands in the lobby's marble
    x = X0 + T + 0.5 + 2.75 * k
    for (a0, a1, b0, b1) in rect_minus(x - 0.09, x + 0.09, Z0 + T + 0.1, Z1 - T - 0.1, [(KX0 - 0.3, KX1 + 0.3, KZ0 - 0.6, KZ1 + 0.6), (34.8, 35.2, -13, -3.9), (46.8, 47.2, 5.4, 15)]):
        box("Inlay", a0, a1, 0.0, 0.024, b0, b1, "city_marble_green", collide=False)
dress(lv, ROOMS, skirt="city_wood_dark", rail="city_wood_dark", frame="steel_dk", outer_frame=GRAY, outer_paint="doorpaint", inner_paint="doorpaint_green")
for (W, a, y) in ((WF("z", X0, -1), 1.0, 2.95), (WF("z", X1, 1), -8.15, 2.7), (WF("x", Z1, 1), 33.85, 2.7)):
    wall_lamp(W, a, y)
for (W, a) in ((WF("z", X0 + T, 1), 1.0), (WF("z", X1 - T, -1), -8.15), (WF("x", Z1 - T, -1), 33.85)):
    exit_sign(W, a, 3.18 if a == 1.0 else 2.9, right_of(W))
CORE_S, CORE_N = WF("x", KZ0 - 0.3, -1), WF("x", KZ1 + 0.3, 1)
for f in range(NF):
    y = 4.0 * f
    b = y + (0.015 if f == 0 else 0.0)
    lifts(CORE_N, (39.0, 41.5), y, ACC[f], b)
    sign_text(CORE_N, "FLOOR %d" % (f + 1), 41.15, y + 3.1, 0.05, "black" if f else "steel_dk", 0.0, 0.02, "FloorLetter")
    board(CORE_S, 41.15, y + 1.9, 2.6, 1.3, [("NUMBER TWO TOWER", "WE GO ABOVE", "AND BEHIND"), ("2 ACCOUNTS", "WE LOST COUNT"), ("3 SALES", "EVERYTHING GOES"), ("4 LEGAL", "NO COMMENT"), ("5 HUMAN RESOURCES", "NO HUMANS LEFT"), ("6 IT", "TURN IT OFF"), ("7 THE BOSS", "KNOCK FIRST")][f], ink=("poster_lit" if f % 2 == 0 else "neon_yellow"))
    (a0, a1, b0, b1) = (C0 + T, C1 - T, D0 + T, D1 - T) if f in (1, 2) else (X0 + T, X1 - T, Z0 + T, Z1 - T)
    top = y + 3.6
    for (x, ax) in ((a0 + 3.4, "z"), (a1 - 3.4, "z")):
        for z in (b0 + 3.6, (b0 + b1) / 2, b1 - 3.6):
            lamp(x, top, z, ax, 2.0, f)
    for z in (b0 + 3.2, b1 - 3.2):
        lamp(41.2, top, z, "x", 2.0, f)
    lamp(41.15, top, KZ0 + 0.9, "x", 1.4, f, dead=0.0, rng=6.5, drop=0.12)
    if f:
        duct((a0 + 1.4, b0 + 1.1), (a1 - 1.4, b0 + 1.1), top)
        tube("SprinklerMain", (a0, top - 0.12, b1 - 1.3), (a1, top - 0.12, b1 - 1.3), 0.04, "red", 8)
    notice(WF("z", KX0, -1), 2.6, y + 1.75, 5500 + f)
    IWf, IEf = WF("z", a0, 1), WF("z", a1, -1)
    litter(y + (0.015 if f == 0 else 0.0), [(a0 + 1, KX0 - 1, b0 + 1, b1 - 1), (KX1 + 1, a1 - 1, b0 + 1, b1 - 1)], 5600 + f, 16, SPOTS)
for (x0, x1, z0, z1, y, mk, e) in ((29.8, 34.4, 2.6, 8.4, 0.015, "red_dk", "gold"), (44.6, 51.8, 8.0, 13.4, 24.0, "red_dk", "gold"), (30.6, 37.4, -11.6, -7.6, 24.0, "green_dk", "gold")):
    rug(x0, x1, z0, z1, y, mk, e)
portrait(WF("x", Z1 - T, -1), 49.2, 26.2, 1.3, 1.7, "red_dk") if not any(h[0] < 50 and h[1] > 48.4 and h[2] > 24 for h in HOLES["N"]) else None
sign_text(WF("z", KX0, -1), "NUMBER TWO", -0.6, 2.75, 0.1, "brass", 0.0, 0.04, "LobbyLetter")
sign_text(WF("z", KX0, -1), "IS OUR NUMBER ONE", -0.6, 2.1, 0.05, "brass", 0.0, 0.03, "LobbyLetter")

# ---------------------------------------------------------------- outside: weeds, vines, the roof
for (nm, ax, pl, o, a0, a1) in SIDES:
    weeds_along(WF(ax, pl, o), a0 + 0.5, a1 - 0.5, 5700 + ord(nm), n=7)
vine(WF("x", Z0, -1), 30.1, 0.1, 3.0, 5711, spread=0.5)
vine(WF("z", X1, 1), 13.9, 0.1, 3.0, 5712, spread=0.5)
vents(TOP, ((32.0, -10.0), (50.0, -9.0), (33.0, 12.0)))
for k in range(5):  # tar seams on the roof
    z = Z0 + 3.2 + 5.2 * k
    for (a0, a1, b0, b1) in rect_minus(X0 + T + 0.3, X1 - T - 0.3, z - 0.06, z + 0.06, [holes[-1]]):
        box("TarSeam", a0, a1, TOP - 0.005, TOP + 0.01, b0, b1, "black", collide=False)
wall_art(lv, ROOMS, lambda W, y: (picture, wall_clock, extinguisher) if y in (0.0, 24.0) else (poster, whiteboard, notice_, picture, wall_clock, extinguisher, radiator, grille, shelf_wall), 5801)
