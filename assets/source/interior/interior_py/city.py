# More furniture (made for the first large map, removed 2026-12-19; the small map uses it too): the same
# frame, materials, collision and export as kit.py, which this runs first. Front towards -Z.
# Run: exec(open(".../city.py").read()); build_city()   (or build("cubicle"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/interior_py/kit.py")).read())

CITY_KIT = ["vending_machine", "bed"]


def _text(text, x, y, z, u, mk, base="Letter", d=0.005):
    block_text(lambda a0, a1, y0, y1: ob(base, ((a0 + a1) / 2, (y0 + y1) / 2, z), ((a1 - a0) / 2, (y1 - y0) / 2, d), mk), text, x, y, u, -1)


def _center():
    """Slides the whole piece so its visible box is centered in XZ."""
    vis = [o for o in S["coll"].objects if o.type == "MESH"]
    P = [o.matrix_world @ v.co for o in vis if not o.name.endswith("colonly") for v in o.data.vertices]
    d = Vector((-(min(p.x for p in P) + max(p.x for p in P)) / 2, -(min(p.y for p in P) + max(p.y for p in P)) / 2, 0))
    for o in vis:
        o.data.transform(Matrix.Translation(d))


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


def build_city():
    return {n: build(n) for n in CITY_KIT}
