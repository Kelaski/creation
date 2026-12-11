# The abandoned town's street fill and rim landmarks (small map redesign, plan v5): bus_wreck,
# tanker_wreck, fallen_tree, dumpster, scrap_pile and pool_dry stand inside the fence as cover to
# run around; water_tower, grain_silo and fallen_overpass stand outside it as the three rim
# landmarks. New props (no earlier .blend): each builds its own Collision-colonly from convex
# parts, like the park kit. Godot frame: origin at the base center, front towards -Z, +Y up.
# References: creation-reference small-city/street-fill and small-city/rim (a guide, not a copy).
# Run: tools/blender/gen_here.py -- assets/source/street/street_py/wrecks.py "run(WRECKS)"
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/street/street_py/props.py")).read())

WRECKS = ["bus_wreck", "tanker_wreck", "fallen_tree", "dumpster", "scrap_pile", "pool_dry", "square_island",
          "water_tower", "grain_silo", "fallen_overpass", "hydrant", "trash_can", "yield_sign",
          "selfie_statue"]
# Ground dressing (flat, walked over, no collision): broken road and sidewalk, puddles, growth.
GROUND = ["road_blowout", "road_blowout_small", "road_cracks", "tar_patch", "walk_break", "manhole",
          "storm_drain", "puddle", "grass_patch", "wildflowers", "leaf_litter"]
# Yard and alley dressing (solid, low): what is left behind a building, and what grew back.
YARD = ["trash_bags", "pallet_stack", "crate_pile", "barrel_group", "cardboard_pile", "planter_box",
        "tree_pit", "stump", "log_fallen"]
ROOF = ["billboard_roof"]
# the inside of the town wall (keter 2026-12-11: "the inner edge ... feels quite empty"): what a
# walled-in town keeps along its back lots
EDGE = ["utility_pole", "garden_plot", "clothesline", "wall_lean_to", "camp_tent"]
WRECKS = WRECKS + GROUND + YARD + ROOF + EDGE
PARK = PARK + tuple(WRECKS)   # build(): these make their own collision
PROPS = PROPS + WRECKS

COLORS.update(roles({
    "bus_yellow": "amber", "bus_roof": "trim_white", "seat_green": "green_deep", "rubber": "rubber",
    "chrome": "chrome", "stop_red": "red", "tank_white": "plaster_white",
    "tank_band": "orange", "cab_red": "red_dk", "frame": "iron", "frame_hi": "gunmetal",
    "oil": "black", "placard": "orange", "dump_green": "green_deep", "dump_lid": "trim_charcoal",
    "bag": "iron", "bag_white": "trim_white", "card": "wood", "crush_blue": "denim",
    "crush_red": "red_dk", "crush_teal": "patina", "pool_tile": "sky", "pool_line": "blue",
    "deck": "concrete", "sludge": "moss", "cart": "steel", "tower_white": "plaster_white",
    "tower_red": "red_dk", "tower_leg": "maroon", "silo": "concrete", "silo_dk": "concrete_dk",
    "tin": "steel_lt", "tin_dk": "steel_dk", "sign_green": "green_deep", "rebar": "copper",
    "asphalt": "trim_charcoal", "line_yellow": "amber", "dead_leaf": "wood", "root": "wood_dk",
    "tar": "black", "grit": "concrete_dk", "mud": "wood_dk", "puddle": "gunmetal", "puddle_lt": "steel_dk",
    "flag": "concrete", "grate": "iron", "clover": "leaf_lt",
    "pallet": "wood", "pallet_dk": "wood_dk", "drum_blue": "denim", "drum_red": "red_dk", "drum_lid": "steel_dk",
    "planter": "concrete", "planter_dk": "concrete_dk", "tape": "amber",
    "pole_wood": "wood_dk", "ceramic": "trim_white", "wire": "rubber", "cloth_w": "paper", "cloth_b": "denim",
    "cloth_r": "red_dk", "cloth_y": "wall_mustard", "tent": "trim_green", "tent_dk": "green_dk", "rope": "cardboard",
    "bed_wood": "wood", "cane": "wood_lt", "pumpkin": "orange", "cabbage": "leaf_lt", "canvas": "cardboard",
    "fire_stone": "stone_dk", "ash": "concrete_dk", "tool_steel": "steel", "log_end": "wood_lt",
}))

_XF = [None]   # the transform wrapped round the helpers below: (rotation, origin) or None


def at(origin=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
    """Every rb / bx / tb piece from here on is turned (yaw, pitch, roll about `origin`'s frame)
    and moved to origin; at() with no arguments switches it off."""
    _XF[0] = None if (origin == (0.0, 0.0, 0.0) and not (yaw or pitch or roll)) else (_rot(yaw, pitch, roll), Vector(origin))


def P(p):
    if _XF[0] is None:
        return tuple(p)
    return tuple(_XF[0][0] @ Vector(p) + _XF[0][1])


_OCT = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (0.707, 0.707, 0), (0.707, 0, 0.707), (0, 0.707, 0.707), (0.577, 0.577, 0.577)]


def rb_pts(x0, x1, y0, y1, z0, z1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    pts = []
    for (sx, cx) in ((-1, x0 + r), (1, x1 - r)):
        for (sy, cy) in ((-1, y0 + r), (1, y1 - r)):
            for (sz, cz) in ((-1, z0 + r), (1, z1 - r)):
                for (dx, dy, dz) in _OCT:
                    pts.append((cx + sx * dx * r, cy + sy * dy * r, cz + sz * dz * r))
    return pts


def rb(base, x0, x1, y0, y1, z0, z1, r, mk):
    """A box with rounded edges and corners (one convex hull), in the current at() frame."""
    return _hull(base, [P(p) for p in rb_pts(x0, x1, y0, y1, z0, z1, r)], mk, False)


def bx(base, c, h, mk, yaw=0.0, pitch=0.0, roll=0.0, r=0.0):
    """A box of half-size h at c, turned about its own center, in the current at() frame."""
    R = _rot(yaw, pitch, roll)
    src = rb_pts(-h[0], h[0], -h[1], h[1], -h[2], h[2], r) if r > 0 else [(sx * h[0], sy * h[1], sz * h[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return _hull(base, [P(tuple(R @ Vector(p) + Vector(c))) for p in src], mk, False)


def ring_pts(a, b, r0, r1, n):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    out = []
    for (c, r) in ((a, r0), (b, r1)):
        if r <= 1e-5:
            out.append(tuple(c))
            continue
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n
            out.append(tuple(c + (u * math.cos(t) + v * math.sin(t)) * r))
    return out


def tb(base, a, b, r, mk, n=10, r1=None):
    """A round bar or cone from a to b (radius r, r1 at b), in the current at() frame."""
    return _hull(base, [P(p) for p in ring_pts(a, b, r, r if r1 is None else r1, n)], mk, False)


def drum(base, a, b, r, mk, n=18, dome=0.25):
    """A tank: a cylinder from a to b with domed ends (one hull), in the current at() frame."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    pts = ring_pts(a, b, r, r, n)
    pts += ring_pts(a - d * dome * 0.6, b + d * dome * 0.6, r * 0.8, r * 0.8, n)
    pts += ring_pts(a - d * dome, b + d * dome, r * 0.4, r * 0.4, n)
    return _hull(base, [P(p) for p in pts], mk, False)


def hull_col(pts):
    return [P(p) for p in pts]


def wheel_x(base, x, y, z, w, r, hub="frame_hi", flat=0.0):
    """A wheel on an axle along x: tire x..x+w (w may be negative), a hub cap on its outer face."""
    x0, x1 = min(x, x + w), max(x, x + w)
    tb(base, (x0, y, z), (x1, y, z), r, "rubber", 14)
    xo = x + w
    tb(base + "Hub", (xo - math.copysign(0.02, w), y, z), (xo + math.copysign(0.015, w), y, z), r * 0.5, hub, 10)
    if flat:
        rb(base + "Flat", x0, x1, 0.0, flat, z - r * 0.8, z + r * 0.8, 0.04, "rubber")


def rust_spots(seed, n, face, mk="rust"):
    """n thin rust plates: face(rnd) -> (center, half, yaw, pitch, roll)."""
    rnd = random.Random(seed)
    done = []
    for _ in range(n):
        for _try in range(40):   # no two plates of one call overlap: stacked plates z-fight
            c, h, yaw, pitch, roll = face(rnd)
            m = max(h)
            if all(any(abs(c[i] - c2[i]) > m + m2 + 0.02 for i in range(3)) for (c2, m2) in done):
                done.append((c, m))
                bx("Rust", c, h, mk, yaw, pitch, roll)
                break


# ------------------------------------------------------------------------------------------------
def loft(base, secs, mk):
    """One convex hull through cross-sections: secs is [(z, [(x, y), ...]), ...]."""
    return _hull(base, [P((x, y, z)) for (z, pts) in secs for (x, y) in pts], mk, False)


def arc_band(base, x0, x1, yc, zc, r0, r1, a0, a1, n, mk):
    """A curved band (a wheel arch, a fender) about an axle along x at (yc, zc): n hull segments
    from angle a0 to a1 (degrees, 0 = towards +z, 90 = up), radii r0..r1, from x0 to x1."""
    for i in range(n):
        t0, t1 = math.radians(a0 + (a1 - a0) * i / n), math.radians(a0 + (a1 - a0) * (i + 1) / n)
        e = 0.0   # segments abut exactly (shared edges): flush side faces that do not overlap never fight
        _hull(base, [P((x, yc + r * math.sin(t), zc + r * math.cos(t))) for x in (x0 + e, x1 - e) for r in (r0 + e, r1 - e) for t in (t0, t1)], mk, False)


def wheel_full(base, x, y, z, w, r, flat=0.0, hub="bus_roof"):
    """A truck wheel on an axle along x: a tire with rounded shoulders, a dished steel rim, a hub
    and lug nuts on its outer face (x + w side); `flat` squashes a bulge onto the ground."""
    s = math.copysign(1.0, w)
    x0, x1 = x, x + w
    _hull(base, [P(q) for q in ring_pts((x0, y, z), (x1, y, z), r * 0.93, r * 0.93, 16) + ring_pts((x0 + s * 0.04, y, z), (x1 - s * 0.04, y, z), r, r, 16)], "rubber", False)
    tb(base + "Rim", (x1 - s * 0.05, y, z), (x1 + s * 0.004, y, z), r * 0.62, hub, 14)
    tb(base + "Dish", (x1 - s * 0.01, y, z), (x1 + s * 0.012, y, z), r * 0.5, "frame", 14)
    tb(base + "Hub", (x1, y, z), (x1 + s * 0.07, y, z), r * 0.24, "frame_hi", 10, r1=r * 0.17)
    for i in range(8):
        t = math.radians(i * 45 + 22.5)
        cy, cz = y + r * 0.37 * math.sin(t), z + r * 0.37 * math.cos(t)
        tb(base + "Lug", (x1 + s * 0.01, cy, cz), (x1 + s * 0.04, cy, cz), 0.022, "chrome", 6)
    if flat:
        rb(base + "Flat", min(x0, x1) - 0.03, max(x0, x1) + 0.03, 0.0, flat, z - r * 0.72, z + r * 0.72, 0.04, "rubber")


def bus_wreck():
    """A school bus left where it stopped (conventional type, 9.2 x 2.5 x 2.8 m, solid): faded
    yellow with black rub rails, an arched ribbed roof with hatches and warning lamps, a tapered
    hood with fenders, grille and a hanging bumper, sash windows (some whole, some down, some
    smashed), two rows of green benches, the driver's seat and wheel, the folding door open on
    its steps, the stop arm out, the rear emergency door ajar, frame, axles, tank and exhaust
    underneath; three tires flat, the fourth corner on cinder blocks, rust on the sills, ivy over
    the back corner, glass on the ground. Front towards -z, door on +x."""
    # (roof top 2.80 m: the height of the bus it replaced, so its roof is no higher a perch)
    W, YS, YF, Y0, Y1, YR = 1.22, 0.52, 0.98, 1.72, 2.26, 2.80
    ZF, ZR = -2.35, 4.65              # cab front wall, rear wall
    ZA, ZB, WR = -3.45, 2.7, 0.5      # front and rear axle, wheel radius
    AY = 0.47                         # axle height (tires flat)
    rnd = random.Random(4100)

    # ---- body shell: the belt (floor to sill) and the arched roof, rounded at the back
    # (walls and a floor, not a block: the benches show through the windows and the doors)
    for sx in (-1, 1):
        z0 = ZF if sx < 0 else -1.45 - 0.055
        sec = [(sx * (W - 0.07), YF - 0.06), (sx * (W - 0.03), YF - 0.06), (sx * W, YF - 0.01), (sx * W, Y0 - 0.02), (sx * (W - 0.02), Y0), (sx * (W - 0.07), Y0)]
        loft("BeltWall", [(z0, sec), (ZR - 0.1, sec)], "bus_yellow")
        tb("RearCorner", (sx * (W - 0.1), YF - 0.06, ZR - 0.1), (sx * (W - 0.1), Y1 + 0.02, ZR - 0.1), 0.1, "bus_yellow", 12)
        rb("RearLower", min(sx * 0.36, sx * (W - 0.1)), max(sx * 0.36, sx * (W - 0.1)), YF - 0.06, Y0 - 0.02, ZR - 0.09, ZR, 0.02, "bus_yellow")
    rb("FloorPan", -W + 0.04, W - 0.04, YF - 0.07, YF, -1.45 - 0.05, ZR - 0.03, 0.01, "frame_hi")
    rb("FloorPanCab", -W + 0.04, 0.34, YF - 0.065, YF - 0.002, ZF + 0.0, -1.45 - 0.04, 0.01, "frame_hi")
    def arch(w, lift=0.0):
        return [(-w, Y1), (-w, Y1 + 0.2), (-w + 0.1, Y1 + 0.4), (-w + 0.38, Y1 + 0.52), (0.0, YR + lift), (w - 0.38, Y1 + 0.52), (w - 0.1, Y1 + 0.4), (w, Y1 + 0.2), (w, Y1)]
    loft("Roof", [(ZF - 0.16, arch(W - 0.12, -0.08)), (ZF, arch(W)), (ZR - 0.15, arch(W)), (ZR + 0.1, arch(W - 0.16, -0.1))], "bus_yellow")
    for k in range(9):   # roof ribs
        z = ZF + 0.55 + k * 0.78
        loft("RoofRib", [(z - 0.025, [(x * 1.012, Y1 + (y - Y1) * 1.03) for (x, y) in arch(W)[1:-1]]), (z + 0.025, [(x * 1.012, Y1 + (y - Y1) * 1.03) for (x, y) in arch(W)[1:-1]])], "bus_yellow")
    rb("RoofStripe", -0.5, 0.5, YR - 0.015, YR + 0.012, ZF + 0.3, ZR - 0.4, 0.01, "bus_roof")
    for (z, open_) in ((-0.4, True), (2.9, False)):
        rb("HatchCurb", -0.36, 0.36, YR - 0.01, YR + 0.07, z - 0.36, z + 0.36, 0.02, "frame_hi")
        if open_:
            bx("HatchLid", (0.0, YR + 0.2, z + 0.16), (0.37, 0.022, 0.37), "bus_roof", pitch=-32, r=0.02)
            tb("HatchStay", (0.3, YR + 0.07, z - 0.2), (0.3, YR + 0.33, z - 0.12), 0.012, "frame", 6)
        else:
            rb("HatchLid", -0.39, 0.39, YR + 0.07, YR + 0.115, z - 0.39, z + 0.39, 0.02, "bus_roof")
    # skirts below the floor, cut round the rear wheel arches and the door bay
    for sx in (-1, 1):
        zs0 = ZF + 0.02 if sx < 0 else -1.42
        for (n, z0, z1) in (("SkirtA", zs0, ZB - 0.66), ("SkirtB", ZB + 0.66, ZR - 0.14)):
            rb(n, min(sx * (W - 0.1), sx * (W - 0.012)), max(sx * (W - 0.1), sx * (W - 0.012)), YS, YF - 0.04, z0, z1, 0.02, "bus_yellow")
        arc_band("ArchLip", min(sx * (W - 0.11), sx * (W + 0.012)), max(sx * (W - 0.11), sx * (W + 0.012)), AY - 0.02, ZB, 0.6, 0.68, 4, 176, 9, "frame")
        for (zc, sg) in ((ZB - 0.66, 1), (ZB + 0.66, -1)):   # the corners between the arch and the skirt ends
            for i in range(3):   # a fan of wedges, each a hair thinner and overlapping the next: no shared planes
                t0, t1 = math.radians(90 + sg * (42 + i * 14)), math.radians(90 + sg * (42 + (i + 1) * 14))
                q = [(YF - 0.04, zc), (AY - 0.02 + 0.66 * math.sin(t0), ZB + 0.66 * math.cos(t0)), (AY - 0.02 + 0.66 * math.sin(t1), ZB + 0.66 * math.cos(t1))]
                _hull("ArchFill", [P((x, y, z)) for x in (sx * (W - 0.1), sx * (W - 0.012)) for (y, z) in q], "bus_yellow", False)
        rb("WheelWell", min(sx * 0.6, sx * (W - 0.1)), max(sx * 0.6, sx * (W - 0.1)), YF - 0.1, YF - 0.055, ZB - 0.7, ZB + 0.7, 0.01, "oil")
    # ---- window band: pillars, sash bars, panes (whole, dropped half way, smashed, gone)
    zs = [-1.45 + k * 0.76 for k in range(9)]        # eight passenger bays a side
    for sx in (-1, 1):
        cols = zs + ([ZF + 0.06] if sx < 0 else [])
        for z in cols:
            rb("Pillar", sx * W - 0.05, sx * W + 0.05, Y0 - 0.01, Y1 + 0.02, z - 0.055, z + 0.055, 0.03, "bus_yellow")
        bays = [(zs[k] + 0.055, zs[k + 1] - 0.055, k) for k in range(8)] + ([(ZF + 0.115, zs[0] - 0.055, 8)] if sx < 0 else [])
        for (z0, z1, k) in bays:
            zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
            state = ("whole", "down", "smash", "gone", "whole", "smash", "down", "gone", "whole")[(k * 2 + (1 if sx > 0 else 0)) % 9]
            bx("SashHead", (sx * (W - 0.012), Y1 - 0.02, zc), (0.02, 0.022, hz + 0.004), "frame")
            bx("SashSill", (sx * (W - 0.012), Y0 + 0.02, zc), (0.02, 0.022, hz + 0.004), "frame")
            if state != "gone":
                bx("SashBar", (sx * (W - 0.014), (Y0 + Y1) / 2, zc), (0.015, 0.016, hz + 0.004), "frame")
            if state == "whole":
                bx("Pane", (sx * (W - 0.014), (Y0 + Y1) / 2, zc), (0.004, (Y1 - Y0) / 2 - 0.04, hz), "city_glass")
            elif state == "down":    # the upper sash dropped: the top half open
                bx("Pane", (sx * (W - 0.014), Y0 + 0.19, zc), (0.004, 0.15, hz), "city_glass")
                bx("PaneDown", (sx * (W - 0.06), Y0 + 0.27, zc), (0.003, 0.16, hz - 0.012), "city_glass")
                bx("SashBarDown", (sx * (W - 0.06), Y0 + 0.44, zc), (0.006, 0.014, hz - 0.008), "frame")
            elif state == "smash":   # jagged teeth left in the lower frame
                xs = sx * (W - 0.02)
                for (f0, f1, h) in ((0.0, 0.42, 0.19), (0.36, 0.7, 0.1), (0.64, 1.0, 0.21)):
                    za, zb = z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1
                    _hull("Shard", [P((xs + dx, y, z)) for dx in (-0.005, 0.005) for (y, z) in ((Y0 + 0.04, za), (Y0 + 0.04, zb), (Y0 + 0.04 + h, za + (zb - za) * 0.3), (Y0 + 0.04 + h * 0.5, zb))], "city_glass", False)
        # rub rails, lettering band, reflectors, marker lamps
        zr0 = ZF + 0.02 if sx < 0 else -1.42
        for (y, hh) in ((1.08, 0.035), (1.36, 0.03), (1.6, 0.03)):
            bx("RubRail", (sx * (W + 0.008), y, (zr0 + ZR - 0.16) / 2), (0.014, hh, (ZR - 0.16 - zr0) / 2), "frame", r=0.012)
        for k in range(11):   # the district's name, in ink bars of uneven length
            if k in (4, 8):
                continue
            bx("Letter", (sx * (W + 0.0035), 1.48, -0.6 + k * 0.36), (0.0035, 0.06, 0.1 + 0.04 * ((k * 7) % 3)), "frame")
        for z in (zr0 + 0.25, ZR - 0.5):
            tb("Reflector", (sx * W, 0.78, z), (sx * (W + 0.014), 0.78, z), 0.05, "tank_band", 8)
        for z in (ZF + 0.5, 1.2, ZR - 0.4):
            rb("MarkerLamp", sx * (W - 0.02) - 0.03, sx * (W - 0.02) + 0.03, Y1 + 0.24, Y1 + 0.29, z - 0.06, z + 0.06, 0.015, "tank_band")
    # ---- front: windshield, pillars, header sign and warning lamps, wipers
    for x in (-W + 0.07, 0.0, W - 0.07):
        rb("APillar", x - 0.055, x + 0.055, Y0 - 0.01, Y1 + 0.02, ZF - 0.03, ZF + 0.07, 0.03, "bus_yellow")
    rb("Cowl", -W + 0.02, W - 0.02, YF - 0.04, Y0 + 0.03, ZF - 0.04, ZF + 0.06, 0.03, "bus_yellow")
    bx("Windshield", (-0.57, (Y0 + Y1) / 2 + 0.01, ZF + 0.012), (0.5, (Y1 - Y0) / 2 - 0.03, 0.006), "city_glass")
    for (x, y, rl, ln) in ((-0.75, 2.1, 35, 0.2), (-0.5, 2.0, -50, 0.16), (-0.62, 2.22, 80, 0.14), (-0.4, 2.18, 12, 0.12)):
        bx("Crack", (x, y, ZF + 0.0035), (ln, 0.006, 0.0025), "bus_roof", roll=rl)
    for (f0, f1, h) in ((0.0, 0.35, 0.3), (0.3, 0.62, 0.14), (0.58, 1.0, 0.22)):   # the right pane is smashed
        xa, xb = 0.07 + 1.0 * f0, 0.07 + 1.0 * f1
        _hull("Shard", [P((x, y, ZF + 0.012 + dz)) for dz in (-0.005, 0.005) for (x, y) in ((xa, Y0 + 0.04), (xb, Y0 + 0.04), (xa + (xb - xa) * 0.4, Y0 + 0.04 + h), (xb, Y0 + 0.04 + h * 0.4))], "city_glass", False)
    for x in (-0.85, -0.3):
        tb("Wiper", (x, Y0 + 0.05, ZF - 0.045), (x + 0.3, Y0 + 0.42, ZF - 0.02), 0.012, "frame", 6)
        tb("WiperPivot", (x, Y0 + 0.05, ZF - 0.06), (x, Y0 + 0.05, ZF - 0.03), 0.03, "frame_hi", 8)
    rb("HeaderSign", -0.62, 0.62, Y1 + 0.12, Y1 + 0.36, ZF - 0.2, ZF - 0.1, 0.03, "frame")
    for k in range(9):
        if k == 6:
            continue
        bx("HeaderInk", (-0.52 + k * 0.13, Y1 + 0.24, ZF - 0.203), (0.045, 0.07, 0.003), "bus_yellow")
    for (zz, sgn) in ((ZF - 0.19, -1), (ZR + 0.13, 1)):   # eight-way lamps: amber inside, red outside
        for sx in (-1, 1):
            for (x, mk) in ((0.76, "tank_band"), (0.98, "stop_red")):
                tb("WarnBezel", (sx * x, Y1 + 0.25, zz - sgn * 0.05), (sx * x, Y1 + 0.25, zz + sgn * 0.012), 0.095, "frame", 10)
                tb("WarnLamp", (sx * x, Y1 + 0.25, zz), (sx * x, Y1 + 0.25, zz + sgn * 0.03), 0.075, mk, 10)
    # ---- rear: wall, windows, the emergency door ajar, lamps, bumper, plate
    for (x0, x1) in ((-W + 0.1, -0.36), (0.36, W - 0.1)):
        rb("RearWall", x0, x1, Y0 - 0.02, Y1 + 0.02, ZR - 0.1, ZR, 0.03, "bus_yellow")
        bx("RearPane", ((x0 + x1) / 2, (Y0 + Y1) / 2, ZR + 0.004), ((x1 - x0) / 2 - 0.09, 0.24, 0.005), "city_glass" if x0 < 0 else "oil", r=0.004)
        bx("RearPaneRim", ((x0 + x1) / 2, (Y0 + Y1) / 2, ZR + 0.001), ((x1 - x0) / 2 - 0.06, 0.27, 0.004), "frame")
    rb("RearHeader", -0.36, 0.36, Y1 - 0.12, Y1 + 0.02, ZR - 0.1, ZR, 0.02, "bus_yellow")
    rb("RearSign", -0.55, 0.55, Y1 + 0.12, Y1 + 0.34, ZR + 0.02, ZR + 0.1, 0.03, "frame")
    for k in range(8):
        if k == 2:
            continue
        bx("RearInk", (-0.45 + k * 0.13, Y1 + 0.23, ZR + 0.103), (0.045, 0.065, 0.003), "bus_yellow")
    at((-0.34, 0.0, ZR), yaw=-38)    # the emergency door, hinged on its left edge, swung out
    rb("RearDoor", 0.0, 0.68, YF - 0.02, Y1 - 0.14, -0.02, 0.03, 0.015, "bus_yellow")
    bx("RearDoorPane", (0.34, 2.0, 0.034), (0.24, 0.24, 0.004), "city_glass")
    bx("RearDoorRim", (0.34, 2.0, 0.031), (0.27, 0.27, 0.003), "frame")
    bx("RearDoorPane", (0.34, 1.32, 0.034), (0.24, 0.16, 0.004), "city_glass")
    bx("RearDoorRim", (0.34, 1.32, 0.031), (0.27, 0.19, 0.003), "frame")
    tb("RearHandle", (0.56, 1.62, 0.03), (0.56, 1.62, 0.09), 0.018, "chrome", 6)
    tb("RearHandle", (0.56, 1.62, 0.09), (0.4, 1.62, 0.09), 0.014, "chrome", 6)
    for y in (1.2, 2.1):
        rb("RearHinge", -0.03, 0.05, y - 0.05, y + 0.05, -0.035, 0.045, 0.01, "frame")
    at()
    rb("RearSill", -0.36, 0.36, YF - 0.06, YF + 0.0, ZR - 0.12, ZR + 0.02, 0.01, "frame_hi")
    for sx in (-1, 1):
        for (y, mk, r) in ((1.5, "stop_red", 0.085), (1.28, "tank_band", 0.07), (1.08, "bus_roof", 0.06)):
            tb("TailBezel", (sx * 0.9, y, ZR - 0.01), (sx * 0.9, y, ZR + 0.014), r + 0.018, "frame", 10)
            tb("TailLamp", (sx * 0.9, y, ZR), (sx * 0.9, y, ZR + 0.035), r, mk, 10)
    rb("RearBumper", -W - 0.02, W + 0.02, 0.5, 0.72, ZR - 0.02, ZR + 0.16, 0.05, "frame")
    for sx in (-0.7, 0.7):
        rb("BumperIron", sx - 0.04, sx + 0.04, 0.56, 0.66, ZR - 0.3, ZR + 0.0, 0.01, "frame_hi")
    bx("Plate", (-0.6, 0.86, ZR + 0.006), (0.15, 0.075, 0.005), "bus_roof", roll=7, r=0.004)
    bx("PlateInk", (-0.6, 0.86, ZR + 0.0125), (0.1, 0.035, 0.002), "frame", roll=7)
    # ---- hood: tapered nose, fenders round the front wheels, grille, lamps, the bumper hanging
    def nose(w, y0, y1):
        return [(-w + 0.1, y0), (-w, y0 + 0.12), (-w, y1 - 0.2), (-w + 0.22, y1), (w - 0.22, y1), (w, y1 - 0.2), (w, y0 + 0.12), (w - 0.1, y0)]
    loft("Hood", [(ZF - 0.02, nose(0.97, 0.92, 1.74)), (-3.6, nose(0.9, 0.9, 1.62)), (-4.22, nose(0.8, 0.9, 1.46)), (-4.32, nose(0.72, 0.96, 1.36))], "bus_yellow")
    for sx in (-1, 1):
        bx("HoodSeam", (sx * 0.5, 1.672, -3.2), (0.006, 0.004, 0.78), "frame", pitch=-6.5)
        rb("HoodVent", min(sx * 0.93, sx * 0.975), max(sx * 0.93, sx * 0.975), 1.3, 1.5, -3.2, -2.6, 0.01, "frame")
        for k in range(4):
            bx("VentSlat", (sx * 0.978, 1.33 + k * 0.048, -2.9), (0.004, 0.012, 0.27), "bus_yellow")
        arc_band("Fender", min(sx * 0.7, sx * 1.2), max(sx * 0.7, sx * 1.2), AY, ZA, 0.6, 0.7, -12, 192, 10, "bus_yellow")
        arc_band("FenderLip", min(sx * 1.17, sx * 1.215), max(sx * 1.17, sx * 1.215), AY, ZA, 0.58, 0.72, -12, 192, 10, "frame")
        rb("FenderBrace", min(sx * 0.7, sx * 0.95), max(sx * 0.7, sx * 0.95), 1.05, 1.2, ZA - 0.5, ZA + 0.5, 0.03, "bus_yellow")
        rb("LampPod", sx * 0.97 - 0.17, sx * 0.97 + 0.17, 0.98, 1.26, -4.24, -3.98, 0.05, "bus_yellow")
        tb("Headlamp", (sx * 0.97, 1.12, -4.2), (sx * 0.97, 1.12, -4.262), 0.11, "chrome", 12)
        tb("HeadlampGlass", (sx * 0.97, 1.12, -4.262), (sx * 0.97, 1.12, -4.272), 0.088, "oil" if sx > 0 else "bus_roof", 12)
        rb("TurnLamp", sx * 0.97 - 0.07, sx * 0.97 + 0.07, 1.25, 1.315, -4.2, -4.06, 0.02, "tank_band")
        # cross-view mirror on a fender arm, the big mirror on the cab corner
        tb("MirrorArm", (sx * 1.05, 1.2, -4.0), (sx * 1.3, 1.9, -4.3), 0.016, "frame", 6)
        tb("MirrorArm", (sx * 1.05, 1.2, -3.6), (sx * 1.3, 1.9, -4.3), 0.016, "frame", 6)
        tb("CrossMirror", (sx * 1.3, 1.9, -4.36), (sx * 1.3, 1.9, -4.3), 0.13, "chrome", 10, r1=0.15)
        tb("MirrorArm", (sx * (W - 0.04), 2.3, ZF + 0.02), (sx * (W + 0.3), 2.25, ZF - 0.25), 0.016, "frame", 6)
        tb("MirrorArm", (sx * (W - 0.04), 1.75, ZF + 0.02), (sx * (W + 0.3), 1.8, ZF - 0.25), 0.016, "frame", 6)
        tb("MirrorArm", (sx * (W + 0.3), 1.75, ZF - 0.25), (sx * (W + 0.3), 2.3, ZF - 0.25), 0.014, "frame", 6)
        if sx < 0:
            bx("Mirror", (sx * (W + 0.3), 2.05, ZF - 0.27), (0.1, 0.19, 0.022), "chrome", yaw=sx * 12, r=0.015)
    rb("GrilleSurround", -0.6, 0.6, 0.98, 1.4, -4.36, -4.28, 0.04, "chrome")
    rb("Grille", -0.53, 0.53, 1.03, 1.35, -4.375, -4.32, 0.02, "oil")
    for k in range(6):
        bx("GrilleBar", (0.0, 1.06 + k * 0.052, -4.378), (0.52, 0.01, 0.005), "chrome")
    for k in range(7):
        bx("GrilleRib", (-0.45 + k * 0.15, 1.19, -4.3815), (0.008, 0.15, 0.004), "chrome")
    bx("Badge", (0.0, 1.47, -4.2), (0.12, 0.03, 0.012), "chrome", pitch=-22, r=0.008)
    bx("Bumper", (0.04, 0.6, -4.5), (1.2, 0.12, 0.06), "frame", yaw=4, roll=7, r=0.04)   # one end dropped
    for (sx, y) in ((-1, 0.69), (1, 0.52)):
        bx("BumperIron", (sx * 0.5, y, -4.36), (0.035, 0.04, 0.14), "frame_hi")
        tb("TowHook", (sx * 0.5, y - 0.1, -4.56), (sx * 0.5, y - 0.1, -4.44), 0.03, "frame_hi", 6)
    bx("FrontPlate", (0.04, 0.6, -4.566), (0.15, 0.07, 0.004), "bus_roof", roll=7, r=0.004)
    # ---- inside: floor, benches, the driver's place, the door well and steps
    rb("AisleMat", -0.2, 0.2, YF - 0.005, YF + 0.012, ZF + 0.5, ZR - 0.15, 0.004, "rubber")
    for k in range(8):
        z = -1.07 + k * 0.76
        for sx in (-1, 1):
            if sx > 0 and k == 0:
                continue
            x0, x1 = (0.24, W - 0.09) if sx > 0 else (-W + 0.09, -0.24)
            torn = (k, sx) in ((2, 1), (5, -1))
            rb("SeatCushion", x0, x1, YF + 0.36, YF + 0.5, z - 0.4, z + 0.02, 0.05, "seat_green")
            bx("SeatBack", ((x0 + x1) / 2, YF + 0.78, z + 0.08), ((x1 - x0) / 2, 0.36, 0.05), "seat_green", pitch=5, r=0.045)
            bx("SeatBackPan", ((x0 + x1) / 2, YF + 0.74, z + 0.137), ((x1 - x0) / 2 - 0.03, 0.3, 0.006), "frame_hi", pitch=5)
            for x in (x0 + 0.06, x1 - 0.06):
                tb("SeatLeg", (x, YF, z - 0.2), (x, YF + 0.37, z - 0.2), 0.02, "frame", 6)
            tb("SeatRail", (x0 + 0.06, YF + 0.3, z - 0.2), (x1 - 0.06, YF + 0.3, z - 0.2), 0.016, "frame", 6)
            if torn:
                bx("SeatFoam", ((x0 + x1) / 2 + 0.1, YF + 0.505, z - 0.2), (0.16, 0.012, 0.1), "card", yaw=20, r=0.008)
    # the driver's seat, wheel, dash, the stanchion and rail by the door
    rb("DriverBase", -0.86, -0.42, YF, YF + 0.34, ZF + 0.72, ZF + 1.12, 0.03, "frame")
    rb("DriverCushion", -0.9, -0.38, YF + 0.34, YF + 0.47, ZF + 0.62, ZF + 1.14, 0.05, "seat_green")
    bx("DriverBack", (-0.64, YF + 0.86, ZF + 1.16), (0.25, 0.42, 0.05), "seat_green", pitch=8, r=0.045)
    rb("Dash", -W + 0.08, 0.1, Y0 - 0.34, Y0 - 0.04, ZF + 0.06, ZF + 0.42, 0.06, "frame")
    rb("DashCluster", -0.86, -0.42, Y0 - 0.06, Y0 + 0.05, ZF + 0.2, ZF + 0.4, 0.03, "frame_hi")
    tb("SteerColumn", (-0.64, Y0 - 0.2, ZF + 0.36), (-0.64, Y0 + 0.02, ZF + 0.6), 0.03, "frame", 8)
    for i in range(12):   # the wheel rim, tilted towards the driver
        t0, t1 = math.radians(i * 30), math.radians(i * 30 + 31)
        q = lambda t: (-0.64 + 0.22 * math.cos(t), Y0 + 0.02 + 0.22 * math.sin(t) * 0.75, ZF + 0.6 - 0.22 * math.sin(t) * 0.66)
        tb("SteerRim", q(t0), q(t1), 0.018, "frame", 6)
    for t in (math.radians(90), math.radians(210), math.radians(330)):
        tb("SteerSpoke", (-0.64, Y0 + 0.02, ZF + 0.6), (-0.64 + 0.22 * math.cos(t), Y0 + 0.02 + 0.22 * math.sin(t) * 0.75, ZF + 0.6 - 0.22 * math.sin(t) * 0.66), 0.012, "frame_hi", 6)
    tb("GearStick", (-0.25, YF, ZF + 0.6), (-0.2, YF + 0.55, ZF + 0.52), 0.014, "frame", 6)
    tb("GearKnob", (-0.2, YF + 0.55, ZF + 0.52), (-0.197, YF + 0.6, ZF + 0.515), 0.03, "frame_hi", 8)
    tb("Stanchion", (0.32, YF, zs[0] + 0.02), (0.32, Y1 + 0.3, zs[0] + 0.02), 0.02, "chrome", 8)
    tb("GrabRail", (0.32, YF + 0.95, zs[0] + 0.02), (W - 0.1, YF + 0.95, zs[0] + 0.02), 0.018, "chrome", 8)
    rb("DoorWell", 0.34, W - 0.02, YS + 0.02, YF - 0.02, ZF + 0.07, zs[0] - 0.06, 0.02, "frame_hi")
    for k in range(2):
        e = 0.03 * k
        rb("Step", 0.36 + 0.3 * k, W - 0.03 - e, YS + 0.04 + 0.0, YS + 0.2 + 0.2 * k, ZF + 0.09 + e, zs[0] - 0.08 - e, 0.015, "frame")
        bx("StepTread", (0.36 + 0.3 * k + (W - 0.39 - e - 0.3 * k) / 2, YS + 0.2 + 0.2 * k + 0.004, (ZF + zs[0]) / 2), ((W - 0.39 - e - 0.3 * k) / 2 - 0.03, 0.004, (zs[0] - ZF) / 2 - 0.14 - e), "rubber")
    rb("DoorHeader", W - 0.07, W + 0.03, Y1 - 0.08, Y1 + 0.02, ZF + 0.06, zs[0] - 0.05, 0.02, "bus_yellow")
    for (zh, yw) in ((ZF + 0.08, 72), (zs[0] - 0.07, -64)):   # the two folding leaves, swung out
        at((W, 0.0, zh), yaw=yw)
        zz = 0.2 if yw > 0 else -0.2
        bx("DoorLeaf", (0.0, (YS + Y1) / 2 - 0.02, zz), (0.022, (Y1 - YS) / 2 - 0.07, 0.2), "bus_yellow", r=0.015)
        bx("DoorLeafPane", (0.0, 1.95, zz), (0.03, 0.3, 0.14), "city_glass")
        bx("DoorLeafPane", (0.0, 1.05, zz), (0.031, 0.3, 0.13), "city_glass" if yw > 0 else "oil")
        bx("DoorLeafSeal", (0.0, (YS + Y1) / 2 - 0.02, zz * 2 - math.copysign(0.004, zz)), (0.034, (Y1 - YS) / 2 - 0.08, 0.012), "rubber")
        at()
    # the stop arm, swung out on the driver's side under the driver's window
    tb("StopArmPivot", (-W - 0.0, 1.48, ZF + 0.6), (-W - 0.06, 1.48, ZF + 0.6), 0.05, "frame", 8)
    bx("StopArmBar", (-W - 0.26, 1.48, ZF + 0.6), (0.22, 0.03, 0.012), "frame")
    tb("StopSign", (-W - 0.52, 1.48, ZF + 0.58), (-W - 0.52, 1.48, ZF + 0.62), 0.25, "stop_red", 8)
    tb("StopBorder", (-W - 0.52, 1.48, ZF + 0.572), (-W - 0.52, 1.48, ZF + 0.58), 0.22, "bus_roof", 8)
    tb("StopFace", (-W - 0.52, 1.48, ZF + 0.566), (-W - 0.52, 1.48, ZF + 0.572), 0.2, "stop_red", 8)
    bx("StopInk", (-W - 0.52, 1.48, ZF + 0.563), (0.14, 0.045, 0.003), "bus_roof")
    for y in (1.68, 1.28):
        tb("StopLamp", (-W - 0.52, y, ZF + 0.56), (-W - 0.52, y, ZF + 0.572), 0.035, "tank_band", 8)
    # ---- underneath: frame rails, axles, springs, driveshaft, tank, exhaust, battery box, mudflaps
    for sx in (-0.45, 0.45):
        rb("FrameRail", sx - 0.05, sx + 0.05, 0.62, 0.84, -4.3, ZR - 0.05, 0.015, "frame")
        for (zc, ln) in ((ZA, 0.6), (ZB, 0.75)):
            bx("LeafSpring", (sx * 1.35, AY + 0.1, zc), (0.04, 0.035, ln), "frame_hi", r=0.01)
            for dz in (-ln + 0.05, ln - 0.05):
                bx("SpringHanger", (sx * 1.35, 0.62, zc + dz), (0.03, 0.09, 0.04), "frame")
            rb("SpringPad", sx * 1.35 - 0.06, sx * 1.35 + 0.06, AY + 0.0, AY + 0.07, zc - 0.09, zc + 0.09, 0.01, "frame")
    for z in (-3.9, -2.6, -0.8, 1.0, 3.7):
        rb("CrossMember", -0.46, 0.46, 0.66, 0.78, z - 0.04, z + 0.04, 0.01, "frame_hi")
    for z in (-1.6, 0.2, 1.8, 3.6):
        rb("FloorJoist", -W + 0.12, W - 0.12, 0.84, 0.925, z - 0.03, z + 0.03, 0.01, "frame")
    tb("AxleFront", (-1.0, AY, ZA), (0.86, AY, ZA), 0.06, "frame", 8)
    tb("AxleRear", (-0.74, AY, ZB), (0.74, AY, ZB), 0.075, "frame", 8)
    _hull("Diff", [P(q) for q in ring_pts((0.0, AY, ZB - 0.26), (0.0, AY, ZB + 0.2), 0.12, 0.2, 10) + ring_pts((0.0, AY, ZB + 0.2), (0.0, AY, ZB + 0.24), 0.2, 0.1, 10)], "frame_hi", False)
    tb("DriveShaft", (0.0, 0.62, -2.2), (0.0, AY + 0.02, ZB - 0.26), 0.04, "frame_hi", 8)
    rb("Gearbox", -0.2, 0.2, 0.5, 0.86, -2.9, -2.2, 0.06, "frame_hi")
    rb("OilPan", -0.24, 0.24, 0.44, 0.9, -4.0, -2.9, 0.08, "frame")
    drum("FuelTank", (-0.86, 0.66, 0.2), (-0.86, 0.66, 1.5), 0.2, "frame_hi", n=12, dome=0.08)
    for z in (0.45, 1.25):
        tb("TankStrap", (-0.86, 0.86, z), (-0.86, 0.455, z), 0.025, "frame", 6)
    tb("Exhaust", (0.3, 0.6, -2.8), (0.3, 0.58, 1.6), 0.045, "rust", 8)
    drum("Muffler", (0.3, 0.58, 0.3), (0.3, 0.58, 1.3), 0.11, "rust", n=10, dome=0.06)
    tb("Exhaust", (0.3, 0.58, 1.6), (0.75, 0.6, 3.6), 0.045, "rust", 8)
    tb("TailPipe", (0.75, 0.6, 3.6), (0.78, 0.56, ZR + 0.1), 0.045, "rust", 8)
    rb("BatteryBox", 0.62, W - 0.13, 0.56, 0.92, -1.2, -0.5, 0.02, "frame")
    for sx in (-1, 1):
        bx("Mudflap", (sx * 0.92, 0.42, ZB + 0.72), (0.2, 0.26, 0.012), "rubber", pitch=4)
        bx("MudflapBar", (sx * 0.92, 0.7, ZB + 0.72), (0.21, 0.025, 0.02), "frame")
    # ---- wheels: three flat, the front right gone (its hub on cinder blocks, the tire lying by)
    wheel_full("WheelFL", -0.82, AY, ZA, -0.3, WR, flat=0.1)
    for sx in (-1, 1):
        wheel_full("WheelRO", sx * 0.86, AY, ZB, sx * 0.28, WR, flat=0.1)
        wheel_full("WheelRI", sx * 0.52, AY, ZB, sx * 0.28, WR, flat=0.1)
    tb("BrakeDrum", (0.86, AY, ZA), (1.0, AY, ZA), 0.21, "rust", 12)
    tb("HubStub", (1.0, AY, ZA), (1.08, AY, ZA), 0.09, "frame_hi", 8)
    for i in range(8):
        t = math.radians(i * 45)
        tb("Stud", (1.0, AY + 0.15 * math.sin(t), ZA + 0.15 * math.cos(t)), (1.05, AY + 0.15 * math.sin(t), ZA + 0.15 * math.cos(t)), 0.012, "chrome", 5)
    for (y, yw) in ((0.07, 8), (0.21, -84)):
        for dz in (-0.11, 0.11):
            bx("Cinder", (0.5 + (0.0 if yw > 0 else dz), y, ZA + (dz if yw > 0 else 0.0)), (0.2, 0.07, 0.1), "deck", yaw=yw, r=0.01)
    bx("CinderPost", (0.5, 0.33, ZA), (0.1, 0.05, 0.1), "card", yaw=20, r=0.008)
    # ---- wear: rust on the sills, seams and roof, dents, flaked paint
    rust_spots(4101, 18, lambda r: ((r.choice((-W - 0.002, W + 0.002)), r.uniform(0.58, 0.9), r.uniform(-1.2, 4.3)), (0.003, r.uniform(0.04, 0.12), r.uniform(0.08, 0.3)), 0, 0, 0))
    rust_spots(4102, 8, lambda r: ((r.uniform(-0.3, 0.3), YR + 0.013, r.uniform(0.3, 2.3)), (r.uniform(0.06, 0.16), 0.002, r.uniform(0.08, 0.2)), r.uniform(0, 90), 0, 0), mk="rust")
    rust_spots(4104, 6, lambda r: ((r.uniform(-0.9, 0.9), r.uniform(0.57, 0.65), ZR + 0.162), (r.uniform(0.05, 0.14), r.uniform(0.02, 0.04), 0.002), 0, 0, 0))
    # ---- round it: ivy over the back corner, weeds, glass, the lost tire, a traffic-worn shoe
    leaves((-1.0, 2.75, 4.1), 0.5, 4110, n=6, squash=0.55)
    leaves((-1.3, 1.6, 4.35), 0.42, 4111, n=5, squash=0.9)
    leaves((-1.24, 0.5, 4.5), 0.45, 4112, n=5, squash=0.8)
    for (x, z, sd) in ((-1.4, 2.6, 1), (1.36, 3.4, 2), (-1.4, -3.3, 3), (0.4, -4.75, 4), (1.5, -0.4, 5), (-1.36, 0.6, 6), (0.9, 4.95, 7), (0.2, 1.2, 8)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4120 + sd)
    for k in range(14):
        ob("GlassBit", (rnd.choice((-1.5, 1.55)) + rnd.uniform(-0.2, 0.2), 0.02, rnd.uniform(-2.2, 4.0)), (rnd.uniform(0.02, 0.05), 0.02, rnd.uniform(0.015, 0.04)), "city_glass", yaw=rnd.uniform(0, 180))
    lathe("TireLoose", [(0.0, 0.03), (0.26, 0.0), (0.42, 0.0), (0.5, 0.07), (0.5, 0.21), (0.42, 0.28), (0.26, 0.28), (0.0, 0.25)], "rubber", 16, c=(1.85, -3.2))
    lathe("TireLooseRim", [(0.0, 0.26), (0.3, 0.26), (0.3, 0.29), (0.0, 0.29)], "bus_roof", 14, c=(1.85, -3.2))
    lathe("TireLooseHub", [(0.0, 0.29), (0.12, 0.29), (0.09, 0.34), (0.0, 0.34)], "frame_hi", 10, c=(1.85, -3.2))
    col_parts([box_pts(-W, W, 0.3, YR, ZF, ZR + 0.1), box_pts(-1.0, 1.0, 0.3, 1.72, -4.5, ZF),
               box_pts(-1.15, 1.15, 0.0, 0.5, ZB - 0.5, ZB + 0.5), box_pts(-1.15, 1.15, 0.0, 0.5, ZA - 0.5, ZA + 0.5)])


def tanker_wreck():
    """A fuel tanker jackknifed and rolled (11 x 4.6 x 2.6 m, solid): the tank on its side, belly
    frame and bogie wheels in the air, manhole domes and the catwalk rail facing the road, a seam
    burst and a black spill dried on the ground, hazard diamonds, the red cab still on its wheels
    at an angle with a crumpled corner and the door open."""
    Y, R = 1.22, 1.2
    drum("Tank", (0.0, Y, -1.6), (0.0, Y, 4.6), R, "tank_white", 18, dome=0.3)
    for (z, w, mk) in ((0.2, 0.34, "tank_band"), (0.75, 0.1, "tank_band"), (3.6, 0.12, "frame_hi"), (-1.0, 0.12, "frame_hi")):
        tb("Band", (0.0, Y, z - w), (0.0, Y, z + w), R + 0.012, mk, 18)
    # the top of the tank (now facing +x): manhole domes, a catwalk rail, the ladder at the back
    for z in (-0.6, 1.5, 3.4):
        tb("Manhole", (R - 0.06, Y, z), (R + 0.2, Y, z), 0.3, "frame_hi", 12)
        tb("ManholeLid", (R + 0.2, Y, z), (R + 0.26, Y, z), 0.33, "tank_white" if z != 1.5 else "rust", 12)
        bx("LidClamp", (R + 0.27, Y, z), (0.02, 0.03, 0.3), "frame")
    for sy in (-0.45, 0.45):
        tb("CatRail", (R + 0.3, Y + sy, -1.2), (R + 0.3, Y + sy, 4.0), 0.022, "frame", 6)
        for z in (-1.2, 0.45, 2.45, 4.0):
            tb("CatPost", (R * 0.92, Y + sy, z), (R + 0.3, Y + sy, z), 0.02, "frame", 6)
    for sy in (-0.22, 0.22):
        tb("LadderRail", (0.2, Y + sy, 4.86), (R + 0.3, Y + sy, 4.86), 0.02, "frame", 6)
    for k in range(4):
        tb("Rung", (0.4 + k * 0.3, Y - 0.22, 4.86), (0.4 + k * 0.3, Y + 0.22, 4.86), 0.014, "frame", 6)
    tb("LadderFoot", (0.2, Y - 0.22, 4.86), (0.2, Y + 0.22, 4.86), 0.03, "frame", 6)
    # the belly (now facing -x): frame rails, the bogie with its wheels in the air, landing legs
    for sy in (-0.42, 0.42):
        rb("Rail", -R - 0.16, -R * 0.86, Y + sy - 0.07, Y + sy + 0.07, -1.3, 4.4, 0.02, "frame")
    for z in (2.7, 3.75):
        tb("Axle", (-R - 0.42, 0.24, z), (-R - 0.42, 2.26, z), 0.07, "frame", 8)
        bx("Hanger", (-R - 0.3, Y, z), (0.15, 0.5, 0.09), "frame_hi", r=0.02)
        for (y0, y1) in ((0.0, 0.3), (0.34, 0.64), (1.8, 2.1), (2.14, 2.44)):
            tb("BogieWheel", (-R - 0.42, y0, z), (-R - 0.42, y1, z), 0.5, "rubber", 14)
        tb("BogieHub", (-R - 0.42, 2.44, z), (-R - 0.42, 2.47, z), 0.24, "frame_hi", 10)
    rb("Mudflap", -R - 0.95, -R - 0.14, 1.66, 2.4, 4.22, 4.26, 0.01, "rubber")
    for sy in (-0.42, 0.42):
        tb("LandingLeg", (-R - 0.14, Y + sy, -0.7), (-R - 0.85, Y + sy, -0.7), 0.05, "frame_hi", 8)
        bx("LandingFoot", (-R - 0.87, Y + sy, -0.7), (0.02, 0.1, 0.1), "frame")
    tb("LandingBrace", (-R - 0.6, Y - 0.42, -0.7), (-R - 0.6, Y + 0.42, -0.7), 0.025, "frame", 6)
    rb("Kingpin", -R - 0.14, -R * 0.9, Y - 0.4, Y + 0.4, -1.75, -1.1, 0.03, "frame_hi")
    # hazard diamonds, the outlet valves, the burst seam and the spill
    for (c, yw) in (((0.0, Y, 4.925), 0), ((-0.2, 2.428, 2.1), 90)):
        if yw == 0:
            bx("Placard", c, (0.2, 0.2, 0.006), "placard", roll=45)
            bx("PlacardInk", (c[0], c[1], c[2] + 0.007), (0.1, 0.035, 0.002), "oil")
        else:
            bx("Placard", c, (0.2, 0.006, 0.2), "placard", yaw=45)
            bx("PlacardInk", (c[0], c[1] + 0.007, c[2]), (0.035, 0.002, 0.1), "oil")
    for k in range(3):
        tb("Outlet", (-R * 0.7, 0.38, 0.9 + k * 0.5), (-R - 0.3, 0.38, 0.9 + k * 0.5), 0.07, "chrome", 8)
        tb("OutletCap", (-R - 0.3, 0.38, 0.9 + k * 0.5), (-R - 0.34, 0.38, 0.9 + k * 0.5), 0.09, "stop_red", 8)
    bx("Seam", (0.72, 0.3, 2.3), (0.02, 0.012, 0.55), "oil", roll=-52)
    bx("SeamLip", (0.78, 0.36, 2.3), (0.05, 0.01, 0.5), "frame_hi", roll=-38)
    lathe("Spill", [(1.5, 0.0), (1.44, 0.03), (1.1, 0.045)], "oil", 22, c=(1.35, 2.5))
    lathe("Spill", [(0.8, 0.0), (0.75, 0.03), (0.5, 0.045)], "oil", 16, c=(2.4, 3.6))
    lathe("Spill", [(0.55, 0.0), (0.51, 0.03), (0.3, 0.045)], "oil", 14, c=(0.9, 0.9))
    rust_spots(4201, 8, lambda r: ((r.uniform(-0.25, 0.25), Y + R + 0.004, r.uniform(-1.2, 4.2)), (r.uniform(0.1, 0.22), 0.004, r.uniform(0.15, 0.4)), 0, 0, 0))
    rust_spots(4202, 6, lambda r: ((0.855, Y + 0.855, r.uniform(-1.2, 4.2)), (0.004, r.uniform(0.1, 0.25), r.uniform(0.12, 0.3)), 0, 0, 45))
    # the cab, still upright, turned across the road
    at((-1.1, 0.0, -3.6), yaw=52.0)
    R_, G_ = "cab_red", "city_glass"
    # chassis: rails, cross members, axles, the drive shaft
    for sx in (-1, 1):
        rb("ChassisRail", sx * 0.42 - 0.05, sx * 0.42 + 0.05, 0.5, 0.7, -2.8, 1.78, 0.015, "frame")
    for z in (-2.5, -0.9, 0.6, 1.7):
        rb("CrossMember", -0.42, 0.42, 0.54, 0.66, z - 0.05, z + 0.05, 0.012, "frame")
    tb("FrontAxle", (-0.9, 0.48, -2.1), (0.9, 0.48, -2.1), 0.06, "frame", 8)
    tb("RearAxle", (-0.6, 0.48, 1.2), (0.6, 0.48, 1.2), 0.08, "frame", 8)
    tb("Diff", (0.0, 0.48, 0.98), (0.0, 0.48, 1.36), 0.14, "frame", 10, r1=0.2)
    tb("DriveShaft", (0.0, 0.56, -0.6), (0.0, 0.5, 1.05), 0.045, "frame_hi", 8)
    for sx in (-1, 1):
        wheel_full("CabWheelF", sx * 0.76, 0.48, -2.1, sx * 0.34, 0.48, flat=0.07 if sx < 0 else 0.0, hub="chrome")
        tb("CabWheelInner", (sx * 0.5, 0.48, 1.2), (sx * 0.78, 0.48, 1.2), 0.47, "rubber", 16)
        wheel_full("CabWheelR", sx * 0.81, 0.48, 1.2, sx * 0.3, 0.48, flat=0.07, hub="chrome")
        x0, x1 = sorted((sx * 0.72, sx * 1.14))
        arc_band("Fender", x0, x1, 0.48, -2.1, 0.55, 0.62, 8, 172, 8, R_)
        x0, x1 = sorted((sx * 0.47, sx * 1.14))
        arc_band("RearFender", x0, x1, 0.48, 1.2, 0.55, 0.6, 25, 155, 6, "frame")
        tb("RearFenderStay", (sx * 0.47, 0.72, 1.2), (sx * 0.47, 1.06, 1.2), 0.025, "frame", 6)
    # the hood: louvered sides, a chrome spine, the grille shell with its bars, lamps in pods
    rb("Bonnet", -0.74, 0.74, 0.72, 1.62, -2.72, -1.5, 0.18, R_)
    bx("BonnetSpine", (0.0, 1.622, -2.1), (0.035, 0.012, 0.55), "chrome", r=0.008)
    rb("GrilleShell", -0.56, 0.56, 0.78, 1.6, -2.83, -2.68, 0.06, "chrome")
    bx("GrilleBack", (0.0, 1.19, -2.838), (0.46, 0.33, 0.006), "oil")
    for k in range(9):
        tb("GrilleBar", (-0.4 + k * 0.1, 0.87, -2.853), (-0.4 + k * 0.1, 1.51, -2.853), 0.016, "chrome", 5)
    rb("Badge", -0.13, 0.13, 1.5, 1.585, -2.868, -2.82, 0.012, R_)
    bx("BadgeBar", (0.0, 1.5425, -2.8765), (0.09, 0.012, 0.0015), "chrome")
    for sx in (-1, 1):
        for k in range(5):
            bx("Louver", (sx * 0.742, 1.2, -2.45 + k * 0.17), (0.01, 0.17, 0.03), "oil")
        bx("LampStalk", (sx * 0.9, 1.0, -2.56), (0.06, 0.1, 0.07), R_, r=0.02)
        tb("LampPod", (sx * 0.9, 1.14, -2.45), (sx * 0.9, 1.14, -2.74), 0.14, R_, 10, )
        tb("LampBezel", (sx * 0.9, 1.14, -2.73), (sx * 0.9, 1.14, -2.77), 0.155, "chrome", 10)
        tb("LampLens", (sx * 0.9, 1.14, -2.765), (sx * 0.9, 1.14, -2.785), 0.115, "tank_white" if sx > 0 else "oil", 10)
        tb("TurnLamp", (sx * 0.95, 1.08, -2.1), (sx * 0.95, 1.15, -2.1), 0.045, "placard", 8)
        bx("BumperBracket", (sx * 0.42, 0.55, -2.84), (0.05, 0.07, 0.09), "frame")
    bx("CabBumper", (0.0, 0.5, -2.93), (1.18, 0.15, 0.06), "chrome", yaw=-4, roll=-6, r=0.04)
    bx("NumberPlate", (0.0, 0.5, -2.995), (0.17, 0.08, 0.004), "tank_white", yaw=-4, roll=-6)
    bx("NumberPlateInk", (0.0, 0.5, -3.0055), (0.12, 0.03, 0.0015), "oil", yaw=-4, roll=-6)
    # the cab: body, cowl, pillars, roof with visor, marker lamps and horns
    rb("CabLower", -1.12, 1.12, 0.62, 1.62, -1.58, 0.28, 0.1, R_)
    rb("Cowl", -1.0, 1.0, 1.5, 1.66, -1.68, -1.4, 0.05, R_)
    for sx in (-1, 1):
        tb("PillarA", (sx * 1.04, 1.56, -1.5), (sx * 0.99, 2.36, -1.34), 0.055, R_, 6)
        tb("PillarB", (sx * 1.06, 1.56, -0.3), (sx * 1.02, 2.36, -0.3), 0.055, R_, 6)
        tb("Horn", (sx * 0.35, 2.57, -0.95), (sx * 0.35, 2.57, -1.45), 0.03, "chrome", 8, r1=0.075)
        bx("HornFoot", (sx * 0.35, 2.52, -1.02), (0.03, 0.035, 0.05), "chrome")
    tb("ScreenPost", (0.0, 1.6, -1.53), (0.0, 2.36, -1.37), 0.03, R_, 6)
    rb("CabBack", -1.1, 1.1, 1.55, 2.4, 0.1, 0.28, 0.05, R_)
    rb("Roof", -1.08, 1.08, 2.3, 2.5, -1.5, 0.28, 0.09, R_)
    rb("Visor", -1.0, 1.0, 2.25, 2.33, -1.74, -1.4, 0.03, R_)
    for k in range(5):
        tb("MarkerLamp", (-0.6 + k * 0.3, 2.49, -1.3), (-0.6 + k * 0.3, 2.55, -1.3), 0.045, "placard", 8)
    tb("Antenna", (0.92, 2.48, 0.1), (1.02, 3.25, 0.22), 0.008, "frame", 4)
    # glass: the split windscreen (the driver's half starred), the left side window
    def screen_z(y):
        return -1.535 + (y - 1.64) * 0.2424
    for (xa, xb) in ((-0.97, -0.035), (0.035, 0.97)):
        _hull("CabScreen", [P((x, y, screen_z(y) + dz)) for x in (xa, xb) for y in (1.64, 2.3) for dz in (-0.006, 0.006)], G_, False)
    for (dx, dy) in ((0.28, 0.14), (-0.22, 0.2), (0.3, -0.16), (-0.16, -0.2), (0.02, 0.26)):
        tb("ScreenCrack", (-0.5, 1.96, screen_z(1.96) - 0.014), (-0.5 + dx, 1.96 + dy, screen_z(1.96 + dy) - 0.014), 0.005, "tank_white", 4)
    tb("Wiper", (0.5, 1.66, screen_z(1.66) - 0.02), (0.15, 1.95, screen_z(1.95) - 0.02), 0.01, "frame", 4)
    tb("Wiper", (-0.5, 1.66, screen_z(1.66) - 0.02), (-0.85, 1.9, screen_z(1.9) - 0.02), 0.01, "frame", 4)
    _hull("SideGlass", [P((x + dx, y, z)) for (x, y, z) in ((-1.05, 1.64, -1.44), (-1.065, 1.64, -0.36), (-1.0, 2.3, -1.3), (-1.03, 2.3, -0.36)) for dx in (-0.005, 0.005)], G_, False)
    # the left door, shut: its skin, handle, the mirror on its arms; the step and fuel tank under it
    rb("DoorSkin", -1.136, -1.1, 0.72, 1.6, -1.42, -0.38, 0.014, R_)
    rb("DoorHandle", -1.16, -1.13, 1.38, 1.43, -0.6, -0.46, 0.008, "chrome")
    for (y, y2) in ((1.72, 1.78), (2.2, 2.14)):
        tb("MirrorArm", (-1.08, y, -1.4), (-1.42, y2, -1.47), 0.014, "chrome", 5)
    rb("Mirror", -1.5, -1.32, 1.72, 2.2, -1.49, -1.44, 0.015, "chrome")
    bx("MirrorGlass", (-1.41, 1.96, -1.4315), (0.07, 0.21, 0.0015), "tank_white")
    for sx in (-1, 1):
        tb("FuelTank", (sx * 0.88, 0.72, -1.2), (sx * 0.88, 0.72, -0.1), 0.3, "chrome", 14)
        for z in (-0.98, -0.32):
            tb("TankStrap", (sx * 0.88, 0.72, z - 0.03), (sx * 0.88, 0.72, z + 0.03), 0.309, "frame", 14)
        tb("TankCap", (sx * 0.98, 1.0, -0.65), (sx * 1.0, 1.06, -0.65), 0.05, "frame_hi", 8)
        x0, x1 = sorted((sx * 0.86, sx * 1.2))
        rb("CabStep", x0, x1, 0.98, 1.025, -1.15, -0.15, 0.01, "frame_hi")
        for k in range(5):
            bx("StepTread", ((x0 + x1) / 2, 1.031, -1.05 + k * 0.2), (0.15, 0.006, 0.02), "frame")
    # the right door: open on its front hinge, the window broken out of its frame
    hx, hz = 1.125, -1.42
    dd, nn = Vector((0.94, 0.0, 0.342)), Vector((-0.342, 0.0, 0.94))
    def dpt(u, y, t):
        return P((hx + dd.x * u + nn.x * t, y, hz + dd.z * u + nn.z * t))
    def dbox(base, u0, u1, y0, y1, t0, t1, mk):
        return _hull(base, [dpt(u, y, t) for u in (u0, u1) for y in (y0, y1) for t in (t0, t1)], mk, False)
    rb("DoorHole", 1.1, 1.132, 0.74, 1.6, -1.4, -0.4, 0.01, "oil")
    dbox("CabDoor", 0.0, 1.04, 0.72, 1.6, -0.03, 0.03, R_)
    dbox("CabDoorTrim", 0.06, 0.98, 0.78, 1.54, 0.03, 0.045, "frame")
    dbox("CabDoorArmrest", 0.3, 0.8, 1.2, 1.27, 0.045, 0.1, "seat_green")
    dbox("CabDoorHandle", 0.8, 0.94, 1.38, 1.43, -0.06, -0.03, "chrome")
    dbox("CabDoorFrame", 0.0, 1.04, 2.22, 2.3, -0.025, 0.025, R_)
    dbox("CabDoorFrame", 0.0, 0.07, 1.58, 2.24, -0.025, 0.025, R_)
    dbox("CabDoorFrame", 0.97, 1.04, 1.58, 2.24, -0.025, 0.025, R_)
    _hull("CabDoorGlass", [dpt(u, y, t) for (u, y) in ((0.07, 1.6), (0.97, 1.6), (0.07, 1.92), (0.5, 1.7), (0.97, 1.76)) for t in (-0.005, 0.005)], G_, False)
    for sy in (0.9, 1.5):
        tb("DoorHinge", (hx, sy - 0.05, hz), (hx, sy + 0.05, hz), 0.025, "frame", 6)
    # inside: floor mat, dash, steering wheel on its column, two seats, the gear stick
    rb("CabFloor", -0.98, 0.98, 1.6, 1.635, -1.2, 0.1, 0.01, "oil")
    rb("Dash", -1.0, 1.0, 1.5, 1.74, -1.46, -1.2, 0.05, "frame")
    rb("DashBinnacle", -0.72, -0.28, 1.7, 1.8, -1.42, -1.24, 0.03, "frame")
    tb("SteerColumn", (-0.5, 1.62, -1.28), (-0.5, 1.8, -0.98), 0.028, "frame", 6)
    C_, v_ = Vector((-0.5, 1.8, -0.98)), Vector((0.0, 0.857, -0.514))
    ring = [C_ + 0.19 * (Vector((1, 0, 0)) * math.cos(2 * math.pi * k / 10) + v_ * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    for k in range(10):
        tb("SteerWheel", tuple(ring[k]), tuple(ring[(k + 1) % 10]), 0.017, "frame", 5)
    for k in (0, 3, 7):
        tb("SteerSpoke", tuple(C_), tuple(ring[k]), 0.012, "frame_hi", 4)
    for sx in (-1, 1):
        rb("Seat", sx * 0.5 - 0.27, sx * 0.5 + 0.27, 1.5, 1.76, -0.85, -0.3, 0.06, "seat_green")
        rb("SeatBack", sx * 0.5 - 0.27, sx * 0.5 + 0.27, 1.7, 2.26, -0.38, -0.2, 0.06, "seat_green")
    tb("GearStick", (0.0, 1.6, -0.9), (0.06, 1.96, -0.96), 0.015, "chrome", 5)
    tb("GearKnob", (0.058, 1.95, -0.958), (0.064, 2.01, -0.964), 0.032, "oil", 8, r1=0.024)
    # the sleeper box, the stacks (one snapped off and lying beside the cab), the air cleaner
    rb("Sleeper", -1.1, 1.1, 0.72, 2.36, 0.24, 0.78, 0.1, R_)
    for sx in (-1, 1):
        bx("SleeperVent", (sx * 1.107, 1.9, 0.5), (0.006, 0.1, 0.14), "oil")
        top = 2.9 if sx < 0 else 1.75
        tb("Stack", (sx * 1.0, 0.9, 0.92), (sx * 1.0, top, 0.92), 0.065, "chrome", 10)
        tb("StackShield", (sx * 1.0, 1.15, 0.92), (sx * 1.0, min(top - 0.1, 2.15), 0.92), 0.09, "frame_hi", 10)
        tb("StackPipe", (sx * 1.0, 0.92, 0.92), (sx * 0.45, 0.62, 0.92), 0.05, "frame", 8)
        bx("StackBracket", (sx * 1.0, 1.5, 0.83), (0.05, 0.04, 0.08), "frame")
    tb("StackTip", (-1.0, 2.9, 0.92), (-1.0, 3.02, 0.99), 0.065, "chrome", 10, r1=0.05)
    tb("StackDown", (1.7, 0.07, 1.5), (2.5, 0.07, 1.85), 0.065, "chrome", 10)
    tb("StackDownTip", (2.5, 0.07, 1.85), (2.61, 0.08, 1.9), 0.065, "chrome", 10, r1=0.05)
    tb("AirCleaner", (-1.02, 1.2, -1.53), (-1.02, 1.78, -1.53), 0.13, "chrome", 12)
    tb("AirCleanerCap", (-1.02, 1.78, -1.53), (-1.02, 1.86, -1.53), 0.15, "frame_hi", 12, r1=0.09)
    tb("AirPipe", (-1.02, 1.3, -1.53), (-0.7, 1.3, -1.72), 0.05, "chrome", 8)
    # behind the cab: the fifth wheel, the air lines torn off the trailer, lamps and mud flaps
    rb("FifthWheel", -0.45, 0.45, 0.68, 0.8, 0.95, 1.7, 0.04, "frame_hi")
    bx("FifthWheelSlot", (0.0, 0.806, 1.5), (0.07, 0.004, 0.2), "oil")
    chain("AirLine", (-0.15, 1.5, 0.8), (-0.3, 0.82, 1.3), 0.25, 8, "stop_red", 0.014)
    chain("AirLine", (0.15, 1.5, 0.8), (0.32, 0.82, 1.25), 0.3, 8, "pool_line", 0.014)
    for sx in (-1, 1):
        tb("FlapHanger", (sx * 0.47, 0.72, 1.755), (sx * 1.12, 0.72, 1.755), 0.02, "frame", 5)
        rb("Mudflap", sx * 0.8 - 0.3, sx * 0.8 + 0.3, 0.12, 0.74, 1.742, 1.768, 0.008, "rubber")
        tb("TailLamp", (sx * 0.42, 0.6, 1.775), (sx * 0.42, 0.6, 1.81), 0.05, "stop_red", 8)
    bx("Crumple", (-0.98, 2.2, 0.3), (0.28, 0.3, 0.42), R_, yaw=12, roll=-22, r=0.1)
    rust_spots(4203, 8, lambda r: ((-1.139, r.uniform(0.8, 1.3), r.uniform(-1.3, -0.5)), (0.003, r.uniform(0.05, 0.14), r.uniform(0.08, 0.2)), 0, 0, 0))
    cab_col = hull_col(box_pts(-1.15, 1.15, 0.0, 2.5, -1.6, 0.75)) + hull_col(box_pts(-0.95, 0.95, 0.0, 1.55, -2.9, -1.5))
    cab_tail = hull_col(box_pts(-0.75, 0.75, 0.0, 0.95, 0.75, 1.75))
    at()
    for (x, z, sd) in ((1.5, -1.2, 1), (-2.0, 1.4, 2), (1.6, 4.6, 3), (-2.2, 4.4, 4), (0.4, -6.2, 5), (-3.2, -2.6, 6)):
        tuft("Weeds", (x, 0.0, z), 0.32, 4220 + sd)
    tank_col = ring_pts((0.0, Y, -1.9), (0.0, Y, 4.9), R, R, 12)
    col_parts([tank_col, cab_col, cab_tail, box_pts(-R - 0.95, -R, 0.0, 2.45, 2.2, 4.3), box_pts(-R - 0.9, -R, 0.7, 1.75, -1.75, -0.55)])


def fallen_tree():
    """A big street tree down across the road (10 x 4 x 2.6 m, solid trunk and root plate, soft
    crown): the root plate torn up with soil and broken paving in it, a split where a limb tore
    off, dead brown foliage with some green still on, bracket fungus, a crushed mailbox under it."""
    # the trunk, butt at -z (the root plate), crown at +z, resting on its limbs
    segs = [((0.0, 0.62, -4.0), 0.5), ((0.05, 0.6, -2.2), 0.44), ((-0.05, 0.66, -0.4), 0.39), ((0.08, 0.78, 1.4), 0.32), ((0.0, 0.95, 3.0), 0.24), ((-0.1, 1.15, 4.3), 0.15)]
    for k in range(len(segs) - 1):
        (a, ra), (b, rb_) = segs[k], segs[k + 1]
        tb("Trunk", a, b, ra, "bark", 12, r1=rb_)
    def trunk_at(z):
        """The trunk's center (x, y) and radius at z."""
        for k in range(len(segs) - 1):
            (a, ra), (b, rb_) = segs[k], segs[k + 1]
            if a[2] <= z <= b[2]:
                t = (z - a[2]) / (b[2] - a[2])
                return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ra + (rb_ - ra) * t
        return segs[-1][0][0], segs[-1][0][1], segs[-1][1]
    for k in range(9):
        z = -3.6 + k * 0.72
        cx, cy, r = trunk_at(z)
        a = k * 2.1
        r *= 0.93   # sunk into the twelve-sided trunk
        bx("BarkRidge", (cx + r * math.cos(a), cy + r * math.sin(a), z), (0.035, 0.03, 0.22), "bark_dk", roll=math.degrees(a) + 90)
    # the root plate: a tilted disc of soil with roots radiating, paving slabs caught in it
    at((0.0, 0.0, -4.0), pitch=-12.0)
    lathe_pts = ring_pts((0.0, 0.95, -0.22), (0.0, 0.95, 0.2), 1.2, 1.35, 12) + [(0.0, 0.95, -0.5)]
    _hull("RootPlate", [P(p) for p in lathe_pts], "soil", False)
    for k in range(9):
        a = k * 0.7 + 0.2
        r0, r1 = 0.3, 1.3 + 0.25 * math.sin(k * 2.3)
        tb("Root", (r0 * math.cos(a), 0.95 + r0 * math.sin(a), -0.3), (r1 * math.cos(a), max(0.95 + r1 * math.sin(a), 0.02), -0.42 - 0.12 * math.cos(k)), 0.1, "root", 7, r1=0.03)
    tb("TapRoot", (0.0, 0.95, -0.3), (0.1, 1.0, -1.0), 0.16, "root", 8, r1=0.04)
    for (x, y, rl) in ((-0.7, 1.5, 20), (0.6, 0.5, -15), (0.2, 1.9, 50)):
        bx("PavingSlab", (x, y, -0.36), (0.26, 0.2, 0.04), "deck", roll=rl, pitch=10, r=0.015)
    at()
    lathe("RootHole", [(0.0, 0.0), (1.3, 0.0), (1.15, 0.04), (0.0, 0.04)], "soil", 12, c=(0.0, -5.0))
    for (x, z, s) in ((-0.9, -5.3, 1), (0.8, -5.5, 2), (0.3, -4.6, 3)):
        blob("Clod", (x, 0.08, z), 0.16, "bark_dk", 4300 + s, squash=0.6)
    # limbs: two props holding the trunk up, the split where a third tore off, the crown's boughs
    tb("Limb", (0.05, 0.6, -1.9), (1.3, 0.04, -1.2), 0.17, "bark", 8, r1=0.09)
    tb("Limb", (-0.02, 0.7, 0.2), (-1.5, 0.05, 0.9), 0.15, "bark", 8, r1=0.08)
    tb("LimbStub", (0.05, 0.9, -1.0), (0.3, 1.45, -0.9), 0.14, "bark", 8, r1=0.11)
    tb("StubHeart", (0.3, 1.45, -0.9), (0.33, 1.5, -0.895), 0.1, "card", 8, r1=0.06)
    bx("Split", (0.0, 1.03, -0.3), (0.05, 0.012, 0.5), "card", yaw=4)
    boughs = [((0.0, 0.95, 3.0), (1.6, 1.9, 4.0), 0.14), ((0.0, 0.95, 3.0), (-1.7, 0.5, 4.2), 0.13), ((-0.1, 1.15, 4.3), (0.4, 1.3, 5.6), 0.11),
              ((0.08, 0.78, 1.4), (1.7, 0.25, 2.5), 0.13), ((0.08, 0.78, 1.4), (-1.2, 2.0, 2.3), 0.12), ((-0.1, 1.15, 4.3), (-1.0, 2.1, 5.0), 0.09)]
    for (a, b, r) in boughs:
        tb("Bough", a, b, r, "bark", 7, r1=0.04)
    tones_dead = ("root", "dead_leaf", "dead_leaf")
    for (k, (a, b, r)) in enumerate(boughs):
        leaves((b[0], max(b[1], 0.45), b[2]), 0.75 if k % 2 else 0.9, 4310 + k, n=6, squash=0.7,
               tones=tones_dead if k in (1, 3, 5) else ("leaf_dk", "leaf", "leaf_lt"))
    leaves((0.1, 1.2, 4.6), 0.8, 4320, n=6, squash=0.7, tones=tones_dead)
    for k in range(4):
        z = -2.9 + k * 0.28
        cx, cy, r = trunk_at(z)
        x = 0.24 + 0.03 * k
        lathe("Fungus", [(0.0, 0.0), (0.12, 0.0), (0.1, 0.03), (0.0, 0.04)], "card", 8, c=(x, z), y_ofs=cy + math.sqrt((r * 0.95) ** 2 - (x - cx) ** 2) - 0.035)
    # what it fell on: a mailbox flattened, a kinked sign pole
    bx("MailPost", (-0.55, 0.2, -1.3), (0.05, 0.22, 0.05), "frame", roll=28)
    rb("Mailbox", -0.95, -0.45, 0.0, 0.2, -1.55, -1.0, 0.07, "pool_line")
    bx("MailFlag", (-0.44, 0.14, -1.2), (0.012, 0.05, 0.08), "stop_red")
    tb("SignPole", (0.9, 0.0, 0.7), (0.75, 0.5, 0.45), 0.03, "frame_hi", 6)
    tb("SignPoleBent", (0.75, 0.5, 0.45), (0.2, 0.56, 0.1), 0.03, "frame_hi", 6)
    for (x, z, sd) in ((1.2, -3.0, 1), (-1.3, -2.2, 2), (1.1, 1.8, 3), (-0.9, 2.9, 4), (1.6, -5.2, 5), (-1.5, -4.6, 6)):
        tuft("Weeds", (x, 0.0, z), 0.3, 4330 + sd)
    rnd = random.Random(4340)
    for k in range(14):
        ob("LeafLitter", (rnd.uniform(-2.2, 2.2), 0.02, rnd.uniform(1.0, 5.6)), (0.05, 0.02, 0.03), rnd.choice(("dead_leaf", "root", "leaf")), yaw=rnd.uniform(0, 180))
    parts = []
    for k in range(len(segs) - 2):
        (a, ra), (b, rb_) = segs[k], segs[k + 1]
        parts.append(ring_pts(a, b, ra, rb_, 8))
    parts.append([tuple(_rot(0, -12, 0) @ Vector(p) + Vector((0.0, 0.0, -4.0))) for p in ring_pts((0.0, 0.95, -0.45), (0.0, 0.95, 0.2), 1.25, 1.35, 10)])
    col_parts(parts)


def chain(base, a, b, sag, n, mk="frame_hi", r=0.006):
    """A slack chain from a to b hanging `sag` below the straight line: n short links."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
    for i in range(n):
        tb(base, tuple(pts[i]), tuple(pts[i + 1]), r, mk, 4)


def strap(base, ang, r, y0, y1, w, th, mk, lean=0.0):
    """A flat upright strap on a circle of radius r about the vertical at angle ang (radians):
    w wide along the circle, th thick outward, its top pushed `lean` outward."""
    n = Vector((math.cos(ang), 0.0, math.sin(ang)))
    t = Vector((-math.sin(ang), 0.0, math.cos(ang)))
    pts = []
    for (y, rr) in ((y0, r), (y1, r + lean)):
        for st in (-1, 1):
            for sn in (0, 1):
                pts.append(P(tuple(n * (rr + sn * th) + t * (st * w / 2) + Vector((0, y, 0)))))
    return _hull(base, pts, mk, False)


def hydrant():
    """A dry-barrel fire hydrant (0.4 x 0.8 x 0.4 m, clutter, walk-through): the boot and its
    breakaway flange bolted to a cracked concrete collar, a fluted barrel with a cast band, the
    nozzle section with two capped hose outlets and the big pumper outlet facing the road (-z),
    each cap on its chain, the bolted bonnet with its pentagon operating nut. Years unpainted:
    rust at the flanges, one cap's chain hanging loose, weeds in the collar's crack."""
    lathe("Collar", [(0.2, 0.0), (0.2, 0.022), (0.17, 0.03)], "deck", 10)
    bx("CollarCrack", (0.12, 0.029, 0.08), (0.07, 0.003, 0.006), "oil", yaw=35)
    bx("CollarCrack", (-0.1, 0.029, -0.1), (0.06, 0.003, 0.005), "oil", yaw=-50)
    lathe("Boot", [(0.088, 0.02), (0.088, 0.1)], "frame", 12)
    lathe("BreakFlange", [(0.118, 0.1), (0.132, 0.108), (0.132, 0.132), (0.118, 0.14)], "stop_red", 12)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        tb("FlangeBolt", (0.112 * math.cos(a), 0.094, 0.112 * math.sin(a)), (0.112 * math.cos(a), 0.152, 0.112 * math.sin(a)), 0.011, "frame_hi", 6)
    lathe("Barrel", [(0.094, 0.14), (0.094, 0.2), (0.086, 0.215), (0.086, 0.4), (0.094, 0.415), (0.1, 0.44)], "stop_red", 12)
    lathe("BarrelBand", [(0.096, 0.286), (0.101, 0.292), (0.101, 0.308), (0.096, 0.314)], "stop_red", 12)
    for i in range(8):
        a = 2 * math.pi * i / 8
        for (y0, y1) in ((0.222, 0.282), (0.318, 0.394)):
            tb("Flute", (0.086 * math.cos(a), y0, 0.086 * math.sin(a)), (0.086 * math.cos(a), y1, 0.086 * math.sin(a)), 0.012, "stop_red", 5)
    lathe("NozzleSection", [(0.1, 0.44), (0.108, 0.46), (0.108, 0.585), (0.1, 0.6)], "stop_red", 12)
    lathe("BonnetFlange", [(0.122, 0.6), (0.136, 0.607), (0.136, 0.63), (0.122, 0.637)], "bus_roof", 12)
    for i in range(6):
        a = 2 * math.pi * i / 6
        tb("BonnetBolt", (0.118 * math.cos(a), 0.594, 0.118 * math.sin(a)), (0.118 * math.cos(a), 0.65, 0.118 * math.sin(a)), 0.011, "frame_hi", 6)
    lathe("Bonnet", [(0.112, 0.637), (0.108, 0.67), (0.09, 0.705), (0.06, 0.728), (0.04, 0.735)], "bus_roof", 12)
    lathe("NutSeat", [(0.045, 0.735), (0.045, 0.75), (0.034, 0.756)], "frame_hi", 10)
    tb("OperatingNut", (0.0, 0.756, 0.0), (0.0, 0.8, 0.0), 0.026, "frame_hi", 5, r1=0.022)
    # the two hose outlets (along x) and the pumper outlet (towards the road, -z)
    for sx in (-1, 1):
        tb("HoseNeck", (sx * 0.1, 0.525, 0.0), (sx * 0.152, 0.525, 0.0), 0.046, "stop_red", 10)
        tb("HoseCap", (sx * 0.15, 0.525, 0.0), (sx * 0.186, 0.525, 0.0), 0.056, "bus_roof", 10, r1=0.05)
        for k in range(4):
            a = math.pi / 2 * k + 0.4
            tb("HoseCapLug", (sx * 0.168, 0.525 + 0.05 * math.cos(a), 0.05 * math.sin(a)), (sx * 0.168, 0.525 + 0.066 * math.cos(a), 0.066 * math.sin(a)), 0.011, "bus_roof", 5)
        tb("HoseCapNut", (sx * 0.186, 0.525, 0.0), (sx * 0.2, 0.525, 0.0), 0.02, "frame_hi", 5)
    tb("PumperNeck", (0.0, 0.5, -0.1), (0.0, 0.5, -0.15), 0.064, "stop_red", 12)
    tb("PumperCap", (0.0, 0.5, -0.148), (0.0, 0.5, -0.186), 0.078, "bus_roof", 12, r1=0.07)
    for k in range(8):
        a = math.pi / 4 * k
        tb("PumperCapRib", (0.072 * math.cos(a), 0.5 + 0.072 * math.sin(a), -0.166), (0.088 * math.cos(a), 0.5 + 0.088 * math.sin(a), -0.166), 0.012, "bus_roof", 5)
    tb("PumperCapNut", (0.0, 0.5, -0.186), (0.0, 0.5, -0.2), 0.024, "frame_hi", 5)
    # chains: cap to an eye on the barrel; the pumper cap's has come off its eye and hangs
    for sx in (-1, 1):
        tb("ChainEye", (sx * 0.07, 0.43, -0.075), (sx * 0.078, 0.43, -0.088), 0.012, "frame_hi", 5)
        chain("Chain", (sx * 0.176, 0.472, -0.01), (sx * 0.078, 0.43, -0.088), 0.07, 7)
    chain("ChainLoose", (0.03, 0.425, -0.172), (0.05, 0.16, -0.125), 0.0, 8)
    # the foundry's cast lettering and the year, as raised bars on the barrel's back
    for k in range(3):
        strap("CastMark", math.pi / 2 + (k - 1) * 0.0, 0.0935, 0.345 - k * 0.03, 0.36 - k * 0.03, 0.07 - k * 0.012, 0.004, "stop_red")
    # rust where water sits, paint flaked off the bonnet
    for (a, y, w, h) in ((0.5, 0.14, 0.05, 0.03), (2.3, 0.14, 0.07, 0.04), (4.0, 0.14, 0.04, 0.05), (5.4, 0.14, 0.06, 0.025)):
        strap("Rust", a, 0.0945, y, y + h, w, 0.003, "rust")
    for (a, y, w, h) in ((1.2, 0.47, 0.05, 0.05), (3.6, 0.5, 0.04, 0.07), (5.0, 0.465, 0.06, 0.03)):
        strap("Rust", a, 0.1085, y, y + h, w, 0.003, "rust")
    tuft("Weeds", (0.13, 0.0, 0.1), 0.16, 5001)
    tuft("Weeds", (-0.14, 0.0, -0.06), 0.12, 5002)


def trash_can():
    """A street litter bin (0.6 x 1.0 x 0.6 m, clutter, walk-through): a round steel basket of
    flat straps between two hoops on three feet, a dark liner inside, four posts carrying a domed
    rain hood, the town's KEEP IT CLEAN plate towards the road (-z), a hinged door with its
    latch at the back. Abandoned: two straps gone and one bent out, rust, the liner's last bag
    slumped inside, a can and a cup blown against its foot."""
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        tb("Foot", (0.2 * math.cos(a), 0.0, 0.2 * math.sin(a)), (0.2 * math.cos(a), 0.07, 0.2 * math.sin(a)), 0.022, "frame", 6, r1=0.016)
    lathe("Floor", [(0.25, 0.06), (0.262, 0.068), (0.262, 0.092), (0.25, 0.1)], "bin_green", 16)
    ring_lathe("Liner", [(0.2, 0.1), (0.212, 0.1), (0.212, 0.775), (0.2, 0.775)], "oil", 16)
    lathe("LinerFloor", [(0.2, 0.1), (0.2, 0.13)], "oil", 16)
    N = 26
    gone = (10, 11, 15)
    for i in range(N):
        a = 2 * math.pi * i / N
        if i in gone:
            continue
        strap("Strap", a, 0.236, 0.095, 0.775, 0.036, 0.006, "rust" if i in (9, 21) else "bin_green", lean=0.045 if i == 12 else 0.0)
    ring_lathe("HoopLow", [(0.24, 0.17), (0.25, 0.17), (0.25, 0.2), (0.24, 0.2)], "bin_green", 16)
    ring_lathe("HoopMid", [(0.24, 0.43), (0.25, 0.43), (0.25, 0.46), (0.24, 0.46)], "bin_green", 16)
    ring_lathe("Rim", [(0.214, 0.765), (0.262, 0.765), (0.268, 0.785), (0.262, 0.805), (0.214, 0.805)], "bin_green", 16)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        tb("HoodPost", (0.24 * math.cos(a), 0.8, 0.24 * math.sin(a)), (0.24 * math.cos(a), 0.915, 0.24 * math.sin(a)), 0.014, "bin_green", 6)
    ring_lathe("HoodBand", [(0.215, 0.905), (0.262, 0.905), (0.262, 0.93), (0.215, 0.93)], "bin_green", 16)
    lathe("Hood", [(0.3, 0.925), (0.3, 0.943), (0.25, 0.962), (0.16, 0.984), (0.06, 0.995)], "bin_green", 16)
    lathe("HoodKnob", [(0.035, 0.993), (0.035, 1.0)], "frame", 8)
    lathe("AshDish", [(0.05, 0.875), (0.11, 0.9), (0.11, 0.91)], "frame", 10)
    # the plate towards the road, the door at the back
    fr = -math.pi / 2
    strap("Plate", fr, 0.2425, 0.5, 0.66, 0.2, 0.006, "bus_roof")
    for (y, w) in ((0.62, 0.15), (0.585, 0.11), (0.55, 0.13)):
        strap("PlateInk", fr, 0.249, y - 0.01, y + 0.01, w, 0.002, "oil")
    strap("PlateBadge", fr, 0.249, 0.512, 0.532, 0.04, 0.002, "stop_red")
    bk = math.pi / 2
    for y in (0.27, 0.62):
        strap("Hinge", bk - 0.42, 0.25, y, y + 0.07, 0.03, 0.012, "frame")
    strap("Latch", bk + 0.42, 0.25, 0.42, 0.5, 0.05, 0.02, "frame")
    strap("LatchHasp", bk + 0.42, 0.27, 0.445, 0.475, 0.022, 0.012, "frame_hi")
    # rust at the floor, the bag inside, litter at the foot
    for (a, w, h) in ((0.3, 0.06, 0.05), (1.9, 0.08, 0.035), (3.3, 0.05, 0.06), (5.6, 0.07, 0.04)):
        strap("Rust", a, 0.2625, 0.064, 0.064 + h * 0.5, w, 0.003, "rust")
    blob("BagIn", (0.02, 0.36, 0.0), 0.19, "bag", 5011, squash=0.9)
    lathe("Can", [(0.033, 0.0), (0.04, 0.03), (0.033, 0.06)], "stop_red", 8, c=(0.2, -0.17))
    lathe("Cup", [(0.028, 0.0), (0.04, 0.1)], "bus_roof", 8, c=(-0.2, 0.15))
    bx("Paper", (-0.08, 0.006, -0.2), (0.08, 0.004, 0.06), "bus_roof", yaw=25)
    tuft("Weeds", (0.24, 0.0, 0.16), 0.2, 5012)


def news_box():
    """A newspaper vending box on a pedestal (0.52 x 1.1 x 0.5 m): a bolted foot plate, a post
    with gussets, the round-cornered body with a raised door (framed window, the last paper
    behind it, a pull bar on standoffs), the coin head with slot, dial and return cup, the
    paper's name plate, a sloped rain lid on two hinges; pressed panels and rivets on the sides
    and back, louvers, the maker's plate, a lost-cat notice, a chain and padlock that once tied
    it to a post. Rust, a dent, stickers, a paper jammed under the lid, bird lime on top."""
    rb("FootPlate", -0.2, 0.2, 0.0, 0.014, -0.17, 0.17, 0.006, "steel_dk")
    for (x, z) in ((-0.16, -0.13), (0.16, -0.13), (-0.16, 0.13), (0.16, 0.13)):
        tb("Bolt", (x, 0.01, z), (x, 0.026, z), 0.012, "steel", 6)
    rb("Pedestal", -0.065, 0.065, 0.01, 0.37, -0.065, 0.065, 0.014, "news_blue")
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        _hull("Gusset", [P((dx * a + dz * w, y, dz * a + dx * w)) for (a, y) in ((0.06, 0.012), (0.15, 0.012), (0.06, 0.13)) for w in (-0.006, 0.006)], "steel_dk", False)
    rb("PedestalCollar", -0.11, 0.11, 0.33, 0.372, -0.1, 0.1, 0.012, "steel_dk")
    rb("Body", -0.245, 0.245, 0.36, 1.03, -0.215, 0.215, 0.028, "news_blue")
    # the lid: a rain rim round the top, the sloped cover on its hinges
    rb("LidRim", -0.258, 0.258, 1.0, 1.036, -0.24, 0.228, 0.012, "news_blue")
    _hull("Lid", [P((x, y, z)) for x in (-0.25, 0.25) for (y, z) in ((1.03, -0.232), (1.03, 0.22), (1.066, -0.232), (1.1, 0.22))], "news_blue", False)
    rb("LidLip", -0.25, 0.25, 1.022, 1.05, -0.252, -0.236, 0.006, "steel")
    for x in (-0.15, 0.15):
        tb("Hinge", (x - 0.05, 1.04, 0.232), (x + 0.05, 1.04, 0.232), 0.013, "steel", 6)
        bx("HingeLeaf", (x, 1.0, 0.226), (0.04, 0.03, 0.005), "steel")
    # the door: a raised panel, the window frame, the paper, the pull bar
    rb("Door", -0.222, 0.222, 0.6, 1.0, -0.232, -0.2, 0.012, "news_blue")
    for (x, y, hx, hy) in ((0.0, 0.972, 0.2, 0.016), (0.0, 0.668, 0.2, 0.016), (-0.186, 0.82, 0.016, 0.168), (0.186, 0.82, 0.016, 0.168)):
        bx("WindowFrame", (x, y, -0.239), (hx, hy, 0.008), "steel", r=0.004)
    bx("Paper", (0.0, 0.82, -0.2355), (0.17, 0.137, 0.0035), "paper")
    bx("Headline", (0.0, 0.915, -0.2455), (0.14, 0.024, 0.0015), "black")
    bx("Photo", (-0.075, 0.795, -0.2455), (0.065, 0.065, 0.0015), "rock_dk")
    for k in range(6):
        bx("Column", (0.085, 0.862 - k * 0.028, -0.2455), (0.06 if k % 3 else 0.045, 0.005, 0.0015), "dark")
    for k in range(2):
        bx("Caption", (-0.075, 0.716 - k * 0.016, -0.2455), (0.06 - k * 0.02, 0.004, 0.0015), "dark")
    for x in (-0.1, 0.1):
        tb("HandlePost", (x, 0.625, -0.23), (x, 0.625, -0.262), 0.009, "chrome", 6)
    tb("Handle", (-0.125, 0.625, -0.262), (0.125, 0.625, -0.262), 0.012, "chrome", 8)
    # below the door: the coin head and the paper's name plate
    rb("CoinHead", 0.04, 0.205, 0.425, 0.575, -0.262, -0.2, 0.014, "chrome")
    bx("CoinSlot", (0.085, 0.535, -0.2695), (0.004, 0.022, 0.0015), "black")
    tb("PriceDial", (0.15, 0.53, -0.26), (0.15, 0.53, -0.272), 0.026, "white", 10)
    tb("PriceDialHub", (0.15, 0.53, -0.27), (0.15, 0.53, -0.28), 0.008, "black", 6)
    rb("ReturnCup", 0.07, 0.175, 0.44, 0.482, -0.272, -0.255, 0.008, "steel_dk")
    tb("ReturnButton", (0.19, 0.47, -0.26), (0.19, 0.47, -0.275), 0.011, "news_red", 8)
    rb("Brand", -0.205, -0.0, 0.44, 0.56, -0.246, -0.2, 0.01, "news_red")
    bx("BrandBar", (-0.1025, 0.515, -0.2545), (0.08, 0.014, 0.0015), "white")
    bx("BrandBar", (-0.1025, 0.475, -0.2545), (0.055, 0.008, 0.0015), "white")
    # sides: a pressed panel with rivets; back: panel, louvers, the maker's plate
    for sx in (-1, 1):
        rb("SidePanel", sx * 0.251 - 0.012, sx * 0.251 + 0.012, 0.46, 0.96, -0.165, 0.165, 0.008, "news_blue")
        for (y, z) in ((0.49, -0.135), (0.49, 0.135), (0.93, -0.135), (0.93, 0.135), (0.71, -0.135), (0.71, 0.135)):
            tb("Rivet", (sx * 0.26, y, z), (sx * 0.268, y, z), 0.008, "steel", 6)
    rb("BackPanel", -0.2, 0.2, 0.46, 0.96, 0.2, 0.229, 0.008, "news_blue")
    for (x, y) in ((-0.17, 0.49), (0.17, 0.49), (-0.17, 0.93), (0.17, 0.93)):
        tb("Rivet", (x, y, 0.226), (x, y, 0.236), 0.008, "steel", 6)
    for k in range(4):
        bx("Louver", (0.07, 0.86 - k * 0.035, 0.233), (0.09, 0.008, 0.01), "steel_dk", pitch=-30)
    bx("MakerPlate", (0.1, 0.53, 0.2325), (0.06, 0.03, 0.0035), "steel")
    bx("MakerPlateInk", (0.1, 0.535, 0.2425), (0.04, 0.005, 0.0015), "black")
    bx("Notice", (-0.09, 0.73, 0.2325), (0.075, 0.1, 0.0035), "paper", roll=4)
    bx("NoticePhoto", (-0.09, 0.765, 0.2425), (0.045, 0.04, 0.0015), "rock_dk", roll=4)
    for k in range(3):
        bx("NoticeInk", (-0.088, 0.705 - k * 0.022, 0.2425), (0.055 - k * 0.012, 0.005, 0.0015), "dark", roll=4)
    bx("NoticeTape", (-0.09, 0.832, 0.2425), (0.03, 0.01, 0.0015), "yellow", roll=4)
    # the chain that tied it to a post: an eye on the side, the chain down to a heap, the padlock
    tb("ChainEye", (0.262, 0.52, 0.09), (0.29, 0.52, 0.09), 0.014, "steel_dk", 6)
    chain("Chain", (0.285, 0.51, 0.09), (0.25, 0.02, 0.12), 0.0, 9, "steel_dk", 0.008)
    lathe("ChainHeap", [(0.06, 0.0), (0.05, 0.02), (0.025, 0.032)], "steel_dk", 8, c=(0.22, 0.12))
    rb("Padlock", 0.268, 0.3, 0.42, 0.47, 0.065, 0.115, 0.006, "yellow")
    # wear
    bx("Rust", (-0.15, 0.39, -0.2175), (0.06, 0.02, 0.003), "rust")
    bx("Rust", (0.13, 1.0, 0.2325), (0.035, 0.035, 0.0035), "rust")
    bx("RustRun", (0.13, 0.985, 0.2425), (0.012, 0.012, 0.0015), "rust")
    bx("Rust", (-0.2705, 0.52, 0.06), (0.002, 0.04, 0.06), "rust")
    ball("Dent", (0.2, 0.42, -0.17), 0.05, "news_blue")
    bx("Sticker", (0.2705, 0.82, -0.04), (0.002, 0.045, 0.045), "graffiti", pitch=8)
    bx("Sticker", (-0.2705, 0.8, 0.02), (0.002, 0.035, 0.055), "yellow", pitch=-6)
    bx("Sticker", (-0.2705, 0.66, -0.07), (0.002, 0.03, 0.03), "news_red", pitch=14)
    bx("JammedPaper", (0.0, 1.052, -0.215), (0.12, 0.004, 0.06), "paper", pitch=12)
    for (x, z, r_) in ((0.1, 0.05, 0.03), (0.14, 0.1, 0.018), (-0.12, -0.02, 0.022)):
        lathe("BirdLime", [(r_, 1.03), (r_ * 0.6, 1.108)], "white", 7, c=(x, z))
    tuft("Weeds", (0.17, 0.0, 0.16), 0.2, 17)
    tuft("Weeds", (-0.19, 0.0, -0.1), 0.14, 18)


def _plinth():
    """The statues' stone plinth, 1.76 m: two bullnosed steps, a molded base, the die with a framed
    panel on each face and the bronze plaque on the front, a dentil cornice and cap; a spray tag."""
    S, D = "city_stone", "stone_dk"
    rb("Step", -0.7, 0.7, 0.0, 0.2, -0.7, 0.7, 0.035, S)
    rb("Step", -0.58, 0.58, 0.17, 0.36, -0.58, 0.58, 0.035, S)
    rb("BaseMold", -0.51, 0.51, 0.33, 0.45, -0.51, 0.51, 0.04, D)
    rb("Die", -0.45, 0.45, 0.42, 1.5, -0.45, 0.45, 0.012, S)
    for (dx, dz) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for (u, y, hu, hy) in ((0.0, 1.36, 0.33, 0.025), (0.0, 0.62, 0.33, 0.025), (-0.305, 0.99, 0.025, 0.345), (0.305, 0.99, 0.025, 0.345)):
            c = (dx * 0.455 + dz * u, y, dz * 0.455 + dx * u)
            h = (0.011 if dx else hu, hy, 0.011 if dz else hu)
            bx("PanelFrame", c, h, D)
        for k in range(7):
            u = -0.39 + k * 0.13
            bx("Dentil", (dx * 0.46 + dz * u, 1.465, dz * 0.46 + dx * u), (0.03 if dz else 0.025, 0.035, 0.03 if dx else 0.025), S)
    rb("Cornice", -0.5, 0.5, 1.49, 1.6, -0.5, 0.5, 0.03, D)
    rb("Cap", -0.53, 0.53, 1.58, 1.69, -0.53, 0.53, 0.04, S)
    rb("CapTop", -0.44, 0.44, 1.66, 1.76, -0.44, 0.44, 0.025, S)
    rb("Plaque", -0.25, 0.25, 0.8, 1.2, -0.474, -0.44, 0.01, "brass")
    for (x, y, hx, hy) in ((0.0, 1.18, 0.25, 0.012), (0.0, 0.82, 0.25, 0.012), (-0.24, 1.0, 0.012, 0.19), (0.24, 1.0, 0.012, 0.19)):
        bx("PlaqueRim", (x, y, -0.478), (hx, hy, 0.006), "bronze_dk")
    for k in range(5):
        bx("PlaqueInk", (0.0, 1.12 - k * 0.06, -0.4815), (0.19 - (k % 3) * 0.035, 0.011, 0.0015), "dark")
    for (x, z) in ((-0.21, 0), (0.21, 0)):
        for y in (0.85, 1.15):
            tb("PlaqueStud", (x, y, -0.474), (x, y, -0.486), 0.012, "bronze_dk", 6)
    for j in range(5):
        bx("Tag", (-0.27 + j * 0.13, 0.56 + 0.04 * math.sin(j * 2.0), -0.472), (0.065, 0.024, 0.002), "graffiti", roll=25 * math.sin(j * 1.7))


def statue():
    """The town founder on a stone plinth (1.44 x 3.83 x 1.44 m, solid): two bullnosed steps, a
    molded base, the die with a framed panel on each face and the bronze plaque on the front, a
    dentil cornice and cap; the bronze (verdigris) figure -- a portly man in a frock coat with
    lapels, waistcoat, watch chain and cravat, one hand on his lapel, the other pointing a
    rolled charter, side whiskers, a top hat. Streaked green where the rain runs, bird lime, a
    pigeon on the hat, a nest in the crook of his arm, a spray tag on the plinth. The collision
    tops out in a point: nothing up there to stand on."""
    _plinth()
    # ---- the figure
    y0 = 1.76
    B, BD, BH = "bronze", "bronze_dk", "bronze_hi"
    for s in (-1, 1):
        rb("Boot", s * 0.12 - 0.065, s * 0.12 + 0.065, y0 - 0.005, y0 + 0.1, -0.2, 0.08, 0.035, BD)
        rb("BootHeel", s * 0.12 - 0.06, s * 0.12 + 0.06, y0 - 0.005, y0 + 0.035, 0.02, 0.095, 0.012, BD)
        tb("Leg", (s * 0.12, y0 + 0.07, 0.0), (s * 0.115, y0 + 0.64, 0.0), 0.075, B, 10, r1=0.1)
        tb("TrouserCuff", (s * 0.12, y0 + 0.085, 0.0), (s * 0.12, y0 + 0.12, 0.0), 0.083, BH, 10)
    lathe("Coat", [(0.31, y0 + 0.43), (0.315, y0 + 0.52), (0.3, y0 + 0.78), (0.33, y0 + 1.0), (0.305, y0 + 1.2), (0.25, y0 + 1.33), (0.13, y0 + 1.42)], B, 14)
    lathe("CoatHem", [(0.312, y0 + 0.42), (0.325, y0 + 0.44), (0.312, y0 + 0.46)], BD, 14)
    lathe("CoatWaist", [(0.3, y0 + 0.76), (0.31, y0 + 0.78), (0.3, y0 + 0.8)], BD, 14)
    for s in (-1, 1):
        bx("CoatEdge", (s * 0.024, y0 + 0.62, -0.313), (0.014, 0.2, 0.012), BD)
        _hull("Lapel", [P((s * x, y0 + y, z + dz)) for (x, y, z) in ((0.03, 0.9, -0.33), (0.18, 1.27, -0.262), (0.045, 1.33, -0.27)) for dz in (0.0, -0.028)], BH, False)
        tb("CoatButton", (s * 0.06, y0 + 0.74, -0.3), (s * 0.06, y0 + 0.74, -0.326), 0.018, BD, 8)
        ball("Shoulder", (s * 0.27, y0 + 1.27, 0.0), 0.105, B, 3, 10)
    rb("Waistcoat", -0.075, 0.075, y0 + 0.93, y0 + 1.3, -0.325, -0.24, 0.02, BH)
    for k in range(4):
        ball("Button", (0.0, y0 + 0.98 + k * 0.075, -0.326), 0.014, BD, 2, 6)
    chain("WatchChain", (-0.07, y0 + 1.03, -0.335), (0.075, y0 + 1.05, -0.33), 0.045, 6, BD, 0.006)
    ball("Cravat", (0.0, y0 + 1.34, -0.245), 0.055, BH, 3, 8)
    # the left arm: hand on the lapel
    tb("ArmL", (-0.29, y0 + 1.25, 0.0), (-0.34, y0 + 0.99, -0.07), 0.075, B, 10, r1=0.068)
    ball("ElbowL", (-0.34, y0 + 0.99, -0.07), 0.07, B, 3, 8)
    tb("ForearmL", (-0.34, y0 + 0.99, -0.07), (-0.15, y0 + 1.12, -0.3), 0.066, B, 10, r1=0.052)
    tb("CuffL", (-0.19, y0 + 1.093, -0.252), (-0.15, y0 + 1.12, -0.3), 0.058, BH, 10)
    ball("HandL", (-0.125, y0 + 1.135, -0.322), 0.05, BH, 3, 8)
    tb("ThumbL", (-0.115, y0 + 1.15, -0.33), (-0.1, y0 + 1.215, -0.325), 0.016, BH, 5)
    # the right arm: pointing the rolled charter down Main Street
    tb("ArmR", (0.29, y0 + 1.26, 0.0), (0.45, y0 + 1.29, -0.2), 0.075, B, 10, r1=0.066)
    ball("ElbowR", (0.45, y0 + 1.29, -0.2), 0.068, B, 3, 8)
    tb("ForearmR", (0.45, y0 + 1.29, -0.2), (0.585, y0 + 1.37, -0.41), 0.064, B, 10, r1=0.05)
    tb("CuffR", (0.555, y0 + 1.352, -0.363), (0.585, y0 + 1.37, -0.41), 0.056, BH, 10)
    ball("HandR", (0.605, y0 + 1.382, -0.44), 0.05, BH, 3, 8)
    tb("Charter", (0.54, y0 + 1.345, -0.385), (0.715, y0 + 1.44, -0.585), 0.027, BH, 8)
    for t in (0.06, 0.94):
        q = (0.54 + 0.175 * t, y0 + 1.345 + 0.095 * t, -0.385 - 0.2 * t)
        q2 = (0.54 + 0.175 * (t + 0.04), y0 + 1.345 + 0.095 * (t + 0.04), -0.385 - 0.2 * (t + 0.04))
        tb("CharterRibbon", q, q2, 0.036, BD, 8)
    # head, whiskers, hat
    tb("Neck", (0.0, y0 + 1.38, 0.0), (0.0, y0 + 1.52, -0.01), 0.072, B, 10)
    lathe("Collar", [(0.085, y0 + 1.4), (0.092, y0 + 1.45), (0.08, y0 + 1.47)], BH, 10)
    ball("Head", (0.0, y0 + 1.6, -0.02), 0.125, B, 5, 12)
    ball("Jaw", (0.0, y0 + 1.535, -0.045), 0.098, B, 4, 10)
    tb("Nose", (0.0, y0 + 1.6, -0.13), (0.0, y0 + 1.575, -0.175), 0.022, BH, 6, r1=0.03)
    for s in (-1, 1):
        tb("Moustache", (s * 0.01, y0 + 1.553, -0.145), (s * 0.085, y0 + 1.53, -0.115), 0.022, BD, 6, r1=0.008)
        rb("Whisker", s * 0.118 - 0.02, s * 0.118 + 0.02, y0 + 1.5, y0 + 1.62, -0.07, -0.005, 0.014, BD)
        ball("Ear", (s * 0.126, y0 + 1.6, 0.0), 0.028, B, 2, 6)
        tb("Brow", (s * 0.02, y0 + 1.642, -0.132), (s * 0.075, y0 + 1.648, -0.112), 0.011, BD, 5)
    lathe("HatBrim", [(0.19, y0 + 1.68), (0.212, y0 + 1.695), (0.19, y0 + 1.712)], BD, 14)
    lathe("Hat", [(0.127, y0 + 1.7), (0.12, y0 + 1.83), (0.137, y0 + 1.945), (0.125, y0 + 1.962)], BD, 14)
    lathe("HatBand", [(0.131, y0 + 1.712), (0.131, y0 + 1.765)], BH, 14)
    # verdigris rain streaks, bird lime, the pigeon, the nest
    for k in range(6):
        a = k * 1.05 + 0.5
        strap("Streak", a, 0.312, y0 + 0.55, y0 + 0.95, 0.022, 0.004, BH)
    for (x, y, z, r_) in ((0.08, y0 + 1.962, 0.03, 0.035), (-0.24, y0 + 1.368, 0.03, 0.03), (0.27, y0 + 1.37, 0.05, 0.026)):
        lathe("Dropping", [(r_, y - 0.012), (r_ * 0.5, y + 0.006)], "dropping", 7, c=(x, z))
    bx("DroppingRun", (-0.3, y0 + 1.25, 0.075), (0.012, 0.08, 0.006), "dropping")
    blob("Pigeon", (-0.01, y0 + 1.995, 0.0), 0.07, "pigeon", 690, squash=0.8)
    ball("PigeonHead", (-0.01, y0 + 2.045, -0.06), 0.03, "pigeon", 3, 7)
    tb("PigeonBeak", (-0.01, y0 + 2.045, -0.085), (-0.01, y0 + 2.038, -0.11), 0.009, "brass", 4, r1=0.002)
    bx("PigeonTail", (-0.01, y0 + 1.99, 0.085), (0.025, 0.008, 0.04), "pigeon", pitch=-12)
    lathe("Nest", [(0.05, y0 + 1.2), (0.085, y0 + 1.225), (0.08, y0 + 1.255), (0.05, y0 + 1.25)], "bark", 8, c=(-0.33, -0.16))
    for k in range(5):
        a = k * 1.3
        tb("NestTwig", (-0.33 + 0.05 * math.cos(a), y0 + 1.245, -0.16 + 0.05 * math.sin(a)), (-0.33 + 0.12 * math.cos(a), y0 + 1.275, -0.16 + 0.12 * math.sin(a)), 0.006, "bark", 4)
    tuft("Weeds", (0.72, 0.0, 0.3), 0.2, 691)
    tuft("Weeds", (-0.3, 0.0, 0.72), 0.18, 692)
    tuft("Weeds", (-0.6, 0.2, -0.62), 0.12, 693)
    col_parts([box_pts(-0.7, 0.7, 0.0, 0.2, -0.7, 0.7), box_pts(-0.47, 0.47, 0.2, 1.76, -0.47, 0.47),
               box_pts(-0.42, 0.42, 1.76, 1.8, -0.42, 0.42) + [(0.0, y0 + 2.1, 0.0)]])


def selfie_statue():
    """A young man taking a mirror selfie, a tenth over life size (the founder's height) on the
    statues' plinth (1.44 x 3.83 x 1.44 m, solid): painted in full color, now faded and streaked. Ball
    cap with its crest, oversized tee with a print on the chest, skinny jeans, slides, the phone in
    his right hand; bird lime on cap and shoulders. The figure comes finished from selfie_py/ (its
    own mesh, "Figure"). The collision tops out in a point: nothing up there to stand on."""
    _plinth()
    y0 = 1.76
    ns = {}
    exec(open(ROOT + "assets/source/street/selfie_py/selfie_statue.py", encoding="utf-8").read(), ns)
    fig, foot = ns["build_figure"](ROOT, STYLE["SWATCH"], S["coll"])
    # his front (Blender -Y) to the prop's front (Godot -Z, Blender +Y), soles bedded in the cap,
    # the feet's middle over the plinth's
    low = [v.co for v in fig.data.vertices if v.co.z < foot + 0.05]
    mid = [(min(p[i] for p in low) + max(p[i] for p in low)) / 2 for i in (0, 1)]
    fig.data.transform(Matrix.Translation((0.0, 0.0, y0 - 0.004)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(1.1, 4) @ Matrix.Translation((-mid[0], -mid[1], -foot)))
    READY.append(fig)
    for (x, z, r_) in ((-0.31, 0.31, 0.035), (0.34, 0.3, 0.026)):
        lathe("Dropping", [(r_, y0 - 0.012), (r_ * 0.5, y0 + 0.004)], "dropping", 7, c=(x, z))
    tuft("Weeds", (0.72, 0.0, 0.3), 0.2, 691)
    tuft("Weeds", (-0.3, 0.0, 0.72), 0.18, 692)
    tuft("Weeds", (-0.6, 0.2, -0.62), 0.12, 693)
    col_parts([box_pts(-0.7, 0.7, 0.0, 0.2, -0.7, 0.7), box_pts(-0.47, 0.47, 0.2, 1.76, -0.47, 0.47),
               box_pts(-0.42, 0.42, 1.76, 1.8, -0.42, 0.42) + [(0.0, y0 + 2.1, 0.0)]])


def dumpster():
    """A steel dumpster (2.0 x 1.25 x 1.5 m). A real open bin: a floor and four 4 cm walls (the
    sides rise with the sloped top), a rim bar round the mouth and one between the two lids, the
    inside stained dark and half full, so you look down into it past the open lid. Its collision
    stays one solid block with the sloped top: nobody gets in. Ribbed green sides with fork
    pockets, one plastic lid flung back and one shut, casters, rust at the seams, a tag, a stain
    running out from under it."""
    WT = 0.04
    slope = math.degrees(math.atan2(0.3, 1.1))
    rb("BinFloor", -0.95, 0.95, 0.16, 0.2, -0.55, 0.55, 0.012, "dump_green")
    rb("BinFront", -0.95, 0.95, 0.2, 1.12, -0.55, -0.55 + WT, 0.012, "dump_green")
    rb("BinBack", -0.95, 0.95, 0.2, 1.42, 0.55 - WT, 0.55, 0.012, "dump_green")
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.95, sx * (0.95 - WT)))
        _hull("BinSide", [(x, y, z) for x in (xa, xb) for (y, z) in ((0.2, -0.55 + WT), (1.131, -0.55 + WT), (0.2, 0.55 - WT), (1.409, 0.55 - WT))], "dump_green", False)
    # the mouth: a rim bar along the low front and the high back, one down each sloped side and
    # one between the lids
    rb("Rim", -0.98, 0.98, 1.08, 1.14, -0.58, -0.5, 0.02, "frame")
    rb("Rim", -0.98, 0.98, 1.38, 1.44, 0.5, 0.58, 0.02, "frame")
    for x in (-0.955, 0.955):
        bx("Rim", (x, 1.262, 0.0), (0.03, 0.028, 0.56), "frame", pitch=-slope, r=0.012)
    bx("RimMid", (0.0, 1.262, 0.0), (0.025, 0.022, 0.55), "frame", pitch=-slope, r=0.01)
    # the inside of the open half: grime up the walls, sludge on the floor, a tide line
    bx("Grime", (0.47, 0.62, -0.55 + WT + 0.003), (0.43, 0.4, 0.003), "oil")
    bx("Grime", (0.47, 0.76, 0.55 - WT - 0.003), (0.43, 0.54, 0.003), "oil")
    bx("Grime", (0.95 - WT - 0.003, 0.66, 0.0), (0.003, 0.44, 0.5), "oil")
    bx("Sludge", (0.0, 0.206, 0.0), (0.9, 0.006, 0.5), "oil")
    for (x, y, w) in ((0.3, 1.02, 0.1), (0.62, 0.96, 0.14), (0.8, 1.05, 0.06)):
        bx("GrimeRun", (x, y, -0.55 + WT + 0.0075), (w / 2, 0.07, 0.0015), "sludge")
    for x in (-0.6, -0.2, 0.2, 0.6):
        for sz in (-1, 1):
            rb("Rib", x - 0.035, x + 0.035, 0.22, 1.06, sz * 0.55 - 0.03, sz * 0.55 + 0.03, 0.015, "dump_green")
    for sx in (-1, 1):
        rb("Pocket", sx * 0.95 - 0.07, sx * 0.95 + 0.07, 0.62, 0.86, -0.42, 0.42, 0.02, "frame")
        for sz in (-1, 1):   # the fork sleeves run front to back: open, dark ends
            bx("PocketHole", (sx * 0.95, 0.74, sz * 0.4275), (0.045, 0.085, 0.0015), "oil")
        rb("BumperPad", sx * 0.95 - 0.03, sx * 0.95 + 0.05 * sx + 0.03, 0.3, 0.5, -0.5, -0.38, 0.015, "rubber")
        tb("Trunnion", (sx * 0.95, 1.0, 0.1), (sx * 1.1, 1.0, 0.1), 0.035, "frame_hi", 8)
        for sz in (-1, 1):
            tb("Caster", (sx * 0.78 - 0.03, 0.08, sz * 0.42), (sx * 0.78 + 0.03, 0.08, sz * 0.42), 0.08, "rubber", 10)
            bx("CasterFork", (sx * 0.78, 0.15, sz * 0.42), (0.045, 0.035, 0.03), "frame")
    # lids: the left one shut on the slope, the right one flung back behind
    bx("Lid", (-0.48, 1.305, 0.0), (0.45, 0.02, 0.6), "dump_lid", pitch=-slope, r=0.015)
    bx("LidHandle", (-0.48, 1.175, -0.5), (0.12, 0.02, 0.03), "frame", pitch=-slope)
    at((0.48, 0.86, 0.6), pitch=-4.0)
    rb("LidBack", -0.45, 0.45, -0.58, 0.58, -0.02, 0.02, 0.015, "dump_lid")
    for x in (-0.3, 0.0, 0.3):
        rb("LidBackRib", x - 0.04, x + 0.04, -0.5, 0.5, 0.012, 0.045, 0.012, "dump_lid")
    rb("LidBackLip", -0.45, 0.45, -0.6, -0.54, -0.035, 0.03, 0.012, "dump_lid")
    rb("LidBackHandle", -0.14, 0.14, -0.5, -0.44, 0.03, 0.075, 0.012, "frame")
    at()
    at((-0.48, 1.305, 0.0), pitch=-slope)
    for x in (-0.3, 0.0, 0.3):
        rb("LidRib", x - 0.04, x + 0.04, 0.012, 0.045, -0.5, 0.5, 0.012, "dump_lid")
    at()
    for x in (-0.9, 0.0, 0.9):
        rb("HingeLug", x - 0.04, x + 0.04, 1.36, 1.47, 0.5, 0.6, 0.012, "frame")
    tb("DrainPlug", (-0.6, 0.24, 0.55), (-0.6, 0.24, 0.6), 0.04, "frame_hi", 8)
    bx("Stencil", (-0.4, 0.8, 0.5825), (0.22, 0.05, 0.0015), "bag_white")
    bx("Stencil", (-0.4, 0.7, 0.5825), (0.14, 0.025, 0.0015), "bag_white")
    tb("HingeBar", (-0.95, 1.43, 0.56), (0.95, 1.43, 0.56), 0.02, "frame", 6)
    # the load, down inside: bags on the floor of the bin with more on top, half way up the
    # walls; a pizza box on the heap, a plank stood in the corner and sticking out
    for (k, (x, y, z, rr, mk)) in enumerate(((0.3, 0.2, -0.2, 0.3, "bag"), (0.6, 0.2, 0.18, 0.28, "bag_white"), (0.28, 0.2, 0.26, 0.26, "bag"),
                                              (0.64, 0.2, -0.24, 0.24, "bag"), (0.48, 0.52, 0.02, 0.27, "bag"), (0.25, 0.5, -0.12, 0.2, "bag_white"),
                                              (0.68, 0.5, 0.24, 0.2, "bag"), (-0.4, 0.2, 0.0, 0.3, "bag"), (-0.6, 0.2, 0.24, 0.24, "bag_white"))):
        blob("Bag", (x, y, z), rr, mk, 4401 + k, squash=0.78)
    bx("PizzaBox", (0.48, 0.7, 0.02), (0.2, 0.02, 0.2), "card", yaw=20, roll=5)
    bx("Plank", (0.82, 0.95, 0.38), (0.05, 0.62, 0.012), "card", roll=-7, pitch=6)
    tb("Bottle", (0.08, 0.242, -0.3), (0.1, 0.242, -0.44), 0.03, "sludge", 8)
    blob("BagDown", (1.2, 0.14, -0.35), 0.24, "bag", 4404, squash=0.7)
    blob("BagDown", (1.08, 0.1, -0.66), 0.19, "bag_white", 4405, squash=0.7)
    lathe("Can", [(0.033, 0.0), (0.04, 0.03), (0.033, 0.06)], "stop_red", 8, c=(-0.6, -0.8))
    # paint: a plate, a tag, rust at the seams, the stain
    bx("Plate", (-0.5, 0.75, -0.582), (0.2, 0.09, 0.003), "bag_white")
    for k in range(3):
        bx("PlateInk", (-0.5, 0.8 - k * 0.05, -0.586), (0.15 - k * 0.03, 0.012, 0.0015), "oil")
    for j in range(5):
        bx("Tag", (0.15 + j * 0.13, 0.55 + 0.05 * math.sin(j * 2.1), -0.582), (0.06, 0.03, 0.002), "graffiti", roll=24 * math.sin(j * 1.7))
    rust_spots(4410, 9, lambda r: ((r.choice((-0.8, -0.4, 0.0, 0.4, 0.8)) + r.uniform(-0.03, 0.03), r.uniform(0.2, 0.36), r.choice((-0.552, 0.552))), (r.uniform(0.05, 0.1), r.uniform(0.03, 0.09), 0.003), 0, 0, 0))
    rust_spots(4411, 5, lambda r: ((r.choice((-0.952, 0.952)), r.uniform(0.24, 0.44), r.uniform(-0.45, 0.45)), (0.003, r.uniform(0.04, 0.1), r.uniform(0.05, 0.14)), 0, 0, 0))
    lathe("Stain", [(0.62, 0.0), (0.58, 0.03), (0.4, 0.045)], "oil", 18, c=(0.2, -0.75))
    tuft("Weeds", (-1.05, 0.0, 0.5), 0.26, 4420)
    tuft("Weeds", (0.9, 0.0, 0.75), 0.22, 4421)
    col_parts([box_pts(-0.98, 0.98, 0.0, 1.12, -0.58, 0.58) + [(-0.98, 1.44, 0.58), (0.98, 1.44, 0.58)], box_pts(0.03, 0.93, 0.25, 1.44, 0.58, 0.64)])


def _crushed(base, y, mk, seed, yaw=0.0, roll=0.0, x=0.0, z=0.0):
    """A car crushed flat (4.1 x 1.8 x 0.56 m): the body with its hood and trunk decks still
    told apart, the cabin pressed down to a dark slit of window under the buckled roof, squashed
    wheels with their hubs, the grille, lamps and bumpers, door seams and a trim strip along the
    flanks, a sprung hood corner, rust."""
    at((x, y, z), yaw=yaw, roll=roll)
    rnd = random.Random(seed)
    rb(base, -0.9, 0.9, 0.0, 0.34, -2.05, 2.05, 0.1, mk)
    rb(base + "Hood", -0.84, 0.84, 0.26, 0.43, -2.0, -0.82, 0.07, mk)
    rb(base + "Trunk", -0.84, 0.84, 0.26, 0.41, 1.02, 2.0, 0.07, mk)
    rb(base + "Glasshouse", -0.77, 0.77, 0.3, 0.48, -0.9, 1.08, 0.03, "oil")
    rb(base + "Roof", -0.74, 0.74, 0.45, 0.56, -0.84, 1.0, 0.05, mk)
    bx(base + "RoofDent", (rnd.uniform(-0.25, 0.25), 0.565, rnd.uniform(-0.3, 0.4)), (0.42, 0.012, 0.4), "frame_hi", yaw=rnd.uniform(-20, 20), r=0.01)
    for sx in (-1, 1):
        for sz in (-0.86, 1.04):
            rb(base + "Pillar", sx * 0.76 - 0.04, sx * 0.76 + 0.04, 0.3, 0.5, sz - 0.05, sz + 0.05, 0.02, mk)
        for k in range(3):
            bx(base + "Shard", (sx * 0.775, 0.33 + 0.02 * k, -0.5 + k * 0.55 + rnd.uniform(-0.1, 0.1)), (0.004, 0.035, 0.06), "tank_white", pitch=rnd.uniform(-40, 40))
        for wz in (-1.35, 1.35):
            tb(base + "Wheel", (sx * 0.68, 0.2, wz), (sx * 0.94, 0.2, wz), 0.2, "rubber", 12)
            tb(base + "WheelHub", (sx * 0.93, 0.2, wz), (sx * 0.955, 0.2, wz), 0.1, "chrome", 8)
            rb(base + "WheelFlat", min(sx * 0.68, sx * 0.94) - 0.01, max(sx * 0.68, sx * 0.94) + 0.01, 0.0, 0.07, wz - 0.17, wz + 0.17, 0.03, "rubber")
        for sz in (-0.8, 0.12, 1.0):
            bx(base + "Seam", (sx * 0.902, 0.2, sz), (0.004, 0.12, 0.01), "oil")
        bx(base + "TrimStrip", (sx * 0.902, 0.29, 0.1), (0.005, 0.012, 1.5), "chrome")
        bx(base + "Rust", (sx * 0.902, rnd.uniform(0.08, 0.14), rnd.uniform(-1.0, 1.0)), (0.003, 0.05, rnd.uniform(0.2, 0.5)), "rust")
        tb(base + "HeadLamp", (sx * 0.6, 0.24, -2.03), (sx * 0.6, 0.24, -2.07), 0.09, "tank_white" if (sx > 0) == (seed % 2 == 0) else "oil", 8)
        rb(base + "TailLamp", sx * 0.62 - 0.14, sx * 0.62 + 0.14, 0.2, 0.3, 2.03, 2.07, 0.015, "stop_red")
    rb(base + "Grille", -0.42, 0.42, 0.16, 0.31, -2.075, -2.03, 0.02, "chrome")
    for k in range(6):
        bx(base + "GrilleSlot", (-0.3 + k * 0.12, 0.235, -2.0815), (0.035, 0.05, 0.0015), "oil")
    bx(base + "Bumper", (0.0, 0.1, -2.09), (0.86, 0.05, 0.035), "chrome", roll=rnd.uniform(-5, 5), r=0.02)
    bx(base + "Bumper", (0.0, 0.1, 2.09), (0.86, 0.05, 0.035), "chrome", roll=rnd.uniform(-5, 5), r=0.02)
    bx(base + "HoodSprung", (rnd.choice((-0.45, 0.45)), 0.46, -1.5), (0.36, 0.012, 0.5), mk, pitch=rnd.uniform(5, 11), roll=rnd.uniform(-8, 8), r=0.01)
    bx(base + "Rust", (rnd.uniform(-0.4, 0.4), 0.414, 1.55), (0.25, 0.003, 0.3), "rust", yaw=rnd.uniform(0, 60))
    pts = hull_col(box_pts(-0.9, 0.9, 0.0, 0.56, -2.05, 2.05))
    at()
    return pts


def scrap_pile():
    """A scrapyard stack (4.6 x 3.2 x 2.3 m, solid): three crushed cars piled up, the top one
    slid half off and tilted (nothing flat to stand on up there), a heap of tires, an engine
    block, a car door leaned on the side, an oil drum, weeds through it all."""
    cols = [_crushed("CarA", 0.0, "crush_blue", 4501, yaw=4), _crushed("CarB", 0.56, "crush_red", 4502, yaw=-7, x=0.08),
            _crushed("CarC", 1.2, "crush_teal", 4503, yaw=10, roll=24, x=-0.3, z=0.2)]
    bx("Chock", (0.55, 1.2, 0.2), (0.12, 0.09, 0.6), "card", yaw=10, r=0.02)
    # tires: a heap at the +x side
    for (x, y, z, pt, rl) in ((1.75, 0.0, -0.9, 0, 0), (1.85, 0.27, -0.75, 0, 0), (1.7, 0.54, -0.95, 0, 0), (1.8, 0.0, 0.3, 0, 0), (1.72, 0.27, 0.45, 0, 0)):
        lathe("Tire", [(0.14, 0.0), (0.3, 0.0), (0.4, 0.06), (0.4, 0.2), (0.3, 0.26), (0.14, 0.26)], "rubber", 12, c=(x, z), y_ofs=y)
    tb("TireLean", (1.45, 0.42, 1.35), (1.2, 0.5, 1.55), 0.42, "rubber", 12)
    # an engine block, a door, a drum
    rb("Engine", -1.75, -1.15, 0.0, 0.5, 0.9, 1.6, 0.06, "frame_hi")
    for k in range(4):
        tb("Cylinder", (-1.45, 0.5, 1.0 + k * 0.17), (-1.45, 0.58, 1.0 + k * 0.17), 0.06, "rust", 8)
    tb("Manifold", (-1.14, 0.3, 0.95), (-1.14, 0.3, 1.55), 0.05, "rust", 8)
    tb("Flywheel", (-1.45, 0.25, 1.6), (-1.45, 0.25, 1.66), 0.22, "frame", 12)
    # the door leaned on the stack: skin, a window frame with the glass gone, handle, trim
    at((-1.08, 0.0, -0.8), roll=-17.0)
    rb("Door", -0.03, 0.03, 0.0, 0.62, -0.55, 0.55, 0.02, "crush_red")
    for (y0, y1, z0, z1) in ((0.6, 0.98, -0.55, -0.49), (0.6, 0.98, 0.49, 0.55), (0.92, 0.98, -0.49, 0.49)):
        rb("DoorFrame", -0.022, 0.022, y0, y1, z0, z1, 0.012, "crush_red")
    rb("DoorHandle", -0.055, -0.025, 0.46, 0.5, 0.25, 0.42, 0.008, "chrome")
    bx("DoorTrim", (-0.034, 0.3, 0.0), (0.005, 0.012, 0.5), "chrome")
    bx("DoorInner", (0.034, 0.3, 0.0), (0.005, 0.24, 0.46), "frame")
    at()
    lathe("Drum", [(0.0, 0.0), (0.29, 0.0), (0.3, 0.3), (0.29, 0.31), (0.3, 0.6), (0.29, 0.88), (0.0, 0.88)], "rust", 12, c=(-1.5, -1.9))
    lathe("DrumLid", [(0.0, 0.88), (0.26, 0.88), (0.26, 0.9), (0.0, 0.9)], "frame", 12, c=(-1.5, -1.9))
    lathe("Puddle", [(0.6, 0.0), (0.56, 0.03), (0.36, 0.045)], "oil", 16, c=(-1.4, -1.35))
    bx("Plate", (0.2, 0.3, -2.115), (0.26, 0.13, 0.004), "bus_yellow", roll=-8)
    bx("PlateInk", (0.2, 0.3, -2.12), (0.2, 0.03, 0.002), "oil", roll=-8)
    for (x, z, sd) in ((1.3, -2.2, 1), (-1.2, 2.2, 2), (2.2, 1.0, 3), (-1.9, 0.2, 4), (0.4, 2.3, 5), (-0.8, -2.4, 6)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4520 + sd)
    leaves((1.3, 0.98, 1.45), 0.4, 4530, n=4, squash=0.6)
    col_parts(cols + [cyl_pts(1.78, -0.85, 0.42, 0.0, 0.8, 8), cyl_pts(1.76, 0.38, 0.42, 0.0, 0.53, 8), box_pts(-1.75, -1.15, 0.0, 0.58, 0.9, 1.66), cyl_pts(-1.5, -1.9, 0.3, 0.0, 0.9, 8)])


def pool_dry():
    """The motel's drained pool, sunk in the ground (basin 6.4 x 3.0 m, 0.9 m shallow end at -x
    down to 1.6 m at +x; the arena cuts POOL_HOLE out of its floor under it). Coping stones round
    the rim (one tipped in, one gone), a slab apron with weeds in the joints, tiled walls with a
    waterline band and depth plates, walk-in steps with a handrail in the shallow end, a ladder
    and a stagnant puddle with a shopping cart in the deep end, a snapped diving board, dead
    underwater lamps, a tipped lounger, a rules sign on a post and the pump hatch, all inside a low
    rail fence with a gate on each long side (one open, one off its hinges)."""
    BX, BZ, TW = 3.2, 1.5, 0.15          # basin half sizes (inside), wall thickness
    SH, DP, X0 = -0.9, -1.6, 0.3         # shallow and deep floor heights, where the slope starts
    BOT = -1.78

    def fy(x):
        return SH if x <= X0 else SH + (DP - SH) * (x - X0) / (BX - X0)

    # shell: four walls (tops hidden under the coping) and a floor that slopes to the deep end
    for (n, x0, x1, z0, z1) in (("WallN", -BX - TW, BX + TW, -BZ - TW, -BZ), ("WallS", -BX - TW, BX + TW, BZ, BZ + TW),
                                ("WallW", -BX - TW, -BX, -BZ, BZ), ("WallE", BX, BX + TW, -BZ, BZ)):
        _hull("Pool" + n, [P(q) for q in box_pts(x0, x1, BOT, -0.03, z0, z1)], "pool_tile", False)
    _hull("PoolFloor", [P((x, y, z)) for z in (-BZ, BZ) for (x, y) in ((-BX, SH), (X0, SH), (BX, DP), (BX, BOT), (-BX, BOT))], "pool_tile", False)
    # waterline band, grout courses and depth plates on the walls
    for sz in (-1, 1):
        bx("TileBand", (0.0, -0.2, sz * (BZ - 0.004)), (BX - 0.02, 0.07, 0.004), "pool_line")
        for y in (-0.5, -0.8):
            bx("Grout", (0.0, y, sz * (BZ - 0.003)), (BX - 0.02, 0.008, 0.003), "bus_roof")
    for sx in (-1, 1):
        bx("TileBand", (sx * (BX - 0.004), -0.2, 0.0), (0.004, 0.07, BZ - 0.03), "pool_line")
        for y in (-0.5, -0.8):
            bx("Grout", (sx * (BX - 0.003), y, 0.0), (0.003, 0.008, BZ - 0.03), "bus_roof")
    for (x, deep) in ((-2.2, False), (2.3, True)):
        bx("DepthPlate", (x, -0.2, -BZ + 0.011), (0.22, 0.055, 0.003), "bus_roof")
        for k in range(2 if deep else 1):   # one bar for the shallow end, two for the deep end
            bx("DepthInk", (x - 0.06 + k * 0.12, -0.2, -BZ + 0.0155), (0.03, 0.035, 0.0015), "stop_red")
    # dead underwater lamps: a chrome ring and a dark lens set in the long walls
    for (x, sz) in ((-1.2, -1), (1.6, -1), (0.2, 1)):
        y = fy(x) + 0.45
        tb("LampRing", (x, y, sz * (BZ - 0.002)), (x, y, sz * (BZ - 0.03)), 0.13, "chrome", 12)
        tb("LampLens", (x, y, sz * (BZ - 0.02)), (x, y, sz * (BZ - 0.042)), 0.1, "oil", 12)
    # lane lines down the floor (flat part and slope), the drain grate at the deep end
    for z in (-0.5, 0.5):
        bx("Lane", ((-BX + X0) / 2 + 0.55, SH + 0.003, z), ((X0 + BX) / 2 - 0.6, 0.003, 0.06), "pool_line")
        sl = math.degrees(math.atan2(SH - DP, BX - X0))
        bx("Lane", ((X0 + BX) / 2 - 0.25, (SH + fy(BX - 0.5)) / 2 + 0.003, z), ((BX - X0) / 2 - 0.26, 0.003, 0.06), "pool_line", roll=-sl)
    # walk-in steps in the shallow end's north corner, with a handrail
    for k in range(2):
        e = 0.04 * (k + 1)   # each step runs into the walls by its own amount: no shared planes
        rb("PoolStep", -BX - e, -BX + 0.42 * (2 - k), SH - 0.02 + 0.27 * k, SH + 0.3 * (k + 1), -BZ - e, -0.1 - e, 0.025, "pool_tile")
        bx("StepNose", (-BX + 0.42 * (2 - k) - 0.03, SH + 0.3 * (k + 1) + 0.002, -0.8), (0.03, 0.003, 0.68), "pool_line")
    for x in (-BX - 0.32, -BX + 0.75):
        tb("StepRailPost", (x, -0.02 if x < -BX else SH, -0.25), (x, 0.82 if x < -BX else -0.12, -0.25), 0.022, "chrome", 8)
    tb("StepRail", (-BX - 0.32, 0.82, -0.25), (-BX + 0.75, -0.12, -0.25), 0.022, "chrome", 8)
    lathe("StepRailFoot", [(0.0, 0.03), (0.06, 0.03), (0.06, 0.045), (0.0, 0.045)], "chrome", 10, c=(-BX - 0.32, -0.25))
    # coping stones round the rim: one tipped into the basin, one missing (its bed shows)
    rnd = random.Random(4640)
    k = 0
    for (ax, lo, hi, fixed, sgn) in (("x", -BX - 0.3, BX + 0.3, -BZ, -1), ("x", -BX - 0.3, BX + 0.3, BZ, 1), ("z", -BZ, BZ, -BX, -1), ("z", -BZ, BZ, BX, 1)):
        n = max(1, round((hi - lo) / 0.8))
        for i in range(n):
            a, b = lo + (hi - lo) * i / n + 0.006, lo + (hi - lo) * (i + 1) / n - 0.006
            k += 1
            i0, i1 = (fixed - 0.05, fixed + 0.3) if sgn > 0 else (fixed - 0.3, fixed + 0.05)
            dy = rnd.uniform(-0.006, 0.006)
            if k == 5:    # the missing stone: mortar bed and grit
                (rb("CopingBed", a, b, -0.04, 0.012, i0 + 0.04, i1 - 0.04, 0.005, "silo_dk") if ax == "x" else rb("CopingBed", i0 + 0.04, i1 - 0.04, -0.04, 0.012, a, b, 0.005, "silo_dk"))
                continue
            if ax == "x":
                rb("Coping", a, b, -0.04, 0.085 + dy, i0, i1, 0.03, "bus_roof")
            else:
                rb("Coping", i0, i1, -0.04, 0.085 + dy, a, b, 0.03, "bus_roof")
    bx("CopingFallen", (-0.9, SH + 0.08, -BZ + 0.45), (0.39, 0.062, 0.17), "bus_roof", yaw=24, roll=9, r=0.03)
    # the slab apron: 0.9 m of concrete flags round the coping, joints open, a few sunk or cracked
    AX, AZ = BX + 0.3, BZ + 0.3
    slabs = []
    nx = 9
    for i in range(nx):
        x0, x1 = -AX - 0.9 + (2 * AX + 1.8) * i / nx, -AX - 0.9 + (2 * AX + 1.8) * (i + 1) / nx
        slabs += [(x0, x1, -AZ - 0.9, -AZ), (x0, x1, AZ, AZ + 0.9)]
    for i in range(4):
        z0, z1 = -AZ + 2 * AZ * i / 4, -AZ + 2 * AZ * (i + 1) / 4
        slabs += [(-AX - 0.9, -AX, z0, z1), (AX, AX + 0.9, z0, z1)]
    for (j, (x0, x1, z0, z1)) in enumerate(slabs):
        dy = rnd.uniform(-0.008, 0.008) - (0.02 if j in (3, 14) else 0.0)
        rb("ApronSlab", x0 + 0.008, x1 - 0.008, -0.06, 0.035 + dy, z0 + 0.008, z1 - 0.008, 0.012, "deck")
        if j in (1, 8, 12, 19, 23):
            bx("Crack", ((x0 + x1) / 2, 0.035 + dy + 0.001, (z0 + z1) / 2), (0.3, 0.002, 0.008), "oil", yaw=rnd.uniform(15, 75))
        if j % 3 == 0:
            tuft("Weeds", (x1, 0.0, (z0 + z1) / 2 + 0.2), 0.22, 4650 + j)
    # the deep end: a stagnant puddle with a shopping cart on its side, leaves, the drain
    rb("Sludge", 1.75, BX - 0.004, DP - 0.1, DP + 0.2, -BZ + 0.004, BZ - 0.004, 0.02, "sludge")
    for (x, z, r) in ((1.55, -0.6, 0.32), (1.5, 0.75, 0.24), (1.35, 0.1, 0.16)):   # scum left where it dried back
        bx("Scum", (x, fy(x) + 0.004, z), (r, 0.003, r * 0.7), "sludge", yaw=rnd.uniform(0, 90), roll=-math.degrees(math.atan2(SH - DP, BX - X0)))
    at((2.45, DP + 0.42, 0.45), yaw=25, roll=90)
    for (y, z0, z1) in ((0.0, -0.45, 0.4), (0.45, -0.5, 0.45)):
        for sx in (-0.26, 0.26):
            tb("CartRail", (sx, y, z0), (sx, y, z1), 0.012, "cart", 6)
        for zz in (z0, z1):
            tb("CartRail", (-0.26, y, zz), (0.26, y, zz), 0.012, "cart", 6)
    for kk in range(6):
        z = -0.42 + kk * 0.16
        for sx in (-0.26, 0.26):
            tb("CartWire", (sx, 0.0, z), (sx, 0.45, z), 0.006, "cart", 4)
        tb("CartWire", (-0.26, 0.0, z), (0.26, 0.0, z), 0.006, "cart", 4)
    for sx in (-0.26, 0.26):
        tb("CartLeg", (sx, 0.0, 0.3), (sx, -0.4, 0.42), 0.012, "cart", 6)
        tb("CartLeg", (sx, 0.0, -0.4), (sx, -0.4, -0.4), 0.012, "cart", 6)
        for zz in (0.42, -0.4):
            tb("CartWheel", (sx - 0.02, -0.42, zz), (sx + 0.02, -0.42, zz), 0.05, "rubber", 8)
    tb("CartHandle", (-0.26, 0.5, 0.5), (0.26, 0.5, 0.5), 0.016, "stop_red", 6)
    for sx in (-0.26, 0.26):
        tb("CartHandleArm", (sx, 0.45, 0.45), (sx, 0.5, 0.5), 0.012, "cart", 6)
    at()
    # ladder on the deep end's south wall: rails bowed over the coping, bolted to the apron
    for dx in (-0.25, 0.25):
        x = 2.2 + dx
        tb("LadderRail", (x, DP + 0.35, BZ - 0.07), (x, 0.8, BZ - 0.07), 0.022, "chrome", 8)
        tb("LadderBow", (x, 0.8, BZ - 0.07), (x, 0.8, BZ + 0.5), 0.022, "chrome", 8)
        tb("LadderPost", (x, 0.03, BZ + 0.5), (x, 0.8, BZ + 0.5), 0.022, "chrome", 8)
        lathe("LadderFoot", [(0.0, 0.035), (0.055, 0.035), (0.055, 0.05), (0.0, 0.05)], "chrome", 10, c=(x, BZ + 0.5))
    for kk in range(4):
        rb("LadderStep", 1.95, 2.45, -1.05 + kk * 0.27, -1.02 + kk * 0.27, BZ - 0.13, BZ - 0.02, 0.008, "chrome")
    # the diving board at the deep end: a steel stand on the apron, the plank snapped past it
    rb("BoardBase", BX + 0.42, BX + 1.02, 0.03, 0.09, -0.34, 0.34, 0.015, "silo_dk")
    for sz in (-0.24, 0.24):
        tb("BoardLeg", (BX + 0.55, 0.09, sz), (BX + 0.55, 0.5, sz), 0.03, "chrome", 8)
        tb("BoardLeg", (BX + 0.9, 0.09, sz), (BX + 0.9, 0.42, sz), 0.03, "chrome", 8)
        for x in (BX + 0.55, BX + 0.9):
            lathe("BoardBolt", [(0.0, 0.09), (0.045, 0.09), (0.045, 0.1), (0.0, 0.1)], "frame_hi", 8, c=(x, sz))
    tb("BoardAxle", (BX + 0.55, 0.5, -0.27), (BX + 0.55, 0.5, 0.27), 0.03, "chrome", 8)
    bx("Board", (BX + 0.35, 0.535, 0.0), (0.7, 0.025, 0.22), "pool_tile", roll=-6, r=0.02)
    bx("BoardGrip", (BX + 0.35, 0.563, 0.0), (0.62, 0.003, 0.18), "bus_roof", roll=-6)
    bx("BoardEnd", (2.3, DP + 0.36, -0.55), (0.42, 0.025, 0.22), "pool_tile", yaw=35, roll=14, r=0.02)
    # apron dressing: a tipped lounger, a faded ring, the rules sign, the pump hatch, a towel
    at((0.6, 0.035, -BZ - 0.75), yaw=96)
    rb("Lounger", -0.3, 0.3, 0.24, 0.3, -0.95, 0.45, 0.02, "bus_roof")
    bx("LoungerBack", (0.0, 0.44, 0.68), (0.3, 0.03, 0.3), "bus_roof", pitch=-40, r=0.02)
    for (x, z) in ((-0.26, -0.85), (0.26, -0.85), (-0.26, 0.38), (0.26, 0.38)):
        tb("LoungerLeg", (x, 0.0, z), (x, 0.25, z), 0.018, "chrome", 6)
    for kk in range(5):
        bx("LoungerStrap", (0.0, 0.303, -0.8 + kk * 0.28), (0.3, 0.003, 0.05), "pool_line")
    at()
    ring_lathe("SwimRing", [(0.2, 0.04), (0.34, 0.04), (0.38, 0.11), (0.34, 0.18), (0.2, 0.18), (0.16, 0.11)], "tank_band", 14).data.transform(Matrix.Translation(Vector(g2b((-2.4, 0.0, BZ + 0.68)))))
    tb("RulesPost", (-AX - 0.6, 0.03, AZ + 0.6), (-AX - 0.6, 1.7, AZ + 0.6), 0.03, "chrome", 8)
    lathe("RulesFoot", [(0.0, 0.035), (0.09, 0.035), (0.075, 0.06), (0.0, 0.06)], "frame_hi", 10, c=(-AX - 0.6, AZ + 0.6))
    bx("RulesBoard", (-AX - 0.6, 1.4, AZ + 0.565), (0.3, 0.36, 0.012), "bus_roof", r=0.01)
    bx("RulesHead", (-AX - 0.6, 1.66, AZ + 0.55), (0.24, 0.05, 0.003), "pool_line")
    for kk in range(5):
        bx("RulesLine", (-AX - 0.62 + (0.03 if kk % 2 else 0.0), 1.52 - kk * 0.09, AZ + 0.55), (0.2 - 0.03 * (kk % 2), 0.014, 0.003), "frame")
    rb("PumpHatch", AX + 0.12, AX + 0.78, 0.03, 0.065, -AZ - 0.78, -AZ - 0.12, 0.012, "tin_dk")
    tb("PumpHandle", (AX + 0.3, 0.085, -AZ - 0.45), (AX + 0.6, 0.085, -AZ - 0.45), 0.012, "chrome", 6)
    for x in (AX + 0.3, AX + 0.6):
        tb("PumpHandleLeg", (x, 0.065, -AZ - 0.45), (x, 0.085, -AZ - 0.45), 0.012, "chrome", 6)
    k = 0
    while k < 18:   # leaf litter on the dry tile (clear of the lane lines, steps and puddle)
        x, z = rnd.uniform(-BX + 1.0, 1.2), rnd.uniform(-BZ + 0.15, BZ - 0.15)
        if abs(abs(z) - 0.5) < 0.16 or math.hypot(x + 0.9, z + 1.05) < 0.6:
            continue
        ob("LeafLitter", (x, fy(x) + 0.004 + (0.03 if x > X0 else 0.0), z), (0.05, 0.004, 0.03), rnd.choice(("dead_leaf", "root", "leaf")), yaw=rnd.uniform(0, 180))
        k += 1
    for (x, z, sd) in ((-2.6, 1.2, 7), (-0.2, -1.3, 8), (0.9, 1.35, 9)):
        tuft("Weeds", (x, fy(x), z), 0.2, 4620 + sd)
    # the pool fence: a low painted rail fence (1.0 m) on the apron's edge, posts with caps on
    # bolted flanges, a top and a bottom rail and round pickets. A gate on each long side: the
    # north one swung out and left open, the south one off its hinges and lying on the slabs; one
    # bay at the shallow end kicked flat onto the coping. Paint gone to rust at the feet.
    FX, FZ, FH = AX + 0.84, AZ + 0.84, 1.0
    f_col = []
    def f_bay(p0, p1, flat=None):
        """Rails and pickets from p0 to p1 (x, z); flat = (ox, oz) lays the bay down that way."""
        def pt(t, h):
            x, z = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            if flat is None:
                return (x, 0.035 + h, z)
            return (x + flat[0] * h, 0.052 + h * 0.078, z + flat[1] * h)
        tb("FenceTop", pt(0.0, FH - 0.04), pt(1.0, FH - 0.04), 0.022, "bus_roof", 8)
        tb("FenceBottom", pt(0.0, 0.11), pt(1.0, 0.11), 0.016, "bus_roof", 6)
        for q in range(7):
            t = (q + 0.5) / 7
            tb("FencePicket", pt(t, 0.11), pt(t, FH - 0.04), 0.009, "bus_roof", 5)
    def f_post(x, z, lean=0.0):
        lathe("FenceFlange", [(0.07, 0.03), (0.07, 0.048), (0.035, 0.055), (0.0, 0.055)], "frame_hi", 8, c=(x, z))
        tb("FencePost", (x, 0.04, z), (x + lean, FH, z), 0.028, "bus_roof", 8)
        tb("FencePostRust", (x, 0.05, z), (x + lean * 0.14, 0.18, z), 0.037, "rust", 8, r1=0.035)
        ball("FenceCap", (x + lean, FH + 0.012, z), 0.036, "chrome", 3, 8)
    sides = []   # (posts along the side, outward direction)
    for sz in (-1, 1):
        sides.append(([(-FX + 2 * FX * q / 8, sz * FZ) for q in range(9)], (0.0, sz)))
    for sx in (-1, 1):
        sides.append(([(sx * FX, -FZ + 2 * FZ * q / 5) for q in range(6)], (sx, 0.0)))
    for (si, (posts, out)) in enumerate(sides):
        for (q, (x, z)) in enumerate(posts[:-1] if si < 2 else posts[1:-1]):
            f_post(x, z, 0.05 if (si, q) == (1, 6) else 0.0)
        if si < 2:
            f_post(*posts[-1])
        for q in range(len(posts) - 1):
            p0, p1 = posts[q], posts[q + 1]
            if (si, q) == (0, 3):      # north gate: hinged on p0, swung out and a little past square
                g1 = (p0[0] + 0.2, p0[1] + out[1] * (p1[0] - p0[0]) * 0.97)
                f_bay(p0, g1)
                tb("GateStile", (g1[0], 0.1, g1[1]), (g1[0], FH - 0.02, g1[1]), 0.022, "bus_roof", 8)
                tb("GateLatch", (g1[0], 0.62, g1[1]), (g1[0] + 0.1, 0.62, g1[1]), 0.012, "chrome", 6)
                tb("GateHinge", (p0[0], 0.2, p0[1] - 0.03), (p0[0], 0.26, p0[1] - 0.03), 0.02, "chrome", 6)
                tb("GateHinge", (p0[0], 0.8, p0[1] - 0.03), (p0[0], 0.86, p0[1] - 0.03), 0.02, "chrome", 6)
                continue
            if (si, q) == (1, 5):      # south gate: off its hinges, flat on the slabs inside
                f_bay((p0[0] + 0.25, p0[1] - 0.25), (p1[0] + 0.05, p1[1] - 0.4), flat=(0.12, -0.99))
                continue
            if (si, q) == (2, 1):      # shallow end: a bay kicked flat inwards, lying up on the coping
                f_bay((p0[0] + 0.06, p0[1]), (p1[0] + 0.06, p1[1]), flat=(1.0, 0.0))
                continue
            f_bay(p0, p1)
            f_col.append(box_pts(min(p0[0], p1[0]) - 0.025, max(p0[0], p1[0]) + 0.025, 0.0, FH, min(p0[1], p1[1]) - 0.025, max(p0[1], p1[1]) + 0.025))
    col_parts(f_col + [box_pts(-BX - TW, BX + TW, BOT, 0.0, -BZ - TW, -BZ), box_pts(-BX - TW, BX + TW, BOT, 0.0, BZ, BZ + TW),
               box_pts(-BX - TW, -BX, BOT, 0.0, -BZ, BZ), box_pts(BX, BX + TW, BOT, 0.0, -BZ, BZ),
               [(x, y, z) for z in (-BZ, BZ) for (x, y) in ((-BX, SH), (X0, SH), (BX, DP), (BX, BOT), (-BX, BOT))],
               box_pts(-BX, -BX + 0.84, SH, SH + 0.3, -BZ, -0.1), box_pts(-BX, -BX + 0.42, SH, SH + 0.6, -BZ, -0.1),
               box_pts(BX - 0.35, BX + 1.02, 0.0, 0.58, -0.3, 0.3), box_pts(2.3, 2.6, DP, DP + 0.8, 0.0, 0.9)])


def square_island():
    """The town square on the roundabout's center island (5.8 m across, 0.16 m high, walked over):
    a stone curb ramping up off the ring road, a truck apron of cracked paving with weeds in the
    joints and a few slabs gone, a low stone kerb round the memorial garden, rough grass and
    wildflowers for the statue to stand in, a low iron fence round the garden (its gate
    swung open, one bay knocked flat), a black-and-white chevron board facing each street
    (one hit and leaning), old wreaths at the statue's foot."""
    R = 2.9
    lathe("Curb", [(R, 0.0), (R - 0.13, 0.13), (R - 0.3, 0.16), (0.0, 0.16)], "city_stone", 32)
    ring_lathe("Paving", [(R - 0.32, 0.15), (R - 0.32, 0.178), (1.62, 0.178), (1.62, 0.15)], "deck", 32)
    ring_lathe("GardenKerb", [(1.66, 0.15), (1.66, 0.25), (1.62, 0.27), (1.52, 0.27), (1.48, 0.25), (1.48, 0.15)], "city_stone", 24)
    lathe("Grass", [(1.5, 0.15), (1.42, 0.22), (0.9, 0.25), (0.0, 0.26)], "leaf", 20)
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.1
        bx("Joint", (2.12 * math.cos(a), 0.184, 2.12 * math.sin(a)), (0.44, 0.003, 0.012), "silo_dk", yaw=-math.degrees(a))
    ring_lathe("JointRing", [(2.1, 0.177), (2.1, 0.196), (2.124, 0.196), (2.124, 0.177)], "silo_dk", 32)
    for (a, r, sd) in ((0.36, 2.33, 1), (2.2, 1.9, 2), (3.93, 2.35, 3), (5.34, 1.9, 4)):   # between the joints
        bx("SlabGone", (r * math.cos(a), 0.184, r * math.sin(a)), (0.2, 0.003, 0.22), "soil", yaw=-math.degrees(a))
        tuft("Weeds", (r * math.cos(a), 0.178, r * math.sin(a)), 0.3, 5000 + sd)
    for (a, r, ln, tw) in ((1.22, 1.9, 0.3, 12), (3.02, 2.33, 0.3, -14), (4.81, 1.9, 0.26, 10), (6.16, 2.33, 0.25, -8)):
        bx("Crack", (r * math.cos(a), 0.184, r * math.sin(a)), (ln, 0.003, 0.01), "oil", yaw=-math.degrees(a) + tw)
    # a low wrought-iron fence round the garden (0.75 m over its kerb): twelve posts with ball finials on the
    # kerb, two rails and spear pickets between them; the gate bay on the south side stands open
    # with its gate swung in, and one bay has been knocked flat onto the apron
    n, FR = 12, 1.57
    post = lambda k: (FR * math.cos(2 * math.pi * (k + 0.5) / n), FR * math.sin(2 * math.pi * (k + 0.5) / n))
    GATE, DOWN = 2, 7
    def bay(p0, p1, base_y, lean=None):
        """Rails and pickets from p0 to p1; lean = (ox, oz) lays the bay flat, tops pointing that way."""
        def pt(t, h):
            x, z = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            if lean is None:
                return (x, base_y + h, z)
            return (x + lean[0] * h, base_y + 0.03 + h * 0.06, z + lean[1] * h)
        for h in (0.12, 0.52):
            tb("FenceRail", pt(0.0, h), pt(1.0, h), 0.014, "iron", 6)
        for q in range(5):
            t = (q + 1) / 6
            tb("FencePicket", pt(t, 0.04), pt(t, 0.6), 0.009, "iron", 5)
            tb("FenceSpear", pt(t, 0.6), pt(t, 0.69), 0.017, "iron_hi", 5, r1=0.002)
        tb("FenceBoss", pt(0.5, 0.25), pt(0.5, 0.32), 0.006, "iron_hi", 6, r1=0.032)   # a diamond boss mid-bay
        tb("FenceBoss", pt(0.5, 0.32), pt(0.5, 0.39), 0.032, "iron_hi", 6, r1=0.006)
    for k in range(n):
        x, z = post(k)
        lathe("FencePost", [(0.05, 0.26), (0.05, 0.3), (0.028, 0.32), (0.028, 0.98), (0.04, 1.0), (0.04, 1.02), (0.0, 1.02)], "iron", 8, c=(x, z))
        ball("FenceFinial", (x, 1.055, z), 0.04, "iron_hi", 3, 8)
    for k in range(n):
        p0, p1 = post(k), post((k + 1) % n)
        if k == GATE:
            # the gate, hinged on p0 and swung in over the grass
            g1 = (p0[0] * 0.62 + 0.18, p0[1] * 0.62 - 0.1)
            bay(p0, g1, 0.27)
            tb("GateStile", (g1[0], 0.3, g1[1]), (g1[0], 0.95, g1[1]), 0.016, "iron", 6)
            tb("GateLatch", (g1[0], 0.64, g1[1]), (g1[0], 0.7, g1[1]), 0.026, "iron_hi", 6)
            continue
        if k == DOWN:
            mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            d = math.hypot(mx, mz)
            bay((p0[0] * 1.04, p0[1] * 1.04), (p1[0] * 1.04, p1[1] * 1.04), 0.178, lean=(mx / d, mz / d))
            continue
        bay(p0, p1, 0.27)
    # a chevron board on the apron facing each street as it comes in: two posts, a black board
    # with white arrowheads pointing the way round (to the driver's right), a yellow backing rim
    for (k, (dx, dz)) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        hit = k == 2
        at((dx * 2.28, 0.17, dz * 2.28), yaw=math.degrees(math.atan2(-dz, dx)) - 90.0 + (14.0 if hit else 0.0), roll=(-17.0 if hit else 0.0))
        for sx in (-0.4, 0.4):
            tb("ChevronPost", (sx, 0.0, 0.0), (sx, 0.92, 0.0), 0.025, "frame", 6)
            tb("ChevronFoot", (sx, 0.0, 0.0), (sx, 0.02, 0.0), 0.06, "frame", 6)
        bx("ChevronRim", (0.0, 0.72, -0.03), (0.6, 0.22, 0.012), "bus_yellow")
        bx("ChevronBoard", (0.0, 0.72, -0.047), (0.57, 0.19, 0.008), "oil")
        bx("ChevronBack", (0.0, 0.72, -0.012), (0.56, 0.18, 0.006), "frame_hi")
        for j in range(3):
            xc = -0.36 + j * 0.36
            for sgn in (-1, 1):   # one arrowhead: two white bars meeting at a point
                bx("ChevronArrow", (xc, 0.72 + sgn * 0.075, -0.067), (0.115, 0.032, 0.004), "tank_white", roll=sgn * 38.0)
        bx("ChevronScuff", (0.3, 0.58, -0.067), (0.12, 0.02, 0.004), "rust", roll=8)
        at()
    for (x, z, mk, sd) in ((0.95, -0.55, "flower_r", 1), (-0.9, 0.7, "flower_w", 2), (0.3, 1.05, "flower_y", 3)):
        ring_lathe("Wreath", [(0.16, 0.0), (0.26, 0.0), (0.28, 0.05), (0.26, 0.1), (0.16, 0.1), (0.14, 0.05)], "leaf_dk", 10).data.transform(Matrix.Translation(Vector(g2b((x, 0.235, z)))))
        for j in range(5):
            a = j * 1.26 + sd
            ball("WreathFlower", (x + 0.21 * math.cos(a), 0.34, z + 0.21 * math.sin(a)), 0.045, mk, 2, 6)
    for (a, r, sd) in ((0.9, 1.2, 5), (2.6, 1.0, 6), (4.1, 1.25, 7), (5.6, 0.95, 8)):
        tuft("Weeds", (r * math.cos(a), 0.22, r * math.sin(a)), 0.34, 5010 + sd)
    for (a, r, mk) in ((0.3, 1.25, "flower_y"), (1.5, 1.3, "flower_w"), (2.2, 1.15, "flower_r"), (3.4, 1.3, "flower_y"), (4.6, 1.2, "flower_w"), (5.2, 1.3, "flower_r")):
        x, z = r * math.cos(a), r * math.sin(a)
        tube("WildStem", (x, 0.22, z), (x, 0.4, z), 0.008, "leaf_dk", 4)
        ball("WildFlower", (x, 0.42, z), 0.04, mk, 2, 6)
    col_parts([[(r * math.cos(2 * math.pi * i / 16), y, r * math.sin(2 * math.pi * i / 16)) for (r, y) in ((R, 0.0), (R - 0.3, 0.17), (1.5, 0.21)) for i in range(16)] + [(0.0, 0.26, 0.0)]]
              + [[(px * f, y, pz * f) for (px, pz) in (post(k), post((k + 1) % n)) for f in (0.985, 1.015) for y in (0.2, 1.0)]
                 for k in range(n) if k not in (GATE, DOWN)])


# ------------------------------------------------------------------------------------------------
def _tri_pts(cy, half, rc, down=True):
    """An equilateral triangle's outline (x, y) with rounded corners: `half` its half-width, rc the
    corner radius, centered on (0, cy), point down for a yield sign."""
    h = half * math.sqrt(3.0)
    corners = [(-half, h / 3), (half, h / 3), (0.0, -2 * h / 3)]
    pts = []
    for (x, y) in corners:
        d = math.hypot(x, y)
        ix, iy = x * (1 - 2 * rc / d), y * (1 - 2 * rc / d)   # the corner's arc center
        a0 = math.atan2(y, x)
        for k in range(5):
            a = a0 + (k - 2) * math.pi / 6
            pts.append((ix + rc * math.cos(a), (iy + rc * math.sin(a)) * (1 if down else -1) + cy))
    return pts


def yield_sign():
    """A yield sign at a roundabout entry (2.6 m, faces -Z): a concrete collar, a galvanized post
    with its bolt holes and a kicked-in dent, the red-bordered white triangle on two back
    brackets, a round blue 'keep right round the island' plate with its arrows under it, a band
    clamp with an old flyer, rust at the foot."""
    lathe("Collar", [(0.17, 0.0), (0.16, 0.05), (0.09, 0.08), (0.0, 0.08)], "silo", 10)
    tb("Post", (0.0, 0.06, 0.0), (0.0, 2.6, 0.0), 0.038, "frame", 8)
    tb("PostCap", (0.0, 2.6, 0.0), (0.0, 2.625, 0.0), 0.044, "frame_hi", 8)
    for i in (0, 1, 4, 5):   # clear of the flyer and the plates
        bx("PostHole", (0.0, 0.42 + i * 0.16, -0.044), (0.008, 0.008, 0.002), "oil")
    tb("PostRust", (0.0, 0.08, 0.0), (0.0, 0.3, 0.0), 0.048, "rust", 8, r1=0.046)
    # the yield triangle: red plate, white inset, brackets and bolts
    loft("YieldPlate", [(-0.062, _tri_pts(2.16, 0.4, 0.035)), (-0.05, _tri_pts(2.16, 0.4, 0.035))], "stop_red")
    loft("YieldInset", [(-0.071, _tri_pts(2.185, 0.235, 0.02)), (-0.06, _tri_pts(2.185, 0.235, 0.02))], "tank_white")
    loft("YieldBack", [(-0.05, _tri_pts(2.16, 0.385, 0.03)), (-0.034, _tri_pts(2.16, 0.385, 0.03))], "frame_hi")
    for y in (2.3, 1.98):
        bx("Bracket", (0.0, y, -0.006), (0.07, 0.022, 0.02), "frame")
        bolt("BracketBolt", (0.0, y, -0.074), 0.011, "-z")
    # the blue round plate: keep right, round the island
    tb("RoundBack", (0.0, 1.45, -0.048), (0.0, 1.45, -0.03), 0.255, "frame_hi", 20)
    tb("RoundBorder", (0.0, 1.45, -0.057), (0.0, 1.45, -0.048), 0.25, "tank_white", 20)
    tb("RoundPlate", (0.0, 1.45, -0.066), (0.0, 1.45, -0.057), 0.228, "sign_blue", 20)
    for k in range(3):   # three arrows chasing each other round a ring: abutting arc pieces, a head
        a = 90 + k * 120
        pt = lambda r, deg: (r * math.cos(math.radians(deg)), 1.45 + r * math.sin(math.radians(deg)))
        for q in range(4):
            a0, a1 = a + q * 18, a + q * 18 + 18
            sec = [pt(0.125, a0), pt(0.155, a0), pt(0.155, a1), pt(0.125, a1)]
            loft("RingArrow", [(-0.075, sec), (-0.069, sec)], "tank_white")
        head = [pt(0.1, a + 72), pt(0.18, a + 72), pt(0.14, a + 98)]
        loft("RingArrowHead", [(-0.075, head), (-0.069, head)], "tank_white")
    for y in (1.56, 1.34):
        bx("RoundBracket", (0.0, y, 0.0), (0.06, 0.02, 0.016), "frame")
        bolt("RoundBolt", (0.0, y, -0.086), 0.01, "-z")
    # a band clamp with a flyer taped under it, a dent low on the post
    tb("Clamp", (0.0, 0.98, 0.0), (0.0, 1.03, 0.0), 0.046, "frame_hi", 8)
    bx("Flyer", (0.0, 0.86, -0.045), (0.075, 0.1, 0.003), "tank_white", roll=-5.0)
    bx("FlyerLine", (0.0, 0.9, -0.053), (0.05, 0.008, 0.003), "oil", roll=-5.0)
    bx("FlyerLine", (-0.005, 0.85, -0.053), (0.05, 0.006, 0.003), "silo_dk", roll=-5.0)
    bx("FlyerTape", (0.0, 0.95, -0.054), (0.03, 0.012, 0.004), "bus_yellow", roll=4.0)
    bx("Dent", (0.012, 0.5, -0.04), (0.022, 0.03, 0.008), "silo_dk", roll=12.0)
    col_parts([cyl_pts(0.0, 0.0, 0.05, 0.0, 2.62, 6),
               [(x, y, z) for (x, y) in _tri_pts(2.16, 0.4, 0.035) for z in (-0.066, -0.03)],
               [(0.255 * math.cos(math.pi * k / 6), 1.45 + 0.255 * math.sin(math.pi * k / 6), z) for k in range(12) for z in (-0.07, -0.03)]])


# ------------------------------------------------------------------------------------------------
def water_tower():
    """The town's water tower, leaning (rim landmark, 22 m): four braced legs and a riser pipe, a
    round-bottomed tank with a faded red band and a conical roof, a catwalk with a broken rail,
    a ladder, rust streaks, a finial; the whole thing 7 degrees off true, one footing heaved up."""
    for (x, z) in ((-3.4, -3.4), (3.4, -3.4), (-3.4, 3.4), (3.4, 3.4)):
        rb("Footing", x - 0.8, x + 0.8, 0.0, 0.7, z - 0.8, z + 0.8, 0.08, "silo")
    bx("FootingHeaved", (3.6, 0.5, 3.5), (0.9, 0.3, 0.9), "silo_dk", roll=14, pitch=-8, r=0.08)
    at((0.0, 0.0, 0.0), roll=-7.0, pitch=2.0)
    legs = [(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)]
    top = lambda p: (p[0] * 0.62, 13.2, p[1] * 0.62)
    for p in legs:
        tb("Leg", (p[0], 0.3, p[1]), top(p), 0.2, "tower_leg", 8, r1=0.16)
    for (y, f) in ((4.6, 0.868), (9.0, 0.742)):
        for k in range(4):
            a, b = legs[k], legs[(k + 1) % 4]
            tb("Girt", (a[0] * f, y, a[1] * f), (b[0] * f, y, b[1] * f), 0.09, "tower_leg", 6)
    lv = [(0.3, 1.0), (4.6, 0.868), (9.0, 0.742), (13.2, 0.62)]
    for j in range(3):
        (y0, f0), (y1, f1) = lv[j], lv[j + 1]
        for k in range(4):
            a, b = legs[k], legs[(k + 1) % 4]
            tb("Brace", (a[0] * f0, y0 + 0.1, a[1] * f0), (b[0] * f1, y1 - 0.1, b[1] * f1), 0.035, "tower_leg", 5)
            if (j + k) % 3:
                tb("Brace", (b[0] * f0, y0 + 0.1, b[1] * f0), (a[0] * f1, y1 - 0.1, a[1] * f1), 0.035, "tower_leg", 5)
    tb("Riser", (0.0, 0.0, 0.0), (0.0, 12.2, 0.0), 0.55, "tower_white", 12)
    tb("RiserFlange", (0.0, 5.9, 0.0), (0.0, 6.1, 0.0), 0.62, "tower_leg", 12)
    # the tank: bowl, shell, roof; the catwalk round it
    lathe_prof = [(0.0, 11.6), (1.6, 11.8), (2.9, 12.5), (3.6, 13.4), (3.75, 14.0), (3.75, 18.2), (3.5, 18.5), (2.2, 19.4), (0.5, 20.1), (0.0, 20.15)]
    _hull("TankBowl", [P((r * math.cos(2 * math.pi * i / 20), y, r * math.sin(2 * math.pi * i / 20))) for (r, y) in lathe_prof[:5] for i in range(20)], "tower_leg", False)
    _hull("TankShell", [P((r * math.cos(2 * math.pi * i / 20), y, r * math.sin(2 * math.pi * i / 20))) for (r, y) in lathe_prof[4:6] for i in range(20)], "tower_white", False)
    _hull("TankRoof", [P((r * math.cos(2 * math.pi * i / 20), y, r * math.sin(2 * math.pi * i / 20))) for (r, y) in lathe_prof[5:] for i in range(20)], "tower_red", False)
    tb("Band", (0.0, 15.3, 0.0), (0.0, 16.7, 0.0), 3.77, "tower_red", 20)
    for k in range(7):   # the town's name, as ink blocks across the band
        a = math.radians(-90 - 36 + k * 12)
        bx("Letter", (3.745 * math.cos(a), 16.0, 3.745 * math.sin(a)), (0.3, 0.42, 0.012), "tower_white", yaw=90 - math.degrees(a))
    tb("Finial", (0.0, 20.1, 0.0), (0.0, 21.6, 0.0), 0.07, "tower_leg", 6)
    ball("FinialBall", P((0.0, 21.7, 0.0)), 0.2, "tower_leg", 3, 8)
    tb("CatwalkDeck", (0.0, 13.75, 0.0), (0.0, 13.87, 0.0), 4.6, "tin_dk", 20)
    for k in range(20):
        a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
        p0, p1 = (4.5 * math.cos(a0), 14.9, 4.5 * math.sin(a0)), (4.5 * math.cos(a1), 14.9, 4.5 * math.sin(a1))
        tb("RailPost", (p0[0], 13.85, p0[2]), p0, 0.035, "tower_leg", 5)
        if k not in (6, 7):   # a stretch of rail gone
            tb("Rail", p0, p1, 0.035, "tower_leg", 5)
            tb("RailMid", (p0[0], 14.4, p0[2]), (p1[0], 14.4, p1[2]), 0.025, "tower_leg", 5)
    tb("RailHang", (4.5 * math.cos(2 * math.pi * 6 / 20), 14.9, 4.5 * math.sin(2 * math.pi * 6 / 20)), (4.9 * math.cos(2 * math.pi * 6.6 / 20), 12.6, 4.9 * math.sin(2 * math.pi * 6.6 / 20)), 0.035, "tower_leg", 5)
    # ladder up one leg and the tank, rust streaks under the band and the roof edge
    for sx in (-0.22, 0.22):
        tb("LadderRail", (-3.5 + sx, 0.4, -3.62), (-2.2 + sx, 13.8, -2.35), 0.03, "tower_leg", 5)
        tb("LadderRailTop", (sx, 13.9, -3.82), (sx, 18.4, -3.82), 0.03, "tower_leg", 5)
    for k in range(22):
        t = (k + 0.5) / 22
        tb("Rung", (-3.72 + 1.3 * t, 0.4 + 13.4 * t, -3.62 + 1.27 * t), (-3.28 + 1.3 * t, 0.4 + 13.4 * t, -3.62 + 1.27 * t), 0.02, "tower_leg", 4)
    for k in range(9):
        tb("RungTop", (-0.22, 14.2 + k * 0.5, -3.82), (0.22, 14.2 + k * 0.5, -3.82), 0.02, "tower_leg", 4)
    rnd = random.Random(4701)
    for k in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        ln = rnd.uniform(0.4, 1.3)
        y = rnd.choice((15.3, 18.1)) - ln
        bx("RustStreak", (3.722 * math.cos(a), y, 3.722 * math.sin(a)), (rnd.uniform(0.06, 0.12), ln, 0.008), "rust", yaw=90 - math.degrees(a))
    col = [P(p) for p in cyl_pts(0.0, 0.0, 4.6, 11.6, 18.3, 10)] + [P((0.0, 20.2, 0.0))]
    legs_col = [[P((p[0] + dx, 0.3, p[1] + dz)) for dx in (-0.25, 0.25) for dz in (-0.25, 0.25)] + [P((top(p)[0] + dx, 13.2, top(p)[2] + dz)) for dx in (-0.25, 0.25) for dz in (-0.25, 0.25)] for p in legs]
    at()
    for (x, z, sd) in ((-4.4, -3.0, 1), (4.5, -2.6, 2), (-2.8, 4.4, 3), (0.8, 0.9, 4), (4.6, 4.5, 5)):
        tuft("Weeds", (x, 0.0, z), 0.45, 4720 + sd)
    col_parts([col] + legs_col + [box_pts(x - 0.8, x + 0.8, 0.0, 0.7, z - 0.8, z + 0.8) for (x, z) in ((-3.4, -3.4), (3.4, -3.4), (-3.4, 3.4), (3.4, 3.4))])


def grain_silo():
    """The co-op grain elevator (rim landmark, 19 x 8 x 21 m): three concrete bins in a row with
    domed tin caps, a tin head house across the top with a pitched roof and a hole in it, the leg
    tower up one end, spouts down to the bins, a faded painted band, rust and a split bin."""
    xs = (-5.6, 0.0, 5.6)
    for (k, x) in enumerate(xs):
        _hull("Bin", [p for p in cyl_pts(x, 0.0, 3.1, 0.0, 14.0, 18)], "silo", False)
        lathe("BinCap", [(3.18, 14.0), (3.18, 14.25), (2.3, 15.0), (0.9, 15.45), (0.0, 15.5)], "tin", 18, c=(x, 0.0))
        for y in (3.5, 7.0, 10.5):
            lathe("BinHoop", [(3.13, y - 0.07), (3.13, y + 0.07)], "silo_dk", 18, c=(x, 0.0))
        lathe("BinBand", [(3.115, 11.2), (3.115, 12.6)], "tower_red", 18, c=(x, 0.0))
        for j in range(3):
            a = math.radians(-90 - 17 + j * 17)
            bx("BandLetter", (x + 3.085 * math.cos(a), 11.9, 3.085 * math.sin(a)), (0.3, 0.42, 0.012), "bus_roof", yaw=90 - math.degrees(a))
        rb("BinDoor", x - 0.5, x + 0.5, 0.0, 1.9, -3.2, -3.0, 0.04, "tin_dk")
        bx("BinDoorBar", (x, 1.0, -3.205), (0.45, 0.05, 0.01), "rust")
    for x in (-2.8, 2.8):
        rb("Web", x - 0.5, x + 0.5, 0.0, 14.0, -1.6, 1.6, 0.05, "silo")
    # the split bin (east): a dark crack with rebar, spilled grain at the foot
    bx("Split", (7.6, 4.5, -2.48), (0.16, 3.2, 0.03), "oil", yaw=-38, roll=5)
    for k in range(4):
        tb("Rebar", (7.45 + 0.08 * k, 2.4 + k * 1.3, -2.2), (7.75 + 0.05 * k, 2.6 + k * 1.3, -2.95), 0.03, "rebar", 4)
    blob("Grain", (8.0, 0.35, -3.3), 1.5, "bus_yellow", 4801, squash=0.4)
    blob("Grain", (6.9, 0.2, -3.6), 0.9, "bus_yellow", 4802, squash=0.4)
    # the head house along the top, on a gallery deck
    rb("Gallery", -7.4, 7.4, 15.3, 15.6, -1.5, 1.5, 0.05, "tin_dk")
    rb("HeadHouse", -7.2, 7.2, 15.6, 18.0, -1.3, 1.3, 0.05, "tin")
    _hull("HeadRoof", [(x, y, z) for x in (-7.45, 7.45) for (y, z) in ((18.0, -1.55), (18.0, 1.55), (18.95, 0.0))], "tower_red", False)
    bx("RoofHole", (2.2, 18.52, -0.78), (0.9, 0.012, 0.45), "oil", pitch=-31.5)
    bx("RoofSheet", (3.6, 18.6, -0.95), (0.5, 0.015, 0.5), "tin_dk", pitch=-50, yaw=14)
    for k in range(9):
        x = -6.4 + k * 1.6
        bx("HeadWindow", (x, 16.9, -1.305), (0.35, 0.4, 0.008), "oil" if k % 3 else "city_glass")
        bx("HeadSeam", (x + 0.8, 16.8, -1.303), (0.02, 1.2, 0.006), "tin_dk")
    rust_spots(4810, 10, lambda r: ((r.uniform(-7.0, 7.0), r.uniform(15.7, 16.3), -1.306), (r.uniform(0.15, 0.4), r.uniform(0.08, 0.3), 0.006), 0, 0, 0))
    # the leg tower at the west end, with its spouts
    rb("LegTower", -8.9, -7.2, 0.0, 20.6, -1.0, 1.0, 0.06, "tin")
    _hull("LegRoof", [(x, y, z) for z in (-1.15, 1.15) for (x, y) in ((-9.05, 20.6), (-7.05, 20.6), (-8.05, 21.3))], "tower_red", False)
    for y in (4.0, 8.0, 12.0, 16.0):
        rb("LegSeam", -8.93, -7.17, y - 0.05, y + 0.05, -1.03, 1.03, 0.02, "tin_dk")
    bx("LegDoor", (-8.05, 1.05, -1.005), (0.45, 1.05, 0.01), "tin_dk")
    bx("LegWindow", (-8.05, 19.3, -1.006), (0.4, 0.45, 0.008), "oil")
    for (k, x) in enumerate(xs):
        tb("Spout", (-7.3, 19.6 - k * 0.5, 0.0 if k else -0.6), (x, 15.6, -2.0 if k == 1 else -1.9), 0.22, "tin_dk", 8)
    tb("DustPipe", (-8.9, 6.0, 0.5), (-9.9, 6.0, 0.5), 0.25, "tin_dk", 8)
    tb("DustPipeDown", (-9.9, 6.2, 0.5), (-9.9, 1.6, 0.5), 0.25, "tin_dk", 8)
    lathe("Cyclone", [(0.0, 0.0), (0.2, 0.0), (0.7, 1.4), (0.7, 2.0), (0.0, 2.0)], "tin", 10, c=(-9.9, 0.5))
    # ladder cage up the middle bin, rust streaks from the hoops
    for sx in (-0.22, 0.22):
        tb("LadderRail", (sx, 0.3, -3.2), (sx, 15.3, -3.2), 0.03, "tin_dk", 5)
    for k in range(30):
        tb("Rung", (-0.22, 0.6 + k * 0.5, -3.2), (0.22, 0.6 + k * 0.5, -3.2), 0.02, "tin_dk", 4)
    for k in range(5):
        bx("LadderTie", (0.0, 1.5 + k * 3.2, -3.15), (0.26, 0.03, 0.06), "tin_dk")
    for (bi, x) in enumerate(xs):   # rust runs down from under the hoops and the caps
        for k in range(6):
            a = math.pi * (1.14 + 0.13 * k) + 0.03 * bi
            y = (3.5, 10.5, 7.0, 14.0, 7.0, 3.5)[(k + bi) % 6] - 0.09
            ln = 0.5 + 0.22 * ((k * 3 + bi) % 5)
            bx("RustStreak", (x + 3.07 * math.cos(a), y - ln, 3.07 * math.sin(a)), (0.09 + 0.02 * (k % 3), ln, 0.008), "rust", yaw=90 - math.degrees(a))
    for (x, z, sd) in ((-3.0, -3.4, 1), (3.2, -3.5, 2), (9.2, -1.5, 3), (-10.6, -0.8, 4), (6.5, -4.6, 5)):
        tuft("Weeds", (x, 0.0, z), 0.5, 4830 + sd)
    col_parts([cyl_pts(x, 0.0, 3.2, 0.0, 15.5, 10) for x in xs] + [box_pts(-7.4, 7.4, 15.3, 18.0, -1.5, 1.5) + [(-7.4, 18.95, 0.0), (7.4, 18.95, 0.0)],
               box_pts(-8.9, -7.2, 0.0, 20.6, -1.0, 1.0) + [(-8.05, 21.3, 0.0)], box_pts(-3.3, 3.3, 0.0, 14.0, -1.6, 1.6)])


def fallen_overpass():
    """The highway overpass that came down (rim landmark, 34 x 9 x 9 m): two hammerhead piers and
    an abutment, one span still up with its guardrail, the next one dropped at one end onto the
    ground, the third gone but for rubble; rebar out of the broken ends, a bent exit sign on its
    gantry, a car nose-down where the deck ends, lane lines still on the asphalt."""
    W = 4.2   # deck half width (z)
    def deck(base, x0, x1, y, roll=0.0, pivot=None):
        at(pivot or (0.0, 0.0, 0.0), roll=roll)
        ox = (pivot or (0.0, 0.0, 0.0))[0]
        oy = (pivot or (0.0, 0.0, 0.0))[1]
        a, b = x0 - ox, x1 - ox
        yy = y - oy
        rb(base, a, b, yy - 0.9, yy - 0.25, -W + 0.6, W - 0.6, 0.08, "silo_dk")
        rb(base + "Slab", a, b, yy - 0.3, yy, -W, W, 0.05, "silo")
        rb(base + "Asphalt", a + 0.05, b - 0.05, yy - 0.02, yy + 0.04, -W + 0.5, W - 0.5, 0.01, "asphalt")
        n = int((b - a) / 2.4)
        for k in range(n):
            bx(base + "Line", (a + 1.2 + k * 2.4, yy + 0.042, 0.0), (0.6, 0.004, 0.07), "line_yellow")
        for sz in (-1, 1):
            rb(base + "Parapet", a, b, yy, yy + 0.75, sz * W - (0.0 if sz < 0 else 0.3), sz * W + (0.3 if sz < 0 else 0.0), 0.06, "silo")
            tb(base + "Rail", (a + 0.1, yy + 0.95, sz * (W - 0.15)), (b - 0.1, yy + 0.95, sz * (W - 0.15)), 0.05, "tin", 6)
            for k in range(int((b - a) / 2.0) + 1):
                tb(base + "RailPost", (a + 0.1 + k * 2.0, yy + 0.7, sz * (W - 0.15)), (a + 0.1 + k * 2.0, yy + 0.95, sz * (W - 0.15)), 0.04, "tin", 5)
            bx(base + "Edge", ((a + b) / 2, yy - 0.15, sz * (W + 0.003)), ((b - a) / 2 - 0.2, 0.06, 0.004), "silo_dk")
        pts = hull_col(box_pts(a, b, yy - 0.9, yy + 0.75, -W, W))
        at()
        return pts

    def pier(x, lean=0.0):
        at((x, 0.0, 0.0), roll=lean)
        rb("PierFoot", -1.5, 1.5, 0.0, 0.6, -2.4, 2.4, 0.08, "silo_dk")
        rb("PierStem", -0.75, 0.75, 0.5, 5.4, -1.3, 1.3, 0.3, "silo")
        _hull("PierHead", [P(p) for p in [(sx * 0.85, y, sz * z) for sx in (-1, 1) for sz in (-1, 1) for (y, z) in ((5.3, 1.3), (6.3, 3.9), (7.0, 3.9), (7.0, 1.0))]], "silo", False)
        for sz in (-1, 1):
            for k in range(2):
                rb("Bearing", -0.5, 0.5, 7.0, 7.12, sz * (1.2 + k * 1.8) - 0.3, sz * (1.2 + k * 1.8) + 0.3, 0.02, "frame")
            bx("PierStain", (0.0, 3.0, sz * 1.305), (0.3, 1.6, 0.006), "silo_dk")
        bx("PierTag", (0.755, 1.6, 0.42), (0.006, 0.28, 0.5), "graffiti", pitch=8)
        bx("PierTag", (0.755, 1.0, -0.6), (0.006, 0.2, 0.32), "graffiti2", pitch=-12)
        pts = hull_col(box_pts(-0.85, 0.85, 0.0, 7.1, -1.3, 1.3)) , hull_col(box_pts(-0.85, 0.85, 6.3, 7.1, -3.9, 3.9))
        at()
        return list(pts)

    cols = []
    # the west abutment with its embankment, pier 1, the span between them still up
    rb("Abutment", -17.0, -15.2, 0.0, 7.1, -W - 0.3, W + 0.3, 0.1, "silo")
    _hull("Embankment", [(-17.0, 0.0, -W - 2.5), (-17.0, 0.0, W + 2.5), (-17.0, 7.0, -W), (-17.0, 7.0, W), (-11.5, 0.0, -W - 1.0), (-11.5, 0.0, W + 1.0),
                         (-15.2, 6.2, -W), (-15.2, 6.2, W), (-18.6, 0.0, -W - 2.5), (-18.6, 0.0, W + 2.5), (-18.6, 7.9, -W - 0.3), (-18.6, 7.9, W + 0.3)], "soil", False)
    leaves((-13.4, 1.6, -W - 0.9), 1.3, 4901, n=6, squash=0.6)
    leaves((-12.6, 0.7, W + 0.6), 1.1, 4902, n=5, squash=0.6)
    cols += pier(-5.0)
    cols.append(deck("SpanA", -18.6, -4.3, 8.0))
    # span B: its east end dropped to the ground, the west end still hooked on pier 1
    ang = -math.degrees(math.asin((8.0 - 1.1) / 11.2))
    cols.append(deck("SpanB", -4.2, 7.0, 8.0, roll=ang, pivot=(-4.2, 8.0, 0.0)))
    at((-4.2, 8.0, 0.0), roll=ang)
    for k in range(7):
        z = -3.0 + k * 1.0
        tb("Rebar", (11.2, -0.5, z), (11.9 + 0.2 * math.sin(k * 2.2), -0.3 + 0.4 * math.cos(k * 1.7), z + 0.2 * math.sin(k)), 0.035, "rebar", 4)
    at()
    for k in range(6):
        z = -3.2 + k * 1.25
        tb("Rebar", (-4.3, 7.5, z), (-3.7, 7.1 - 0.2 * math.sin(k * 1.9), z + 0.15 * math.cos(k * 2.0)), 0.035, "rebar", 4)
    # pier 2, cracked and leaning, with the far span gone to rubble
    cols += pier(9.5, lean=-5.0)
    rnd = random.Random(4910)
    for k in range(11):
        x, z = rnd.uniform(6.2, 15.5), rnd.uniform(-4.5, 4.5)
        s = rnd.uniform(0.5, 1.4)
        bx("Chunk", (x, s * 0.3, z), (s, s * 0.32, s * rnd.uniform(0.5, 0.9)), rnd.choice(("silo", "silo_dk")), yaw=rnd.uniform(0, 90), roll=rnd.uniform(-14, 14), r=0.08)
    bx("DeckSlabDown", (13.6, 0.55, 0.6), (2.6, 0.22, 3.4), "silo", yaw=14, roll=9, r=0.06)
    bx("DeckSlabAsphalt", (13.55, 0.79, 0.6), (2.45, 0.03, 2.9), "asphalt", yaw=14, roll=9)
    for k in range(5):
        tb("Rebar", (15.4, 0.75 + 0.05 * k, -2.0 + k * 1.0), (16.7, 1.3 + 0.2 * math.sin(k), -1.9 + k * 1.0), 0.035, "rebar", 4)
    # the exit sign on its gantry over span A, bent
    for sz in (-1, 1):
        tb("GantryPost", (-12.0, 8.7, sz * (W - 0.15)), (-12.0, 12.6, sz * (W - 0.15)), 0.14, "tin", 8)
    tb("GantryBeam", (-12.0, 12.4, -W + 0.15), (-12.0, 12.4, W - 0.15), 0.12, "tin", 8)
    tb("GantryBeam", (-12.0, 11.6, -W + 0.15), (-12.0, 11.6, W - 0.15), 0.08, "tin", 8)
    bx("ExitSign", (-11.85, 11.7, -1.0), (0.05, 1.0, 2.4), "sign_green", pitch=-9, yaw=4, r=0.03)
    bx("ExitSignRim", (-11.79, 11.7, -1.0), (0.008, 0.9, 2.28), "bus_roof", pitch=-9, yaw=4)
    bx("ExitSignFace", (-11.775, 11.7, -1.0), (0.008, 0.84, 2.2), "sign_green", pitch=-9, yaw=4)
    for (y, hz) in ((0.4, 1.6), (0.0, 1.1), (-0.45, 1.4)):
        bx("ExitInk", (-11.76, 11.7 + y, -1.0 - y * 0.16), (0.006, 0.13, hz), "bus_roof", pitch=-9, yaw=4)
    bx("SpeedSign", (-11.86, 10.6, 2.6), (0.03, 0.55, 0.42), "bus_roof", pitch=30, r=0.03)
    tb("SpeedSignHang", (-12.0, 11.6, 2.9), (-11.9, 11.05, 2.75), 0.03, "tin", 5)
    # the car that went over where the deck ends: nose down on the fallen span
    at((-2.4, 6.75, 1.6), roll=-58.0, yaw=8)
    rb("CarBody", -2.0, 2.0, 0.0, 0.75, -0.85, 0.85, 0.2, "crush_blue")
    rb("CarCabin", -1.0, 0.9, 0.7, 1.3, -0.75, 0.75, 0.22, "crush_blue")
    bx("CarGlass", (-0.05, 1.02, -0.756), (0.8, 0.2, 0.004), "oil")
    bx("CarGlass", (-0.05, 1.02, 0.756), (0.8, 0.2, 0.004), "oil")
    for (x, z) in ((-1.25, -0.8), (1.25, -0.8), (-1.25, 0.8), (1.25, 0.8)):
        tb("CarWheel", (x, 0.1, z - 0.1 if z < 0 else z - 0.12), (x, 0.1, z + 0.12 if z < 0 else z + 0.1), 0.36, "rubber", 10)
    bx("CarTrunk", (1.95, 1.0, 0.0), (0.03, 0.45, 0.8), "crush_blue", roll=35, r=0.02)
    car_col = hull_col(box_pts(-2.0, 2.0, 0.0, 1.3, -0.85, 0.85))
    at()
    cols.append(car_col)
    for (x, z, sd) in ((-10.5, -5.6, 1), (-7.0, 3.2, 2), (2.0, -4.9, 3), (6.0, 5.0, 4), (11.5, -4.2, 5), (15.8, 3.6, 6), (-1.0, 4.9, 7)):
        tuft("Weeds", (x, 0.0, z), 0.55, 4920 + sd)
    leaves((7.4, 0.45, -4.9), 1.0, 4930, n=5, squash=0.6)
    cols.append(box_pts(-18.6, -15.2, 0.0, 7.9, -W - 0.3, W + 0.3))
    cols.append([(-17.0, 0.0, -W - 2.5), (-17.0, 0.0, W + 2.5), (-11.5, 0.0, -W - 1.0), (-11.5, 0.0, W + 1.0), (-15.2, 6.2, -W), (-15.2, 6.2, W), (-17.0, 7.0, -W), (-17.0, 7.0, W)])
    cols.append(box_pts(11.0, 16.2, 0.0, 1.2, -2.9, 4.1))
    col_parts(cols)


# ================================================================================================
# Ground dressing. Every piece lies within 6 cm of the surface it is placed on and has no
# collision: it is walked and slid over. The layout sets each prop on its surface (road 0.01,
# sidewalk 0.15, lawn 0); pieces start at local 0 so they rest on any of them. Overlapping flat
# pieces sit 8 mm apart in height so none share a plane.
def gpatch(base, c, r, y0, y1, mk, seed, n=11, sq=1.0, yaw=0.0, jag=0.38):
    """A flat irregular slab: the hull of n jittered points round c (x, z), r wide and r * sq deep,
    turned yaw degrees, from y0 to y1."""
    rnd = random.Random(seed)
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = []
    for k in range(n):
        a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / n
        rr = r * (1.0 - jag + jag * rnd.random())
        x, z = rr * math.cos(a), rr * math.sin(a) * sq
        for y in (y0, y1):
            pts.append(P((c[0] + x * cy - z * sy, y, c[1] + x * sy + z * cy)))
    return _hull(base, pts, mk, False)


def gcrack(base, a, b, y, seed, mk="tar", w=0.014, wig=0.12, weeds=0):
    """A crack from a to b (x, z): short dark strips end to end, wandering, alternating between two
    heights 8 mm apart so the overlapping ends never share a plane; `weeds` tufts along it."""
    rnd = random.Random(seed)
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.42))
    pts = [a]
    for k in range(1, n):
        t = k / n
        px, pz = -(b[1] - a[1]), b[0] - a[0]
        d = math.hypot(px, pz)
        o = rnd.uniform(-wig, wig)
        pts.append((a[0] + (b[0] - a[0]) * t + px / d * o, a[1] + (b[1] - a[1]) * t + pz / d * o))
    pts.append(b)
    for k in range(n):
        (x0, z0), (x1, z1) = pts[k], pts[k + 1]
        ln = math.hypot(x1 - x0, z1 - z0)
        yy = y + (0.008 if k % 2 else 0.0)
        bx(base, ((x0 + x1) / 2, yy - 0.003, (z0 + z1) / 2), (ln / 2 + 0.012, 0.003, w * (0.6 + 0.8 * rnd.random())), mk,
           yaw=-math.degrees(math.atan2(z1 - z0, x1 - x0)))
    for k in range(weeds):
        (x, z) = pts[rnd.randrange(1, len(pts) - 1)] if len(pts) > 2 else pts[0]
        tuft("Weeds", P((x, 0.0, z)), rnd.uniform(0.14, 0.3), seed * 7 + k)


def grubble(base, c, r, seed, n=10, mk="asphalt", big=0.2, y=0.03):
    """Broken slabs thrown round c: n tilted chunks on a ring of radius about r, and grit between."""
    rnd = random.Random(seed)
    for k in range(n):
        a = 2 * math.pi * (k + rnd.uniform(-0.35, 0.35)) / n
        rr = r * rnd.uniform(0.85, 1.25)
        hx, hz = big * rnd.uniform(0.5, 1.0), big * rnd.uniform(0.35, 0.75)
        bx(base, (c[0] + rr * math.cos(a), y + 0.012, c[1] + rr * math.sin(a)), (hx, 0.02, hz), mk,
           yaw=rnd.uniform(0, 180), pitch=rnd.uniform(-9, 9), roll=rnd.uniform(-9, 9), r=0.008)
    for k in range(n * 2):
        a, rr = rnd.uniform(0, 2 * math.pi), r * rnd.uniform(0.2, 1.5)
        s = rnd.uniform(0.018, 0.04)
        bx(base + "Grit", (c[0] + rr * math.cos(a), s * 0.75, c[1] + rr * math.sin(a)), (s, s * 0.6, s * 0.8), "grit",
           yaw=rnd.uniform(0, 180), roll=rnd.uniform(-20, 20))


def _blowout(R, seed, tufts, sapling):
    rnd = random.Random(seed)
    gpatch("Scorch", (0.0, 0.0), R * 1.25, 0.0, 0.014, "tar", seed + 1, 13, 0.9, rnd.uniform(0, 90))
    gpatch("Dirt", (0.0, 0.0), R, 0.0, 0.022, "mud", seed + 2, 12, 0.85, rnd.uniform(0, 90))
    gpatch("Soil", (R * 0.1, -R * 0.05), R * 0.62, 0.0, 0.03, "soil", seed + 3, 10, 0.8, rnd.uniform(0, 90))
    gpatch("SoilDark", (-R * 0.12, R * 0.1), R * 0.3, 0.0, 0.038, "bark_dk", seed + 4, 8, 0.9, rnd.uniform(0, 90))
    grubble("Chunk", (0.0, 0.0), R * 0.95, seed + 5, n=int(8 + R * 3), big=0.13 + R * 0.05)
    for k in range(int(4 + R * 2)):   # cracks running out from the rim
        a = 2 * math.pi * k / int(4 + R * 2) + rnd.uniform(-0.3, 0.3)
        r0, r1 = R * 1.3, R * rnd.uniform(1.7, 2.3)
        gcrack("Crack", (r0 * math.cos(a), r0 * math.sin(a) * 0.9), (r1 * math.cos(a + 0.2), r1 * math.sin(a + 0.2) * 0.9), 0.02, seed + 20 + k, weeds=1 if k % 2 else 0)
    for k in range(tufts):
        a, rr = rnd.uniform(0, 2 * math.pi), R * rnd.uniform(0.1, 0.8)
        tuft("Weeds", (rr * math.cos(a), 0.02, rr * math.sin(a) * 0.85), rnd.uniform(0.22, 0.5), seed + 40 + k)
    for k in range(tufts // 2):
        a, rr = rnd.uniform(0, 2 * math.pi), R * rnd.uniform(0.2, 0.7)
        x, z = rr * math.cos(a), rr * math.sin(a) * 0.85
        tube("FlowerStem", (x, 0.02, z), (x, 0.2, z), 0.006, "leaf_dk", 4)
        ball("Flower", (x, 0.215, z), 0.028, ("flower_y", "flower_w")[k % 2], 2, 6)
    if sapling:   # a young tree come up through the middle
        x, z = -R * 0.15, R * 0.08
        tube("SaplingStem", (x, 0.02, z), (x + 0.05, 0.75, z + 0.02), 0.022, "bark", 6)
        tube("SaplingStem", (x + 0.05, 0.75, z + 0.02), (x - 0.02, 1.3, z - 0.03), 0.014, "bark", 5)
        for (dx, dy, dz, r, sd) in ((0.1, 1.05, 0.05, 0.2, 1), (-0.12, 1.3, -0.05, 0.24, 2), (0.04, 1.5, 0.08, 0.17, 3)):
            clump("LeafSapling", (x + dx, dy, z + dz), r, "leaf", seed + 60 + sd)


def road_blowout():
    """A blast hole in the road (about 5 m with its cracks): scorched tar round a bed of dirt and
    dark soil, the asphalt thrown back in tilted slabs and grit, cracks running out with weeds in
    them, grass and dandelions and a sapling come up through the middle."""
    _blowout(1.45, 6100, 9, True)


def road_blowout_small():
    """A smaller hole (about 2.6 m): dirt, broken slabs, a few cracks and weeds."""
    _blowout(0.75, 6200, 5, False)


def road_cracks():
    """A run of cracked road (7 m along x): one long wandering crack with branches, tar sealing
    poured over part of it long ago, weeds along it and two sunken alligator patches."""
    gcrack("Crack", (-3.5, -0.3), (3.5, 0.45), 0.02, 6301, w=0.02, wig=0.2, weeds=5)
    for (k, (x0, z0, x1, z1)) in enumerate(((-1.9, -0.1, -2.7, -1.5), (-0.4, 0.1, 0.5, 1.6), (1.6, 0.3, 2.6, -0.9), (2.4, 0.4, 3.1, 1.4))):
        gcrack("Branch", (x0, z0), (x1, z1), 0.02, 6310 + k, w=0.013, weeds=1)
    gcrack("Seal", (-3.3, -0.62), (-0.6, -0.3), 0.012, 6320, mk="oil", w=0.045, wig=0.05)
    for (k, (x, z, r)) in enumerate(((-0.9, 0.75, 0.5), (2.2, -0.2, 0.42))):
        gpatch("Alligator", (x, z), r, 0.0, 0.016, "grit", 6330 + k, 9, 0.8, 30 * k)
        for j in range(6):   # spokes out from the middle: they never cross
            a = j * 1.047 + k * 0.4
            gcrack("AlligatorCrack", (x + r * 0.14 * math.cos(a), z + r * 0.11 * math.sin(a)), (x + r * 0.62 * math.cos(a + 0.25), z + r * 0.5 * math.sin(a + 0.25)), 0.026, 6340 + k * 10 + j, w=0.009, wig=0.03)


def tar_patch():
    """Old road repairs (3 x 2.4 m): two squared tar patches of different ages, one sunk and
    cracked again, a strip trench patch across, sealing squiggles round their edges."""
    rb("PatchOld", -1.5, 0.1, 0.0, 0.016, -1.2, 0.2, 0.004, "grit")
    rb("PatchNew", -0.2, 1.5, 0.0, 0.024, -0.3, 1.2, 0.004, "tar")
    rb("Trench", -1.3, 1.4, 0.0, 0.032, -0.75, -0.48, 0.004, "oil")
    for (k, (a, b)) in enumerate((((-1.35, -1.2), (-0.05, -1.2)), ((0.1, -1.05), (0.1, -0.9)), ((-1.5, 0.05), (-1.5, -1.05)), ((-0.05, 1.2), (1.35, 1.2)), ((1.5, 1.05), (1.5, -0.15)))):
        gcrack("Seal", a, b, 0.04, 6400 + k, mk="oil", w=0.03, wig=0.03)
    gcrack("Crack", (-1.3, -0.2), (-0.3, -1.1), 0.04, 6410, w=0.012, weeds=2)
    grubble("Chunk", (0.9, 0.5), 0.25, 6420, n=4, big=0.07)


def walk_break():
    """A stretch of broken sidewalk (3.2 x 2 m): flags heaved and tilted by a root, one cracked in
    two, one gone with soil and weeds in its bed, the root itself, grit and grass in the joints."""
    rnd = random.Random(6500)
    gpatch("Bed", (0.0, 0.0), 1.75, 0.0, 0.012, "mud", 6501, 12, 0.6)
    k = 0
    for i in range(4):
        for j in range(2):
            x, z = -1.2 + i * 0.8, -0.4 + j * 0.8
            k += 1
            if k == 6:    # the missing flag: soil, weeds
                gpatch("Soil", (x, z), 0.42, 0.0, 0.02, "soil", 6510, 9)
                for q in range(4):
                    tuft("Weeds", (x + rnd.uniform(-0.25, 0.25), 0.02, z + rnd.uniform(-0.25, 0.25)), rnd.uniform(0.2, 0.42), 6520 + q)
                continue
            if k == 3:    # cracked in two
                for (dx, rl) in ((-0.2, 4.0), (0.2, -5.0)):
                    bx("Flag", (x + dx, 0.034, z), (0.185, 0.02, 0.385), "flag", roll=rl, yaw=rnd.uniform(-3, 3), r=0.006)
                continue
            bx("Flag", (x, 0.032 + 0.004 * (k % 3), z), (0.385, 0.02, 0.385), "flag",
               yaw=rnd.uniform(-4, 4), pitch=rnd.uniform(-4.5, 4.5), roll=rnd.uniform(-4.5, 4.5), r=0.006)
    tb("Root", (-1.6, 0.03, 0.75), (-0.3, 0.045, 0.1), 0.04, "root", 6, r1=0.03)
    tb("Root", (-0.3, 0.045, 0.1), (0.9, 0.035, -0.35), 0.03, "root", 6, r1=0.018)
    tb("RootBranch", (-0.3, 0.045, 0.1), (0.2, 0.03, 0.85), 0.022, "root", 5, r1=0.012)
    for q in range(6):
        tuft("Weeds", (-1.2 + q * 0.47 + rnd.uniform(-0.1, 0.1), 0.01, rnd.choice((-0.82, 0.0, 0.82)) + rnd.uniform(-0.03, 0.03)), rnd.uniform(0.12, 0.26), 6530 + q)
    grubble("Chip", (0.4, 0.0), 0.9, 6540, n=5, mk="flag", big=0.06)


def manhole():
    """A manhole (1 m): an iron frame ring set in a concrete collar, the cover with its raised
    lug pattern and two pick holes, the cover shifted half off its seat, dark below."""
    lathe("Collar", [(0.56, 0.0), (0.56, 0.012), (0.0, 0.012)], "grit", 12)
    lathe("Shaft", [(0.39, 0.0), (0.39, 0.024), (0.0, 0.024)], "oil", 20)
    ring_lathe("Frame", [(0.4, 0.0), (0.4, 0.036), (0.46, 0.036), (0.47, 0.0)], "grate", 20)
    lathe("Cover", [(0.385, 0.036), (0.385, 0.054), (0.37, 0.058), (0.0, 0.058)], "frame_hi", 20, c=(0.2, 0.11))
    at((0.2, 0.0, 0.11), yaw=18)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(i, j) > 2.3:
                continue
            bx("CoverLug", (i * 0.12, 0.064, j * 0.12), (0.034, 0.006, 0.034), "grate", yaw=45)
    for sx in (-0.26, 0.26):
        bx("PickHole", (sx, 0.064, 0.0), (0.03, 0.006, 0.012), "oil")
    at()


def storm_drain():
    """A curb storm drain (1.2 m, the curb side is -z): an iron grate in its frame, slots choked
    with leaves and a can, a silt fan washed out across the road in front of it."""
    gpatch("Silt", (0.0, 0.5), 0.62, 0.0, 0.012, "grit", 6700, 11, 0.42)
    gpatch("SiltWet", (0.1, 0.42), 0.34, 0.0, 0.02, "tar", 6701, 9, 0.4)
    rb("Frame", -0.6, 0.6, 0.0, 0.024, -0.28, 0.28, 0.006, "frame_hi")
    rb("Pit", -0.53, 0.53, 0.0, 0.036, -0.21, 0.21, 0.004, "oil")
    for k in range(8):
        x = -0.46 + k * 0.1314
        bx("Bar", (x, 0.042, 0.0), (0.028, 0.006, 0.2), "grate")
    for z in (-0.1, 0.1):
        bx("CrossBar", (0.0, 0.054, z), (0.5, 0.006, 0.016), "grate")
    rnd = random.Random(6710)
    for k in range(9):   # leaves caught on the bars, in three layers so none share a plane
        bx("LeafLitter", (-0.44 + k * 0.11, 0.07 + 0.01 * (k % 3), rnd.choice((-0.16, -0.03, 0.04, 0.17))), (0.05, 0.003, 0.03), rnd.choice(("dead_leaf", "root", "dead_leaf")), yaw=rnd.uniform(0, 180))
    tb("Can", (0.28, 0.08, 0.02), (0.4, 0.08, 0.05), 0.032, "can_red", 8)


def puddle():
    """A puddle (2.2 m): a muddy rim, dark standing water in two pools, a paler sheen where the
    sky shows in it, leaves afloat."""
    gpatch("Mud", (0.0, 0.0), 1.15, 0.0, 0.012, "soil", 6800, 15, 0.7, 15, jag=0.3)
    gpatch("Water", (-0.15, 0.0), 0.82, 0.0, 0.02, "puddle", 6801, 12, 0.62, 10, jag=0.25)
    gpatch("Water", (0.75, 0.25), 0.36, 0.0, 0.021, "puddle", 6802, 9, 0.7, 50, jag=0.25)
    gpatch("Sheen", (-0.3, -0.05), 0.4, 0.0, 0.028, "puddle_lt", 6803, 9, 0.4, 25, jag=0.3)
    gpatch("Sheen", (0.3, 0.12), 0.2, 0.0, 0.029, "puddle_lt", 6804, 8, 0.45, -10, jag=0.3)
    rnd = random.Random(6810)
    for k in range(6):
        ob("LeafLitter", (rnd.uniform(-0.7, 0.6), 0.034, rnd.uniform(-0.3, 0.3)), (0.05, 0.004, 0.03), rnd.choice(("dead_leaf", "leaf")), yaw=rnd.uniform(0, 180))


def grass_patch():
    """A stand of tall grass (2 m): clumps of long blades in three heights round a bald earth
    middle, seed heads, clover at the edge and a few dandelions."""
    rnd = random.Random(6900)
    gpatch("Earth", (0.0, 0.0), 0.55, 0.0, 0.012, "mud", 6901, 9, 0.8)
    for k in range(16):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 1.0)
        x, z = rr * math.cos(a), rr * math.sin(a) * 0.8
        h = rnd.choice((0.3, 0.45, 0.62))
        tuft("Weeds", (x, 0.0, z), h, 6910 + k)
        if k % 4 == 0:
            tube("SeedStem", (x, 0.0, z), (x + 0.04, h + 0.12, z + 0.02), 0.006, "weeds", 4)
            tb("SeedHead", (x + 0.04, h + 0.12, z + 0.02), (x + 0.055, h + 0.24, z + 0.03), 0.016, "dead_leaf", 5, r1=0.004)
    for k in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        x, z = 0.95 * math.cos(a), 0.75 * math.sin(a)
        gpatch("Clover", (x, z), 0.16, 0.0, 0.02 + 0.008 * (k % 2), "clover", 6930 + k, 7)
    for k in range(4):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.5, 0.9)
        x, z = rr * math.cos(a), rr * math.sin(a) * 0.8
        tube("FlowerStem", (x, 0.0, z), (x, 0.16, z), 0.006, "leaf_dk", 4)
        ball("Flower", (x, 0.175, z), 0.03, "flower_y", 2, 6)


def wildflowers():
    """A drift of wildflowers (2.4 x 1.4 m): poppies, daisies and yellow heads on thin stems over
    low leafy clumps, a few gone to seed."""
    rnd = random.Random(7000)
    for k in range(7):
        x, z = rnd.uniform(-0.95, 0.95), rnd.uniform(-0.5, 0.5)
        clump("LeafLow", (x, 0.07, z), rnd.uniform(0.13, 0.2), "leaf", 7010 + k, squash=0.5)
    for k in range(22):
        x, z = rnd.uniform(-1.15, 1.15), rnd.uniform(-0.65, 0.65)
        h = rnd.uniform(0.22, 0.5)
        lx, lz = rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)
        tube("FlowerStem", (x, 0.0, z), (x + lx, h, z + lz), 0.006, "leaf_dk", 4)
        mk = ("flower_r", "flower_w", "flower_y", "flower_r", "flower_w")[k % 5]
        if k % 7 == 6:
            ball("SeedHead", (x + lx, h + 0.02, z + lz), 0.035, "board_white", 2, 6)
        else:
            lathe("Flower", [(0.0, h - 0.004), (0.045, h + 0.012), (0.03, h + 0.022), (0.0, h + 0.016)], mk, 6, c=(x + lx, z + lz))
            ball("FlowerEye", (x + lx, h + 0.022, z + lz), 0.014, "flower_y" if mk != "flower_y" else "dead_leaf", 2, 5)
    for k in range(6):
        tuft("Weeds", (rnd.uniform(-1.1, 1.1), 0.0, rnd.uniform(-0.6, 0.6)), rnd.uniform(0.2, 0.34), 7050 + k)


def leaf_litter():
    """A drift of fallen leaves (2 m): a low heap blown against something, loose leaves trailing
    off downwind, a few twigs."""
    rnd = random.Random(7100)
    gpatch("LeafHeap", (0.0, -0.25), 0.7, 0.0, 0.03, "dead_leaf", 7101, 11, 0.5, 5)
    gpatch("LeafHeap", (0.1, -0.3), 0.4, 0.0, 0.05, "root", 7102, 9, 0.5, -10)
    for k in range(34):
        x = rnd.uniform(-1.0, 1.0)
        z = -0.3 + abs(rnd.gauss(0.0, 0.5)) * (1 if rnd.random() < 0.85 else -0.4)
        ob("LeafLitter", (x, 0.006 + 0.008 * (k % 2), z), (0.05, 0.004, 0.03), rnd.choice(("dead_leaf", "root", "leaf", "dead_leaf", "line_yellow")), yaw=rnd.uniform(0, 180))
    for k in range(3):
        x, z = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.2, 0.6)
        a = rnd.uniform(0, math.pi)
        tb("Twig", (x, 0.012, z), (x + 0.3 * math.cos(a), 0.016, z + 0.3 * math.sin(a)), 0.008, "root", 4)


# ================================================================================================
# Yard and alley dressing: solid, each with its own collision, none taller than 1.05 m.
def _pallet(c, yaw=0.0, pitch=0.0, roll=0.0, broken=False):
    """One shipping pallet (1.2 x 0.14 x 1.0 m) at c: three stringers, seven deck boards (one gone
    and one snapped when `broken`), three bottom boards."""
    at(c, yaw=yaw, pitch=pitch, roll=roll)
    for z in (-0.44, 0.0, 0.44):
        rb("Stringer", -0.6, 0.6, 0.022, 0.118, z - 0.045, z + 0.045, 0.006, "pallet_dk")
    for k in range(7):
        x = -0.54 + k * 0.18
        if broken and k == 4:
            continue
        if broken and k == 2:
            rb("DeckBoard", x - 0.05, x + 0.05, 0.118, 0.14, -0.5, 0.02, 0.004, "pallet")
            continue
        rb("DeckBoard", x - 0.05, x + 0.05, 0.118, 0.14, -0.5, 0.5, 0.004, "pallet")
    for x in (-0.54, 0.0, 0.54):
        rb("BottomBoard", x - 0.05, x + 0.05, 0.0, 0.022, -0.5, 0.5, 0.004, "pallet")
    at()


def trash_bags():
    """A heap of trash bags (1.9 x 1.3 m, 0.7 m high): black and white sacks slumped on each
    other, one split with its litter out, a pizza box, a bottle crate under them, flies' worth
    of leaves blown against it."""
    for (k, (x, y, z, r, mk, sq)) in enumerate(((-0.45, 0.0, 0.0, 0.36, "bag", 1.0), (0.2, 0.0, -0.15, 0.34, "bag", 0.95), (0.55, 0.0, 0.3, 0.3, "bag_white", 1.0),
                                                (-0.1, 0.0, 0.42, 0.3, "bag", 0.9), (-0.12, 0.3, 0.04, 0.27, "bag", 0.9), (0.34, 0.27, 0.08, 0.24, "bag_white", 0.9),
                                                (-0.75, 0.0, 0.4, 0.24, "bag_white", 0.9))):
        h = r * 1.15 * sq   # a tied sack: a slumped belly, gathered shoulders, the neck and its tuft above the tie
        lathe("Bag", [(0.0, y), (r * 0.82, y + 0.015), (r, y + h * 0.3), (r * 0.94, y + h * 0.55), (r * 0.62, y + h * 0.84), (r * 0.16, y + h), (0.0, y + h)], mk, 9, c=(x, z))
        lathe("BagNeck", [(r * 0.14, y + h - 0.02), (r * 0.1, y + h + 0.03), (r * 0.26, y + h + 0.1), (r * 0.2, y + h + 0.12), (0.0, y + h + 0.09)], mk, 7, c=(x, z))
        tb("BagTie", (x, y + h + 0.018, z), (x, y + h + 0.04, z), r * 0.15, "tape" if mk == "bag" else "stop_red", 7)
        for j in range(3):   # creases down the belly
            a = k * 1.3 + j * 2.1
            tb("BagCrease", (x + r * 0.6 * math.cos(a), y + h * 0.86, z + r * 0.6 * math.sin(a)), (x + r * 1.0 * math.cos(a + 0.2), y + h * 0.34, z + r * 1.0 * math.sin(a + 0.2)), 0.012, mk, 4, r1=0.02)
    rb("Crate", 0.55, 0.95, 0.0, 0.26, -0.5, -0.15, 0.012, "drum_red")
    for k in range(3):
        tb("Bottle", (0.65 + k * 0.1, 0.26, -0.33), (0.65 + k * 0.1, 0.36, -0.33), 0.028, "leaf_dk", 6, r1=0.012)
    bx("PizzaBox", (-0.62, 0.02, -0.38), (0.2, 0.02, 0.2), "card", yaw=20)
    bx("PizzaLid", (-0.66, 0.13, -0.55), (0.2, 0.012, 0.16), "card", yaw=20, pitch=-52)
    rnd = random.Random(7230)
    for k in range(10):   # what came out of the split bag
        x, z = 0.7 + rnd.uniform(-0.25, 0.3), 0.55 + rnd.uniform(-0.2, 0.25)
        if k % 3 == 0:
            tb("Can", (x, 0.032, z), (x + 0.11 * math.cos(k), 0.032, z + 0.11 * math.sin(k)), 0.032, ("can_red", "tin")[k % 2], 7)
        else:
            ob("Litter", (x, 0.006 + 0.008 * (k % 2), z), (0.06, 0.004, 0.04), ("wrapper", "board_white", "card")[k % 3], yaw=rnd.uniform(0, 180))
    col_parts([box_pts(-0.8, 0.85, 0.0, 0.36, -0.45, 0.7), box_pts(-0.4, 0.55, 0.36, 0.6, -0.25, 0.35), box_pts(0.55, 0.95, 0.0, 0.3, -0.5, -0.15)])


def pallet_stack():
    """Pallets (1.5 x 1.3 m, 0.6 m): three stacked a little askew, a broken one leaned on them,
    a strap and a torn shrink-wrap rag, weeds through the slats."""
    _pallet((0.0, 0.0, 0.0), yaw=2)
    _pallet((0.02, 0.146, 0.03), yaw=-5)
    _pallet((-0.03, 0.292, -0.02), yaw=4, broken=True)
    _pallet((0.86, 0.54, 0.0), yaw=90, pitch=0, roll=-66, broken=True)
    bx("Wrap", (-0.2, 0.445, 0.2), (0.3, 0.004, 0.22), "bag_white", yaw=30, roll=4)
    bx("WrapTail", (-0.56, 0.3, 0.5), (0.1, 0.16, 0.004), "bag_white", yaw=12, pitch=8)
    tb("Strap", (-0.62, 0.02, -0.3), (-0.62, 0.44, -0.3), 0.012, "tape", 4)
    tb("Strap", (-0.62, 0.44, -0.3), (0.2, 0.445, -0.3), 0.012, "tape", 4)
    for (x, z, sd) in ((-0.3, 0.6, 1), (0.4, -0.58, 2), (-0.68, -0.1, 3)):
        tuft("Weeds", (x, 0.0, z), 0.3, 7300 + sd)
    col_parts([box_pts(-0.64, 0.64, 0.0, 0.44, -0.54, 0.54), [(0.6, 0.0, -0.6), (0.6, 0.0, 0.6), (1.05, 0.0, -0.6), (1.05, 0.0, 0.6), (0.62, 0.58, -0.6), (0.62, 0.58, 0.6)]])


def _crate(c, s, h, yaw=0.0, roll=0.0, mk="pallet", open_top=False):
    """A slatted wooden crate, s wide and h high, at c (its floor center)."""
    at(c, yaw=yaw, roll=roll)
    rb("CrateCore", -s / 2 + 0.02, s / 2 - 0.02, 0.02, h - (0.06 if open_top else 0.02), -s / 2 + 0.02, s / 2 - 0.02, 0.004, "pallet_dk")
    n = max(3, int(h / 0.14))
    for k in range(n):
        y0 = 0.012 + (h - 0.024) * k / n
        y1 = y0 + (h - 0.024) / n - 0.018
        for sg in (-1, 1):
            rb("CrateSlat", -s / 2, s / 2, y0, y1, sg * s / 2 - 0.012, sg * s / 2 + 0.012, 0.004, mk)
            rb("CrateSlat", sg * s / 2 - 0.012, sg * s / 2 + 0.012, y0, y1, -s / 2 + 0.02, s / 2 - 0.02, 0.004, mk)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rb("CratePost", sx * s / 2 - 0.03, sx * s / 2 + 0.03, 0.0, h, sz * s / 2 - 0.03, sz * s / 2 + 0.03, 0.005, "pallet_dk")
    if not open_top:
        for k in range(4):
            x0 = -s / 2 + s * k / 4
            rb("CrateLid", x0 + 0.006, x0 + s / 4 - 0.006, h - 0.006, h + 0.018, -s / 2 - 0.01, s / 2 + 0.01, 0.004, mk)
    at()


def crate_pile():
    """Crates (1.9 x 1.4 m, 0.95 m): a big one with a small one on it, an open one with straw
    spilling, one tipped on its side, a stencil and a loose lid on the ground."""
    _crate((-0.35, 0.0, 0.0), 0.8, 0.62, yaw=6)
    _crate((-0.4, 0.64, 0.05), 0.46, 0.3, yaw=-14)
    _crate((0.55, 0.0, -0.25), 0.6, 0.5, yaw=-8, open_top=True)
    _crate((0.55, 0.0, 0.52), 0.5, 0.42, yaw=24, roll=0)
    bx("Stencil", (-0.35 + 0.0, 0.34, -0.418), (0.2, 0.09, 0.004), "oil", yaw=-6)
    for k in range(8):
        a = k * 0.8
        tb("Straw", (0.55 + 0.12 * math.cos(a), 0.44, -0.25 + 0.12 * math.sin(a)), (0.55 + 0.34 * math.cos(a), 0.52 + 0.05 * (k % 3), -0.25 + 0.34 * math.sin(a)), 0.008, "line_yellow", 4)
    blob("StrawHeap", (0.55, 0.42, -0.25), 0.22, "line_yellow", 7401, squash=0.45)
    bx("LooseLid", (1.05, 0.02, 0.1), (0.3, 0.014, 0.3), "pallet", yaw=35)
    for (x, z, sd) in ((-0.9, 0.3, 1), (0.1, 0.65, 2)):
        tuft("Weeds", (x, 0.0, z), 0.3, 7410 + sd)
    col_parts([box_pts(-0.78, 0.08, 0.0, 0.64, -0.43, 0.43), box_pts(-0.65, -0.15, 0.64, 0.95, -0.2, 0.3),
               box_pts(0.23, 0.87, 0.0, 0.5, -0.57, 0.07), box_pts(0.28, 0.82, 0.0, 0.44, 0.25, 0.79)])


def _drum(c, mk, yaw=0.0, roll=0.0, dent=False):
    """A 200 l steel drum (0.58 m across, 0.88 m) standing at c, or lying when roll is 90."""
    at(c, yaw=yaw, roll=roll)
    tb("Drum", (0.0, 0.0, 0.0), (0.0, 0.88, 0.0), 0.285, mk, 14)
    for y in (0.0, 0.29, 0.59, 0.86):
        tb("DrumHoop", (0.0, y, 0.0), (0.0, y + 0.03, 0.0), 0.297, mk, 14)
    tb("DrumLid", (0.0, 0.88, 0.0), (0.0, 0.892, 0.0), 0.262, "drum_lid", 14)
    tb("DrumBung", (0.14, 0.892, 0.08), (0.14, 0.915, 0.08), 0.035, "frame_hi", 8)
    tb("DrumBung", (-0.16, 0.892, -0.05), (-0.16, 0.908, -0.05), 0.02, "frame_hi", 6)
    bx("DrumLabel", (0.0, 0.45, -0.296), (0.13, 0.1, 0.004), "placard", r=0.0)
    bx("DrumLabelInk", (0.0, 0.45, -0.305), (0.07, 0.05, 0.004), "oil", roll=45)
    tb("DrumRust", (0.0, 0.03, 0.0), (0.0, 0.16, 0.0), 0.306, "rust", 14, r1=0.3)
    if dent:
        bx("DrumDent", (0.2, 0.62, -0.22), (0.1, 0.12, 0.03), "drum_lid", yaw=-40, r=0.02)
    at()


def barrel_group():
    """Oil drums (1.7 x 1.5 m, 0.92 m): two standing (one dented, its lid off and full of
    rainwater), one on its side leaking a dark stain, a funnel and a jerry can."""
    _drum((-0.35, 0.0, -0.2), "drum_blue", yaw=20)
    _drum((0.3, 0.0, -0.3), "drum_red", yaw=-50, dent=True)
    _drum((0.2, 0.297, 0.55), "drum_blue", yaw=100, roll=90)
    gpatch("OilStain", (0.95, 0.5), 0.5, 0.0, 0.012, "oil", 7500, 10, 0.7, 20)
    gpatch("OilStain", (1.25, 0.62), 0.22, 0.0, 0.02, "oil", 7501, 8, 0.8)
    rb("JerryCan", -0.95, -0.6, 0.0, 0.46, 0.28, 0.44, 0.03, "dump_green")
    tb("JerrySpout", (-0.66, 0.46, 0.36), (-0.62, 0.53, 0.36), 0.025, "oil", 6)
    bx("JerryHandle", (-0.8, 0.49, 0.36), (0.09, 0.012, 0.02), "dump_green", r=0.008)
    tb("Funnel", (-0.35, 0.915, -0.12), (-0.35, 0.99, -0.12), 0.02, "tin", 8, r1=0.11)
    for (x, z, sd) in ((-0.75, -0.45, 1), (0.75, -0.55, 2), (-0.2, 0.75, 3)):
        tuft("Weeds", (x, 0.0, z), 0.32, 7510 + sd)
    col_parts([cyl_pts(-0.35, -0.2, 0.3, 0.0, 0.92, 8), cyl_pts(0.3, -0.3, 0.3, 0.0, 0.92, 8),
               box_pts(-0.3, 0.65, 0.0, 0.6, 0.25, 0.85), box_pts(-0.95, -0.6, 0.0, 0.46, 0.28, 0.44)])


def cardboard_pile():
    """Flattened boxes (1.7 x 1.2 m, 0.5 m): a soggy stack tied with twine, two boxes still
    standing (one caved in), flaps open, packing tape, a rain-warped sheet slid off."""
    for k in range(5):
        bx("Flat", (-0.35 + 0.02 * (k % 2), 0.022 + k * 0.042, 0.0), (0.5 - 0.02 * k, 0.018, 0.36 - 0.01 * k), "card", yaw=(-6, 4, -2, 7, 0)[k], r=0.004)
    tb("Twine", (-0.35, 0.0, -0.4), (-0.35, 0.225, -0.38), 0.008, "tape", 4)
    tb("Twine", (-0.35, 0.225, -0.38), (-0.35, 0.225, 0.38), 0.008, "tape", 4)
    tb("Twine", (-0.35, 0.225, 0.38), (-0.35, 0.0, 0.4), 0.008, "tape", 4)
    rb("Box", 0.3, 0.8, 0.0, 0.42, -0.3, 0.2, 0.01, "card")
    bx("BoxTape", (0.55, 0.424, -0.05), (0.25, 0.004, 0.03), "tape")
    bx("BoxFlap", (0.55, 0.4, 0.29), (0.24, 0.006, 0.1), "card")
    bx("BoxFlap", (0.88, 0.388, -0.05), (0.09, 0.006, 0.24), "card")
    at((0.55, 0.0, 0.62), yaw=30)
    rb("BoxCaved", -0.22, 0.22, 0.0, 0.26, -0.18, 0.18, 0.01, "card")
    bx("BoxCavedTop", (0.0, 0.25, 0.0), (0.2, 0.01, 0.16), "pallet_dk", roll=10, pitch=6)
    at()
    bx("Sheet", (-0.3, 0.02, 0.62), (0.4, 0.008, 0.26), "card", yaw=-25, roll=3)
    for (x, z, sd) in ((-0.9, 0.2, 1), (0.95, 0.4, 2)):
        tuft("Weeds", (x, 0.0, z), 0.26, 7600 + sd)
    col_parts([box_pts(-0.87, 0.17, 0.0, 0.23, -0.38, 0.38), box_pts(0.3, 0.96, 0.0, 0.5, -0.3, 0.36), box_pts(0.3, 0.8, 0.0, 0.27, 0.42, 0.82)])


def planter_box():
    """A sidewalk planter gone wild (1.8 x 0.7 m, 0.5 m box): a cast-concrete trough on two feet
    with a chamfered rim and a cracked corner, soil, a shrub that has outgrown it, grasses,
    trailing ivy down one side, marigolds, a drink cup someone left."""
    for x in (-0.6, 0.6):
        rb("Foot", x - 0.12, x + 0.12, 0.0, 0.06, -0.3, 0.3, 0.012, "planter_dk")
    rb("Trough", -0.9, 0.9, 0.05, 0.44, -0.35, 0.35, 0.03, "planter")
    for (x0, x1, z0, z1) in ((-0.93, 0.93, -0.38, -0.27), (-0.93, 0.93, 0.27, 0.38), (-0.93, -0.82, -0.27, 0.27), (0.82, 0.93, -0.27, 0.27)):
        rb("Rim", x0, x1, 0.43, 0.5, z0, z1, 0.02, "planter")
    rb("Soil", -0.84, 0.84, 0.38, 0.47, -0.29, 0.29, 0.02, "soil")
    for sg in (-1, 1):
        bx("Panel", (0.0, 0.25, sg * 0.354), (0.6, 0.1, 0.008), "planter_dk", r=0.004)
    bx("Crack", (0.78, 0.27, -0.357), (0.012, 0.16, 0.008), "oil", roll=14)
    bx("Crack", (0.84, 0.16, -0.357), (0.01, 0.08, 0.008), "oil", roll=-24)
    bx("Chip", (1.05, 0.03, -0.5), (0.07, 0.03, 0.05), "planter", yaw=30, roll=12, r=0.01)
    for (x, y, z, r, sd, mk) in ((-0.3, 0.66, 0.0, 0.3, 1, "leaf"), (0.05, 0.78, 0.05, 0.26, 2, "leaf_dk"), (-0.52, 0.58, -0.08, 0.2, 3, "leaf_dk"), (0.3, 0.6, -0.05, 0.2, 4, "leaf")):
        clump("LeafShrub", (x, y, z), r, mk, 7700 + sd)
    tube("ShrubStem", (-0.15, 0.45, 0.0), (-0.1, 0.7, 0.02), 0.025, "bark", 6)
    for k in range(5):   # ivy trailing over the rim and down the +z face
        x = 0.35 + k * 0.1
        tube("IvyVine", (x, 0.47, 0.2), (x + 0.02, 0.5, 0.39), 0.008, "leaf_dk", 4)
        tube("IvyVine", (x + 0.02, 0.5, 0.39), (x + 0.04 * (k % 2), 0.18 + 0.05 * (k % 3), 0.375), 0.008, "leaf_dk", 4)
        for j in range(3):
            ob("LeafIvy", (x + 0.03 * ((j + k) % 2), 0.42 - j * 0.09, 0.385), (0.035, 0.03, 0.004), "leaf", yaw=0, roll=30 * (j - 1))
    for (x, z, sd) in ((0.62, 0.1, 1), (0.72, -0.12, 2), (-0.75, 0.15, 3)):
        tuft("Weeds", (x, 0.47, z), 0.36, 7720 + sd)
    for (k, (x, z)) in enumerate(((0.45, -0.18), (0.55, 0.16), (-0.7, -0.14), (0.2, 0.2))):
        tube("FlowerStem", (x, 0.47, z), (x, 0.6, z), 0.006, "leaf_dk", 4)
        ball("Flower", (x, 0.615, z), 0.03, ("flower_y", "tank_band")[k % 2], 2, 6)
    tb("Cup", (-0.86, 0.5, 0.3), (-0.86, 0.6, 0.3), 0.03, "board_white", 8, r1=0.04)
    tb("CupStraw", (-0.86, 0.6, 0.3), (-0.83, 0.68, 0.31), 0.005, "stop_red", 4)
    col_parts([box_pts(-0.93, 0.93, 0.0, 0.5, -0.38, 0.38)])


def tree_pit():
    """A street tree's pit (1.4 m square): an iron grate in four leaves round the trunk hole with
    its slots, one leaf heaved up by a root, the dead young tree snapped off at knee height with
    its stake and tie still on, suckers coming from the base, weeds in the slots."""
    for (k, (sx, sz)) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        up = k == 3
        at((sx * 0.352, 0.055 if up else 0.0, sz * 0.352), roll=(7.0 if up else 0.0), pitch=(-5.0 if up else 0.0))
        rb("GrateLeaf", -0.342, 0.342, 0.0, 0.03, -0.342, 0.342, 0.006, "grate")
        for i in range(5):
            bx("GrateSlot", (-0.22 + i * 0.11, 0.036, 0.0), (0.02, 0.005, 0.24), "oil")
        at()
    lathe("PitSoil", [(0.3, 0.0), (0.3, 0.04), (0.0, 0.05)], "soil", 10)
    tube("Trunk", (0.0, 0.03, 0.0), (0.03, 0.5, 0.0), 0.06, "bark", 8)
    tb("TrunkSnap", (0.03, 0.5, 0.0), (0.08, 0.62, 0.02), 0.055, "pallet", 6, r1=0.012)
    tube("Stake", (0.22, 0.0, 0.12), (0.2, 1.0, 0.1), 0.022, "pallet_dk", 5)
    tube("Tie", (0.03, 0.44, 0.0), (0.2, 0.46, 0.1), 0.012, "rubber", 4)
    for (k, (dx, dz, h)) in enumerate(((0.08, -0.06, 0.5), (-0.09, 0.04, 0.38), (-0.02, 0.1, 0.44))):
        tube("Sucker", (dx * 0.6, 0.04, dz * 0.6), (dx * 1.6, h, dz * 1.6), 0.01, "bark", 4)
        clump("LeafSucker", (dx * 1.7, h + 0.05, dz * 1.7), 0.09, "leaf_lt", 7800 + k)
    tb("Root", (0.1, 0.035, 0.1), (0.5, 0.07, 0.46), 0.035, "root", 6, r1=0.02)
    for (x, z, sd) in ((-0.5, -0.3, 1), (-0.25, 0.5, 2), (0.55, -0.5, 3), (0.42, 0.55, 4)):
        tuft("Weeds", (x, 0.03, z), 0.24, 7810 + sd)
    col_parts([cyl_pts(0.02, 0.0, 0.08, 0.0, 0.6, 6)])


def stump():
    """A cut tree stump (0.9 m, 0.45 m high): flared roots into the ground, bark in plates, the
    saw-cut top with its rings and a wedge taken out, shelf fungus up one side, sawdust and a
    seedling in a root's crook."""
    lathe("StumpBark", [(0.46, 0.0), (0.36, 0.1), (0.31, 0.25), (0.3, 0.43), (0.0, 0.43)], "bark", 10)
    lathe("StumpTop", [(0.27, 0.43), (0.27, 0.445), (0.0, 0.445)], "pallet", 10)
    for (k, r) in enumerate((0.2, 0.12, 0.05)):
        ring_lathe("StumpRing", [(r, 0.44), (r, 0.453 + 0.001 * k), (r + 0.012, 0.453 + 0.001 * k), (r + 0.012, 0.44)], "pallet_dk", 10)
    bx("StumpWedge", (0.2, 0.41, 0.12), (0.12, 0.05, 0.07), "pallet", yaw=30, roll=-28, r=0.01)
    for k in range(5):
        a = k * 1.3 + 0.3
        tb("StumpRoot", (0.3 * math.cos(a), 0.14, 0.3 * math.sin(a)), (0.72 * math.cos(a + 0.15), 0.035, 0.72 * math.sin(a + 0.15)), 0.1, "bark", 6, r1=0.04)
    for (k, (a, y, r)) in enumerate(((2.2, 0.2, 0.13), (2.45, 0.3, 0.1), (2.0, 0.34, 0.08))):
        at((0.31 * math.cos(a), y, 0.31 * math.sin(a)), yaw=-math.degrees(a))
        loft("Fungus", [(-r, [(0.0, 0.0), (0.012, 0.012)]), (0.0, [(r * 0.9, 0.0), (r * 0.9, 0.02), (0.0, 0.03)]), (r, [(0.0, 0.0), (0.012, 0.012)])], "tank_band")
        at()
    gpatch("Sawdust", (0.55, -0.45), 0.42, 0.0, 0.012, "line_yellow", 7900, 9, 0.7)
    tube("SeedlingStem", (-0.5, 0.0, 0.25), (-0.5, 0.26, 0.26), 0.008, "leaf_dk", 4)
    clump("LeafSeedling", (-0.5, 0.3, 0.26), 0.08, "leaf_lt", 7901)
    for (x, z, sd) in ((0.6, 0.3, 1), (-0.3, -0.6, 2)):
        tuft("Weeds", (x, 0.0, z), 0.3, 7910 + sd)
    col_parts([cyl_pts(0.0, 0.0, 0.36, 0.0, 0.44, 8)])


def log_fallen():
    """A fallen trunk (3.4 m long, 0.5 m thick) sawn into two lengths: bark and broken branch
    stubs, moss along the top, cut ends with rings, one length rolled aside, ferns and
    mushrooms in its shelter."""
    for (k, (x0, x1, z, r, yw)) in enumerate(((-1.7, -0.15, 0.0, 0.25, 0.0), (0.05, 1.6, 0.25, 0.22, 9.0))):
        at(((x0 + x1) / 2, 0.0, z), yaw=yw)
        L = (x1 - x0) / 2
        tb("LogBark", (-L, r, 0.0), (L, r * 0.94, 0.0), r, "bark", 10, r1=r * 0.92)
        for sg in (-1, 1):
            tb("LogCut", (sg * L, r * (1 if sg < 0 else 0.94), 0.0), (sg * (L + 0.012), r * (1 if sg < 0 else 0.94), 0.0), r * 0.86, "pallet", 10)
            tb("LogRing", (sg * (L + 0.012), r * (1 if sg < 0 else 0.94), 0.0), (sg * (L + 0.02), r * (1 if sg < 0 else 0.94), 0.0), r * 0.4, "pallet_dk", 8)
        for (j, (bxx, a)) in enumerate(((-L * 0.5, 60), (L * 0.3, 120), (L * 0.6, 40))):
            ar = math.radians(a)
            tb("LogStub", (bxx, r + r * 0.7 * math.sin(ar), r * 0.7 * math.cos(ar)), (bxx + 0.05, r + (r + 0.22) * math.sin(ar), (r + 0.22) * math.cos(ar)), 0.05, "bark", 6, r1=0.03)
        for j in range(4):
            blob("MossLog", P((-L * 0.7 + j * L * 0.45, r * 1.84, 0.02 * (j % 2))), 0.13 + 0.03 * (j % 2), "leaf_dk", 8000 + k * 10 + j, squash=0.5)
        at()
    for (k, (x, z)) in enumerate(((-0.9, 0.42), (-0.6, 0.5), (0.6, -0.12))):   # mushrooms
        tube("MushroomStem", (x, 0.0, z), (x, 0.09 + 0.02 * k, z), 0.014, "board_white", 5)
        lathe("MushroomCap", [(0.0, 0.085 + 0.02 * k), (0.05, 0.09 + 0.02 * k), (0.035, 0.115 + 0.02 * k), (0.0, 0.125 + 0.02 * k)], "stop_red" if k != 1 else "pallet", 7, c=(x, z))
    for (k, (x, z)) in enumerate(((-1.3, -0.45), (0.9, 0.7), (-0.2, -0.4))):   # ferns
        for j in range(6):
            a = j * 1.05 + k
            tube("Frond", (x, 0.0, z), (x + 0.3 * math.cos(a), 0.24, z + 0.3 * math.sin(a)), 0.01, "leaf_dk", 4)
            ob("LeafFrond", (x + 0.2 * math.cos(a), 0.17, z + 0.2 * math.sin(a)), (0.11, 0.004, 0.045), "leaf", yaw=-math.degrees(a), roll=38)
    col_parts([box_pts(-1.7, -0.15, 0.0, 0.5, -0.25, 0.25), box_pts(0.05, 1.6, 0.0, 0.44, 0.0, 0.5)])


# ------------------------------------------------------------------------------------------------
# Rooftop pieces.
def utility_pole():
    """A timber power pole (7.6 m): the town's line ran round the back lots inside the wall. A
    tapered pole in a mound of packed dirt, a crossarm on two flat braces with four insulators,
    a lower phone arm with its pegs, a transformer can on brackets with fins and bushings, a
    ground wire stapled down the pole, climbing pegs, a number plate and a stapled notice. The
    lines are down: they hang from the insulators, one to the ground where it lies coiled. A guy
    wire in a yellow guard runs to an anchor. Only the pole is solid, and it ends in a point."""
    lathe("PoleMound", [(0.0, 0.0), (0.55, 0.0), (0.4, 0.07), (0.2, 0.12), (0.0, 0.12)], "soil", 10)
    tb("Pole", (0.0, 0.0, 0.0), (0.0, 7.6, 0.0), 0.15, "pole_wood", 10, r1=0.1)
    tb("PoleCap", (0.0, 7.6, 0.0), (0.0, 7.63, 0.0), 0.115, "tin_dk", 10, r1=0.06)
    for (k, y) in enumerate((1.1, 3.4, 5.9)):   # the checks that open in an old pole
        bx("PoleCheck", (0.0, y, -0.146 + 0.006 * k), (0.008, 0.3 + 0.1 * k, 0.004), "oil", roll=2.0 * (k - 1))
    # the crossarm, a little off level, on its two braces and a through bolt
    at((0.0, 6.9, 0.0), roll=3.0)
    rb("Crossarm", -1.15, 1.15, -0.06, 0.06, -0.19, -0.09, 0.012, "pole_wood")
    for sx in (-1, 1):
        tb("ArmBrace", (sx * 0.7, -0.06, -0.085), (0.0, -0.62, -0.13), 0.016, "frame", 4)
        tb("BraceBolt", (sx * 0.7, -0.03, -0.2), (sx * 0.7, -0.03, -0.07), 0.014, "frame_hi", 6)
        for x in (0.45, 1.0):
            tb("InsulatorPin", (sx * x, 0.06, -0.14), (sx * x, 0.13, -0.14), 0.012, "frame", 6)
            tb("Insulator", (sx * x, 0.13, -0.14), (sx * x, 0.2, -0.14), 0.05, "ceramic", 8, r1=0.036)
            tb("InsulatorTop", (sx * x, 0.2, -0.14), (sx * x, 0.26, -0.14), 0.04, "ceramic", 8, r1=0.022)
    tb("ArmBolt", (0.0, 0.0, -0.21), (0.0, 0.0, 0.14), 0.016, "frame_hi", 6)
    at()
    # the phone arm below it
    rb("PhoneArm", -0.6, 0.6, 5.86, 5.94, -0.19, -0.11, 0.01, "pole_wood")
    for k in range(6):
        x = -0.5 + k * 0.2
        tb("PhonePeg", (x, 5.94, -0.15), (x, 6.0, -0.15), 0.014, "frame", 6)
        tb("PhoneKnob", (x, 6.0, -0.15), (x, 6.045, -0.15), 0.026, "patina", 8, r1=0.016)
    # the transformer: a can on two brackets, lid, bushings, cooling fins, its leads
    for y in (4.85, 5.35):
        rb("CanBracket", 0.08, 0.3, y, y + 0.07, -0.07, 0.07, 0.01, "frame")
    tb("TransformerCan", (0.44, 4.6, 0.0), (0.44, 5.5, 0.0), 0.25, "tin_dk", 12)
    tb("CanLid", (0.44, 5.5, 0.0), (0.44, 5.56, 0.0), 0.27, "tin", 12, r1=0.2)
    tb("CanFoot", (0.44, 4.55, 0.0), (0.44, 4.6, 0.0), 0.2, "frame", 12, r1=0.25)
    for sz in (-1, 1):
        tb("Bushing", (0.44, 5.56, sz * 0.1), (0.44, 5.74, sz * 0.1), 0.04, "ceramic", 8, r1=0.024)
        tube("CanLead", (0.44, 5.74, sz * 0.1), (0.3 + sz * 0.1, 6.6, -0.12), 0.008, "wire", 4)
    for k in range(7):
        an = math.radians(-60 + k * 20)
        bx("CanFin", (0.44 + math.cos(an) * 0.262, 5.05, math.sin(an) * 0.262), (0.02, 0.3, 0.006), "tin", yaw=-math.degrees(an))
    bx("CanPlate", (0.44, 5.2, -0.252), (0.08, 0.05, 0.003), "line_yellow")
    # ground wire and its staples, climbing pegs up the far side
    tube("GroundWire", (0.0, 0.1, 0.152), (0.0, 6.8, 0.112), 0.007, "rebar", 4)
    for k in range(9):
        y = 0.5 + k * 0.75
        bx("Staple", (0.0, y, 0.154 - y * 0.0055), (0.02, 0.006, 0.006), "frame_hi")
    for k in range(8):
        sx = -1 if k % 2 else 1
        y = 2.7 + k * 0.42
        tb("ClimbPeg", (sx * 0.1, y, 0.06), (sx * 0.3, y + 0.01, 0.08), 0.012, "frame", 5)
    # the number plate and a notice gone to rags
    bx("PolePlate", (0.0, 1.9, -0.152), (0.055, 0.075, 0.003), "line_yellow")
    for k in range(2):
        bx("PlateDigit", (0.0, 1.93 - k * 0.06, -0.156), (0.03, 0.018, 0.0015), "oil")
    bx("Notice", (0.02, 1.45, -0.153), (0.085, 0.11, 0.002), "cloth_w", roll=-5)
    bx("NoticeTorn", (0.07, 1.3, -0.156), (0.035, 0.05, 0.002), "cloth_w", roll=18)
    for (x, y) in ((-0.05, 1.54), (0.09, 1.55)):
        bx("NoticeStaple", (x, y, -0.157), (0.008, 0.003, 0.002), "frame_hi")
    # the downed lines: short tails off three insulators, one long run to the ground and a coil
    r = rng(8102)
    for (k, x) in enumerate((-1.0, -0.45, 0.45)):
        a = (x, 7.14 + x * 0.05, -0.14)
        for j in range(3):
            b = (a[0] + r.uniform(-0.12, 0.12), a[1] - r.uniform(0.3, 0.55), a[2] - r.uniform(0.02, 0.16))
            tube("DeadLine", a, b, 0.009, "wire", 4)
            a = b
    a = (1.0, 7.19, -0.14)
    for b in ((1.12, 5.6, -0.3), (1.2, 3.6, -0.42), (1.22, 1.6, -0.5), (1.3, 0.3, -0.58), (1.5, 0.03, -0.7)):
        tube("DownLine", a, b, 0.009, "wire", 4)
        a = b
    for k in range(3):
        lathe("LineCoil", [(0.2 - k * 0.03, 0.0), (0.23 - k * 0.03, 0.012), (0.2 - k * 0.03, 0.03), (0.17 - k * 0.03, 0.012)], "wire", 10, c=(1.75 + k * 0.03, -0.8), y_ofs=k * 0.028)
    # the guy wire: eye bolt, strand, the yellow guard on its low end, the anchor rod
    tube("GuyWire", (0.0, 6.3, 0.14), (0.0, 0.25, 2.3), 0.008, "frame_hi", 4)
    tube("GuyGuard", (0.0, 2.25, 1.547), (0.0, 0.42, 2.237), 0.03, "line_yellow", 6)
    tube("GuyAnchor", (0.0, 0.32, 2.275), (0.0, 0.0, 2.4), 0.014, "frame", 5)
    tb("GuyEye", (-0.03, 6.3, 0.13), (0.03, 6.3, 0.13), 0.03, "frame", 6)
    tuft("Weeds", (0.3, 0.05, 0.25), 0.4, 8110)
    tuft("Weeds", (-0.35, 0.05, -0.1), 0.3, 8111)
    tuft("Weeds", (0.0, 0.0, 2.45), 0.3, 8112)
    col_parts([box_pts(-0.15, 0.15, 0.0, 7.2, -0.15, 0.15) + [(0.0, 7.63, 0.0)]])   # a point on top: no perch (the arm and the can are out of reach, not solid)


def garden_plot():
    """A back-lot vegetable bed (3.4 x 1.3 m, 0.34 m frame): two courses of boards on corner and
    mid stakes, mounded soil in rows; cabbages gone to seed, a pumpkin vine with two pumpkins
    (one over the edge), a bean wigwam of canes tied at the top, staked tomatoes, seed labels at
    the row ends, a watering can, a trowel stuck in, a coiled hose, weeds taking over."""
    for sz in (-1, 1):
        for y in (0.0, 0.17):
            rb("BedBoard", -1.7, 1.7, y, y + 0.16, sz * 0.63 - 0.022, sz * 0.63 + 0.022, 0.008, "bed_wood")
    for sx in (-1, 1):
        for y in (0.0, 0.17):
            rb("BedEnd", sx * 1.7 - 0.022, sx * 1.7 + 0.022, y, y + 0.16, -0.6, 0.6, 0.008, "bed_wood")
    for x in (-1.75, -0.6, 0.6, 1.75):
        for sz in (-1, 1):
            z0, z1 = sorted((sz * 0.655, sz * 0.71))
            rb("BedStake", x - 0.03, x + 0.03, 0.0, 0.42 if abs(x) > 1 else 0.36, z0, z1, 0.008, "pallet_dk")
    rb("BedSoil", -1.67, 1.67, 0.02, 0.27, -0.6, 0.6, 0.03, "soil")
    for z in (-0.38, 0.0, 0.38):
        rb("SoilRow", -1.6, 1.6, 0.2, 0.31, z - 0.14, z + 0.14, 0.03, "soil")
    r = rng(8201)
    # row 1: cabbages, two bolted
    for k in range(5):
        x = -1.35 + k * 0.42
        blob("Cabbage", (x, 0.355, -0.38), 0.13, "cabbage", 8210 + k, squash=0.8)
        for j in range(4):
            an = math.radians(j * 90 + k * 25)
            obox("CabbageLeaf", (x + math.cos(an) * 0.14, 0.34, -0.38 + math.sin(an) * 0.14), (0.07, 0.006, 0.05), "leaf_dk", yaw=-math.degrees(an), roll=22)
        if k in (1, 4):
            tube("CabbageBolt", (x, 0.33, -0.38), (x + 0.03, 0.85, -0.36), 0.012, "leaf", 5)
            ball("BoltFlower", (x + 0.03, 0.86, -0.36), 0.045, "flower_y", 2, 6)
    # row 2: the bean wigwam and staked tomatoes
    for k in range(5):
        an = math.radians(k * 72)
        tube("BeanCane", (-0.95 + math.cos(an) * 0.3, 0.3, math.sin(an) * 0.12), (-0.95 + math.cos(an) * 0.03, 1.75, math.sin(an) * 0.02), 0.011, "cane", 5)
        for j in range(4):
            t = 0.2 + j * 0.2
            clump("BeanLeaf", (-0.95 + math.cos(an) * 0.3 * (1 - t), 0.3 + 1.45 * t, math.sin(an) * 0.12 * (1 - t)), 0.09, "leaf" if (j + k) % 2 else "leaf_dk", 8230 + k * 4 + j)
    tube("CaneTie", (-0.95, 1.6, 0.0), (-0.95, 1.66, 0.0), 0.04, "rope", 6)
    for (k, x) in enumerate((0.2, 0.75, 1.3)):
        tube("TomatoStake", (x, 0.3, 0.0), (x + 0.02, 1.15, 0.01), 0.014, "pallet_dk", 5)
        clump("TomatoPlant", (x, 0.62, 0.02), 0.2, "leaf_dk", 8250 + k)
        clump("TomatoPlant", (x + 0.03, 0.9, -0.02), 0.14, "leaf", 8255 + k)
        for j in range(3):
            tp = (x + (j - 1) * 0.11, 0.5 + 0.13 * j, 0.19 + 0.02 * j)
            tube("TomatoTruss", (x + 0.01, tp[1] + 0.08, 0.0), tp, 0.007, "leaf_dk", 4)
            ball("Tomato", tp, 0.04, "stop_red" if j else "cabbage", 2, 6)
        for (j, (dx, dy, dz, rr)) in enumerate(((-0.1, 0.5, 0.04, 0.14), (0.1, 0.76, -0.03, 0.13), (-0.02, 1.02, 0.02, 0.11))):
            clump("TomatoPlant", (x + dx, dy, dz), rr, "leaf" if j % 2 else "leaf_dk", 8280 + k * 3 + j)
        tube("StakeTie", (x - 0.02, 0.8, -0.02), (x + 0.04, 0.8, 0.03), 0.01, "rope", 5)
    # row 3: the pumpkin vine, off over the edge
    a = (-1.3, 0.33, 0.38)
    for b in ((-0.7, 0.36, 0.44), (-0.1, 0.34, 0.36), (0.5, 0.37, 0.5), (0.9, 0.4, 0.68), (1.1, 0.12, 0.95), (1.35, 0.05, 1.15)):
        tube("PumpkinVine", a, b, 0.014, "leaf_dk", 5)
        clump("VineLeaf", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.05, (a[2] + b[2]) / 2 + 0.04), 0.1, "leaf", 8262 + int(a[0] * 10 + 20))
        a = b
    for (x, y, z, rr, sd) in ((-0.2, 0.37, 0.36, 0.15, 1), (1.4, 0.07, 1.18, 0.19, 2)):
        blob("Pumpkin", (x, y, z), rr, "pumpkin", 8260 + sd, squash=0.72)
        tube("PumpkinStem", (x, y + rr * 0.3, z), (x + 0.03, y + rr * 0.3 + 0.1, z), 0.016, "leaf_dk", 5)
    # labels, tools, the can and the hose
    for (k, z) in enumerate((-0.38, 0.0, 0.38)):
        tube("LabelStick", (1.55, 0.3, z), (1.55, 0.5, z), 0.006, "cane", 4)
        obox("SeedLabel", (1.55, 0.53, z), (0.004, 0.045, 0.035), "cloth_w", roll=8 * (k - 1))
    tube("TrowelBlade", (0.5, 0.3, -0.2), (0.53, 0.42, -0.22), 0.03, "tool_steel", 4)
    tube("TrowelGrip", (0.53, 0.42, -0.22), (0.56, 0.56, -0.24), 0.017, "stop_red", 6)
    tb("CanBody", (-2.15, 0.0, 0.25), (-2.15, 0.3, 0.25), 0.14, "tin", 10, r1=0.12)
    tb("CanRim", (-2.15, 0.3, 0.25), (-2.15, 0.32, 0.25), 0.125, "tin_dk", 10)
    tube("CanSpout", (-2.05, 0.1, 0.25), (-1.82, 0.33, 0.25), 0.02, "tin", 6)
    tb("CanRose", (-1.82, 0.33, 0.25), (-1.78, 0.37, 0.25), 0.02, "tin_dk", 8, r1=0.045)
    for (a, b) in (((-2.27, 0.26, 0.25), (-2.36, 0.2, 0.25)), ((-2.36, 0.2, 0.25), (-2.3, 0.08, 0.25)), ((-2.15, 0.32, 0.17), (-2.15, 0.42, 0.25)), ((-2.15, 0.42, 0.25), (-2.15, 0.32, 0.33))):
        tube("CanHandle", a, b, 0.01, "tin_dk", 4)
    for k in range(4):   # the hose, coiled in four turns
        rr = 0.3 - k * 0.012
        for j in range(12):
            a0, a1 = math.radians(j * 30), math.radians(j * 30 + 30)
            tube("HoseCoil", (-2.2 + math.cos(a0) * rr, 0.02 + k * 0.036, -0.55 + math.sin(a0) * rr), (-2.2 + math.cos(a1) * rr, 0.02 + k * 0.036, -0.55 + math.sin(a1) * rr), 0.02, "sign_green", 5)
    tube("HoseEnd", (-1.92, 0.02, -0.55), (-1.75, 0.02, -0.95), 0.02, "sign_green", 5)
    tb("HoseNozzle", (-1.75, 0.02, -0.95), (-1.7, 0.02, -1.06), 0.024, "rebar", 6, r1=0.014)
    for (x, z, h, sd) in ((-1.5, 0.85, 0.4, 1), (0.2, -0.85, 0.5, 2), (1.95, 0.2, 0.35, 3), (0.9, 0.3, 0.3, 4), (-0.3, -0.15, 0.3, 5)):
        tuft("Weeds", (x, 0.3 if abs(z) < 0.6 and abs(x) < 1.65 else 0.0, z), h, 8270 + sd)
    col_parts([box_pts(-1.78, 1.78, 0.0, 0.34, -0.71, 0.71), box_pts(-2.3, -2.0, 0.0, 0.32, 0.1, 0.4)])


def clothesline():
    """A wash line (4.6 m between two steel T-posts, 2.1 m): three sagging lines; a row of small
    wash left out (shirts, towels, socks, a pair of overalls) gone gray and stiff on its pegs, one
    line snapped and trailing, a wicker basket tipped over with a heap of cloth, a peg bag on the
    post, a prop pole holding the middle up. Only the posts and the basket are solid."""
    for sx in (-1, 1):
        x = sx * 2.3
        tb("LineFooting", (x, 0.0, 0.0), (x, 0.06, 0.0), 0.16, "deck", 8, r1=0.13)
        tb("LinePost", (x, 0.06, 0.0), (x, 2.1, 0.0), 0.035, "tin_dk", 8)
        tb("PostTee", (x, 2.08, -0.5), (x, 2.08, 0.5), 0.028, "tin_dk", 8)
        for sz in (-1, 1):
            tb("TeeBrace", (x, 1.75, 0.0), (x, 2.06, sz * 0.32), 0.014, "tin_dk", 5)
            tb("TeeCap", (x, 2.08, sz * 0.5), (x, 2.08, sz * 0.52), 0.032, "frame", 8)
        for z in (-0.42, 0.0, 0.42):
            tb("LineHook", (x - sx * 0.03, 2.05, z), (x - sx * 0.03, 2.11, z), 0.008, "frame_hi", 5)

    def line(z, sag, cut=None):
        pts = [(-2.27 + 4.54 * t / 8.0, 2.08 - sag * (1 - (2 * t / 8.0 - 1) ** 2), z) for t in range(9)]
        if cut is not None:
            e = pts[cut - 1]
            pts = pts[:cut] + [(e[0] + 0.12, 1.2, z + 0.05), (e[0] + 0.2, 0.4, z + 0.12), (e[0] + 0.5, 0.02, z + 0.3), (e[0] + 0.9, 0.02, z + 0.2)]
        for (a, b) in zip(pts[:-1], pts[1:]):
            tube("WashLine", a, b, 0.006, "cloth_w", 4)
        return pts

    def y_at(pts, x):
        for (a, b) in zip(pts[:-1], pts[1:]):
            if a[0] <= x <= b[0]:
                return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
        return pts[0][1]

    la, lb = line(-0.42, 0.22), line(0.0, 0.3)
    line(0.42, 0.2, cut=4)
    tube("StubLine", (2.27, 2.08, 0.42), (2.15, 1.3, 0.4), 0.006, "cloth_w", 4)
    r = rng(8302)

    def peg(x, y, z):
        obox("Peg", (x, y + 0.012, z), (0.007, 0.035, 0.012), "cane")

    def towel(pts, x, z, w, h, mk):
        y = y_at(pts, x)
        sw = r.uniform(-9, 9)
        obox("Towel", (x, y - h / 2 - 0.006, z), (w / 2, h / 2, 0.006), mk, pitch=sw, pivot=(x, y, z))
        obox("TowelFold", (x, y - 0.05, z + 0.016), (w / 2, 0.045, 0.006), mk, pitch=sw - 8, pivot=(x, y, z))
        peg(x - w / 2 + 0.05, y, z)
        peg(x + w / 2 - 0.05, y, z)

    def shirt(pts, x, z, mk):
        y = y_at(pts, x)
        obox("ShirtBody", (x, y - 0.27, z), (0.21, 0.24, 0.007), mk, pitch=r.uniform(-6, 6), pivot=(x, y, z))
        for sx in (-1, 1):
            obox("ShirtSleeve", (x + sx * 0.3, y - 0.14, z + 0.016), (0.12, 0.07, 0.007), mk, roll=sx * 28, pivot=(x + sx * 0.2, y - 0.06, z + 0.016))
            peg(x + sx * 0.17, y, z)

    def sock(pts, x, z, mk):
        y = y_at(pts, x)
        obox("Sock", (x, y - 0.11, z), (0.035, 0.1, 0.006), mk)
        obox("SockFoot", (x + 0.04, y - 0.2, z + 0.014), (0.07, 0.03, 0.006), mk, roll=-12)
        peg(x, y, z)

    towel(la, -1.6, -0.42, 0.44, 0.46, "cloth_w")
    shirt(la, -0.7, -0.42, "cloth_b")
    for (k, x) in enumerate((0.0, 0.2, 0.42, 0.62)):
        sock(la, x, -0.42, ("cloth_r", "cloth_r", "cloth_w", "cloth_y")[k])
    towel(la, 1.4, -0.42, 0.4, 0.48, "cloth_y")
    shirt(lb, -1.35, 0.0, "cloth_w")
    # overalls: bib, two legs, straps
    yo = y_at(lb, 0.3)
    obox("OverallBib", (0.3, yo - 0.2, 0.0), (0.16, 0.14, 0.007), "cloth_b")
    for sx in (-1, 1):
        obox("OverallLeg", (0.3 + sx * 0.1, yo - 0.66, 0.016), (0.085, 0.33, 0.007), "cloth_b", roll=sx * 3, pivot=(0.3 + sx * 0.1, yo - 0.34, 0.016))
        obox("OverallStrap", (0.3 + sx * 0.1, yo - 0.035, -0.014), (0.016, 0.04, 0.005), "cloth_b")
        peg(0.3 + sx * 0.1, yo, 0.0)
    obox("OverallPatch", (0.24, yo - 0.62, 0.0), (0.04, 0.045, 0.003), "cloth_r")
    towel(lb, 1.45, 0.0, 0.42, 0.44, "cloth_r")
    # the prop pole under the middle line, the peg bag, the basket and what fell out of it
    tube("PropPole", (0.75, 0.0, 0.3), (0.9, y_at(lb, 0.9), 0.0), 0.016, "cane", 5)
    tube("PropFork", (0.9, y_at(lb, 0.9), 0.0), (0.93, y_at(lb, 0.9) + 0.07, -0.03), 0.01, "cane", 4)
    blob("PegBag", (-2.26, 1.55, 0.08), 0.09, "cloth_y", 8310, squash=1.2)
    tube("PegBagLoop", (-2.27, 1.66, 0.06), (-2.3, 2.02, 0.02), 0.005, "rope", 4)
    at((1.2, 0.22, 0.95), roll=78, yaw=25)
    tb("Basket", (0.0, -0.18, 0.0), (0.0, 0.18, 0.0), 0.2, "canvas", 10, r1=0.25)
    tb("BasketRim", (0.0, 0.18, 0.0), (0.0, 0.21, 0.0), 0.262, "cane", 10)
    tb("BasketFoot", (0.0, -0.2, 0.0), (0.0, -0.18, 0.0), 0.205, "cane", 10)
    at()
    for (x, z, rr, mk, sd) in ((1.62, 1.1, 0.17, "cloth_w", 1), (1.9, 0.9, 0.13, "cloth_b", 2), (1.75, 1.32, 0.11, "cloth_y", 3)):
        blob("SpilledWash", (x, 0.0, z), rr, mk, 8320 + sd, squash=0.4)
    for (x, z, sd) in ((-2.2, 0.25, 1), (2.4, -0.2, 2), (0.0, 0.45, 3), (-1.0, -0.6, 4)):
        tuft("Weeds", (x, 0.0, z), 0.32, 8330 + sd)
    col_parts([box_pts(-2.36, -2.24, 0.0, 1.9, -0.06, 0.06) + [(-2.3, 2.12, 0.0)], box_pts(2.24, 2.36, 0.0, 1.9, -0.06, 0.06) + [(2.3, 2.12, 0.0)],
               box_pts(0.98, 1.42, 0.0, 0.46, 0.72, 1.18)])


def wall_lean_to():
    """A wood store in front of the town wall (3.0 x 1.25 m; its back, +z, faces the wall, and it
    stands 1.3 m clear of it: the border run needs the wall's foot free, arena_contract_check):
    six posts, a tin roof pitched 54 degrees so nobody stands on it (0.75 m at the front lip,
    2.45 m at the wall), split logs stacked in two bays with their pale ends out, a chopping block
    with the axe in it, kindling, a wheelbarrow with its last load beside it, a shovel and a rake
    leaned on the end, a folded tarp, a paraffin can."""
    ZB, ZF = 0.55, -0.55
    for x in (-1.45, 0.0, 1.45):
        rb("StorePost", x - 0.045, x + 0.045, 0.0, 2.4, ZB - 0.1, ZB - 0.01, 0.01, "pallet_dk")
        rb("StorePost", x - 0.045, x + 0.045, 0.0, 0.78, ZF + 0.01, ZF + 0.1, 0.01, "pallet_dk")
        tb("Rafter", (x, 0.79, ZF + 0.02), (x, 2.4, ZB - 0.04), 0.035, "pallet", 4)
    run, rise = ZB - ZF + 0.14, 2.45 - 0.75
    slope = math.degrees(math.atan2(rise, run))
    zc, yc = (ZB + ZF - 0.14) / 2, (2.45 + 0.75) / 2 + 0.07
    L = math.hypot(rise, run) / 2
    for (k, x) in enumerate((-1.03, 0.0, 1.03)):
        bx("TinSheet", (x, yc + 0.006 * (k % 2), zc), (0.53, 0.012, L), "cart" if k != 1 else "tin_dk", pitch=-slope, r=0.004)
        for j in range(5):
            bx("TinRib", (x - 0.4 + j * 0.2, yc + 0.024 + 0.006 * (k % 2), zc), (0.02, 0.008, L - 0.01), "cart" if k != 1 else "tin_dk", pitch=-slope)
    for (y, z) in ((0.79, ZF + 0.02), (2.4, ZB - 0.04)):
        tb("Purlin", (-1.5, y, z), (1.5, y, z), 0.03, "pallet", 4)
    for k in range(4):   # back rails
        y = 0.3 + k * 0.55
        rb("BackRail", -1.5, 1.5, y, y + 0.1, ZB - 0.008, ZB + 0.016, 0.006, "pallet")
    for sx in (-1, 1):   # side slats
        for k in range(3):
            y = 0.25 + k * 0.33
            rb("SideSlat", sx * 1.47 - 0.012, sx * 1.47 + 0.012, y, y + 0.1, ZF + 0.1, ZB - 0.1, 0.006, "pallet")
    # the log stack: two bays of rounds seen end-on, a few fallen out front
    r = rng(8402)
    for (x0, top) in ((-1.36, 3), (0.09, 2)):
        for row in range(top):
            for k in range(6):
                rr = r.uniform(0.096, 0.104)
                x = x0 + 0.11 + k * 0.212 + (0.1 if row % 2 else 0.0)
                if x + rr > x0 + 1.3:
                    continue
                y = 0.1 + row * 0.15
                zf = ZF + 0.16 + r.uniform(0.0, 0.05)
                tb("Log", (x, y, zf), (x, y, ZB - 0.12), rr, "bark", 7)
                tb("LogEnd", (x, y, zf - 0.012), (x, y, zf + 0.05), rr - 0.014, "log_end", 7)
    for (x, z, yaw) in ((0.9, -0.95, 30), (0.45, -1.2, -50), (1.3, -1.25, 80)):
        at((x, 0.09, z), yaw=yaw)
        tb("LogLoose", (0.0, 0.0, -0.22), (0.0, 0.0, 0.22), 0.09, "bark", 7)
        tb("LogLooseEnd", (0.0, 0.0, -0.232), (0.0, 0.0, 0.232), 0.075, "log_end", 7)
        at()
    # the chopping block and axe, kindling, splits
    tb("ChopBlock", (-0.5, 0.0, -1.2), (-0.5, 0.42, -1.2), 0.24, "bark", 9)
    tb("ChopBlockTop", (-0.5, 0.42, -1.2), (-0.5, 0.435, -1.2), 0.225, "log_end", 9)
    at((-0.5, 0.43, -1.2), roll=-38, yaw=20)
    bx("AxeHead", (0.0, 0.05, 0.0), (0.02, 0.07, 0.06), "tool_steel", r=0.008)
    tb("AxeHaft", (0.0, 0.08, 0.0), (0.0, 0.78, 0.0), 0.017, "cane", 6)
    at()
    for k in range(6):
        obox("Kindling", (-1.0 + 0.07 * k, 0.014 + 0.026 * (k % 2), -1.75 - 0.05 * (k % 3)), (0.015, 0.012, 0.16), "log_end", yaw=r.uniform(-30, 30))
    for (x, z, yaw) in ((-0.15, -1.6, 40), (-0.95, -1.35, -20)):
        tube("Split", (x, 0.05, z - 0.2), (x + 0.1, 0.05, z + 0.2), 0.055, "log_end", 3)
    # tools on the west end, the wheelbarrow tipped on the east, the tarp, the can
    tube("ShovelHaft", (-1.62, 0.0, 0.15), (-1.5, 1.2, 0.3), 0.016, "cane", 5)
    tube("ShovelBlade", (-1.63, 0.0, 0.14), (-1.61, 0.28, 0.16), 0.09, "tool_steel", 4)
    tube("RakeHaft", (-1.64, 0.02, -0.25), (-1.5, 1.2, -0.1), 0.014, "cane", 5)
    tube("RakeHead", (-1.66, 0.03, -0.45), (-1.66, 0.03, -0.05), 0.012, "tool_steel", 4)
    for k in range(7):
        tube("RakeTine", (-1.66, 0.03, -0.43 + k * 0.06), (-1.72, 0.0, -0.43 + k * 0.06), 0.005, "tool_steel", 4)
    at((2.05, 0.0, 0.1))
    rb("BarrowTray", -0.3, 0.3, 0.3, 0.56, -0.42, 0.42, 0.05, "dump_green")
    rb("BarrowIn", -0.25, 0.25, 0.5, 0.572, -0.37, 0.37, 0.03, "oil")
    tb("BarrowWheel", (-0.04, 0.2, -0.6), (0.04, 0.2, -0.6), 0.2, "rubber", 10)
    tb("BarrowHub", (-0.05, 0.2, -0.6), (0.05, 0.2, -0.6), 0.06, "frame_hi", 8)
    for sx in (-1, 1):
        tb("BarrowHandle", (sx * 0.08, 0.2, -0.6), (sx * 0.3, 0.42, 0.95), 0.018, "cane", 5)
        tb("BarrowLeg", (sx * 0.26, 0.3, 0.35), (sx * 0.28, 0.0, 0.4), 0.014, "frame", 5)
    for (k, x) in enumerate((-0.1, 0.09)):   # the load it never brought in
        tb("BarrowLog", (x, 0.66, -0.28 + 0.05 * k), (x, 0.66, 0.22 + 0.05 * k), 0.09, "bark", 7)
        tb("BarrowLogEnd", (x, 0.66, -0.292 + 0.05 * k), (x, 0.66, 0.232 + 0.05 * k), 0.075, "log_end", 7)
    at()
    blob("Tarp", (0.75, 0.35, ZF + 0.3), 0.3, "sign_green", 8410, squash=0.45)
    tb("ParaffinCan", (0.2, 0.0, -0.85), (0.2, 0.28, -0.85), 0.1, "stop_red", 8)
    tb("CanNeck", (0.2, 0.28, -0.85), (0.2, 0.33, -0.85), 0.03, "frame", 6)
    tube("CanGrip", (0.13, 0.28, -0.85), (0.27, 0.3, -0.85), 0.01, "frame", 4)
    for (x, z, sd) in ((-1.85, -0.5, 1), (1.7, 0.5, 2), (0.6, -0.7, 3)):
        tuft("Weeds", (x, 0.0, z), 0.4, 8420 + sd)
    # collision: the stack and frame as a wedge under the roof (steep: nothing to stand on), the
    # chopping block, the barrow
    col_parts([[(x, y, z) for x in (-1.5, 1.5) for (y, z) in ((0.0, ZF - 0.14), (0.79, ZF - 0.14), (0.0, ZB), (2.47, ZB))],
               box_pts(-0.74, -0.26, 0.0, 0.44, -1.44, -0.96), box_pts(1.72, 2.38, 0.0, 0.3, -0.72, 0.56) + [(2.05, 0.78, -0.5), (2.05, 0.78, 0.4)]])   # the loaded barrow: a ridge, not a step up


def camp_tent():
    """Someone's camp in a back lot (4.2 x 5.5 m): a canvas ridge tent (2.4 m long, 1.5 m ridge,
    walls at 56 degrees: nothing to stand on) on two poles with a ridge rope, guy lines and pegs,
    its door flaps tied back on a bedroll and a pack inside; a ring of stones round a dead fire
    with a pot on a tripod, a crate for a seat, a tin mug, a lit storm lantern on the crate (the
    scene puts the light in it), firewood, a jerry can, a line of tins."""
    HX, HZ, RY = 1.0, 1.2, 1.5
    for sz in (-1, 1):
        tb("TentPole", (0.0, 0.0, sz * (HZ + 0.03)), (0.0, RY + 0.12, sz * (HZ + 0.03)), 0.022, "cane", 6)
        tb("PoleSpike", (0.0, RY + 0.12, sz * (HZ + 0.03)), (0.0, RY + 0.2, sz * (HZ + 0.03)), 0.012, "frame", 5, r1=0.004)
        tube("RidgeGuy", (0.0, RY + 0.1, sz * (HZ + 0.03)), (0.0, 0.03, sz * (HZ + 1.3)), 0.007, "rope", 4)
        tube("RidgePeg", (0.0, 0.14, sz * (HZ + 1.24)), (0.0, 0.0, sz * (HZ + 1.34)), 0.012, "cane", 4)
    tb("RidgeRope", (0.0, RY + 0.1, -HZ - 0.03), (0.0, RY + 0.1, HZ + 0.03), 0.008, "rope", 4)
    ang = math.degrees(math.atan2(RY, HX))
    Ls = math.hypot(RY, HX) / 2
    for sx in (-1, 1):
        bx("TentWall", (sx * HX / 2, RY / 2, 0.0), (Ls, 0.012, HZ), "tent", roll=-sx * ang, r=0.006)
        for k in range(3):
            z = -HZ + 0.15 + k * 1.05
            tube("WallGuy", (sx * HX, 0.06, z), (sx * (HX + 0.45), 0.02, z), 0.006, "rope", 4)
            tube("WallPeg", (sx * (HX + 0.4), 0.12, z), (sx * (HX + 0.48), 0.0, z), 0.011, "cane", 4)
    _hull("TentBack", [(-HX + 0.03, 0.0, HZ - 0.03), (HX - 0.03, 0.0, HZ - 0.03), (0.0, RY - 0.05, HZ - 0.03), (-HX + 0.03, 0.0, HZ - 0.01), (HX - 0.03, 0.0, HZ - 0.01), (0.0, RY - 0.05, HZ - 0.01)], "tent_dk", False)
    for sx in (-1, 1):   # door flaps, tied back
        _hull("DoorFlap", [(sx * (HX - 0.04), 0.02, -HZ + 0.01), (sx * 0.5, 0.75, -HZ + 0.01), (sx * 0.55, 0.02, -HZ + 0.01),
                           (sx * (HX - 0.04), 0.02, -HZ + 0.03), (sx * 0.5, 0.75, -HZ + 0.03), (sx * 0.55, 0.02, -HZ + 0.03)], "tent_dk", False)
        _hull("DoorGable", [(sx * 0.02, RY - 0.06, -HZ + 0.012), (sx * 0.5, 0.75, -HZ + 0.012), (sx * 0.24, 1.1, -HZ + 0.012),
                            (sx * 0.02, RY - 0.06, -HZ + 0.032), (sx * 0.5, 0.75, -HZ + 0.032), (sx * 0.24, 1.1, -HZ + 0.032)], "tent", False)
        tube("FlapTie", (sx * 0.52, 0.72, -HZ + 0.0), (sx * 0.66, 0.6, -HZ - 0.03), 0.006, "rope", 4)
    rb("Groundsheet", -HX + 0.1, HX - 0.1, 0.0, 0.034, -HZ + 0.05, HZ - 0.06, 0.008, "tin_dk")
    rb("Bedroll", -0.75, -0.15, 0.03, 0.1, -0.9, 0.9, 0.04, "cloth_r")
    rb("Blanket", -0.77, -0.13, 0.08, 0.14, -0.2, 0.92, 0.03, "cloth_y")
    blob("Pillow", (-0.45, 0.11, -0.7), 0.17, "cloth_w", 8501, squash=0.45)
    rb("Pack", 0.08, 0.43, 0.03, 0.5, 0.5, 0.85, 0.06, "tent_dk")
    rb("PackFlap", 0.06, 0.45, 0.4, 0.53, 0.47, 0.6, 0.03, "canvas")
    tb("PackRoll", (0.05, 0.59, 0.72), (0.46, 0.59, 0.72), 0.07, "cloth_b", 8)
    # the fire: stones, ash, charred ends, a tripod and pot
    FX, FZ = 0.3, -2.6
    for k in range(9):
        an = math.radians(k * 40)
        blob("FireStone", (FX + math.cos(an) * 0.42, 0.04, FZ + math.sin(an) * 0.42), 0.11 + 0.02 * (k % 3), "fire_stone", 8510 + k, squash=0.7)
    lathe("Ash", [(0.0, 0.0), (0.36, 0.0), (0.3, 0.03), (0.0, 0.05)], "ash", 10, c=(FX, FZ))
    for k in range(4):
        an = math.radians(k * 90 + 30)
        tube("CharredLog", (FX + math.cos(an) * 0.3, 0.05, FZ + math.sin(an) * 0.3), (FX + math.cos(an) * 0.04, 0.1, FZ + math.sin(an) * 0.04), 0.04, "oil", 6)
    for k in range(3):
        an = math.radians(k * 120 + 10)
        tube("TripodLeg", (FX + math.cos(an) * 0.5, 0.0, FZ + math.sin(an) * 0.5), (FX, 1.15, FZ), 0.012, "frame", 5)
    tube("PotChain", (FX, 1.13, FZ), (FX, 0.62, FZ), 0.006, "frame_hi", 4)
    tb("Pot", (FX, 0.36, FZ), (FX, 0.58, FZ), 0.13, "oil", 10, r1=0.16)
    tb("PotRim", (FX, 0.58, FZ), (FX, 0.6, FZ), 0.168, "frame", 10)
    for sx in (-1, 1):
        tube("PotBail", (FX + sx * 0.16, 0.59, FZ), (FX, 0.63, FZ), 0.006, "frame_hi", 4)
    # the seat crate with the lantern and the mug, firewood, the jerry can, the tins
    CX, CZ = -1.1, -2.3
    rb("SeatCrate", CX - 0.25, CX + 0.25, 0.0, 0.36, CZ - 0.2, CZ + 0.2, 0.012, "pallet")
    for y in (0.08, 0.2, 0.3):
        for sz in (-1, 1):
            z0, z1 = sorted((CZ + sz * 0.2, CZ + sz * 0.216))
            rb("CrateSlat", CX - 0.255, CX + 0.255, y - 0.035, y + 0.035, z0, z1, 0.004, "pallet_dk")
    LX, LZ = CX - 0.08, CZ + 0.03
    tb("LanternBase", (LX, 0.36, LZ), (LX, 0.42, LZ), 0.075, "sign_green", 10, r1=0.06)
    tb("LampGlass", (LX, 0.42, LZ), (LX, 0.56, LZ), 0.045, "lamp_glow", 8, r1=0.055)
    tb("LanternCap", (LX, 0.56, LZ), (LX, 0.62, LZ), 0.065, "sign_green", 10, r1=0.03)
    for sx in (-1, 1):
        tube("LanternGuard", (LX + sx * 0.07, 0.42, LZ), (LX + sx * 0.07, 0.58, LZ), 0.005, "frame_hi", 4)
        tube("LanternBail", (LX + sx * 0.07, 0.58, LZ), (LX, 0.7, LZ), 0.005, "frame_hi", 4)
    tb("Mug", (CX + 0.14, 0.36, CZ - 0.08), (CX + 0.14, 0.45, CZ - 0.08), 0.035, "ceramic", 8)
    tube("MugGrip", (CX + 0.175, 0.38, CZ - 0.08), (CX + 0.175, 0.43, CZ - 0.08), 0.008, "ceramic", 4)
    for (k, (x, z, yaw)) in enumerate(((1.25, -2.2, 20), (1.36, -2.42, 14), (1.2, -2.66, 28), (1.3, -2.33, 18))):
        at((x, 0.07 + (0.125 if k == 3 else 0.0), z), yaw=yaw)
        tb("Firewood", (0.0, 0.0, -0.25), (0.0, 0.0, 0.25), 0.07, "bark", 6)
        tb("FirewoodEnd", (0.0, 0.0, -0.26), (0.0, 0.0, 0.26), 0.056, "log_end", 6)
        at()
    rb("JerryCan", 1.25, 1.6, 0.0, 0.46, -1.45, -1.3, 0.03, "tent_dk")
    tb("JerryCap", (1.33, 0.46, -1.375), (1.33, 0.5, -1.375), 0.03, "frame", 6)
    rb("JerryGrip", 1.4, 1.56, 0.45, 0.5, -1.4, -1.35, 0.008, "tent_dk")
    for (k, x) in enumerate((-0.35, -0.2, -0.02)):
        tb("Tin", (x, 0.0, -1.62), (x, 0.11, -1.62), 0.04, ("tin", "stop_red", "tin")[k], 8)
        tb("TinLid", (x, 0.11, -1.62), (x, 0.118, -1.62), 0.038, "tin_dk", 8)
    for (x, z, sd) in ((1.5, 0.6, 1), (-1.5, 1.0, 2), (0.9, -3.2, 3), (-1.7, -1.5, 4)):
        tuft("Weeds", (x, 0.0, z), 0.36, 8530 + sd)
    col_parts([[(x, 0.0, z) for x in (-HX, HX) for z in (-HZ, HZ)] + [(0.0, RY, -HZ), (0.0, RY, HZ)],
               box_pts(CX - 0.26, CX + 0.26, 0.0, 0.36, CZ - 0.22, CZ + 0.22), box_pts(FX - 0.5, FX + 0.5, 0.0, 0.16, FZ - 0.5, FZ + 0.5),
               box_pts(1.24, 1.61, 0.0, 0.46, -1.46, -1.29)])


def billboard_roof():
    """A rooftop billboard (5.8 m wide, 5.1 m to the frame top; reference: creation-reference
    small-city/rooftop-billboard), slim: an 18 cm board box in a 13 cm border. No masonry: three steel skids lie on rubber pads on the roof,
    tied front and back, with concrete ballast on the tail (a roof mount that does not pierce the
    roof); an I-beam upright on each skid carries three girts and the framed board (Board:
    BoardKit paints it, face at z -0.30); a raking stay runs from each upright to its skid's tail,
    with a strut, a knee and crossed tie rods between the bays; a service catwalk hangs under the
    face on arms off the uprights, a ladder at one end, a lifeline along the frame; three flood
    lamps stand out on arms from the catwalk and shine up the face; the feed runs in conduit from
    a disconnect on the tail to a junction box on the middle upright. Faces -z; built at its
    real width, so Billboard.model_width is 5.8."""
    HW, BX, BY0, BY1 = 2.88, 2.75, 1.45, 4.95
    FY0, FY1 = BY0 - 0.13, BY1 + 0.13
    XS = (-2.4, 0.0, 2.4)

    def stay_z(y):
        return 0.18 + (4.6 - y) / 4.4 * 2.32

    # the board and its frame
    ob("Board", (0.0, (BY0 + BY1) / 2, -0.275), (BX, (BY1 - BY0) / 2, 0.025), "board_white")
    rb("FrameBack", -HW, HW, FY0, FY1, -0.25, -0.07, 0.015, "bb_steel")
    rb("FrameTrim", -HW - 0.02, HW + 0.02, BY1, FY1 + 0.02, -0.318, -0.2, 0.012, "bb_steel")
    rb("FrameTrim", -HW - 0.02, HW + 0.02, FY0 - 0.02, BY0, -0.318, -0.2, 0.012, "bb_steel")
    for sg in (-1, 1):
        rb("FrameTrim", min(sg * BX, sg * (HW + 0.02)), max(sg * BX, sg * (HW + 0.02)), BY0, BY1, -0.318, -0.2, 0.012, "bb_steel")
    for k in range(7):
        x = -2.7 + k * 0.9
        for y in (FY0 + 0.055, FY1 - 0.055):
            bolt("TrimBolt", (x, y, -0.3185), 0.016, "-z")
    for y in (BY0 + 0.6, (BY0 + BY1) / 2, BY1 - 0.6):
        for sg in (-1, 1):
            bolt("TrimBolt", (sg * (HW - 0.055), y, -0.3185), 0.016, "-z")
    for x in (-1.5, 1.5):   # the back is three sheets: a cover strip over each seam, riveted
        bx("Seam", (x, (FY0 + FY1) / 2, -0.064), (0.04, (FY1 - FY0) / 2 - 0.05, 0.006), "steel_dk")
        for k in range(6):
            bolt("Rivet", (x, FY0 + 0.4 + k * 0.6, -0.057), 0.01, "z")
    # skids on pads, tied front and back
    for x in XS:
        rb("Skid", x - 0.1, x + 0.1, 0.02, 0.14, -0.9, 2.7, 0.012, "bb_steel")
        for z in (-0.7, 0.4, 1.5, 2.5):
            rb("SkidPad", x - 0.17, x + 0.17, 0.0, 0.022, z - 0.16, z + 0.16, 0.006, "rubber")
        rb("SkidCap", x - 0.105, x + 0.105, 0.025, 0.135, 2.7, 2.712, 0.004, "steel_dk")
    for (z0, z1) in ((-0.86, -0.74), (1.96, 2.08), (2.5, 2.62)):
        rb("Tie", -2.62, 2.62, 0.14, 0.22, z0, z1, 0.01, "bb_steel")
        for x in XS:
            for dx in (-0.06, 0.06):
                bolt("TieBolt", (x + dx, 0.222, (z0 + z1) / 2), 0.014)
    # uprights: I-beams on base plates, gussets to the skid
    for x in XS:
        bx("PostWeb", (x, 2.62, 0.08), (0.012, 2.46, 0.09), "bb_steel")
        for z in (-0.01, 0.17):
            bx("PostFlange", (x, 2.62, z), (0.085, 2.46, 0.012), "bb_steel", r=0.004)
        bx("PostPlate", (x, 0.15, 0.08), (0.15, 0.012, 0.17), "steel_dk", r=0.004)
        for (dx, dz) in ((-0.11, -0.13), (0.11, -0.13), (-0.11, 0.13), (0.11, 0.13)):
            bolt("PlateBolt", (x + dx, 0.164, 0.08 + dz), 0.016)
        bx("PostCap", (x, 5.09, 0.1), (0.1, 0.01, 0.115), "steel_dk", r=0.004)
        for sg in (-1, 1):   # a gusset each side of the web, plate to flange
            loft("PostGusset", [(0.08 + sg * 0.02, [(x + s2 * 0.012, 0.162), (x + s2 * 0.14, 0.162), (x + s2 * 0.012, 0.36)]) for s2 in (1,)] + [(0.08 + sg * 0.03, [(x + 0.012, 0.162), (x + 0.14, 0.162), (x + 0.012, 0.36)])], "steel_dk")
            loft("PostGusset", [(0.08 + sg * 0.02, [(x - 0.012, 0.162), (x - 0.14, 0.162), (x - 0.012, 0.36)]), (0.08 + sg * 0.03, [(x - 0.012, 0.162), (x - 0.14, 0.162), (x - 0.012, 0.36)])], "steel_dk")
        bx("Rust", (x, 0.9, -0.022), (0.03, 0.3, 0.002), "rust")
    # girts: the frame hangs on three channels across the uprights
    for y in (FY0 + 0.3, (FY0 + FY1) / 2, FY1 - 0.3):
        rb("Girt", -HW, HW, y - 0.07, y + 0.07, -0.07, -0.02, 0.008, "bb_steel")
        for x in XS:   # clip angles, girt to flange
            for sg in (-1, 1):
                bx("GirtClip", (x + sg * 0.12, y, -0.015), (0.035, 0.06, 0.006), "steel_dk")
                bolt("GirtBolt", (x + sg * 0.12, y, -0.006), 0.012, "z")
    # raking stays, each with a strut and a knee, gusset plates at both ends
    for x in XS:
        tb("Stay", (x, 4.6, 0.18), (x, 0.2, 2.5), 0.05, "bb_steel", 10)
        bx("StayPlate", (x, 4.55, 0.24), (0.01, 0.2, 0.1), "steel_dk", r=0.003)
        bx("StayPlate", (x, 0.25, 2.42), (0.01, 0.11, 0.17), "steel_dk", r=0.003)
        for (y, z) in ((4.62, 0.21), (4.45, 0.28), (0.3, 2.36), (0.22, 2.5)):
            bolt("StayBolt", (x + 0.012, y, z), 0.014, "x")
        tb("Strut", (x, 2.4, 0.18), (x, 2.4, stay_z(2.4)), 0.032, "bb_steel", 8)
        tb("Knee", (x, 0.3, 0.2), (x, 2.36, stay_z(2.4) - 0.04), 0.026, "bb_steel", 8)
    # crossed tie rods in the stays' plane, a turnbuckle on each
    for (xa, xb) in ((XS[0], XS[1]), (XS[1], XS[2])):
        for (k, (x0, x1)) in enumerate(((xa, xb), (xb, xa))):
            off = 0.03 * (1 if k else -1)
            a = (x0, 4.3, stay_z(4.3) + off)
            b = (x1, 0.6, stay_z(0.6) + off)
            tb("TieRod", a, b, 0.012, "steel_dk", 6)
            m = tuple(a[i] + (b[i] - a[i]) * (0.3 if k else 0.7) for i in range(3))
            m2 = tuple(a[i] + (b[i] - a[i]) * ((0.3 if k else 0.7) + 0.05) for i in range(3))
            tb("Turnbuckle", m, m2, 0.026, "steel", 6)
    # ballast on the tail ties
    for (k, cx) in enumerate((-1.2, 1.2)):
        rb("Ballast", cx - 0.45, cx + 0.45, 0.22, 0.52, 1.92, 2.66, 0.035, "planter")
        rb("Ballast", cx - 0.42 + 0.06 * k, cx + 0.3 + 0.06 * k, 0.52, 0.8, 1.96, 2.62, 0.035, "planter_dk")
        for dx in (-0.2, 0.2):
            tb("BallastEye", (cx + dx + 0.03 * k, 0.8, 2.29), (cx + dx + 0.03 * k, 0.86, 2.29), 0.022, "rebar", 6)
        bx("BallastStain", (cx + 0.1, 0.4, 1.918), (0.12, 0.1, 0.003), "oil")
    bx("BallastChip", (-0.55, 0.05, 2.2), (0.08, 0.05, 0.06), "planter", yaw=25, roll=14, r=0.012)
    # the catwalk: arms off the uprights under the frame, a deck with grating and a toe board
    for x in XS:
        rb("WalkArm", x - 0.04, x + 0.04, 0.9, 0.99, -1.0, -0.01, 0.008, "bb_steel")
        tb("WalkKnee", (x, 0.35, -0.02), (x, 0.9, -0.8), 0.026, "bb_steel", 8)
    rb("Catwalk", -2.95, 2.95, 0.99, 1.02, -1.0, -0.38, 0.006, "steel")
    for k in range(24):
        bx("Grating", (-2.875 + k * 0.25, 1.026, -0.69), (0.012, 0.007, 0.29), "steel_dk")
    for z in (-0.95, -0.69, -0.43):
        bx("Grating", (0.0, 1.035, z), (2.93, 0.005, 0.012), "steel_dk")
    rb("ToeBoard", -2.95, 2.95, 1.02, 1.13, -1.0, -0.975, 0.004, "bb_steel")
    for x in (-2.8, -1.4, 0.0, 1.4, 2.8):   # the lifeline: eye bolts under the frame, a cable through them
        tb("LifeEye", (x, FY0 + 0.02, -0.33), (x, FY0 + 0.02, -0.4), 0.014, "steel_dk", 6)
        ball("LifeEye", (x, FY0 + 0.02, -0.41), 0.024, "steel_dk", 2, 6)
    for k in range(4):
        x0, x1 = -2.8 + k * 1.4, -1.4 + k * 1.4
        tube("Lifeline", (x0, FY0 + 0.02, -0.41), ((x0 + x1) / 2, FY0 - 0.02, -0.41), 0.007, "chain", 5)
        tube("Lifeline", ((x0 + x1) / 2, FY0 - 0.02, -0.41), (x1, FY0 + 0.02, -0.41), 0.007, "chain", 5)
    # the ladder from the roof to the catwalk's end, its rails carried up as handholds
    for z in (-0.92, -0.5):
        tb("Ladder", (2.99, 0.0, z), (2.99, 1.75, z), 0.02, "bb_steel", 8)
        ball("LadderTop", (2.99, 1.75, z), 0.024, "bb_steel", 2, 8)
        tb("LadderFoot", (2.99, 0.0, z), (2.99, 0.012, z), 0.045, "rubber", 8)
    for k in range(5):
        tb("Rung", (2.99, 0.22 + k * 0.26, -0.92), (2.99, 0.22 + k * 0.26, -0.5), 0.014, "steel_dk", 6)
    # flood lamps: an arm out from the catwalk under each third, the head tipped back at the face
    for x in (-2.0, 0.0, 2.0):
        tb("LampArm", (x, 0.96, -0.98), (x, 1.02, -1.78), 0.026, "bb_steel", 8)
        tb("LampStay", (x, 0.6, -0.62), (x, 0.99, -1.5), 0.014, "steel_dk", 6)
        tb("LampYoke", (x - 0.17, 1.05, -1.8), (x + 0.17, 1.05, -1.8), 0.016, "steel_dk", 6)
        at((x, 1.12, -1.8), pitch=38)
        rb("LampHead", -0.2, 0.2, -0.07, 0.09, -0.1, 0.1, 0.02, "bb_steel")
        for i in range(5):
            bx("LampFin", (-0.16 + i * 0.08, -0.085, 0.0), (0.008, 0.02, 0.09), "steel_dk")
        bx("LampLens", (0.0, 0.094, 0.0), (0.17, 0.006, 0.075), "flood")
        rb("LampVisor", -0.21, 0.21, 0.09, 0.15, -0.115, -0.1, 0.004, "steel_dk")
        at()
    tb("LampConduit", (-2.0, 1.143, -0.988), (2.0, 1.143, -0.988), 0.013, "steel", 6)
    # the feed: disconnect on the tail tie, conduit along the middle skid, junction box on the post
    rb("Disconnect", 0.16, 0.42, 0.22, 0.66, 2.5, 2.62, 0.012, "steel_dk")
    bx("DisconnectDoor", (0.29, 0.45, 2.624), (0.11, 0.19, 0.005), "steel", r=0.003)
    tb("DisconnectHandle", (0.44, 0.5, 2.56), (0.47, 0.62, 2.56), 0.012, "stop_red", 6)
    bx("DisconnectTag", (0.29, 0.5, 2.631), (0.05, 0.035, 0.002), "tank_band")
    rb("JBox", -0.14, 0.14, 1.4, 1.76, 0.18, 0.35, 0.012, "steel_dk")
    bx("JBoxLid", (0.0, 1.58, 0.354), (0.12, 0.16, 0.005), "steel", r=0.003)
    for (dx, dy) in ((-0.1, -0.14), (0.1, -0.14), (-0.1, 0.14), (0.1, 0.14)):
        bolt("JBoxScrew", (dx, 1.58 + dy, 0.36), 0.008, "z")
    tb("Conduit", (0.07, 1.4, 0.3), (0.07, 0.155, 0.3), 0.014, "steel", 6)
    tb("Conduit", (0.07, 0.155, 0.3), (0.07, 0.155, 1.94), 0.014, "steel", 6)
    tb("Conduit", (0.07, 0.235, 1.94), (0.07, 0.235, 2.5), 0.014, "steel", 6)
    tb("Conduit", (0.07, 0.155, 1.94), (0.07, 0.235, 1.94), 0.014, "steel", 6)
    tb("Conduit", (0.07, 0.235, 2.5), (0.22, 0.235, 2.5), 0.014, "steel", 6)
    ball("ConduitElbow", (0.07, 0.155, 0.3), 0.02, "steel", 2, 6)
    for z in (0.7, 1.4):
        bx("ConduitClip", (0.07, 0.16, z), (0.03, 0.018, 0.012), "steel_dk")
    tb("Conduit", (0.0, 1.76, 0.28), (0.0, 1.9, 0.28), 0.014, "steel", 6)
    # wear: peeling corners, an old sheet hanging off the bottom, the operator's plate, rust, birds
    for (x, y, rr) in ((-2.55, 4.78, 30), (2.5, 1.62, -20), (1.1, 4.82, 8)):
        ob("Peel", (x, y, -0.306), (0.18, 0.12, 0.003), "board_white", spin=(0, 0, rr))
    bx("OldSheet", (-2.2, 1.74, -0.305), (0.3, 0.2, 0.003), "paper", roll=7)
    bx("OldSheet", (-1.78, 1.66, -0.311), (0.14, 0.12, 0.003), "yellow", roll=-12)
    bx("OpPlate", (1.9, FY0 + 0.055, -0.321), (0.3, 0.045, 0.003), "sign_blue", r=0.002)
    for k in range(3):
        bx("OpPlateInk", (1.75 + k * 0.15, FY0 + 0.055, -0.3255), (0.05, 0.016, 0.0015), "paper")
    for (x, h) in ((-2.7, 0.07), (-0.9, 0.05), (0.9, 0.06), (2.7, 0.07)):
        bx("RustRun", (x + 0.02, FY0 + 0.055 - h / 2 - 0.02, -0.3195), (0.014, h / 2, 0.0015), "rust")
    for (k, (x, sg)) in enumerate(((-1.9, 1), (-1.62, -1), (2.2, 1))):
        ball("Pigeon", (x, FY1 + 0.09, -0.2), 0.075, "pigeon", 3, 8)
        ball("PigeonHead", (x + sg * 0.07, FY1 + 0.175, -0.2), 0.04, "pigeon", 3, 8)
        tb("PigeonBeak", (x + sg * 0.1, FY1 + 0.175, -0.2), (x + sg * 0.145, FY1 + 0.165, -0.2), 0.012, "tank_band", 5, r1=0.002)
        tb("PigeonTail", (x - sg * 0.05, FY1 + 0.095, -0.2), (x - sg * 0.16, FY1 + 0.065, -0.2), 0.035, "steel_dk", 6, r1=0.012)
    for (x, z) in ((-1.75, -0.18), (0.4, -0.14), (2.05, -0.22), (-0.6, -0.24)):
        bx("Dropping", (x, FY1 + 0.022, z), (0.03, 0.003, 0.022), "dropping", yaw=x * 40)
    for (x, h) in ((-1.75, 0.13), (2.05, 0.1)):
        bx("Dropping", (x, FY1 + 0.01 - h / 2, -0.3195), (0.012, h / 2, 0.0015), "dropping")
    parts = [box_pts(-HW - 0.02, HW + 0.02, FY0 - 0.02, FY1 + 0.02, -0.335, 0.18), box_pts(-2.83, 2.83, FY0 - 0.05, FY0 + 0.05, -0.44, -0.33), box_pts(-2.95, 2.95, 0.99, 1.02, -1.0, -0.38),
             box_pts(-0.45 - 1.2, 0.45 - 1.2, 0.14, 0.8, 1.92, 2.66), box_pts(-0.45 + 1.2, 0.45 + 1.2, 0.14, 0.8, 1.92, 2.66)]
    for x in XS:
        parts.append(box_pts(x - 0.1, x + 0.1, 0.0, 0.14, -0.9, 2.7))
        parts.append(box_pts(x - 0.09, x + 0.09, 0.14, FY0, -0.02, 0.18))
        parts.append(box_pts(x - 0.04, x + 0.04, 0.9, 0.99, -1.0, -0.01))
        parts.append([(x + dx, y, z) for dx in (-0.05, 0.05) for (y, z) in ((4.6, 0.13), (4.6, 0.28), (0.14, 2.4), (0.14, 2.6))])
    col_parts(parts)
