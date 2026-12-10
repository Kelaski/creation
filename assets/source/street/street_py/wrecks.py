# The abandoned town's street fill and rim landmarks (small map redesign, plan v5): bus_wreck,
# tanker_wreck, fallen_tree, dumpster, scrap_pile and pool_dry stand inside the fence as cover to
# run around; water_tower, grain_silo and fallen_overpass stand outside it as the three rim
# landmarks. New props (no earlier .blend): each builds its own Collision-colonly from convex
# parts, like the park kit. Godot frame: origin at the base center, front towards -Z, +Y up.
# References: creation-reference small-city/street-fill and small-city/rim (a guide, not a copy).
# Run: tools/blender/gen_here.py -- assets/source/street/street_py/wrecks.py "run(WRECKS)"
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/street/street_py/props.py")).read())

WRECKS = ["bus_wreck", "tanker_wreck", "fallen_tree", "dumpster", "scrap_pile", "pool_dry", "square_island",
          "water_tower", "grain_silo", "fallen_overpass"]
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
def bus_wreck():
    """A school bus left where it stopped (9 x 2.4 x 2.8 m, solid): faded yellow, sunk on flat
    tires, one front wheel gone and the axle on cinder blocks, half the windows out with the seat
    backs showing through, the folding door hanging open, the stop arm swung out, the hood sprung,
    rust along the sills, ivy over the back corner, glass on the ground."""
    at((0.0, 0.0, 0.0), roll=-2.0)
    rb("Chassis", -1.0, 1.0, 0.32, 0.6, -4.25, 4.4, 0.05, "frame")
    rb("Body", -1.2, 1.2, 0.5, 1.56, -2.5, 4.5, 0.12, "bus_yellow")
    rb("Roof", -1.2, 1.2, 2.3, 2.78, -2.5, 4.5, 0.22, "bus_yellow")
    rb("RoofCap", -0.95, 0.95, 2.74, 2.81, -2.2, 4.2, 0.03, "bus_roof")
    for z in (-0.6, 2.4):
        rb("Hatch", -0.4, 0.4, 2.79, 2.88, z - 0.4, z + 0.4, 0.03, "frame_hi")
    bx("HatchLid", (0.0, 2.98, -1.1), (0.38, 0.02, 0.38), "bus_roof", pitch=28)
    bx("HatchStay", (0.0, 2.9, -0.8), (0.015, 0.1, 0.015), "frame")
    # the window band: pillars, the panes still in, seat backs showing through the gaps
    zs = [-2.44 + k * 0.99 for k in range(8)]
    for sx in (-1, 1):
        for z in zs:
            rb("Pillar", sx * 1.2 - 0.045, sx * 1.2 + 0.045, 1.5, 2.36, z - 0.06, z + 0.06, 0.03, "bus_yellow")
        for k in range(7):
            z0, z1 = zs[k] + 0.06, zs[k + 1] - 0.06
            keep = (k * 3 + (1 if sx > 0 else 0)) % 5
            if sx > 0 and k == 0:
                continue  # the door bay
            if keep in (0, 3):
                bx("Pane", (sx * 1.17, 1.93, (z0 + z1) / 2), (0.012, 0.4, (z1 - z0) / 2 + 0.01), "city_glass")
            elif keep == 1:   # a jagged piece left in the frame
                _hull("Shard", [P(p) for p in ((sx * 1.17, 1.54, z0), (sx * 1.17, 1.54, z1), (sx * 1.17, 1.95, z0), (sx * 1.17, 1.7, (z0 + z1) / 2),
                                               (sx * 1.158, 1.54, z0), (sx * 1.158, 1.54, z1), (sx * 1.158, 1.95, z0), (sx * 1.158, 1.7, (z0 + z1) / 2))], "city_glass", False)
        bx("RubRail", (sx * 1.205, 0.95, 1.0), (0.012, 0.035, 3.45), "frame")
        bx("RubRail", (sx * 1.205, 1.3, 1.0), (0.012, 0.03, 3.45), "frame")
    for k in range(7):
        z = -1.75 + k * 0.92
        for sx in (-1, 1):
            rb("SeatBack", sx * 0.25 if sx > 0 else -1.05, 1.05 if sx > 0 else -0.25, 1.5, 1.92, z - 0.07, z + 0.07, 0.05, "seat_green")
    bx("SeatTorn", (0.62, 1.93, -0.83), (0.2, 0.03, 0.075), "card", roll=8)
    # front wall and windshield, rear wall
    for x in (-1.14, 0.0, 1.14):
        rb("APillar", x - 0.05, x + 0.05, 1.5, 2.36, -2.5, -2.4, 0.03, "bus_yellow")
    bx("Windshield", (-0.57, 1.93, -2.46), (0.52, 0.4, 0.012), "city_glass")
    for (x, y, rl) in ((-0.75, 1.95, 35), (-0.45, 1.85, -50), (-0.6, 2.1, 80)):
        bx("Crack", (x, y, -2.474), (0.16, 0.006, 0.002), "bus_roof", roll=rl)
    rb("DestSign", -0.7, 0.7, 2.38, 2.62, -2.56, -2.46, 0.03, "frame")
    for k in range(5):
        bx("DestInk", (-0.48 + k * 0.24, 2.5, -2.563), (0.085, 0.06, 0.002), "bus_yellow")
    rb("RearWall", -1.2, 1.2, 1.5, 2.36, 4.38, 4.5, 0.04, "bus_yellow")
    for x in (-0.65, 0.65):
        bx("RearPane", (x, 1.95, 4.503), (0.36, 0.3, 0.004), "city_glass" if x < 0 else "oil")
    rb("RearDoor", -0.26, 0.26, 0.6, 2.3, 4.5, 4.54, 0.02, "bus_yellow")
    bx("RearDoorPane", (0.0, 1.9, 4.543), (0.18, 0.28, 0.003), "city_glass")
    bx("RearHandle", (0.2, 1.3, 4.55), (0.02, 0.1, 0.012), "chrome")
    for x in (-0.95, 0.95):
        tb("TailLamp", (x, 1.15, 4.5), (x, 1.15, 4.53), 0.09, "stop_red", 10)
    rb("RearBumper", -1.22, 1.22, 0.45, 0.68, 4.5, 4.66, 0.05, "frame")
    # hood, grille, lamps, bumper
    rb("Hood", -0.95, 0.95, 0.55, 1.5, -4.3, -2.48, 0.2, "bus_yellow")
    bx("HoodLid", (0.0, 1.62, -3.45), (0.86, 0.025, 0.85), "bus_yellow", pitch=-14, r=0.02)
    bx("HoodProp", (0.5, 1.55, -4.0), (0.012, 0.13, 0.012), "frame")
    rb("Grille", -0.5, 0.5, 0.72, 1.32, -4.34, -4.28, 0.02, "oil")
    for k in range(5):
        bx("GrilleBar", (0.0, 0.8 + k * 0.11, -4.345), (0.48, 0.015, 0.006), "chrome")
    for sx in (-1, 1):
        tb("Headlamp", (sx * 0.72, 1.02, -4.3), (sx * 0.72, 1.02, -4.345), 0.13, "chrome", 12)
        tb("HeadlampGlass", (sx * 0.72, 1.02, -4.345), (sx * 0.72, 1.02, -4.352), 0.1, "oil" if sx > 0 else "bus_roof", 12)
        rb("Fender", sx * 0.92 - 0.2, sx * 0.92 + 0.2, 0.62, 1.05, -4.05, -2.95, 0.15, "bus_yellow")
    bx("Bumper", (0.0, 0.5, -4.47), (1.15, 0.11, 0.07), "chrome", yaw=3, roll=5, r=0.04)
    for sx in (-1, 1):
        bx("BumperArm", (sx * 0.6, 0.5, -4.36), (0.04, 0.05, 0.1), "frame")
    # wheels: flat all round, the front right gone (the axle sits on cinder blocks)
    wheel_x("WheelFL", -0.82, 0.4, -3.5, -0.34, 0.43, flat=0.09)
    tb("AxleStub", (0.7, 0.42, -3.5), (1.05, 0.42, -3.5), 0.07, "frame", 8)
    tb("BrakeDrum", (1.05, 0.42, -3.5), (1.14, 0.42, -3.5), 0.2, "rust", 12)
    for (y, yw) in ((0.07, 8), (0.21, -6)):
        bx("Cinder", (0.98, y, -3.5), (0.2, 0.07, 0.1), "deck", yaw=yw, r=0.01)
    bx("CinderPost", (0.98, 0.31, -3.5), (0.09, 0.035, 0.09), "card")
    for sx in (-1, 1):
        wheel_x("WheelR", sx * 0.52, 0.4, 2.9, sx * 0.68, 0.43, flat=0.09)
        rb("Arch", sx * 1.2 - 0.03, sx * 1.2 + 0.03, 0.5, 0.95, 2.35, 3.45, 0.02, "frame")
    tb("AxleRear", (-0.6, 0.4, 2.9), (0.6, 0.4, 2.9), 0.07, "frame", 8)
    tb("AxleFront", (-0.9, 0.42, -3.5), (0.75, 0.42, -3.5), 0.06, "frame", 8)
    # the door bay (front right): the folding door hanging open, steps inside
    rb("DoorWell", 0.8, 1.19, 0.5, 2.3, -2.38, -1.52, 0.02, "oil")
    for k in range(2):
        rb("Step", 0.83, 1.22, 0.53 + k * 0.28, 0.63 + k * 0.28, -2.35, -1.55, 0.02, "frame_hi")
    bx("DoorLeaf", (1.38, 1.4, -2.4), (0.2, 0.88, 0.02), "bus_yellow", yaw=-20, r=0.015)
    bx("DoorLeafPane", (1.39, 1.75, -2.425), (0.14, 0.36, 0.004), "city_glass", yaw=-20)
    bx("DoorLeaf", (1.42, 1.4, -1.5), (0.2, 0.88, 0.02), "bus_yellow", yaw=28, r=0.015)
    bx("DoorHinge", (1.21, 2.25, -1.95), (0.03, 0.03, 0.45), "frame")
    # the stop arm, swung out on the driver's side
    bx("StopArmBar", (-1.42, 1.22, -1.6), (0.24, 0.025, 0.02), "frame")
    tb("StopSign", (-1.72, 1.22, -1.62), (-1.72, 1.22, -1.58), 0.27, "stop_red", 8)
    bx("StopInk", (-1.72, 1.22, -1.625), (0.17, 0.05, 0.002), "bus_roof")
    bx("Mirror", (-1.36, 1.75, -2.75), (0.02, 0.14, 0.09), "chrome", r=0.015)
    tb("MirrorArm", (-1.2, 1.6, -2.5), (-1.36, 1.72, -2.75), 0.015, "frame", 6)
    # lettering on the sides (ink bars), rust along the sills and seams, dirt
    for sx in (-1, 1):
        for k in range(9):
            if sx > 0 and k < 1:
                continue
            bx("Letter", (sx * 1.2015, 1.13, -0.9 + k * 0.42), (0.002, 0.075, 0.13), "frame")
    rust_spots(4101, 16, lambda r: ((r.choice((-1.203, 1.203)), r.uniform(0.56, 0.85), r.uniform(-1.3, 4.3)), (0.003, r.uniform(0.05, 0.16), r.uniform(0.1, 0.35)), 0, 0, 0))
    rust_spots(4102, 7, lambda r: ((r.uniform(-0.8, 0.8), 2.812, r.uniform(-2.0, 4.0)), (r.uniform(0.1, 0.3), 0.003, r.uniform(0.1, 0.3)), r.uniform(0, 90), 0, 0))
    rust_spots(4103, 5, lambda r: ((r.choice((-0.952, 0.952)), r.uniform(0.7, 1.2), r.uniform(-4.0, -2.8)), (0.003, r.uniform(0.06, 0.15), r.uniform(0.1, 0.25)), 0, 0, 0))
    at()
    # overgrowth: ivy over the back corner, weeds through the wheels, glass and a lost shoe
    leaves((-1.0, 2.55, 3.9), 0.5, 4110, n=6, squash=0.55)
    leaves((-1.28, 1.5, 4.2), 0.42, 4111, n=5, squash=0.9)
    leaves((-1.22, 0.55, 4.35), 0.45, 4112, n=5, squash=0.8)
    for (x, z, sd) in ((-1.35, 2.6, 1), (1.3, 3.3, 2), (-1.4, -3.3, 3), (0.4, -4.6, 4), (1.45, -0.4, 5), (-1.3, 0.6, 6), (0.9, 4.75, 7)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4120 + sd)
    rnd = random.Random(4130)
    for k in range(12):
        ob("GlassBit", (rnd.choice((-1.45, 1.5)) + rnd.uniform(-0.2, 0.2), 0.02, rnd.uniform(-2.2, 4.0)), (rnd.uniform(0.02, 0.05), 0.02, rnd.uniform(0.015, 0.04)), "city_glass", yaw=rnd.uniform(0, 180))
    lathe("TireLoose", [(0.0, 0.0), (0.3, 0.0), (0.44, 0.07), (0.44, 0.2), (0.3, 0.27), (0.0, 0.27)], "rubber", 14, c=(1.75, -3.3))
    col_parts([box_pts(-1.22, 1.22, 0.0, 2.8, -2.5, 4.55), box_pts(-0.98, 0.98, 0.0, 1.52, -4.5, -2.5)])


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
    lathe("Spill", [(0.0, 0.0), (1.5, 0.0), (1.42, 0.045), (0.0, 0.045)], "oil", 14, c=(1.35, 2.5))
    lathe("Spill", [(0.0, 0.0), (0.8, 0.0), (0.74, 0.045), (0.0, 0.045)], "oil", 10, c=(2.4, 3.6))
    lathe("Spill", [(0.0, 0.0), (0.55, 0.0), (0.5, 0.045), (0.0, 0.045)], "oil", 10, c=(0.9, 0.9))
    rust_spots(4201, 8, lambda r: ((r.uniform(-0.25, 0.25), Y + R + 0.004, r.uniform(-1.2, 4.2)), (r.uniform(0.1, 0.22), 0.004, r.uniform(0.15, 0.4)), 0, 0, 0))
    rust_spots(4202, 6, lambda r: ((0.855, Y + 0.855, r.uniform(-1.2, 4.2)), (0.004, r.uniform(0.1, 0.25), r.uniform(0.12, 0.3)), 0, 0, 45))
    # the cab, still upright, turned across the road
    at((-1.1, 0.0, -3.6), yaw=52.0)
    rb("CabFrame", -0.55, 0.55, 0.45, 0.7, -2.84, 1.7, 0.04, "frame")
    rb("Cab", -1.15, 1.15, 0.6, 2.5, -1.6, 0.25, 0.22, "cab_red")
    rb("Bonnet", -0.95, 0.95, 0.6, 1.55, -2.75, -1.5, 0.2, "cab_red")
    rb("Sleeper", -1.1, 1.1, 0.7, 2.3, 0.2, 0.75, 0.12, "cab_red")
    bx("CabScreen", (0.0, 1.95, -1.61), (0.95, 0.33, 0.012), "city_glass")
    bx("ScreenCrack", (0.3, 1.95, -1.625), (0.3, 0.008, 0.002), "tank_white", roll=30)
    bx("ScreenCrack", (0.45, 2.0, -1.625), (0.2, 0.008, 0.002), "tank_white", roll=-45)
    bx("SideGlass", (-1.152, 1.95, -0.75), (0.006, 0.3, 0.45), "city_glass")
    rb("DoorHole", 1.1, 1.16, 0.85, 2.3, -1.3, -0.2, 0.02, "oil")
    bx("CabDoor", (1.55, 1.55, -1.42), (0.5, 0.72, 0.03), "cab_red", yaw=-18, r=0.025)
    bx("CabDoorGlass", (1.56, 1.95, -1.455), (0.38, 0.26, 0.004), "oil", yaw=-18)
    rb("CabGrille", -0.6, 0.6, 0.75, 1.4, -2.8, -2.74, 0.03, "chrome")
    for k in range(6):
        bx("CabGrilleSlot", (-0.45 + k * 0.18, 1.07, -2.805), (0.05, 0.28, 0.004), "oil")
    for sx in (-1, 1):
        tb("CabLamp", (sx * 0.8, 1.0, -2.74), (sx * 0.8, 1.0, -2.79), 0.11, "chrome", 10)
        tb("Stack", (sx * 1.02, 0.9, 0.5), (sx * 1.02, 2.95 if sx < 0 else 2.2, 0.5), 0.07, "chrome", 8)
        rb("Tank", sx * 0.6, sx * 1.12, 0.42, 0.85, -0.6, 0.6, 0.15, "chrome") if sx > 0 else rb("Tank", sx * 1.12, sx * 0.6, 0.42, 0.85, -0.6, 0.6, 0.15, "chrome")
        wheel_x("CabWheelF", sx * 0.72, 0.48, -2.1, sx * 0.34, 0.48, hub="chrome", flat=0.08)
        wheel_x("CabWheelR", sx * 0.45, 0.48, 1.2, sx * 0.66, 0.48, hub="chrome", flat=0.08)
    bx("CabBumper", (0.0, 0.52, -2.88), (1.1, 0.14, 0.07), "chrome", yaw=-4, roll=-6, r=0.04)
    bx("BumperTie", (0.0, 0.52, -2.8), (0.5, 0.06, 0.06), "frame")
    rb("FifthWheel", -0.45, 0.45, 0.68, 0.8, 0.9, 1.65, 0.04, "frame_hi")
    bx("Crumple", (-0.98, 2.2, 0.3), (0.28, 0.3, 0.42), "cab_red", yaw=12, roll=-22, r=0.1)
    rust_spots(4203, 8, lambda r: ((-1.153, r.uniform(0.7, 1.4), r.uniform(-1.4, 0.1)), (0.003, r.uniform(0.06, 0.2), r.uniform(0.1, 0.3)), 0, 0, 0))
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


def dumpster():
    """A steel dumpster (2.0 x 1.25 x 1.5 m, solid): ribbed green sides with fork pockets, a
    sloped top with one plastic lid flung back and one shut, casters, rust at the seams, a tag,
    bags and a pizza box spilling over, a stain running out from under it."""
    rb("Bin", -0.95, 0.95, 0.16, 1.12, -0.55, 0.55, 0.03, "dump_green")
    _hull("Top", [(x, y, z) for x in (-0.95, 0.95) for (y, z) in ((1.1, -0.55), (1.12, -0.55), (1.1, 0.55), (1.42, 0.55))], "dump_green", False)
    rb("Rim", -0.98, 0.98, 1.08, 1.14, -0.58, 0.58, 0.02, "frame")
    for x in (-0.6, -0.2, 0.2, 0.6):
        for sz in (-1, 1):
            rb("Rib", x - 0.035, x + 0.035, 0.22, 1.06, sz * 0.55 - 0.03, sz * 0.55 + 0.03, 0.015, "dump_green")
    for sx in (-1, 1):
        rb("Pocket", sx * 0.95 - 0.07, sx * 0.95 + 0.07, 0.62, 0.86, -0.42, 0.42, 0.02, "frame")
        bx("PocketHole", (sx * 1.021, 0.74, 0.0), (0.002, 0.07, 0.34), "oil")
        tb("Trunnion", (sx * 0.95, 1.0, 0.1), (sx * 1.1, 1.0, 0.1), 0.035, "frame_hi", 8)
        for sz in (-1, 1):
            tb("Caster", (sx * 0.78 - 0.03, 0.08, sz * 0.42), (sx * 0.78 + 0.03, 0.08, sz * 0.42), 0.08, "rubber", 10)
            bx("CasterFork", (sx * 0.78, 0.15, sz * 0.42), (0.045, 0.035, 0.03), "frame")
    # lids: the left one shut on the slope, the right one flung back behind
    slope = math.degrees(math.atan2(0.3, 1.1))
    bx("Lid", (-0.48, 1.285, 0.0), (0.45, 0.02, 0.6), "dump_lid", pitch=slope, r=0.015)
    bx("LidHandle", (-0.48, 1.155, -0.5), (0.12, 0.02, 0.03), "frame", pitch=slope)
    bx("LidBack", (0.48, 0.86, 0.6), (0.45, 0.58, 0.02), "dump_lid", pitch=-4, r=0.015)
    tb("HingeBar", (-0.95, 1.43, 0.56), (0.95, 1.43, 0.56), 0.02, "frame", 6)
    rb("Inside", 0.05, 0.92, 1.0, 1.1, -0.5, 0.5, 0.01, "oil")
    # the load: bags heaped out of the open side, a pizza box, a plank
    blob("Bag", (0.35, 1.18, 0.1), 0.3, "bag", 4401, squash=0.75)
    blob("Bag", (0.68, 1.16, -0.2), 0.24, "bag_white", 4402, squash=0.8)
    blob("Bag", (0.55, 1.3, 0.28), 0.2, "bag", 4403, squash=0.8)
    bx("PizzaBox", (0.3, 1.36, -0.3), (0.2, 0.02, 0.2), "card", yaw=20, roll=12)
    bx("Plank", (0.75, 1.3, 0.1), (0.05, 0.45, 0.012), "card", roll=-14, pitch=8)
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
    lathe("Stain", [(0.0, 0.0), (0.62, 0.0), (0.55, 0.045), (0.0, 0.045)], "oil", 10, c=(0.2, -0.75))
    tuft("Weeds", (-1.05, 0.0, 0.5), 0.26, 4420)
    tuft("Weeds", (0.9, 0.0, 0.75), 0.22, 4421)
    col_parts([box_pts(-0.98, 0.98, 0.0, 1.12, -0.58, 0.58) + [(-0.98, 1.44, 0.58), (0.98, 1.44, 0.58)], box_pts(0.03, 0.93, 0.25, 1.44, 0.58, 0.64)])


def _crushed(base, y, mk, seed, yaw=0.0, roll=0.0, x=0.0, z=0.0):
    """A car crushed flat (4.1 x 1.8 x 0.55 m): a rounded slab with a dented roof line, flattened
    wheels in the arches, chrome scraps, glass gone dark."""
    at((x, y, z), yaw=yaw, roll=roll)
    rnd = random.Random(seed)
    rb(base, -0.9, 0.9, 0.0, 0.42, -2.05, 2.05, 0.12, mk)
    rb(base + "Roof", -0.75, 0.75, 0.36, 0.56, -0.9, 0.95, 0.09, mk)
    bx(base + "Dent", (rnd.uniform(-0.3, 0.3), 0.565, rnd.uniform(-0.4, 0.4)), (0.5, 0.012, 0.45), "frame_hi", yaw=rnd.uniform(-20, 20))
    for sx in (-1, 1):
        bx(base + "Glass", (sx * 0.752, 0.46, 0.0), (0.003, 0.06, 0.7), "oil")
        for sz in (-1.35, 1.35):
            tb(base + "Wheel", (sx * 0.7, 0.2, sz), (sx * 0.93, 0.2, sz), 0.2, "rubber", 10)
        bx(base + "Rust", (sx * 0.902, rnd.uniform(0.12, 0.3), rnd.uniform(-1.5, 1.5)), (0.003, 0.08, rnd.uniform(0.2, 0.5)), "rust")
    bx(base + "Bumper", (0.0, 0.16, -2.07), (0.8, 0.06, 0.03), "chrome", roll=rnd.uniform(-6, 6), r=0.02)
    bx(base + "Bumper", (0.0, 0.16, 2.07), (0.8, 0.06, 0.03), "chrome", roll=rnd.uniform(-6, 6), r=0.02)
    bx(base + "Rust", (rnd.uniform(-0.5, 0.5), 0.424, -1.5), (0.3, 0.003, 0.3), "rust", yaw=rnd.uniform(0, 60))
    bx(base + "Rust", (rnd.uniform(-0.5, 0.5), 0.424, 1.55), (0.25, 0.003, 0.3), "rust", yaw=rnd.uniform(0, 60))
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
    bx("Door", (-1.08, 0.5, -0.8), (0.03, 0.5, 0.55), "crush_red", roll=-17, r=0.02)
    bx("DoorGlass", (-1.2, 0.86, -0.8), (0.004, 0.15, 0.4), "oil", roll=-17)
    lathe("Drum", [(0.0, 0.0), (0.29, 0.0), (0.3, 0.3), (0.29, 0.31), (0.3, 0.6), (0.29, 0.88), (0.0, 0.88)], "rust", 12, c=(-1.5, -1.9))
    lathe("DrumLid", [(0.0, 0.88), (0.26, 0.88), (0.26, 0.9), (0.0, 0.9)], "frame", 12, c=(-1.5, -1.9))
    lathe("Puddle", [(0.0, 0.0), (0.6, 0.0), (0.52, 0.045), (0.0, 0.045)], "oil", 10, c=(-1.4, -1.35))
    bx("Plate", (0.2, 0.3, -2.115), (0.26, 0.13, 0.004), "bus_yellow", roll=-8)
    bx("PlateInk", (0.2, 0.3, -2.12), (0.2, 0.03, 0.002), "oil", roll=-8)
    for (x, z, sd) in ((1.3, -2.2, 1), (-1.2, 2.2, 2), (2.2, 1.0, 3), (-1.9, 0.2, 4), (0.4, 2.3, 5), (-0.8, -2.4, 6)):
        tuft("Weeds", (x, 0.0, z), 0.34, 4520 + sd)
    leaves((1.3, 0.98, 1.45), 0.4, 4530, n=4, squash=0.6)
    col_parts(cols + [cyl_pts(1.78, -0.85, 0.42, 0.0, 0.8, 8), cyl_pts(1.76, 0.38, 0.42, 0.0, 0.53, 8), box_pts(-1.75, -1.15, 0.0, 0.58, 0.9, 1.66), cyl_pts(-1.5, -1.9, 0.3, 0.0, 0.9, 8)])


def pool_dry():
    """The motel's drained deck pool (9 x 5.4 x 1.3 m, solid deck, open basin): a raised concrete
    deck with a tiled basin down to the ground, a ladder, a diving board with its end snapped, a
    green sludge puddle with a shopping cart in it, a tipped lounger, cracked coping, steps up."""
    X, Z, H, W = 4.5, 2.7, 0.8, 1.0   # outer half sizes, deck height, deck width
    xi, zi = X - W, Z - W
    for (n, x0, x1, z0, z1) in (("DeckN", -X, X, -Z, -zi), ("DeckS", -X, X, zi, Z), ("DeckW", -X, -xi, -zi, zi), ("DeckE", xi, X, -zi, zi)):
        rb(n, x0, x1, 0.0, H, z0, z1, 0.04, "deck")
    # coping round the basin, tile on the inner walls, lane lines and the floor
    for (x0, x1, z0, z1) in ((-xi - 0.12, xi + 0.12, -zi - 0.12, -zi + 0.06), (-xi - 0.12, xi + 0.12, zi - 0.06, zi + 0.12),
                             (-xi - 0.12, -xi + 0.06, -zi, zi), (xi - 0.06, xi + 0.12, -zi, zi)):
        rb("Coping", x0, x1, H - 0.02, H + 0.06, z0, z1, 0.03, "bus_roof")
    for sz in (-1, 1):
        bx("Tile", (0.0, 0.39, sz * (zi - 0.012)), (xi, 0.37, 0.012), "pool_tile")
        bx("TileBand", (0.0, 0.68, sz * (zi - 0.026)), (xi - 0.02, 0.04, 0.003), "pool_line")
    for sx in (-1, 1):
        bx("Tile", (sx * (xi - 0.012), 0.39, 0.0), (0.012, 0.37, zi - 0.02), "pool_tile")
        bx("TileBand", (sx * (xi - 0.026), 0.68, 0.0), (0.003, 0.04, zi - 0.04), "pool_line")
    bx("Floor", (0.0, 0.012, 0.0), (xi - 0.02, 0.012, zi - 0.02), "pool_tile")
    for z in (-0.55, 0.55):
        bx("Lane", (0.0, 0.0265, z), (xi - 0.5, 0.002, 0.06), "pool_line")
    lathe("Sludge", [(0.0, 0.036), (1.25, 0.036), (1.1, 0.052), (0.0, 0.052)], "sludge", 14, c=(-1.9, 0.3))
    lathe("Sludge", [(0.0, 0.036), (0.5, 0.036), (0.42, 0.05), (0.0, 0.05)], "sludge", 10, c=(0.9, -1.15))
    lathe("Drain", [(0.0, 0.018), (0.14, 0.018), (0.14, 0.034), (0.0, 0.034)], "frame", 10, c=(2.6, 0.0))
    # the shopping cart, on its side in the sludge
    at((-1.9, 0.33, 0.35), yaw=25, roll=90)
    for (y, z0, z1) in ((0.0, -0.45, 0.4), (0.45, -0.5, 0.45)):
        for sx in (-0.26, 0.26):
            tb("CartRail", (sx, y, z0), (sx, y, z1), 0.012, "cart", 6)
        for zz in (z0, z1):
            tb("CartRail", (-0.26, y, zz), (0.26, y, zz), 0.012, "cart", 6)
    for k in range(6):
        z = -0.42 + k * 0.16
        for sx in (-0.26, 0.26):
            tb("CartWire", (sx, 0.0, z), (sx, 0.45, z), 0.006, "cart", 4)
    for sx in (-0.26, 0.26):
        tb("CartLeg", (sx, 0.0, 0.3), (sx, -0.4, 0.42), 0.012, "cart", 6)
        tb("CartWheel", (sx - 0.02, -0.42, 0.42), (sx + 0.02, -0.42, 0.42), 0.05, "rubber", 8)
    tb("CartHandle", (-0.26, 0.5, 0.5), (0.26, 0.5, 0.5), 0.016, "stop_red", 6)
    for sx in (-0.26, 0.26):
        tb("CartHandleArm", (sx, 0.45, 0.45), (sx, 0.5, 0.5), 0.012, "cart", 6)
    at()
    # ladder (east end), diving board (west end, snapped), steps up at the south side
    for sz in (-0.25, 0.25):
        tb("LadderRail", (xi - 0.06, 0.03, sz), (xi - 0.06, H + 0.75, sz), 0.022, "chrome", 6)
        tb("LadderBow", (xi - 0.06, H + 0.75, sz), (xi + 0.45, H + 0.75, sz), 0.022, "chrome", 6)
        tb("LadderPost", (xi + 0.45, H, sz), (xi + 0.45, H + 0.75, sz), 0.022, "chrome", 6)
    for k in range(3):
        rb("LadderStep", xi - 0.12, xi - 0.01, 0.16 + k * 0.24, 0.19 + k * 0.24, -0.25, 0.25, 0.01, "chrome")
    rb("BoardStand", -X + 0.25, -X + 0.75, H, H + 0.45, -0.3, 0.3, 0.04, "deck")
    bx("Board", (-X + 1.15, H + 0.48, 0.0), (0.75, 0.03, 0.22), "pool_tile", roll=-3, r=0.02)
    bx("BoardGrip", (-X + 1.15, H + 0.512, 0.0), (0.7, 0.003, 0.18), "bus_roof", roll=-3)
    bx("BoardEnd", (-xi + 0.9, 0.09, 0.5), (0.4, 0.03, 0.22), "pool_tile", yaw=35, roll=6, r=0.02)
    for k in range(3):
        rb("PoolStep", -0.7, 0.7, 0.0, H - (k + 1) * 0.2, Z + k * 0.3, Z + (k + 1) * 0.3, 0.02, "deck")
    # deck dressing: a tipped lounger, a faded ring, cracks, a depth plate, weeds in the joints
    at((2.3, H, -2.15), yaw=82)
    rb("Lounger", -0.3, 0.3, 0.22, 0.28, -0.9, 0.5, 0.02, "bus_roof")
    bx("LoungerBack", (0.0, 0.42, 0.72), (0.3, 0.03, 0.3), "bus_roof", pitch=-40, r=0.02)
    for (x, z) in ((-0.26, -0.8), (0.26, -0.8), (-0.26, 0.4), (0.26, 0.4)):
        tb("LoungerLeg", (x, 0.0, z), (x, 0.23, z), 0.018, "chrome", 6)
    for k in range(5):
        bx("LoungerStrap", (0.0, 0.283, -0.75 + k * 0.28), (0.3, 0.003, 0.05), "pool_line")
    at()
    ring_lathe("SwimRing", [(0.2, H + 0.0), (0.34, H + 0.0), (0.38, H + 0.07), (0.34, H + 0.14), (0.2, H + 0.14), (0.16, H + 0.07)], "tank_band", 14).data.transform(Matrix.Translation(Vector(g2b((-2.6, 0.0, 2.2)))))
    for (x, z, yw, ln) in ((1.0, -2.2, 20, 0.6), (-3.0, -2.25, -35, 0.45), (3.9, 0.6, 80, 0.5), (-0.4, 2.3, 10, 0.7), (-4.0, -0.9, 60, 0.4)):
        bx("Crack", (x, H + 0.002, z), (ln, 0.003, 0.012), "oil", yaw=yw)
    bx("DepthPlate", (0.0, H + 0.003, -zi - 0.4), (0.3, 0.003, 0.12), "bus_roof")
    bx("DepthInk", (0.0, H + 0.007, -zi - 0.4), (0.2, 0.002, 0.05), "pool_line")
    for (x, z, sd) in ((-4.2, -2.9, 1), (4.3, 2.85, 2), (1.5, 2.9, 3), (-2.2, -2.95, 4), (4.65, -1.2, 5), (-4.7, 1.4, 6)):
        tuft("Weeds", (x, 0.0, z), 0.3, 4620 + sd)
    for (x, z, sd) in ((2.9, 1.2, 7), (-3.2, -1.3, 8), (0.6, 1.3, 9)):
        tuft("Weeds", (x, 0.024, z), 0.2, 4620 + sd)
    rnd = random.Random(4630)
    k = 0
    while k < 16:   # leaf litter on the dry tile (clear of the sludge and the lane lines)
        x, z = rnd.uniform(-xi + 0.2, xi - 0.2), rnd.uniform(-zi + 0.15, zi - 0.15)
        if math.hypot(x + 1.9, z - 0.3) < 1.4 or math.hypot(x - 0.9, z + 1.15) < 0.65 or abs(abs(z) - 0.55) < 0.16 or math.hypot(x - 2.6, z) < 0.25:
            continue
        ob("LeafLitter", (x, 0.029, z), (0.05, 0.004, 0.03), rnd.choice(("dead_leaf", "root", "leaf")), yaw=rnd.uniform(0, 180))
        k += 1
    col_parts([box_pts(-X, X, 0.0, H, -Z, -zi), box_pts(-X, X, 0.0, H, zi, Z), box_pts(-X, -xi, 0.0, H, -zi, zi), box_pts(xi, X, 0.0, H, -zi, zi),
               box_pts(-X + 0.25, -X + 1.9, H, H + 0.5, -0.3, 0.3)] + [box_pts(-0.7, 0.7, 0.0, H - (k + 1) * 0.2, Z + k * 0.3, Z + (k + 1) * 0.3) for k in range(3)])


def square_island():
    """The town square's island where the two streets cross (6.8 m across, 0.16 m high, walked
    over): a worn stone curb ramping up, a ring of cracked paving with weeds in the joints and a
    few slabs gone, rough grass in the middle for the statue to stand in, iron bollards with their
    chains (two chains down, one bollard knocked flat), old wreaths at the statue's foot."""
    lathe("Curb", [(3.4, 0.0), (3.28, 0.13), (3.1, 0.16), (0.0, 0.16)], "city_stone", 28)
    ring_lathe("Paving", [(3.08, 0.15), (3.08, 0.178), (1.55, 0.178), (1.55, 0.15)], "deck", 28)
    lathe("Grass", [(1.6, 0.15), (1.5, 0.2), (0.9, 0.23), (0.0, 0.24)], "leaf", 20)
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.1
        bx("Joint", (2.32 * math.cos(a), 0.18, 2.32 * math.sin(a)), (0.74, 0.003, 0.012), "silo_dk", yaw=-math.degrees(a))
    for (a, r, sd) in ((0.3245, 2.5, 1), (2.12, 2.1, 2), (3.92, 2.6, 3), (5.26, 2.2, 4)):   # between the joints
        bx("SlabGone", (r * math.cos(a), 0.18, r * math.sin(a)), (0.34, 0.003, 0.24), "soil", yaw=-math.degrees(a))
        tuft("Weeds", (r * math.cos(a), 0.178, r * math.sin(a)), 0.3, 5000 + sd)
    for (a, r, ln, tw) in ((1.22, 2.3, 0.5, 12), (3.02, 2.5, 0.45, -14), (4.81, 2.1, 0.4, 10), (6.16, 2.6, 0.35, -8)):
        bx("Crack", (r * math.cos(a), 0.18, r * math.sin(a)), (ln, 0.003, 0.01), "oil", yaw=-math.degrees(a) + tw)
    n = 8
    post = lambda k: (2.95 * math.cos(2 * math.pi * (k + 0.5) / n), 2.95 * math.sin(2 * math.pi * (k + 0.5) / n))
    for k in range(n):
        x, z = post(k)
        if k == 5:   # knocked flat, pointing outwards
            tb("BollardDown", (x * 0.92, 0.24, z * 0.92), (x * 1.13, 0.1, z * 1.13), 0.07, "iron", 8)
            ball("BollardDownCap", (x * 1.14, 0.1, z * 1.14), 0.085, "iron", 3, 8)
            continue
        lathe("Bollard", [(0.1, 0.16), (0.075, 0.22), (0.065, 0.72), (0.09, 0.76), (0.09, 0.8), (0.0, 0.86)], "iron", 8, c=(x, z))
        lathe("BollardBand", [(0.085, 0.49), (0.085, 0.55)], "iron_hi", 8, c=(x, z))
    for k in range(n):
        if k in (4, 5):
            continue   # the chains either side of the flat bollard are down
        (x0, z0), (x1, z1) = post(k), post((k + 1) % n)
        if (k + 1) % n == 5:
            continue
        for j in range(6):
            t0, t1 = j / 6, (j + 1) / 6
            sag = lambda t: 0.68 - 0.22 * math.sin(math.pi * t)
            tb("Chain", (x0 + (x1 - x0) * t0, sag(t0), z0 + (z1 - z0) * t0), (x0 + (x1 - x0) * t1, sag(t1), z0 + (z1 - z0) * t1), 0.018, "chain", 5)
    (x0, z0) = post(4)
    tb("ChainDown", (x0, 0.68, z0), (x0 * 0.97, 0.2, z0 * 0.97 + 0.25), 0.018, "chain", 5)
    tb("ChainDown", (x0 * 0.97, 0.2, z0 * 0.97 + 0.25), (x0 * 0.8, 0.19, z0 * 0.8 + 0.7), 0.018, "chain", 5)
    for (x, z, mk, sd) in ((0.95, -0.55, "flower_r", 1), (-0.9, 0.7, "flower_w", 2), (0.3, 1.05, "flower_y", 3)):
        ring_lathe("Wreath", [(0.16, 0.0), (0.26, 0.0), (0.28, 0.05), (0.26, 0.1), (0.16, 0.1), (0.14, 0.05)], "leaf_dk", 10).data.transform(Matrix.Translation(Vector(g2b((x, 0.215, z)))))
        for j in range(5):
            a = j * 1.26 + sd
            ball("WreathFlower", (x + 0.21 * math.cos(a), 0.32, z + 0.21 * math.sin(a)), 0.045, mk, 2, 6)
    for (a, r, sd) in ((0.9, 1.2, 5), (2.6, 1.0, 6), (4.1, 1.25, 7), (5.6, 0.95, 8), (1.9, 3.3, 9), (4.9, 3.35, 10)):
        tuft("Weeds", (r * math.cos(a), 0.2 if r < 2 else 0.0, r * math.sin(a)), 0.34, 5010 + sd)
    col_parts([[(r * math.cos(2 * math.pi * i / 16), y, r * math.sin(2 * math.pi * i / 16)) for (r, y) in ((3.4, 0.0), (3.1, 0.17), (1.5, 0.21)) for i in range(16)] + [(0.0, 0.24, 0.0)]]
              + [cyl_pts(post(k)[0], post(k)[1], 0.09, 0.16, 0.84, 6) for k in range(n) if k != 5])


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
