# FLATULENCE FLATS, detail pass. Run from housing_slab.py after the blockout pieces exist. Brutalist: five
# long galleries with a band of colored panels to each floor, washing over the parapets; twenty flats, each
# in its own paint. Shared parts: large_detail.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [4.0 * f for f in range(NF)]
IX0, IX1 = X0 + T, XG - T
ROOMS = [(IX0, IX1, -0.1, TOP - 0.3, Z0 + T, Z1 - T)]
PAINT = ["city_plaster_yellow", "city_plaster_blue", "city_plaster_rose", "city_plaster_green", "city_plaster_orange", "city_plaster_cream", "city_plaster_lime"]
LAY = ["city_carpet_purple", "city_wood", "city_lino", "city_carpet_blue", "city_wood"]
PANEL = ["city_panel_orange", "city_panel_yellow", "city_panel_teal", "city_panel_blue", "city_panel_pink"]
fl = lambda q: max(0, min(NF - 1, int((q.y + 0.1) / 4.0)))


def flat(q):
    """0..3 the flat along z, 4 the stairs."""
    return 4 if K0 < q.z < K1 else 0 if q.z < 35.6 else 1 if q.z <= K0 else 2 if q.z < 51.3 else 3


SLABS = tuple("Floor%d" % (f + 1) for f in range(1, NF))
SPLIT = shells(("WallW", "WallFront", "Roof") + SLABS)
for z in (35.6, K0, K1, 51.3):
    cut_shells(SPLIT, (0, 0, z), (0, 0, 1))
cut_shells(shells(("Roof",) + SLABS), (IX1, 0, 0), (1, 0, 0))
cut_shells(shells(("WallS", "WallN")), (IX1, 0, 0), (1, 0, 0))
cut_levels(shells(("WallW", "WallFront", "WallS", "WallN")), [4.0 * f for f in range(1, NF)])
paint_shells(shell_rule(ROOMS, lambda q: "city_tile_cream" if flat(q) == 4 else PAINT[(flat(q) * 2 + fl(q) * 3) % 7],
                        lambda q: "city_concrete" if flat(q) == 4 else LAY[(flat(q) + fl(q) * 2) % 5], "city_ceiling_tile",
                        special=lambda b, c, n: PANEL[fl(c)] if b == "WallFront" and n.x > 0.9 else None))
settle_shells()
SPOTS = furniture_spots("housing_slab")

# ---------------------------------------------------------------- windows
W_, E_, GAL = WF("z", X0, -1), WF("z", X1, 1), WF("z", XG, 1)
for f in range(NF):
    y = 4.0 * f
    for (i, (a, b)) in enumerate(FLATS):
        win_row(W_, T, a + 0.2, b - 0.2, 2, 1.7, y + 1.0, y + 2.7, 6000 + 40 * f + i, nx=2, hood=0.34, boarded=0.12, curtain_=("red", "teal", "orange", "blue")[(i + f) % 4])
    deep_window(W_, 42.4, 44.6, y + 1.6, y + 3.0, T, 6300 + f, nx=3, hood=0.34, boarded=0.0)
    for (i, (a0, a1)) in enumerate(((31.3, 33.3), (38.9, 40.3), (47.1, 49.1), (54.7, 56.2))):
        deep_window(GAL, a0, a1, y + 1.0, y + 2.4, T, 6400 + 7 * f + i, nx=2, hood=0.14, boarded=0.15, mk=WHITE, lining=WHITE)

# ---------------------------------------------------------------- the cast skin
holes_w = [(a0, a1, y0, y1) for (V, a0, a1, y0, y1) in S["windows"] if V is W_]
skin(W_, Z0, Z1, 0.0, H - 0.45, holes_w, 6501, t=T, top=H, bands=[(4.0 * f - 0.2, 4.0 * f - 0.05, PANEL[f]) for f in range(1, NF)])
for z in (30.22, 35.6, 41.0, 46.0, 51.3, 56.78):
    fin(W_, z, 0.4, H - 0.6, d=0.42, w=0.18)
for (i, (pl, o)) in enumerate(((Z0, -1), (Z1, 1))):
    W = WF("x", pl, o)
    skin(W, X0, X1, 0.0, H - 0.45, [], 6511 + i, t=T, top=H)
    for f in range(NF):  # a stair of color up the blind ends, and the block's number
        W.box("EndPanel", 5.0 + 1.4 * f, 6.3 + 1.4 * f, 4.0 * f + 0.9, 4.0 * f + 3.3, 0.05, 0.085, PANEL[f])
    sign_text(W, "BLOCK", 7.0, 18.6, 0.1, "steel_dk", 0.05, 0.03)
    sign_text(W, "2", 7.0, 17.0, 0.3, "steel_dk", 0.05, 0.03)
saddle(E_, Z0, Z1, H, -T - 0.02, 0.12, 0.0, GRAY)
cast(E_, Z0, Z1, TOP - 0.28, H - 0.42, [], 6521, ph=0.5)
for f in range(1, NF):
    y = 4.0 * f
    sg = [(39.0, 48.0)] if f == 1 else []  # the sign's place
    band(E_, Z0 + T, Z1 - T, y - 0.28, y - 0.02, 0.06, CON)
    n = 18
    w = (Z1 - Z0 - 2 * T) / n
    for k in range(n):
        a = Z0 + T + k * w
        if not any(a < s[1] and a + w > s[0] for s in sg):
            E_.box("GalleryPanel", a + 0.03, a + w - 0.03, y + 0.06, y + 0.84, 0.0, 0.045, PANEL[f] if (k * 5 + f) % 7 else WHITE)
    laundry(E_, 31.0, 37.6 if f == 1 else 56.0, y + 0.9, 6530 + f)
    band(WF("z", X1 - 0.2, -1), Z0 + T, Z1 - T, y, y + 0.1, 0.02, GRAY)
for z in FINS:
    for W in (WF("x", z - 0.2, -1), WF("x", z + 0.2, 1)):
        W.box("FinFoot", X1 - 0.5, X1, 0.0, 0.3, 0.0, 0.05, STONE)
    E_.box("FinStripe", z - 0.08, z + 0.08, 0.5, 3.3, 0.0, 0.03, PANEL[0])

# ---------------------------------------------------------------- galleries: lamps, numbers, dishes, mats
for f in range(NF):
    y, top = 4.0 * f, 4.0 * f + 3.7
    for (i, d) in enumerate(DOORS):
        GAL.box("NumberPlate", d - 0.5, d - 0.22, y + 1.7, y + 1.98, 0.0, 0.03, "black")
        sign_text(GAL, "%d%d" % (f + 1, i + 1), d - 0.36, y + 1.84, 0.026, "brass", 0.03, 0.01)
        box("DoorMat", XG + 0.12, XG + 0.72, y - 0.004 + (0.015 if f == 0 else 0.0), y + 0.014 + (0.015 if f == 0 else 0.0), d + 0.2, d + 1.1, ("red_dk", "green_dk", "wood_dk", "navy")[(i + f) % 4], collide=False)
        downlight(12.8, top, d + 0.65, (i + f) % 4 != 3)
        if (i + f) % 2 == 0:
            fixture_light("bulb", (12.8, top - 0.15, d + 0.65), energy=1.3, rng=6.5)
    downlight(12.8, top, 43.5, True)
    fixture_light("bulb", (12.8, top - 0.15, 43.5), energy=1.4, rng=7.0)
    GAL.tube("GalleryPipe", (Z0 + T, top - 0.14, 0.09), (Z1 - T, top - 0.14, 0.09), 0.04, "copper", 8)
    sign_text(GAL, "FLOOR %d" % (f + 1), 43.45, y + 3.2, 0.06, "steel_dk", 0.0, 0.025)
    if f:
        dish(W_, 33.0 + 5.3 * ((f * 2) % 4), y + 3.35)
for (a, y) in ((37.1, 6.9), (49.0, 10.9), (53.9, 6.9), (32.9, 14.9)):
    if not blocked(W_, a - 0.4, a + 0.4, y, y + 0.5, T, 0.1):
        ac_unit(W_, a, y, int(a * 10), d0=0.055)

# ---------------------------------------------------------------- the rooms
plate(IX0, IX1, Z0 + T, K0 - 0.1, "city_lino")
plate(IX0, IX1, K0 + 0.1, K1 - 0.1, "city_tile_cream")
plate(IX0, IX1, K1 + 0.1, Z1 - T, "city_wood")
plate(XG, X1, Z0 + T, Z1 - T, "city_paving")
dress(lv, ROOMS, skirt="frame", frame="frame", outer_frame=WHITE, outer_paint="doorpaint_red", outer_state=None)
for f in range(NF):
    y, top = 4.0 * f, 4.0 * f + 3.7
    b = 0.015 if f == 0 else 0.0
    for (i, (a0, a1)) in enumerate(FLATS):
        m = (a0 + a1) / 2
        lamp(6.4, top, m, "x", 1.5, f + i, dead=0.08, energy=1.6)
        if (i * 3 + f) % 4 != 1:
            lamp(9.6, top, m, "x", 1.5, f + i + 9, dead=0.08, energy=1.6)
        rug(6.6, 9.4, m - 0.9, m + 0.9, y + b, ("red_dk", "navy", "green_dk", "orange")[(i * 3 + f) % 4], "paper")
    lamp(10.7, top, 43.2, "z", 1.4, f, dead=0.0)
    litter(y + b, [(5.0, 6.4, a0 + 1.2, a1 - 1.2) for (a0, a1) in FLATS], 6600 + f, 14, SPOTS)
vents(TOP, ((8.0, 34.0), (8.0, 43.0), (8.0, 52.0)))
for k in range(5):
    box("TarSeam", IX0 + 0.3, X1 - T - 0.3, TOP - 0.005, TOP + 0.01, 33.0 + 5.2 * k, 33.12 + 5.2 * k, "black", collide=False)
weeds_along(W_, Z0 + 0.5, Z1 - 0.5, 6701, n=9)
vine(W_, 38.2, 0.1, 7.0, 6702, spread=0.8)
vine(WF("x", Z0, -1), 12.6, 0.1, 8.0, 6703, spread=0.7)
wall_art(lv, ROOMS, lambda W, y: (picture, poster, wall_clock, shelf_wall, radiator, poster), 6801, step=1.8)
