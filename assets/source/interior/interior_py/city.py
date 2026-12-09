# Furniture for the large arena's buildings (docs/decisions/2026-12-07-medium-large-cities.md): the same
# frame, materials, collision and export as kit.py, which this runs first. Front towards -Z.
# Run: exec(open(".../city.py").read()); build_city()   (or build("cubicle"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/interior_py/kit.py")).read())

CITY_KIT = ["cubicle", "server_rack", "vending_machine", "slot_machine", "card_table", "court_pew", "judge_bench",
            "display_case", "sculpture", "bed", "weight_bench"]
FONT35.update({"1": "010 110 010 010 111", "7": "111 001 010 010 010"})


def _text(text, x, y, z, u, mk, base="Letter", d=0.005):
    block_text(lambda a0, a1, y0, y1: ob(base, ((a0 + a1) / 2, (y0 + y1) / 2, z), ((a1 - a0) / 2, (y1 - y0) / 2, d), mk), text, x, y, u, -1)


def _center():
    """Slides the whole piece so its visible box is centered in XZ."""
    vis = [o for o in S["coll"].objects if o.type == "MESH"]
    P = [o.matrix_world @ v.co for o in vis if not o.name.endswith("colonly") for v in o.data.vertices]
    d = Vector((-(min(p.x for p in P) + max(p.x for p in P)) / 2, -(min(p.y for p in P) + max(p.y for p in P)) / 2, 0))
    for o in vis:
        o.data.transform(Matrix.Translation(d))


def cubicle():
    """One office cubicle: fabric screens on the back and one side, a desk with a fat monitor, a keyboard,
    sticky notes, a mug, a drawer unit and a swivel chair pushed out."""
    g = rng(901)
    for (c, h) in (((0, 0.72, 0.92), (1.0, 0.62, 0.025)), ((-0.975, 0.72, 0.1), (0.025, 0.62, 0.795))):
        ob("Screen", c, h, "city_fabric")
    for (c, h) in (((0, 1.37, 0.92), (1.02, 0.025, 0.04)), ((-0.975, 1.372, 0.08), (0.04, 0.027, 0.8)), ((0, 0.075, 0.92), (1.0, 0.025, 0.035)), ((-0.975, 0.073, 0.1), (0.035, 0.025, 0.78))):
        ob("ScreenRail", c, h, "steel_dk")
    for (x, z) in ((-0.97, 0.92), (0.98, 0.92), (-0.975, -0.71)):
        ob("ScreenPost", (x, 0.71, z), (0.032, 0.71, 0.032), "steel_dk")
    ob("DeskTop", (0.02, 0.73, 0.55), (0.95, 0.025, 0.34), "city_oak")
    ob("DeskEdge", (0.02, 0.73, 0.204), (0.935, 0.013, 0.014), "rubber")
    ob("DeskLeg", (-0.88, 0.35, 0.55), (0.02, 0.35, 0.3), "steel_dk")
    ob("Drawers", (0.72, 0.35, 0.55), (0.21, 0.35, 0.3), "city_metal_paint")
    for k in range(3):
        ob("Drawer", (0.72, 0.15 + 0.215 * k, 0.242), (0.185, 0.095, 0.01), "beige")
        ob("DrawerPull", (0.72, 0.19 + 0.215 * k, 0.226), (0.06, 0.012, 0.008), "chrome")
    ob("MonFoot", (-0.1, 0.77, 0.66), (0.13, 0.016, 0.11), "beige")
    _hull("MonBack", [(-0.1 + a, 1.0 + b, z) for (z, w, h) in ((0.6, 0.23, 0.19), (0.84, 0.14, 0.12)) for a in (-w, w) for b in (-h, h)], "beige", False)
    ob("MonNeck", (-0.1, 0.8, 0.66), (0.06, 0.03, 0.06), "beige")
    ob("MonBezel", (-0.1, 1.0, 0.59), (0.25, 0.205, 0.02), "cream")
    ob("MonScreen", (-0.1, 1.015, 0.567), (0.205, 0.155, 0.005), "screen_dark")
    for k in range(5):
        w = g.uniform(0.05, 0.16)
        ob("MonLine", (0.08 - w, 1.12 - 0.05 * k, 0.559), (w, 0.011, 0.004), "screen")
    ob("Keys", (-0.1, 0.767, 0.34), (0.2, 0.012, 0.075), "cream")
    for j in range(3):
        ob("KeyRow", (-0.1, 0.783, 0.29 + 0.05 * j), (0.18, 0.005, 0.018), "beige")
    _ring_hull("Mug", 0.36, 0.42, [(0.755, 0.04), (0.85, 0.042)], "red", 12)
    ob("MugTag", (0.36, 0.805, 0.377), (0.016, 0.02, 0.004), "cream")
    ob("Tray", (0.66, 0.775, 0.62), (0.16, 0.02, 0.12), "rubber")
    for k in range(4):
        ob("Sheet", (0.66, 0.8 + 0.008 * k, 0.62), (0.13, 0.003, 0.1), ("paper", "yellow")[k % 2], yaw=g.uniform(-14, 14))
    for k in range(7):
        ob("Sticky", (-0.78 + 0.1 * k + 0.5 * (k > 2), 1.2 + g.uniform(-0.07, 0.07), 0.888), (0.038, 0.038, 0.005), g.choice(("yellow", "pink", "green", "orange")), roll=g.uniform(-9, 9))
    ob("Chart", (-0.944, 1.1, 0.1), (0.005, 0.17, 0.24), "paper")
    for k in range(4):
        ob("ChartBar", (-0.936, 0.98 + 0.03 * k, -0.05 + 0.1 * k), (0.004, 0.02 + 0.03 * k, 0.03), ("red", "orange", "green", "blue")[k])
    for k in range(5):
        t = 2 * math.pi * k / 5
        tube("ChairLeg", (0.1, 0.09, -0.35), (0.1 + 0.27 * math.cos(t), 0.05, -0.35 + 0.27 * math.sin(t)), 0.02, "steel_dk", 6)
        ball("Caster", (0.1 + 0.27 * math.cos(t), 0.032, -0.35 + 0.27 * math.sin(t)), 0.032, "rubber", 4, 8)
    cyl("ChairPost", 0.1, 0.08, 0.45, -0.35, 0.028, "chrome")
    _ring_hull("ChairSeat", 0.1, -0.35, [(0.44, 0.17), (0.475, 0.235), (0.52, 0.22)], "book_b", 14)
    tube("ChairSpine", (0.1, 0.45, -0.5), (0.1, 0.75, -0.6), 0.018, "steel_dk", 6)
    _hull("ChairBack", [(0.1 + a, y, z) for (y, w) in ((0.64, 0.17), (0.78, 0.21), (0.98, 0.15)) for a in (-w, w) for z in (-0.62, -0.57)], "book_b", False)
    colbox(0, -1.0, 1.0, 0.0, 1.39, 0.88, 0.96)
    colbox(1, -1.0, -0.94, 0.0, 1.39, -0.73, 0.88)
    colbox(2, -0.94, 0.97, 0.0, 0.76, 0.2, 0.88)
    _center()


def server_rack():
    """A server rack: blades with rows of blinking lamps, a nest of cables, one blade pulled out."""
    g = rng(902)
    ob("Plinth", (0, 0.04, 0), (0.39, 0.04, 0.39), "black")
    ob("Case", (0, 1.03, 0.04), (0.4, 0.95, 0.36), "city_panel_dark")
    ob("Cap", (0, 1.99, 0.04), (0.41, 0.02, 0.37), "steel_dk")
    for s in (-1, 1):
        ob("Rail", (s * 0.36, 1.03, -0.345), (0.03, 0.93, 0.025), "steel")
        for k in range(8):
            ob("SideVent", (s * 0.404, 1.4 + 0.05 * k, 0.04), (0.006, 0.012, 0.25), "black")
    for k in range(12):
        y, out = 0.2 + 0.145 * k, 0.12 if k == 4 else 0.0
        ob("Blade", (0, y, -0.34 - out / 2), (0.32, 0.06, 0.02 + out / 2), "steel_dk" if k % 3 else "city_panel_gray")
        z = -0.366 - out
        for j in range(6):
            ob("Lamp", (0.27 - 0.05 * j, y + 0.02, z), (0.011, 0.011, 0.006), g.choice(("register", "register", "neon_cyan", "coin", "black")))
        for j in range(4):
            ob("Slot", (-0.08 - 0.055 * j, y, z), (0.018, 0.035, 0.005), "black")
    for k in range(5):
        x, c = g.uniform(-0.25, 0.25), ("blue", "yellow", "red", "green", "blue")[k]
        y0, y1 = 0.25 + 0.145 * k, 1.1 + 0.145 * k
        P = [(x, y1, -0.36), (x + 0.04, y1 - 0.12, -0.39), (x - 0.03, y0 + 0.1, -0.39), (x, y0, -0.36)]
        for (a, b) in zip(P, P[1:]):
            tube("Cable", a, b, 0.009, c, 6)
    colbox(0, -0.41, 0.41, 0.0, 2.01, -0.37, 0.41)
    _center()


def vending_machine():
    """A vending machine: a lit window of cans and snacks on spirals, a coin panel, a dented tray."""
    g = rng(903)
    ob("Foot", (0, 0.04, 0.02), (0.46, 0.04, 0.35), "black")
    ob("Case", (0, 1.0, 0.06), (0.5, 0.92, 0.33), "city_panel_blue")
    ob("Frame", (0.12, 1.16, -0.285), (0.345, 0.6, 0.02), "black")
    ob("BackLit", (0.12, 1.16, -0.31), (0.315, 0.57, 0.005), "fridge_light")
    for j in range(5):
        y = 0.66 + 0.225 * j
        ob("Shelf", (0.12, y, -0.35), (0.315, 0.008, 0.035), "steel")
        for k in range(5):
            x, c = -0.12 + 0.12 * k, g.choice(("red", "orange", "green", "yellow", "purple", "pink"))
            if g.random() < 0.2:
                continue
            if j % 2:
                _ring_hull("Can", x, -0.35, [(y + 0.01, 0.032), (y + 0.12, 0.032)], c, 10)
            else:
                ob("Bag", (x, y + 0.075, -0.35), (0.042, 0.063, 0.018), c)
                ob("BagBand", (x, y + 0.08, -0.37), (0.036, 0.015, 0.004), "cream")
    ob("Pane", (0.12, 1.16, -0.395), (0.33, 0.585, 0.004), "city_glass")
    for (c, h) in (((0.12, 1.765, -0.357), (0.375, 0.022, 0.06)), ((0.12, 0.555, -0.357), (0.375, 0.022, 0.06)), ((0.475, 1.16, -0.357), (0.02, 0.583, 0.056)), ((-0.235, 1.16, -0.357), (0.02, 0.583, 0.056))):
        ob("PaneFrame", c, h, "chrome")
    ob("CoinPanel", (-0.37, 1.16, -0.29), (0.095, 0.56, 0.03), "city_panel_white")
    ob("CoinScreen", (-0.37, 1.56, -0.325), (0.07, 0.035, 0.006), "register")
    for j in range(4):
        for k in range(3):
            ob("CoinKey", (-0.42 + 0.05 * k, 1.25 + 0.055 * j, -0.325), (0.017, 0.019, 0.007), "black")
    ob("CoinSlot", (-0.37, 1.12, -0.325), (0.035, 0.05, 0.006), "chrome")
    ob("CoinSlit", (-0.37, 1.12, -0.335), (0.005, 0.03, 0.005), "black")
    ob("Tray", (0.12, 0.35, -0.28), (0.3, 0.1, 0.02), "black")
    _hull("TrayFlap", [(0.12 + s * 0.27, y, z) for s in (-1, 1) for (y, z) in ((0.43, -0.3), (0.43, -0.315), (0.29, -0.35), (0.29, -0.335))], "steel", False)
    ob("Header", (0, 1.85, -0.29), (0.47, 0.06, 0.025), "marquee")
    _text("SNACKS", 0.0, 1.85, -0.32, 0.018, "red")
    colbox(0, -0.5, 0.5, 0.0, 1.92, -0.4, 0.39)
    _center()


def slot_machine():
    """A one-armed bandit on its stand: three lit reels, a bulb-lined crown, a lever, a tray of coins; a stool."""
    ob("Stand", (0, 0.32, 0.1), (0.33, 0.32, 0.26), "city_walnut")
    ob("StandDoor", (0, 0.33, -0.17), (0.26, 0.24, 0.012), "velvet")
    ob("Deck", (0, 0.66, 0.05), (0.37, 0.025, 0.34), "brass")
    _hull("Body", [(x, y, z) for x in (-0.35, 0.35) for (y, z) in ((0.685, -0.2), (0.685, 0.35), (1.45, -0.06), (1.45, 0.35))], "city_panel_purple", False)
    lean = lambda y: -0.2 + 0.14 * (y - 0.685) / 0.765
    ob("ReelFrame", (0, 1.17, lean(1.17) - 0.012), (0.29, 0.16, 0.02), "gold")
    for (k, c) in enumerate(("red", "yellow", "green")):
        x = 0.18 - 0.18 * k
        ob("Reel", (x, 1.17, lean(1.17) - 0.04), (0.078, 0.125, 0.01), "marquee" if k == 1 else "paper")
        if k == 1:
            _text("7", x, 1.17, lean(1.17) - 0.056, 0.032, "red")
        else:
            ball("Fruit", (x, 1.17, lean(1.17) - 0.05), 0.04, c, 5, 10)
            ob("FruitStem", (x, 1.215, lean(1.17) - 0.056), (0.005, 0.02, 0.005), "leaf")
    for k in range(5):
        ball("Button", (-0.24 + 0.12 * k, 0.9, lean(0.9) - 0.01), 0.026, ("coin", "register", "neon_cyan", "marquee", "neon_pink")[k], 4, 10)
    _hull("CoinTray", [(x, y, z) for (y, e) in ((0.685, 0.02), (0.76, 0.08)) for x in (-0.24 - e / 2, 0.24 + e / 2) for z in (-0.2 - e, -0.16)], "chrome", False)
    g = rng(904)
    for _k in range(12):
        x = g.uniform(-0.2, 0.2)
        _ring_hull("Coin", x, g.uniform(-0.25, -0.21), [(0.758, 0.02), (0.768 + g.uniform(0.0, 0.012), 0.02)], "gold_bar", 10)
    _hull("Crown", [(x, y, z) for (y, w) in ((1.45, 0.35), (1.68, 0.35), (1.8, 0.14)) for x in (-w, w) for z in (0.0, 0.3)], "gold", False)
    ob("CrownLit", (0, 1.57, -0.008), (0.3, 0.085, 0.012), "marquee")
    _text("FLUSH", 0.0, 1.57, -0.026, 0.026, "red")
    for k in range(8):
        for y in (1.47, 1.67):
            ball("Bulb", (-0.315 + 0.09 * k, y, -0.01), 0.015, "bulb", 3, 6)
    tube("LeverHub", (-0.35, 0.98, 0.08), (-0.4, 0.98, 0.08), 0.045, "chrome", 12)
    tube("Lever", (-0.39, 0.98, 0.08), (-0.41, 1.38, -0.02), 0.014, "chrome", 8)
    ball("LeverKnob", (-0.41, 1.4, -0.025), 0.045, "red", 6, 10)
    _ring_hull("StoolBase", 0, -0.62, [(0.0, 0.19), (0.025, 0.19), (0.05, 0.05)], "chrome", 14)
    _ring_hull("StoolPost", 0, -0.62, [(0.04, 0.028), (0.56, 0.028)], "chrome", 10)
    _ring_hull("StoolSeat", 0, -0.62, [(0.55, 0.16), (0.59, 0.19), (0.65, 0.18)], "city_velvet", 14)
    colbox(0, -0.37, 0.37, 0.0, 1.45, -0.27, 0.39)
    colhull(1, [(x, y, z) for (y, w) in ((1.45, 0.35), (1.68, 0.35), (1.8, 0.14)) for x in (-w, w) for z in (-0.03, 0.35)])
    colbox(2, -0.18, 0.18, 0.0, 0.65, -0.8, -0.44)
    _center()


def card_table():
    """A half-moon card table: green felt, a padded rim, hands left lying, stacks of chips, three stools."""
    g = rng(905)
    arc = [math.pi * k / 12 for k in range(13)]
    half = lambda r, y0, y1: [(r * math.cos(t), y, 0.45 - r * 0.95 * math.sin(t)) for t in arc for y in (y0, y1)]
    _hull("TopRim", half(1.15, 0.84, 0.93), "book_br", False)
    _hull("TopWood", half(1.1, 0.79, 0.84), "city_walnut", False)
    _hull("Felt", [(p[0], p[1], p[2] - 0.03) for p in half(1.0, 0.92, 0.942)], "green", False)
    for k in range(5):
        t = math.pi * (k + 1) / 6
        x, z = 0.72 * math.cos(t), 0.42 - 0.68 * math.sin(t)
        ob("Spot", (x, 0.945, z), (0.075, 0.003, 0.1), "cream", yaw=math.degrees(t) - 90)
        for j in range(2):
            ob("Card", (x * 0.7 + 0.095 * j - 0.047, 0.946, 0.42 + (z - 0.42) * 0.64), (0.034, 0.006, 0.05), "paper", yaw=6 - 14 * j)
        for j in range(2):
            h = 0.02 * g.randint(1, 4)
            _ring_hull("Chips", x * 1.16 + 0.07 * j, 0.42 + (z - 0.42) * 1.12, [(0.94, 0.026), (0.95 + h, 0.026)], g.choice(("red", "blue", "black", "orange")), 10)
    ob("ChipRack", (0, 0.955, 0.32), (0.3, 0.015, 0.06), "black")
    for k in range(7):
        tube("RackChips", (-0.25 + 0.083 * k, 0.978, 0.275), (-0.25 + 0.083 * k, 0.978, 0.365), 0.022, ("red", "blue", "green", "cream", "orange", "purple", "red")[k], 8)
    ob("Shoe", (0.6, 0.985, 0.28), (0.07, 0.045, 0.12), "city_walnut", yaw=-20)
    for s in (-1, 1):
        _ring_hull("LegFoot", s * 0.45, 0.1, [(0.0, 0.2), (0.04, 0.2), (0.12, 0.08)], "brass", 12)
        _ring_hull("Leg", s * 0.45, 0.1, [(0.1, 0.07), (0.45, 0.1), (0.8, 0.07)], "city_walnut", 12)
    cols = []
    for k in range(3):
        t = math.pi * (k + 1) / 4
        x, z = 1.35 * math.cos(t), 0.45 - 1.36 * math.sin(t)
        _ring_hull("StoolBase", x, z, [(0.0, 0.18), (0.025, 0.18), (0.05, 0.05)], "brass", 12)
        _ring_hull("StoolPost", x, z, [(0.04, 0.026), (0.6, 0.026)], "brass", 8)
        _ring_hull("StoolSeat", x, z, [(0.59, 0.15), (0.63, 0.18), (0.69, 0.17)], "city_velvet", 12)
        cols.append((x, z))
    colhull(0, half(1.15, 0.79, 0.94))
    colbox(1, -0.6, 0.6, 0.0, 0.79, -0.05, 0.25)
    for (k, (x, z)) in enumerate(cols):
        colbox(k + 2, x - 0.16, x + 0.16, 0.0, 0.69, z - 0.16, z + 0.16)
    _center()


def court_pew():
    """A long oak pew with shaped ends, a hymn-rail of law books behind and a forgotten hat."""
    ob("Seat", (0, 0.45, -0.03), (1.17, 0.025, 0.23), "city_oak")
    ob("SeatNose", (0, 0.435, -0.275), (1.17, 0.035, 0.018), "city_walnut")
    _hull("Back", [(x, y, z) for x in (-1.17, 1.17) for (y, z) in ((0.45, 0.17), (0.45, 0.21), (0.96, 0.25), (0.96, 0.29))], "city_oak", False)
    tube("BackRail", (-1.19, 0.975, 0.27), (1.19, 0.975, 0.27), 0.036, "city_walnut", 10)
    for k in range(7):
        x = -0.99 + 0.33 * k
        _hull("BackPanel", [(x + a, y, z) for a in (-0.125, 0.125) for (y, z) in ((0.55, 0.163), (0.55, 0.19), (0.88, 0.189), (0.88, 0.216))], "city_walnut", False)
    for s in (-1, 1):
        _hull("End", [(s * x, y, z) for x in (1.17, 1.225) for (y, z) in ((0.0, -0.28), (0.0, 0.3), (0.62, -0.28), (0.68, -0.2), (1.0, 0.18), (1.03, 0.25), (1.0, 0.32))], "city_walnut", False)
        ob("EndPlate", (s * 1.231, 0.4, 0.02), (0.008, 0.2, 0.15), "city_oak")
    for x in (-0.4, 0.4):
        ob("Brace", (x, 0.21, 0.0), (0.025, 0.21, 0.2), "city_walnut")
    ob("Paper", (0.5, 0.481, -0.06), (0.11, 0.004, 0.15), "paper", yaw=12)
    _ring_hull("HatBrim", -0.62, -0.03, [(0.476, 0.15), (0.49, 0.15)], "book_br", 14)
    _ring_hull("HatCrown", -0.62, -0.03, [(0.49, 0.095), (0.58, 0.08)], "book_br", 14)
    _ring_hull("HatBand", -0.62, -0.03, [(0.492, 0.099), (0.515, 0.097)], "red", 14)
    colbox(0, -1.22, 1.22, 0.0, 0.48, -0.29, 0.3)
    colhull(1, [(x, y, z) for x in (-1.22, 1.22) for (y, z) in ((0.48, 0.16), (0.48, 0.3), (1.0, 0.25), (1.0, 0.3))])
    _center()


def judge_bench():
    """The judge's bench: a tall paneled walnut front, a brass seal, a gavel, a lamp, a heap of cases."""
    ob("Plinth", (0, 0.08, 0), (1.6, 0.08, 0.5), "city_marble_green")
    ob("Front", (0, 0.72, -0.3), (1.52, 0.56, 0.1), "city_walnut")
    for s in (-1, 1):
        ob("Side", (s * 1.42, 0.72, 0.12), (0.1, 0.56, 0.32), "city_walnut")
        ob("Pilaster", (s * 1.38, 0.72, -0.43), (0.1, 0.55, 0.03), "city_oak")
        ob("PilasterCap", (s * 1.38, 1.22, -0.445), (0.13, 0.045, 0.045), "brass")
    for x in (-0.92, 0.92):
        ob("PanelRim", (x, 0.72, -0.412), (0.3, 0.42, 0.012), "city_oak")
        ob("PanelField", (x, 0.72, -0.43), (0.23, 0.35, 0.008), "velvet")
    _disc_f("Seal", 0, 0.74, 0.36, -0.4, -0.43, "brass", 24)
    _disc_f("SealField", 0, 0.74, 0.29, -0.43, -0.442, "book_b", 24)
    ob("ScalePost", (0, 0.72, -0.449), (0.014, 0.17, 0.007), "gold")
    ob("ScaleBeam", (0, 0.87, -0.452), (0.17, 0.012, 0.007), "gold")
    for s in (-1, 1):
        ob("ScaleCord", (s * 0.16, 0.8, -0.449), (0.005, 0.06, 0.006), "gold")
        _hull("ScalePan", [(s * 0.16 + a, y, z) for (a, y) in ((-0.075, 0.74), (0.075, 0.74), (0.04, 0.69), (-0.04, 0.69)) for z in (-0.442, -0.456)], "gold", False)
    ob("Top", (0, 1.305, -0.14), (1.6, 0.03, 0.36), "city_marble")
    ob("Desk", (0, 1.0, 0.08), (1.31, 0.025, 0.28), "city_oak")
    _ring_hull("Block", 0.35, -0.2, [(1.335, 0.075), (1.365, 0.075)], "city_walnut", 12)
    tube("GavelHead", (0.29, 1.4, -0.2), (0.41, 1.4, -0.2), 0.035, "book_br", 10)
    tube("GavelGrip", (0.35, 1.4, -0.18), (0.39, 1.375, 0.06), 0.012, "book_br", 8)
    g = rng(907)
    for k in range(7):
        ob("Case", (-0.6 + g.uniform(-0.02, 0.02), 1.352 + 0.034 * k, -0.14), (0.16, 0.016, 0.115), g.choice(("book_r", "book_b", "book_g", "cardboard")), yaw=g.uniform(-9, 9))
    ob("NamePlate", (0, 1.375, -0.4), (0.27, 0.04, 0.02), "brass")
    _text("JUDGE", 0.0, 1.375, -0.424, 0.013, "black", d=0.004)
    _ring_hull("LampFoot", 1.05, -0.12, [(1.335, 0.08), (1.36, 0.08)], "brass", 12)
    cyl("LampPost", 1.05, 1.35, 1.62, -0.12, 0.013, "brass", 8)
    _hull("LampShade", [(1.05 + a, y, -0.12 + b) for (y, w, d) in ((1.6, 0.16, 0.08), (1.69, 0.12, 0.04)) for a in (-w, w) for b in (-d, d)], "green", False)
    ob("LampGlow", (1.05, 1.592, -0.12), (0.13, 0.01, 0.06), "marquee")
    colbox(0, -1.6, 1.6, 0.0, 1.335, -0.5, -0.12)
    colbox(1, -1.52, -1.32, 0.0, 1.335, -0.12, 0.44)
    colbox(2, 1.32, 1.52, 0.0, 1.335, -0.12, 0.44)
    colbox(3, -1.32, 1.32, 0.97, 1.335, -0.12, 0.22)
    _center()


def display_case():
    """A museum case: a lit glass box on a plinth, and in it the golden plunger on a velvet cushion."""
    ob("Plinth", (0, 0.06, 0), (0.6, 0.06, 0.42), "black")
    ob("Base", (0, 0.48, 0), (0.56, 0.36, 0.38), "city_panel_white")
    ob("Label", (0, 0.62, -0.387), (0.26, 0.09, 0.008), "brass")
    _text("DO NOT", 0.0, 0.655, -0.399, 0.011, "black", d=0.004)
    _text("TOUCH", 0.0, 0.585, -0.399, 0.011, "black", d=0.004)
    ob("Bed", (0, 0.86, 0), (0.6, 0.025, 0.42), "city_walnut")
    for x in (-0.57, 0.57):
        for z in (-0.39, 0.39):
            ob("Post", (x, 1.345, z), (0.016, 0.46, 0.016), "brass")
    for z in (-0.39, 0.39):
        ob("Pane", (0, 1.345, z), (0.552, 0.458, 0.004), "city_glass")
    for x in (-0.57, 0.57):
        ob("PaneEnd", (x, 1.345, 0), (0.004, 0.458, 0.372), "city_glass")
    _hull("Lid", [(x, y, z) for (y, w, d) in ((1.805, 0.6, 0.42), (1.84, 0.6, 0.42), (2.0, 0.3, 0.06)) for x in (-w, w) for z in (-d, d)], "city_walnut", False)
    ob("LidLamp", (0, 1.795, 0), (0.45, 0.01, 0.25), "marquee")
    _hull("Cushion", [(x, y, z) for (y, e) in ((0.885, 0.05), (0.94, 0.0), (0.99, 0.07)) for x in (-0.3 + e, 0.3 - e) for z in (-0.22 + e, 0.22 - e)], "velvet", False)
    _ring_hull("Plunger", 0, 0, [(0.985, 0.14), (1.06, 0.13), (1.13, 0.05), (1.16, 0.03)], "gold_bar", 16)
    _ring_hull("PlungerGrip", 0, 0, [(1.15, 0.018), (1.6, 0.018)], "gold_bar", 10)
    ball("PlungerKnob", (0, 1.62, 0), 0.03, "gold_bar", 5, 10)
    # Its lid falls on every side (as lib.CREST).
    colbox(0, -0.6, 0.6, 0.0, 1.805, -0.42, 0.42)
    colhull(1, [(x, y, z) for (y, w, d) in ((1.805, 0.6, 0.42), (1.84, 0.6, 0.42), (2.0, 0.3, 0.06)) for x in (-w, w) for z in (-d, d)])
    _center()


def sculpture():
    """Modern art: three painted steel wedges and a ring balanced on a plinth, with a price on the label."""
    ob("Plinth", (0, 0.3, 0), (0.6, 0.3, 0.6), "city_marble")
    ob("PlinthFoot", (0, 0.05, 0), (0.64, 0.05, 0.64), "city_marble_green")
    ob("Label", (0, 0.4, -0.607), (0.2, 0.08, 0.008), "brass")
    _text("UNTITLED 7", 0.0, 0.4, -0.619, 0.0085, "black", d=0.004)
    _hull("WedgeA", [(x, y, z) for (x, y) in ((-0.45, 0.6), (0.1, 0.6), (-0.1, 1.9)) for z in (-0.16, 0.16)], "city_panel_orange", False)
    _hull("WedgeB", [(x, y, z) for (x, y) in ((0.02, 0.6), (0.46, 0.6), (0.5, 1.35)) for z in (-0.24, 0.02)], "city_panel_teal", False)
    _hull("WedgeC", [(x, y, z) for (x, y) in ((-0.3, 1.5), (0.55, 1.95), (-0.12, 1.85)) for z in (-0.1, 0.1)], "city_panel_yellow", False)
    n = 18
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        tube("Ring", (-0.1 + 0.36 * math.cos(a), 2.2 + 0.36 * math.sin(a), 0.0), (-0.1 + 0.36 * math.cos(b), 2.2 + 0.36 * math.sin(b), 0.0), 0.055, "city_panel_pink", 8)
    ball("Ball", (0.36, 1.46, -0.11), 0.15, "red", 6, 12)
    colbox(0, -0.64, 0.64, 0.0, 0.6, -0.64, 0.64)
    colhull(1, [(x, y, z) for (x, y) in ((-0.46, 0.6), (0.5, 0.6), (0.5, 1.4), (-0.1, 2.6)) for z in (-0.2, 0.2)])
    _center()


def bed():
    """An iron bed slept in and left: a lumpy mattress, a thrown-back patchwork blanket, a flat pillow."""
    g = rng(909)
    for (z, h) in ((0.98, 0.95), (-0.98, 0.68)):
        for x in (-0.5, 0.5):
            cyl("Post", x, 0.0, h, z, 0.026, "steel_dk")
            ball("PostKnob", (x, h + 0.02, z), 0.04, "brass", 5, 10)
        tube("HeadRail", (-0.5, h - 0.06, z), (0.5, h - 0.06, z), 0.02, "steel_dk", 8)
        for k in range(5):
            cyl("HeadBar", -0.33 + 0.165 * k, 0.35, h - 0.06, z, 0.011, "steel_dk", 6)
        tube("FootRail", (-0.5, 0.35, z), (0.5, 0.35, z), 0.018, "steel_dk", 8)
    for x in (-0.5, 0.5):
        ob("SideRail", (x, 0.31, 0), (0.016, 0.035, 0.97), "steel_dk")
    ob("Base", (0, 0.315, 0), (0.484, 0.02, 0.95), "city_plywood")
    _hull("Mattress", [(x, y, z) for (y, e) in ((0.335, 0.02), (0.38, 0.0), (0.5, 0.0), (0.55, 0.05)) for x in (-0.48 + e, 0.48 - e) for z in (-0.94 + e, 0.94 - e)], "cream", False)
    _hull("Pillow", [(x, y, z) for (y, e) in ((0.545, 0.05), (0.59, 0.0), (0.65, 0.08)) for x in (-0.31 + e, 0.31 - e) for z in (0.55 + e, 0.9 - e)], "tile", False)
    _hull("Blanket", [(x, y, z) for (y, w) in ((0.36, 0.51), (0.57, 0.5), (0.585, 0.44)) for x in (-w, w) for z in (-0.9, 0.12)], "city_fabric", False)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                ob("Patch", (-0.32 + 0.213 * i, 0.589, -0.76 + 0.22 * j), (0.098, 0.005, 0.1), g.choice(("book_r", "book_b", "book_g", "book_y")))
    tube("BlanketRoll", (-0.46, 0.6, 0.15), (0.44, 0.6, 0.23), 0.065, "book_r", 10)
    colbox(0, -0.52, 0.52, 0.0, 0.57, -1.0, 1.0)
    colbox(1, -0.52, 0.52, 0.57, 0.95, 0.95, 1.01)
    _center()


def weight_bench():
    """A bench press: a padded bench, a rack, a bar with too many plates on it."""
    ob("Spine", (0, 0.36, -0.1), (0.04, 0.03, 0.7), "city_panel_dark")
    for z in (-0.7, 0.5):
        ob("Foot", (0, 0.03, z), (0.3, 0.03, 0.04), "city_panel_dark")
        ob("FootPost", (0, 0.195, z), (0.035, 0.145, 0.035), "city_panel_dark")
    _hull("Pad", [(x, y, z) for (y, e) in ((0.39, 0.02), (0.42, 0.0), (0.46, 0.0), (0.485, 0.03)) for x in (-0.15 + e, 0.15 - e) for z in (-0.8 + e, 0.6 - e)], "red", False)
    ob("PadTape", (0.02, 0.489, -0.2), (0.1, 0.004, 0.03), "steel_lt", yaw=14)
    for s in (-1, 1):
        ob("RackFoot", (s * 0.5, 0.03, 0.62), (0.04, 0.03, 0.26), "city_panel_dark")
        ob("RackPost", (s * 0.5, 0.54, 0.7), (0.03, 0.48, 0.03), "city_panel_yellow")
        ob("RackHook", (s * 0.5, 0.97, 0.62), (0.03, 0.02, 0.07), "steel")
        ob("RackLip", (s * 0.5, 1.02, 0.56), (0.03, 0.05, 0.012), "steel")
    ob("RackBar", (0, 0.3, 0.7), (0.47, 0.025, 0.025), "city_panel_yellow")
    tube("Bar", (-1.05, 1.005, 0.62), (1.05, 1.005, 0.62), 0.016, "chrome", 8)
    for s in (-1, 1):
        x = 0.66
        for (r, t, c) in ((0.23, 0.05, "black"), (0.23, 0.05, "red"), (0.18, 0.045, "blue"), (0.12, 0.035, "yellow")):
            tube("Plate", (s * x, 1.005, 0.62), (s * (x + t), 1.005, 0.62), r, c, 18)
            x += t + 0.01
        tube("Collar", (s * x, 1.005, 0.62), (s * (x + 0.03), 1.005, 0.62), 0.03, "chrome", 10)
    _ring_hull("Bottle", 0.42, -0.35, [(0.0, 0.04), (0.2, 0.04), (0.23, 0.02)], "neon_cyan", 10)
    ob("Towel", (-0.02, 0.44, -0.55), (0.18, 0.06, 0.1), "tile")
    colbox(0, -0.18, 0.18, 0.0, 0.5, -0.8, 0.6)
    colbox(1, -0.54, 0.54, 0.0, 1.02, 0.6, 0.74)
    colbox(2, 0.64, 0.92, 0.78, 1.23, 0.4, 0.84)
    colbox(3, -0.92, -0.64, 0.78, 1.23, 0.4, 0.84)
    _center()


def build_city():
    return {n: build(n) for n in CITY_KIT}
