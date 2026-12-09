# POOPVILLE HIGH, detail pass. Run from school_brutal.py after the blockout pieces exist. Brutalist: two cast
# blocks with ranks of fins and tall windows, raised walkways between them, painted blades in the breezeway.
# Shared parts: large_detail.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [4.0 * f for f in range(NF)]
ROOMS = [(X0 + T, X1 - T, -0.1, TOP - 0.3, A0 + T, A1 - T), (X0 + T, X1 - T, -0.1, TOP - 0.3, B0 + T, B1 - T)]
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))
HALL = ("city_plaster_green", "city_plaster_yellow", "city_plaster_blue")
CLASS = ("city_plaster_cream", "city_plaster_orange", "city_plaster_rose", "city_plaster_lime", "city_plaster_blue")
ACC = ("city_panel_orange", "city_panel_yellow", "city_panel_teal")


def zone(q):
    """0 the hall and stairs, 1.. the rooms."""
    if q.z < 42.0:
        return 0 if q.z > COR + 0.1 or q.x < -41.4 else 1 if q.x < -35.2 else 2
    return 3 if q.x < -38.6 else 4 if q.x < -33.1 else 5


OUTER = ("WallS", "WallA", "WallB", "WallN", "WallW", "WallE")
SPLIT = shells(OUTER + ("Floor2", "Floor3", "Roof"))
for x in (-41.4, -38.6, -35.2, -33.1):
    cut_shells(SPLIT, (x, 0, 0), (1, 0, 0))
cut_shells(SPLIT, (0, 0, COR + 0.1), (0, 0, 1))
cut_levels(shells(OUTER), [4.0, 8.0])
paint_shells(shell_rule(ROOMS, lambda q: HALL[fl(q)] if zone(q) == 0 else CLASS[(zone(q) + 2 * fl(q)) % 5],
                        lambda q: "city_lino" if zone(q) == 0 or (zone(q) + fl(q)) % 3 else "city_wood", "city_ceiling_tile",
                        special=lambda b, c, n: "city_paving" if b == "FloorBridge" and n.y > 0.9 else None))
settle_shells()
SPOTS = furniture_spots("school_brutal")

# ---------------------------------------------------------------- windows and fins
S_, A_, B_, N_ = WF("x", A0, -1), WF("x", A1, 1), WF("x", B0, -1), WF("x", B1, 1)
on = lambda W: [(a0, a1, y0, y1) for (V, a0, a1, y0, y1) in S["windows"] if V is W]
BL = {A_: [(-42.2, -41.8, 0.0, 3.4)], B_: [(-31.2, -30.8, 0.0, 3.4)]}  # where the blade walls meet the blocks
BRG = [(BR[0], BR[1], y - 0.4, y + 2.7) for y in (4.0, 8.0)]
for f in range(NF):
    y = 4.0 * f
    for (i, W) in enumerate((S_, N_)):
        win_row(W, T, X0 + 0.5, X1 - 0.5, 8, 1.7, y + 0.95, y + 2.95, 8000 + 100 * f + 300 * i, nx=2, rows=[y + 0.95, y + 2.2, y + 2.95], hood=0.4, boarded=0.1 if f else 0.22, frame=ACC[f])
    for (i, W) in enumerate((A_, B_)):
        for (k, c) in enumerate((-43.9, -39.8, -32.4, -28.6)):
            h = (c - 0.75, c + 0.75, y + 1.2, y + 2.6)
            if not blocked(W, *h, T) and not any(b[0] - 0.4 < h[1] and b[1] + 0.4 > h[0] and b[2] < h[3] and b[3] > h[2] for b in BL[W] + BRG):
                deep_window(W, *h, T, 8600 + 60 * f + 200 * i + k, nx=2, hood=0.18, boarded=0.1)
SIDES = []
for (i, (z0, z1)) in enumerate(((A0, A1), (B0, B1))):
    for (j, (pl, o)) in enumerate(((X0, -1), (X1, 1))):
        W = WF("z", pl, o)
        for f in range(NF):
            y = 4.0 * f
            if (i, j, f) != (0, 1, 2):  # (the sign hangs there)
                win_row(W, T, z0 + 0.5, z1 - 0.5, 3, 1.6, y + 0.95, y + 2.95, 9000 + 60 * f + 200 * i + 400 * j, nx=2, rows=[y + 0.95, y + 2.2, y + 2.95], hood=0.4, boarded=0.12, frame=ACC[f])
        SIDES.append((W, z0, z1, i, j))
bands = [(4.0 * f - 0.2, 4.0 * f - 0.04, ACC[f]) for f in (1, 2)]
skin(S_, X0, X1, 0.0, H - 0.45, on(S_) + [DS], 9501, t=T, top=H, bands=bands)
skin(N_, X0, X1, 0.0, H - 0.45, on(N_), 9502, t=T, top=H, bands=bands)
for (k, (W, d)) in enumerate(((A_, DA), (B_, DB))):
    skin(W, X0, X1, 0.0, H - 0.45, on(W) + [d] + BRG + BL[W], 9503 + 2 * k, t=T, top=H, stain=False)
for (W, z0, z1, i, j) in SIDES:
    sg = [(31.6, 38.8, 9.9, 11.3)] if (i, j) == (0, 1) else []
    skin(W, z0, z1, 0.0, H - 0.45, on(W) + sg, 9510 + 4 * i + 2 * j, t=T, top=H, bands=bands)
for W in (S_, N_):
    for k in range(9):
        a = min(max(X0 + 0.5 + (X1 - X0 - 1.0) * k / 8, X0 + 0.2), X1 - 0.2)
        if not (W is S_ and DS[0] - 0.4 < a < DS[1] + 0.4):
            fin(W, a, 0.5, H - 0.6, d=0.44, w=0.15)

# ---------------------------------------------------------------- the breezeway: walkways, blades, paving
for (f, y) in enumerate((4.0, 8.0)):
    for (pl, o) in ((BR[0], -1), (BR[1], 1)):
        W = WF("z", pl, o)
        W.box("BridgeEdge", A1 + 0.1, B0 - 0.1, y - 0.38, y - 0.03, 0.0, 0.05, GRAY)
        for k in range(4):
            W.box("BridgePanel", A1 + 1.0 * k + 0.08, A1 + 1.0 * k + 0.92, y + 0.05, y + 0.86, 0.0, 0.045, ACC[(f + k) % 3])
    for z in (A1 + 1.2, B0 - 1.2):
        downlight(-36.0, y - 0.4, z, True)
    fixture_light("bulb", (-36.0, y - 0.55, A1 + 1.2), energy=1.6, rng=8.0)
    box("BridgeJoint", BR[0] + 0.25, BR[1] - 0.25, y - 0.005, y + 0.012, 42.44, 42.56, "steel_dk", collide=False)
for (x, z0, z1) in ((-42.0, A1, A1 + 2.3), (-31.0, B0 - 2.3, B0)):
    for (pl, o, mk) in ((x - 0.2, -1, "city_panel_teal"), (x + 0.2, 1, "city_panel_orange")):
        W = WF("z", pl, o)
        W.box("BladePanel", z0 + 0.12, z1 - 0.12, 0.4, 3.2, 0.0, 0.03, mk)
        disc(W, (z0 + z1) / 2, 2.0, 0.75, 0.03, 0.042, "paper", "BladeSpot", 24)
        sign_text(W, "P", (z0 + z1) / 2, 2.0, 0.19, "red", 0.042, 0.012, "BladeLetter")
w = (X1 - X0) / 10
for i in range(10):
    for j in range(2):
        a, z = X0 + w * i, A1 + 2.0 * j
        for (p0, p1, q0, q1) in rect_minus(a + 0.03, a + w - 0.03, z + 0.1, z + 1.9, [(-42.25, -41.75, A1, A1 + 2.35), (-31.25, -30.75, B0 - 2.35, B0)]):
            box("Paver", p0, p1, 0.0, 0.016, q0, q1, "city_paving" if (i + j) % 3 else CON, collide=False)
for (W, d) in ((A_, DA), (B_, DB), (S_, DS)):
    wall_lamp(W, (d[0] + d[1]) / 2, 2.85)

# ---------------------------------------------------------------- the rooms
for (z0, z1) in ((A0 + T, A1 - T), (B0 + T, B1 - T)):
    plate(X0 + T, X1 - T, z0, z1, "city_lino")
dress(lv, ROOMS, skirt="city_wood_dark", rail="city_wood_dark", frame="frame_green", outer_frame=GRAY, outer_paint="doorpaint_red")


def blackboard(W, a, y, lines, w=3.0):
    W.box("ChalkFrame", a - w / 2, a + w / 2, y + 1.24, y + 2.6, 0.0, 0.035, "wood_dk")
    W.box("ChalkField", a - w / 2 + 0.06, a + w / 2 - 0.06, y + 1.3, y + 2.54, 0.035, 0.045, "chalk")
    W.box("ChalkTray", a - w / 2, a + w / 2, y + 1.21, y + 1.24, 0.0, 0.11, "wood_dk")
    for (k, s) in enumerate(lines):
        sign_text(W, s, a, y + 2.2 - 0.42 * k, min(0.04, (w - 0.3) / (4 * len(s))), "paper", 0.045, 0.009, "ChalkLetter")


GAGS = (("2 + 2 = POO", "SHOW YOUR WORK"), ("SUB TODAY", "GOOD LUCK"), ("TEST FRIDAY", "IT IS FRIDAY"), ("I WILL NOT", "FLUSH IN CLASS"), ("HISTORY", "IT HAPPENED"), ("ART IS HARD", "SO IS LUNCH"), ("SCIENCE", "DO NOT LICK IT"))
FONT35["="] = "000 111 000 111 000"
gk = 0
for f in range(NF):
    y, top, b = 4.0 * f, 4.0 * f + 3.7, 0.015 if f == 0 else 0.0
    walls = [(WF("z", -35.1, 1), 33.6)] + ([(WF("z", -35.3, -1), 33.6), (WF("z", -38.7, -1), 51.0), (WF("z", -33.0, 1), 51.0)] if f else [])
    for (W, a) in walls:
        blackboard(W, a, y, GAGS[gk % 7])
        gk += 1
    for (x0, x1, z0, z1) in ((-41.3, -35.3, A0 + T, COR), (-35.1, X1 - T, A0 + T, COR), (X0 + T, -38.7, B0 + T, B1 - T), (-38.5, -33.2, B0 + T, B1 - T), (-33.0, X1 - T, B0 + T, B1 - T)):
        room_lamps(x0, x1, z0, z1, top, f, gap=4.4, dead=0.07)
    for x in (-39.0, -33.4, -28.4):
        lamp(x, top, 38.7, "x", 1.8, f, dead=0.05)
    for z in (30.95, 38.9):
        lamp(-43.5, top, z, "x", 1.4, f, dead=0.0)
    litter(y + b, [(-41.0, X1 - 1, A0 + 1, COR - 0.6), (X0 + 1, X1 - 1, B0 + 1, B1 - 1), (-40, X1 - 1, COR + 0.6, A1 - 1)], 9700 + f, 26, SPOTS)
    sign_text(WF("x", COR + 0.2, 1), ("GO LOGS", "READ A BOOK", "NEARLY DONE")[f], -31.0, y + 2.95, 0.06, "red", 0.0, 0.02, "HallLetter")
board(WF("x", A1 - T, -1), -38.6, 1.9, 2.2, 1.3, ("POOPVILLE HIGH", "HOME OF THE", "FIGHTING LOGS")) if not any(h[0] < -37.4 and h[1] > -39.8 and h[2] < 3 for h in on(A_)) else None
exit_sign(WF("x", A0 + T, 1), -29.4, 2.95, right_of(WF("x", A0 + T, 1)))
vents(TOP, ((-43.0, 35.0), (-30.0, 35.0), (-42.0, 49.0), (-30.0, 49.0)))
for (W, a0, a1, sd) in ((S_, X0 + 0.5, X1 - 0.5, 9801), (N_, X0 + 0.5, X1 - 0.5, 9802), (SIDES[0][0], A0 + 0.5, A1 - 0.5, 9803), (SIDES[2][0], B0 + 0.5, B1 - 0.5, 9804)):
    weeds_along(W, a0, a1, sd, n=7)
vine(SIDES[0][0], 39.6, 0.1, 6.5, 9811, spread=0.8)
vine(N_, -26.9, 0.1, 5.0, 9812, spread=0.6)
wall_art(lv, ROOMS, (poster, notice_, wall_clock, extinguisher, poster, picture, radiator, grille), 9850, step=1.8)
