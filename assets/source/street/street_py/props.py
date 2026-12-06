# Street props, redone to the detail bar (quality pass Q2, ruling R14): bench, street_lamp,
# traffic_signal, planter, fountain, bus_stop, tree, rock, shrub, news_box, billboard,
# welcome_sign, fence_panel, fence_post and gate; the park kit (GPF): park_lamp, flower_bed, hedge,
# picnic_table, statue, gazebo, park_bin and bush. Until Q2 these were hand-built twelve-face
# blockouts with no generator.
# Collision is kept exactly: each build first loads the prop's *-colonly / *-convcolonly objects
# from its current .blend (street_post_import.gd puts them on L_WALL, mask 0, no_wallrun by size).
# Godot frame: origin at the base center, front towards -Z (the bus stop's open side is +Z),
# +Y up. Pieces are built apart, run through the z-fight pass, then joined per group:
#   SM_<name>   everything else (flat colors merged into vertex color, vcol_flat, plus the
#               shared city materials -- brick, concrete, the Q2 woods -- and the emissives);
#   Foliage     leaves and moss (prop_audit_check reads them as soft: no collision needed);
#   Water       fountain water (soft likewise);
#   Base/Board  the billboard and welcome sign parts BoardKit scales and paints by name;
#   LampGreen/LampAmber/LampRed  the traffic signal lenses TrafficSignal lights by name;
#   DressA/B/C  the border wall panel's three dressings (ArenaBorder shows one per panel).
# Saved as assets/source/street/<name>.blend, exported to assets/models/street/<name>.glb.
# Run: exec(open(".../props.py").read()); build_all()   (or build("bench"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/interior_py/kit.py")).read())
_cars = open(ROOT + "assets/source/street/street_py/cars.py").read()
exec(_cars[_cars.index("def flatten_colors"):_cars.index("def finish_car")])

PROPS = ["bench", "street_lamp", "traffic_signal", "planter", "fountain", "bus_stop", "tree", "rock",
         "shrub", "news_box", "billboard", "welcome_sign", "fence_panel", "fence_post", "gate",
         "park_lamp", "flower_bed", "hedge", "picnic_table", "statue", "gazebo", "park_bin", "bush"]

COLORS.update({
    # (Base Color values are linear: 0.14 shows as sRGB 0.41, a mid gray. Cast iron and painted
    # poles want to read dark, so they sit low.)
    "iron": (0.035, 0.06, 0.045), "iron_hi": (0.07, 0.11, 0.085), "pole": (0.045, 0.06, 0.055),
    "pole_hi": (0.09, 0.11, 0.10), "sig_yellow": (0.92, 0.62, 0.04), "sig_body": (0.04, 0.045, 0.04),
    "leaf_dk": (0.20, 0.38, 0.14), "leaf": (0.30, 0.52, 0.18), "leaf_lt": (0.46, 0.66, 0.24),
    "bark": (0.36, 0.26, 0.18), "bark_dk": (0.24, 0.17, 0.12), "soil": (0.28, 0.20, 0.14),
    "rock": (0.22, 0.21, 0.19), "rock_dk": (0.12, 0.115, 0.10), "rock_lt": (0.36, 0.34, 0.30),
    "lichen": (0.70, 0.72, 0.40), "water_dk": (0.16, 0.34, 0.36), "algae": (0.30, 0.42, 0.20),
    "coin_c": (0.72, 0.50, 0.24), "news_blue": (0.18, 0.36, 0.66), "news_red": (0.78, 0.18, 0.14),
    "shelter": (0.10, 0.12, 0.13), "shelter_hi": (0.22, 0.25, 0.27), "glass_sh": (0.52, 0.66, 0.68),
    "sign_blue": (0.14, 0.32, 0.62), "board_white": (0.92, 0.90, 0.84), "bb_steel": (0.38, 0.40, 0.40),
    "fence_bar": (0.018, 0.022, 0.026), "fence_frame": (0.05, 0.06, 0.07), "fence_accent": (0.85, 0.42, 0.08),
    "fence_sign": (0.95, 0.75, 0.10), "flower_r": (0.86, 0.22, 0.24), "flower_y": (0.98, 0.84, 0.26),
    "flower_w": (0.95, 0.93, 0.86), "gum": (0.90, 0.50, 0.66), "graffiti": (0.95, 0.30, 0.65),
    "graffiti2": (0.25, 0.80, 0.95), "can_red": (0.80, 0.14, 0.12), "wrapper": (0.95, 0.78, 0.18),
    "cig": (0.92, 0.90, 0.84), "chain": (0.46, 0.46, 0.44), "water": (0.55, 0.78, 0.82),
})
EMIT.update({"lamp_glow": (1.0, 0.84, 0.52), "ad_glow": (0.92, 0.96, 1.0), "flood": (1.0, 0.92, 0.70),
             "water_sheen": (0.55, 0.82, 0.95)})
# water_sheen: falling water catches the sky; lit faintly it never goes dark on a shaded side.
EMIT_STRENGTH.update({"lamp_glow": 2.2, "ad_glow": 1.0, "flood": 2.0, "water_sheen": 0.45})

# Pieces whose base name starts with one of these go to the soft groups (see the header).
FOLIAGE = ("Leaf", "Foliage", "Moss", "Bush", "Hedge")
WATER = ("Water", "Jet", "Splash")
PARK = ("park_lamp", "flower_bed", "hedge", "picnic_table", "statue", "gazebo", "park_bin", "bush")
KEEP = ("Base", "Board", "LampGreen", "LampAmber", "LampRed", "DressA", "DressB", "DressC")


def lathe(base, prof, mkey, sides=16, c=(0.0, 0.0), y_ofs=0.0, twist=0.0):
    """Solid of revolution about the vertical through c: prof is [(radius, y), ...] bottom to top
    (a radius of 0 closes that end to a point); both ends capped."""
    name = _name(base)
    bm = bmesh.new()
    rings = []
    for k, (r, y) in enumerate(prof):
        ring = []
        for i in range(sides):
            t = 2 * math.pi * (i + 0.5) / sides + math.radians(twist)
            ring.append(bm.verts.new(g2b((c[0] + r * math.cos(t), y + y_ofs, c[1] + r * math.sin(t)))))
        rings.append(ring)
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mkey))
    o = bpy.data.objects.new(name, me)
    S["coll"].objects.link(o)
    return o


def ring_lathe(base, loop, mkey, sides=32):
    """A ring solid about the vertical: loop is a closed (radius, y) outline (all radii > 0), swept
    round with no end caps (V2: the fountain's coping and tile lining, which a capped lathe would
    have closed over the water)."""
    name = _name(base)
    bm = bmesh.new()
    rings = []
    for (r, y) in loop:
        rings.append([bm.verts.new(g2b((r * math.cos(2 * math.pi * (i + 0.5) / sides), y, r * math.sin(2 * math.pi * (i + 0.5) / sides))))
                      for i in range(sides)])
    for k in range(len(rings)):
        a, b = rings[k], rings[(k + 1) % len(rings)]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mkey))
    o = bpy.data.objects.new(name, me)
    S["coll"].objects.link(o)
    return o


def keep_collision(name):
    """Links the prop's collision objects from its current .blend (unchanged since Task 3 / Q1)."""
    path = ROOT + "assets/source/street/%s.blend" % name
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects if n.endswith("colonly")]
    out = []
    for o in dst.objects:
        o = o.make_local()
        o.data = o.data.make_local()
        S["coll"].objects.link(o)
        o.display_type = "WIRE"
        out.append(o)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)  # saving over the source .blend needs no link to it
    return out


def bolt(base, c, r=0.012, axis="y", mkey="steel_dk"):
    a = Vector(c)
    d = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1)), "-z": Vector((0, 0, -1))}[axis]
    tube(base, tuple(a - d * 0.004), tuple(a + d * 0.008), r, mkey, 6)


def clump(base, c, r, mkey, seed, squash=0.75):
    """A rounded leaf lump (Q2 fix round: the 14-point blob read as a few flat facets): a
    jittered 5 x 9 sphere, squashed, its points pushed in and out a little so the silhouette
    stays soft and bumpy."""
    rnd = random.Random(seed)
    pts = []
    for k in range(6):
        ph = math.pi * k / 5 - math.pi / 2
        for i in range(9):
            t = 2 * math.pi * (i + 0.5 * (k % 2)) / 9
            rr = r * rnd.uniform(0.86, 1.08)
            pts.append((c[0] + rr * math.cos(ph) * math.cos(t), c[1] + rr * math.sin(ph) * squash, c[2] + rr * math.cos(ph) * math.sin(t)))
    return _hull(base, pts, mkey, False)


def leaves(c, r, seed, n=7, squash=0.75, tones=("leaf_dk", "leaf", "leaf_lt"), spread=1.0):
    """A clump of foliage: overlapping rounded lumps, darker underneath, lighter on top (TF2
    style)."""
    rnd = random.Random(seed)
    blob = lambda base, cc, rr, mk, sd, squash=0.75: clump(base, cc, rr, mk, sd, squash)
    blob("Foliage", (c[0], c[1], c[2]), r, tones[0], seed, squash=squash)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = r * rnd.uniform(0.35, 0.75) * spread
        y = c[1] + r * rnd.uniform(0.0, 0.45) * squash
        blob("Foliage", (c[0] + d * math.cos(a), y, c[2] + d * math.sin(a)), r * rnd.uniform(0.45, 0.65),
             tones[1] if i % 3 else tones[2], seed * 31 + i, squash=squash)
    blob("Foliage", (c[0], c[1] + r * 0.35 * squash, c[2]), r * 0.6, tones[2], seed + 7, squash=squash)


def weeds_ring(cx, cz, r, n, seed, h=0.25):
    rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3)
        tuft("Weeds", (cx + r * math.cos(a), 0.0, cz + r * math.sin(a)), h * rnd.uniform(0.7, 1.2), seed * 13 + i)


def tuft(base, c, h, seed):
    """lib.tuft with the foot sunk 4 mm (not 1 cm) and the lean held to 20 degrees: a prop's
    visual box must start within 2 cm of y 0 (street_props_check)."""
    rnd = random.Random(seed)
    for i in range(7):
        a = i * 51.4 + rnd.uniform(-12, 12)  # spread round: two blades turned alike share a plane
        hb = h * rnd.uniform(0.3, 0.55)
        # 1 x 3 cm blades (Q2 fix round: 2.4 x 7 cm read as chunky crystals)
        obox(base, (c[0], c[1] + hb - 0.004, c[2]), (0.005, hb, 0.015), "weeds",
             yaw=a, roll=rnd.uniform(-20, 20), pivot=(c[0], c[1], c[2]))


# ------------------------------------------------------------------------------------------------
def bench():
    """A park bench: cast-iron scroll ends in dark green, chipped green-painted slats bolted on,
    a centre leg, a memorial plaque on the back, one seat slat cracked and sagging, gum under the
    seat, carved initials, weeds at the feet. Front (seat edge) towards -Z."""
    for s in (-1, 1):
        x = s * 0.83
        # foot pads, front and rear legs (the rear sweeps up into the back support), seat rail
        ob("FootPad", (x, 0.012, -0.21), (0.05, 0.012, 0.05), "iron_hi")
        ob("FootPad", (x, 0.012, 0.2), (0.05, 0.012, 0.05), "iron_hi")
        tube("Leg", (x, 0.02, -0.21), (x, 0.42, -0.19), 0.03, "iron", 8)
        tube("Leg", (x, 0.02, 0.2), (x, 0.4, 0.16), 0.03, "iron", 8)
        tube("BackStay", (x, 0.39, 0.16), (x, 0.84, 0.27), 0.028, "iron", 8)
        ob("SeatRail", (x, 0.41, -0.02), (0.028, 0.025, 0.24), "iron", pitch=-4)
        # the scroll: a curl of short segments under the arm, and the armrest with a knuckle
        for k in range(7):
            a0, a1 = math.radians(40 + k * 40), math.radians(80 + k * 40)
            rr = 0.09 - k * 0.008
            p0 = (x, 0.5 + rr * math.sin(a0), -0.14 + rr * math.cos(a0))
            p1 = (x, 0.5 + (rr - 0.008) * math.sin(a1), -0.14 + (rr - 0.008) * math.cos(a1))
            tube("Scroll", p0, p1, 0.014, "iron", 6)
        tube("ArmPost", (x, 0.42, -0.2), (x, 0.6, -0.22), 0.025, "iron", 8)
        ob("Arm", (x, 0.615, -0.03), (0.04, 0.02, 0.25), "iron_hi", pitch=3)
        ball("ArmKnuckle", (x, 0.62, -0.27), 0.04, "iron_hi", 3, 8)
        tube("ArmStay", (x, 0.6, 0.2), (x, 0.47, 0.19), 0.018, "iron", 6)
        # chipped paint on the iron
        ob("Chip", (x - s * 0.031, 0.25, -0.2), (0.003, 0.03, 0.012), "rust")
    tube("CentreLeg", (0.0, 0.02, -0.12), (0.0, 0.405, -0.05), 0.024, "iron", 8)
    tube("CentreLeg", (0.0, 0.02, 0.1), (0.0, 0.405, 0.06), 0.024, "iron", 8)
    ob("FootPad", (0.0, 0.012, -0.12), (0.04, 0.012, 0.04), "iron_hi")
    ob("FootPad", (0.0, 0.012, 0.1), (0.04, 0.012, 0.04), "iron_hi")
    ob("CentreRail", (0.0, 0.415, -0.02), (0.025, 0.02, 0.2), "iron", pitch=-4)
    # seat slats: five, chipped green paint over gray wood, 1.5 cm gaps, bolted at the ends
    for i in range(5):
        z = -0.21 + i * 0.085
        y = 0.455 - i * 0.004
        if i == 2:
            # cracked through left of center: the short end sags onto the rail below it
            ob("Slat", (0.45, y, z), (0.43, 0.017, 0.034), "city_paintwood_green")
            ob("Slat", (-0.44, y - 0.01, z), (0.42, 0.017, 0.034), "city_paintwood_green", roll=1.5, pivot=(-0.86, y, z))
            ob("Splinter", (0.01, y + 0.005, z + 0.02), (0.012, 0.006, 0.012), "wood", yaw=30)
        else:
            ob("Slat", (0.0, y, z), (0.88, 0.017, 0.034), "city_paintwood_green")
        for s in (-1, 1):
            bolt("Bolt", (s * 0.83, y + 0.017, z), 0.009)
    # back slats, leaning back 18 degrees on the stays
    for i in range(3):
        y = 0.56 + i * 0.095
        z = 0.2 + (y - 0.56) * 0.32
        ob("BackSlat", (0.0, y, z), (0.88, 0.035, 0.016), "city_paintwood_green", pitch=-18)
        for s in (-1, 1):
            bolt("Bolt", (s * 0.83, y, z - 0.02), 0.009, "-z")
    ob("Plaque", (0.0, 0.66, 0.205), (0.11, 0.028, 0.004), "brass", pitch=-18)
    ob("PlaqueInk", (0.0, 0.663, 0.2), (0.08, 0.006, 0.002), "dark", pitch=-18)
    # carved initials, gum under the seat, a dropping, weeds at the feet
    for k in range(3):
        ob("Carving", (-0.5 + k * 0.05, 0.474, -0.04), (0.018, 0.002, 0.004), "dark", yaw=20 + k * 40)
    for (x, z) in ((-0.3, -0.18), (0.4, 0.0), (0.6, -0.1)):
        ball("Gum", (x, 0.43, z), 0.012, "gum", 2, 6)
    ob("Dropping", (0.3, 0.474, 0.08), (0.025, 0.002, 0.02), "dropping")
    for (x, z, sd) in ((-0.86, -0.27, 3), (0.86, 0.25, 4), (0.05, 0.12, 5)):
        tuft("Weeds", (x, 0.0, z), 0.22, sd)


def street_lamp():
    """A cast-iron street lamp: a fluted base with an access door and bolts, a tapered pole with
    collar rings, a ladder bar, a four-pane lantern lit warm in its cage, a cap and finial; a
    flyer taped on, stickers, rust bleeding from the bolts."""
    lathe("Base", [(0.2, 0.0), (0.2, 0.05), (0.17, 0.08), (0.16, 0.42), (0.13, 0.5), (0.13, 0.56), (0.105, 0.62)], "pole", 16)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        ob("Flute", (0.163 * math.cos(a), 0.25, 0.163 * math.sin(a)), (0.012, 0.15, 0.012), "pole_hi", yaw=-math.degrees(a))
    ob("Door", (0.0, 0.26, -0.163), (0.06, 0.1, 0.006), "pole_hi")
    bolt("DoorBolt", (0.0, 0.33, -0.17), 0.008, "-z")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        bolt("AnchorBolt", (0.18 * math.cos(a), 0.05, 0.18 * math.sin(a)), 0.012)
        ob("RustRun", (0.165 * math.cos(a), 0.14, 0.165 * math.sin(a)), (0.004, 0.05, 0.012), "rust", yaw=-math.degrees(a))
    lathe("Pole", [(0.105, 0.6), (0.075, 2.0), (0.06, 5.45), (0.06, 5.5)], "pole", 12)
    for y in (0.62, 2.1, 3.6, 5.05):
        lathe("Collar", [(0.09 - y * 0.004, y - 0.03), (0.1 - y * 0.004, y), (0.09 - y * 0.004, y + 0.03)], "pole_hi", 12)
    # ladder bar
    tube("LadderBar", (-0.17, 5.15, 0.0), (0.17, 5.15, 0.0), 0.016, "pole", 6)
    for s in (-1, 1):
        ball("BarEnd", (s * 0.17, 5.15, 0.0), 0.026, "pole_hi", 2, 6)
    # lantern: spider bracket, base tray, four glowing panes in a cage, a hood and finial
    lathe("Spider", [(0.06, 5.48), (0.12, 5.6), (0.12, 5.64), (0.07, 5.66)], "pole_hi", 12)
    lathe("Tray", [(0.15, 5.64), (0.18, 5.68), (0.18, 5.7)], "pole", 8, twist=22.5)
    lathe("LampGlass", [(0.15, 5.7), (0.19, 5.9)], "lamp_glow", 4, twist=0)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        tube("Cage", (0.155 * math.cos(a), 5.7, 0.155 * math.sin(a)),
             (0.195 * math.cos(a), 5.9, 0.195 * math.sin(a)), 0.012, "pole", 6)
    tube("Mantle", (0.0, 5.7, 0.0), (0.0, 5.78, 0.0), 0.03, "lamp_glow", 8)
    lathe("Hood", [(0.21, 5.9), (0.21, 5.92), (0.12, 5.97), (0.05, 5.985)], "pole", 8, twist=22.5)
    ball("Finial", (0.0, 5.99, 0.0), 0.015, "pole_hi", 2, 6)
    # flyer and stickers on the pole, a dent
    ob("Flyer", (0.0, 1.55, -0.092), (0.07, 0.1, 0.002), "paper", spin=(0, 0, 4))  # 8 mm off the pole's facet
    ob("Tape", (0.0, 1.655, -0.094), (0.03, 0.008, 0.002), "beige")
    ob("Sticker", (0.07, 1.25, -0.045), (0.002, 0.03, 0.03), "graffiti", yaw=-60)
    ob("Sticker", (-0.05, 2.6, 0.055), (0.025, 0.02, 0.002), "yellow", yaw=40)


def traffic_signal():
    """A mast-arm signal: a stepped base with a handhole, the pole with a pedestrian push-button
    box and stickers, a tapered arm with a tie rod and end cap, a street-name blade, and a
    three-lens head on a hanger with visors and a yellow-bordered backplate. The lenses are the
    LampGreen/LampAmber/LampRed meshes TrafficSignal lights."""
    lathe("Base", [(0.18, 0.0), (0.18, 0.08), (0.16, 0.1), (0.14, 0.3), (0.13, 0.32)], "pole", 12)  # 0.45 m deep in all (street_props_check)
    ob("Handhole", (0.0, 0.2, -0.147), (0.05, 0.07, 0.006), "pole_hi")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        bolt("AnchorBolt", (0.155 * math.cos(a), 0.08, 0.155 * math.sin(a)), 0.012)
    lathe("Pole", [(0.13, 0.3), (0.1, 4.6), (0.1, 4.98)], "pole", 12)
    lathe("PoleCap", [(0.105, 4.98), (0.06, 5.0)], "pole_hi", 12)
    # pedestrian button box facing -Z, and a "wait" plate above it
    ob("PedBox", (0.0, 1.1, -0.135), (0.06, 0.09, 0.035), "sig_yellow")
    tube("PedButton", (0.0, 1.08, -0.17), (0.0, 1.08, -0.18), 0.022, "steel", 10)
    ob("PedPlate", (0.0, 1.32, -0.128), (0.07, 0.1, 0.004), "white")  # 8 mm off the pole's facet (zfight_check)
    ob("PedArrow", (0.0, 1.32, -0.1405), (0.04, 0.012, 0.0015), "black")
    ob("Sticker", (0.08, 1.7, -0.06), (0.002, 0.04, 0.03), "graffiti", yaw=-50)
    ob("Sticker", (-0.06, 2.0, -0.08), (0.03, 0.025, 0.002), "graffiti2", yaw=30)
    # mast arm: clamp, tapered pipe, tie rod, end cap
    lathe("ArmClamp", [(0.12, 4.62), (0.12, 4.86)], "pole_hi", 12)
    tube("Arm", (0.1, 4.77, 0.0), (1.5, 4.79, 0.0), 0.075, "pole", 10)
    tube("Arm", (1.5, 4.79, 0.0), (3.05, 4.81, 0.0), 0.06, "pole", 10)
    ball("ArmCap", (3.05, 4.81, 0.0), 0.062, "pole_hi", 3, 10)
    tube("TieRod", (0.1, 4.95, 0.0), (1.9, 4.8, 0.0), 0.016, "pole_hi", 6)
    # street-name blade on the arm near the pole
    ob("NameBlade", (0.75, 4.6, 0.0), (0.42, 0.09, 0.012), "green")
    ob("NameBorder", (0.75, 4.6, 0.0), (0.4, 0.075, 0.019), "white")  # faces 7 mm apart (a 4 mm stack chased)
    ob("NameText", (0.75, 4.6, 0.0), (0.3, 0.03, 0.026), "green")
    tube("BladeHanger", (0.5, 4.69, 0.0), (0.5, 4.75, 0.0), 0.012, "steel", 6)
    tube("BladeHanger", (1.0, 4.69, 0.0), (1.0, 4.75, 0.0), 0.012, "steel", 6)
    # hanger, head, backplate, visors, lenses (z -0.14 .. -0.28 at the visors' tips)
    hx = 2.7
    tube("Hanger", (hx, 4.75, 0.0), (hx, 4.58, 0.0), 0.025, "steel_dk", 8)
    ob("HangerPlate", (hx, 4.575, 0.0), (0.08, 0.01, 0.06), "steel_dk")
    ob("Head", (hx, 4.0, 0.0), (0.18, 0.56, 0.13), "sig_body")
    ob("Backplate", (hx, 4.0, 0.15), (0.29, 0.62, 0.012), "black")
    # the reflective border: a thin strip 7 mm in front of the plate, 1 cm in from its edges
    for (sx, sy, hw, hh) in ((0, 0.59, 0.28, 0.018), (0, -0.59, 0.28, 0.018), (-0.262, 0, 0.018, 0.572), (0.262, 0, 0.018, 0.572)):
        ob("PlateBorder", (hx + sx, 4.0 + sy, 0.128), (hw, hh, 0.003), "sig_yellow")
    for (y, nm) in ((4.35, "LampRed"), (4.0, "LampAmber"), (3.65, "LampGreen")):
        tube("LensRing", (hx, y, -0.128), (hx, y, -0.145), 0.13, "black", 16)
        tube(nm, (hx, y, -0.145), (hx, y, -0.165), 0.105, "white", 16)
        # the visor: a hood over the top half, open below
        for k in range(7):
            a0 = math.radians(-10 + k * 200 / 7)
            a1 = math.radians(-10 + (k + 1) * 200 / 7)
            pts = []
            for a in (a0, a1):
                for z in (-0.13, -0.26):
                    for rr in (0.14, 0.15):  # outside the lens ring (r 0.13): at 0.125-0.135 they shared faces
                        pts.append((hx + rr * math.cos(a), y + rr * math.sin(a), z))
            _hull("Visor", pts, "sig_body", False)
    # the cable down the hanger, grime on the head
    tube("Cable", (hx + 0.1, 4.79, 0.04), (hx + 0.1, 4.57, 0.04), 0.01, "black", 6)
    ob("Grime", (hx + 0.181, 3.6, 0.0), (0.002, 0.15, 0.08), "rust")
    tuft("Weeds", (0.22, 0.0, 0.1), 0.22, 9)


def planter():
    """A brick planter: brick walls on a concrete footing, a concrete coping with a broken corner,
    soil with a clipped bush, marigolds, a dead stem, cigarette butts and a crushed can."""
    ob("Footing", (0.0, 0.02, 0.0), (0.6, 0.02, 0.6), "city_concrete")
    for s in (-1, 1):
        ob("Wall", (s * 0.53, 0.25, 0.0), (0.07, 0.21, 0.6), "city_brick")
        ob("Wall", (0.0, 0.25, s * 0.53), (0.46, 0.21, 0.07), "city_brick")
    # coping: four stones, mitred, one corner knocked off (a rubble chunk lies by it)
    ob("Coping", (0.0, 0.48, -0.55), (0.62, 0.02, 0.07), "city_concrete")
    ob("Coping", (0.0, 0.48, 0.55), (0.5, 0.02, 0.07), "city_concrete")
    ob("Coping", (-0.55, 0.48, 0.0), (0.07, 0.02, 0.48), "city_concrete")
    ob("Coping", (0.55, 0.48, 0.0), (0.07, 0.02, 0.48), "city_concrete")
    ob("Coping", (-0.56, 0.48, 0.55), (0.06, 0.02, 0.07), "city_concrete")
    blob("Rubble", (0.66, 0.0, 0.5), 0.06, "concrete", 4, squash=0.6)
    blob("Rubble", (0.6, 0.0, 0.64), 0.04, "concrete", 5, squash=0.6)
    ob("CopingCrack", (0.2, 0.501, -0.55), (0.004, 0.002, 0.07), "dark", yaw=12)
    # soil, the bush, flowers
    ob("Soil", (0.0, 0.43, 0.0), (0.46, 0.03, 0.46), "soil")
    blob("Clod", (0.25, 0.46, -0.3), 0.05, "soil", 6, squash=0.5)
    tube("Stem", (0.0, 0.45, 0.0), (0.0, 0.62, 0.0), 0.03, "bark", 6)
    leaves((0.0, 0.58, 0.0), 0.3, 11, n=8, squash=0.55)
    rnd = random.Random(12)
    for i in range(9):
        a = 2 * math.pi * i / 9
        x, z = 0.38 * math.cos(a), 0.38 * math.sin(a)
        tube("FlowerStem", (x, 0.45, z), (x, 0.55, z), 0.005, "leaf", 4)
        ball("Flower", (x, 0.56, z), 0.025, "flower_y" if i % 2 else "flower_r", 2, 6)
    tube("DeadStem", (-0.3, 0.45, 0.32), (-0.24, 0.62, 0.28), 0.006, "bark_dk", 4)
    for k in range(4):
        tube("Cig", (-0.2 + k * 0.1, 0.465, 0.2 - k * 0.05), (-0.16 + k * 0.1, 0.465, 0.21 - k * 0.05), 0.006, "cig", 5)
    ob("CanCrushed", (0.3, 0.475, 0.2), (0.035, 0.015, 0.05), "can_red", yaw=30)
    tuft("Weeds", (-0.62, 0.0, -0.3), 0.2, 13)
    tuft("Weeds", (0.3, 0.0, -0.63), 0.18, 14)


def fountain():
    """A park fountain: a round stone basin with a moulded rim (one chunk broken out), green water
    with algae and coins, a fluted pedestal carrying a scalloped bowl, a column with a pine-cone
    finial; water spills from the bowl and a jet rises from the top.
    (V2: no longer concrete -- a brick basin wall under a dressed-stone coping, the inside lined in
    teal tile, carved stone pedestal and bowl, a verdigris-painted metal finial, glossy water.)"""
    lathe("Basin", [(3.0, 0.0), (3.0, 0.58), (2.7, 0.58), (2.7, 0.3)], "city_brick", 32)
    ring_lathe("Coping", [(3.06, 0.555), (3.06, 0.64), (2.95, 0.7), (2.75, 0.7), (2.665, 0.64), (2.665, 0.555)], "city_stone", 32)
    ring_lathe("Lining", [(2.685, 0.3), (2.685, 0.545), (2.7, 0.545), (2.7, 0.3)], "city_tile_teal", 32)
    lathe("Lining", [(2.685, 0.3), (2.685, 0.315)], "city_tile_teal", 32)  # the tiled floor under the water
    lathe("Plinth", [(3.08, 0.0), (3.08, 0.12), (3.0, 0.16)], "city_stone", 32)
    ob("RimChip", (2.85, 0.696, 0.4), (0.1, 0.012, 0.12), "stone_dk", yaw=-8)
    blob("Rubble", (2.6, 0.5, 0.2), 0.07, "stone", 21, squash=0.6)  # the chip's piece, fallen in the water
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        if abs(a - math.atan2(0.4, 2.85)) < 0.2:
            continue  # the joint there broke away with the chip
        ob("RimJoint", (2.86 * math.cos(a), 0.701, 2.86 * math.sin(a)), (0.008, 0.003, 0.13), "stone_dk", yaw=-math.degrees(a))
    lathe("Water", [(2.68, 0.48), (2.68, 0.5)], "city_water", 32)
    for k in range(6):
        a = k * 1.1
        blob("Moss", (2.69 * math.cos(a), 0.5, 2.69 * math.sin(a)), 0.12, "algae", 30 + k, squash=0.25)
    rnd = random.Random(23)
    for k in range(10):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(0.8, 2.3)
        ob("Coin", (d * math.cos(a), 0.503, d * math.sin(a)), (0.012, 0.002, 0.012), "coin_c" if k % 2 else "brass", yaw=a * 50)
    # pedestal, bowl, column, finial
    lathe("Pedestal", [(0.62, 0.3), (0.62, 0.55), (0.48, 0.62), (0.42, 1.2), (0.52, 1.3), (0.52, 1.42)], "city_stone", 16)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        ob("Flute", (0.44 * math.cos(a), 0.9, 0.44 * math.sin(a)), (0.014, 0.25, 0.014), "stone_dk", yaw=-math.degrees(a))
    lathe("Bowl", [(0.3, 1.38), (0.75, 1.48), (1.05, 1.62), (1.1, 1.7), (1.02, 1.7), (0.6, 1.58)], "city_stone", 24)
    for i in range(12):
        a = 2 * math.pi * i / 12
        ball("Scallop", (1.07 * math.cos(a), 1.66, 1.07 * math.sin(a)), 0.07, "stone", 2, 8)
    lathe("Water", [(1.0, 1.64), (1.0, 1.66)], "city_water", 24)
    lathe("Column", [(0.22, 1.58), (0.16, 1.7), (0.14, 2.1), (0.2, 2.18), (0.2, 2.24)], "city_stone", 12)
    lathe("Finial", [(0.14, 2.24), (0.13, 2.3), (0.09, 2.38), (0.0, 2.42)], "city_metal_paint", 12)
    lathe("Jet", [(0.05, 2.36), (0.03, 2.5)], "water_sheen", 8)
    # spill sheets off the bowl rim at four lips, splashing into the basin
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        x, z = math.cos(a), math.sin(a)
        _hull("Water", [(1.1 * x + dx, 1.66, 1.1 * z + dz) for (dx, dz) in ((-0.12 * z, 0.12 * x), (0.12 * z, -0.12 * x))]
              + [(1.3 * x + dx, 0.5, 1.3 * z + dz) for (dx, dz) in ((-0.15 * z, 0.15 * x), (0.15 * z, -0.15 * x))]
              + [(1.12 * x, 1.66, 1.12 * z), (1.33 * x, 0.5, 1.33 * z)], "water_sheen", False)
        # foam streaks down the sheet and a white splash ring where it lands
        for k in (-1, 0, 1):
            ox, oz = -0.07 * k * z, 0.07 * k * x
            tube("WaterStreak", (1.135 * x + ox, 1.62, 1.135 * z + oz), (1.345 * x + ox * 1.2, 0.56, 1.345 * z + oz * 1.2), 0.008, "flower_w", 4)
        blob("Splash", (1.3 * x, 0.5, 1.3 * z), 0.16, "flower_w", 40 + i, squash=0.35)
    for k in range(6):  # clear of the plinth, evenly round (the visual box stays centered)
        tuft("Weeds", (3.12 * math.cos(k * math.pi / 3), 0.0, 3.12 * math.sin(k * math.pi / 3)), 0.22, 50 + k)


def bus_stop():
    """A bus shelter, open towards +Z: four square posts on base plates, a roof with a fascia and
    gutter, framed back and side glass (one pane cracked, tags on another), a slatted metal bench
    on brackets, a lit ad panel in the left side, a route sign on the front post, a timetable
    case, a bin on the right post, gum and a flyer."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 1.65, sz * 0.68
            ob("Post", (x, 1.22, z), (0.05, 1.22, 0.05), "shelter")
            ob("BasePlate", (x, 0.008, z), (0.09, 0.008, 0.09), "steel_dk")
            for (bx, bz) in ((0.06, 0.06), (-0.06, -0.06)):
                bolt("Bolt", (x + bx, 0.016, z + bz), 0.01)
    # roof: a slab, a deeper fascia band at the front, a gutter and a downpipe
    ob("Roof", (0.0, 2.52, 0.0), (1.75, 0.05, 0.8), "shelter_hi")
    ob("Fascia", (0.0, 2.5, 0.79), (1.75, 0.09, 0.012), "sign_blue")
    ob("FasciaStripe", (0.0, 2.5, 0.806), (1.6, 0.02, 0.004), "white")
    tube("Gutter", (-1.72, 2.46, -0.84), (1.72, 2.46, -0.84), 0.035, "shelter", 8)
    tube("Downpipe", (1.72, 2.46, -0.84), (1.72, 0.1, -0.78), 0.025, "shelter", 8)
    ob("RoofRim", (0.0, 2.585, 0.0), (1.74, 0.015, 0.79), "shelter")
    # back glass in three framed panes (frame at z -0.68, glass at -0.68)
    for i in range(3):
        x0 = -1.6 + i * 1.067
        x1 = x0 + 1.067
        xc = (x0 + x1) / 2
        ob("Glass", (xc, 1.3, -0.68), ((x1 - x0) / 2 - 0.03, 0.97, 0.012), "city_glass")
        ob("Mullion", (x1, 1.3, -0.68), (0.025, 1.0, 0.03), "shelter") if i < 2 else None
    ob("FrameRail", (0.0, 0.3, -0.68), (1.6, 0.025, 0.03), "shelter")
    ob("FrameRail", (0.0, 2.3, -0.68), (1.6, 0.025, 0.03), "shelter")
    ob("KickPanel", (0.0, 0.15, -0.68), (1.6, 0.13, 0.015), "shelter_hi")
    # side panes: the right one glass with tags, the left one an ad box lit from inside
    ob("Glass", (1.65, 1.3, 0.0), (0.012, 0.97, 0.6), "city_glass")
    for k, c in enumerate(("graffiti", "graffiti2", "graffiti", "graffiti2")):
        ob("Tag", (1.665, 1.2 + (k % 2) * 0.08, -0.2 + k * 0.1), (0.002, 0.012, 0.06), c, roll=0, yaw=0, pitch=25 - k * 15)
    for (y, z, ang) in ((1.6, 0.2, 30), (1.5, 0.25, -40), (1.7, 0.1, 75)):
        ob("Crack", (1.665, y, z), (0.002, 0.004, 0.12), "white", pitch=ang)
    ob("AdBox", (-1.65, 1.35, 0.0), (0.04, 0.9, 0.58), "shelter")
    ob("AdPanel", (-1.6, 1.35, 0.0), (0.012, 0.8, 0.5), "ad_glow")
    ob("AdArt", (-1.586, 1.55, 0.0), (0.004, 0.3, 0.32), "sign_blue")
    ob("AdArt", (-1.586, 1.0, 0.1), (0.004, 0.08, 0.25), "yellow")
    ob("AdArt", (-1.586, 1.65, -0.1), (0.002, 0.08, 0.12), "white")
    ob("FrameRail", (1.65, 0.3, 0.0), (0.03, 0.025, 0.62), "shelter")
    ob("FrameRail", (1.65, 2.3, 0.0), (0.03, 0.025, 0.62), "shelter")
    # bench: slats on two cantilever brackets from the back frame. (Q3 fix round 1: it stops 0.85 m
    # short of the right side glass, bench and collision both. SpawnE's marker sits 0.28 m inside
    # that glass, so a player spawning there is pushed out to x 1.22 local; with the bench out to
    # 1.1 that push lifted him onto the bench's end, and running on he dropped off its front edge,
    # a landing floor_contact_check caught. Now the push lands him on the pavement.)
    for x in (-0.9, 0.55):
        ob("BenchArm", (x, 0.43, -0.42), (0.025, 0.02, 0.24), "steel_dk")
        tube("BenchStay", (x, 0.42, -0.62), (x, 0.2, -0.66), 0.018, "steel_dk", 6)
        ob("BenchLeg", (x, 0.205, -0.25), (0.02, 0.205, 0.02), "steel_dk")
    for i in range(4):
        ob("BenchSlat", (-0.175, 0.465, -0.6 + i * 0.11), (0.925, 0.015, 0.045), "city_oak")  # varnished hardwood slats
    for (x, z) in ((-0.5, -0.4), (0.3, -0.3)):
        ball("Gum", (x, 0.445, z), 0.012, "gum", 2, 6)
    # route sign on the front right post (+Z side), on its old plane, with a timetable below
    ob("RouteSign", (1.3, 2.0, 0.72), (0.35, 0.22, 0.012), "sign_blue")
    ob("RouteBorder", (1.3, 2.0, 0.736), (0.32, 0.19, 0.004), "white")
    ob("RouteNumber", (1.15, 2.0, 0.742), (0.12, 0.12, 0.003), "yellow")
    ob("RouteBar", (1.45, 2.05, 0.742), (0.12, 0.02, 0.003), "white")
    ob("RouteBar", (1.45, 1.95, 0.742), (0.1, 0.02, 0.003), "white")
    # (Q2 fix round: it read as floating) hung from the roof on two drop rods with a top rail, and
    # clamped to the front post at its end.
    ob("SignRail", (1.3, 2.235, 0.72), (0.37, 0.015, 0.02), "steel_dk")
    for x in (1.02, 1.58):
        tube("SignRod", (x, 2.25, 0.72), (x, 2.47, 0.72), 0.012, "steel_dk", 6)
        ob("RodPlate", (x, 2.465, 0.72), (0.035, 0.005, 0.035), "steel_dk")
    ob("SignClamp", (1.64, 2.12, 0.72), (0.04, 0.02, 0.035), "steel_dk")
    ob("SignClamp", (1.64, 1.88, 0.72), (0.04, 0.02, 0.035), "steel_dk")
    ob("Timetable", (1.3, 1.45, -0.66), (0.22, 0.3, 0.012), "shelter")
    ob("TimetablePaper", (1.3, 1.45, -0.647), (0.19, 0.27, 0.002), "paper")
    for k in range(6):
        ob("TimetableLine", (1.3, 1.62 - k * 0.06, -0.643), (0.15, 0.006, 0.002), "dark")
    # bin on the right front post
    lathe("Bin", [(0.0, 0.55), (0.17, 0.55), (0.19, 0.95), (0.19, 0.98)], "news_blue", 12, c=(1.45, 0.47))
    lathe("BinRim", [(0.195, 0.94), (0.205, 0.97), (0.195, 0.99)], "steel", 12, c=(1.45, 0.47))
    ob("BinBracket", (1.57, 0.78, 0.55), (0.04, 0.06, 0.05), "steel_dk")
    ob("Flyer", (-1.3, 1.5, -0.666), (0.08, 0.11, 0.002), "yellow", spin=(0, 0, -6))
    tuft("Weeds", (-1.75, 0.0, 0.75), 0.22, 15)
    tuft("Weeds", (1.75, 0.0, -0.75), 0.2, 16)


def tree():
    """A park tree: a flared, knotted trunk (one carved heart), roots running into the grass, four
    limbs forking into the crown, a big round crown of layered leaf clumps -- dark under, light
    on top -- a broken branch stub, mushrooms at the foot."""
    prof = [(0.36, 0.0), (0.27, 0.15), (0.22, 0.5), (0.2, 1.5), (0.17, 2.6), (0.14, 3.3)]
    lathe("Trunk", prof, "bark", 12)
    rnd = random.Random(61)
    for i in range(10):
        a = 2 * math.pi * i / 10 + rnd.uniform(-0.2, 0.2)
        y0 = rnd.uniform(0.3, 2.6)
        ob("BarkRidge", (0.2 * math.cos(a), y0, 0.2 * math.sin(a)), (0.02, rnd.uniform(0.2, 0.5), 0.03), "bark_dk", yaw=-math.degrees(a))
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        tube("Root", (0.15 * math.cos(a), 0.16, 0.15 * math.sin(a)), (0.6 * math.cos(a), 0.062, 0.6 * math.sin(a)), 0.06, "bark", 6)
    ball("Knot", (0.0, 1.3, -0.205), 0.05, "bark_dk", 3, 8)
    ob("Heart", (0.08, 1.7, -0.19), (0.04, 0.035, 0.004), "rock_lt", yaw=-25)
    ob("HeartInk", (0.08, 1.7, -0.195), (0.025, 0.02, 0.002), "dark", yaw=-25)
    # limbs
    limbs = []
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.6
        p0 = (0.0, 2.4 + i * 0.2, 0.0)
        p1 = (1.1 * math.cos(a), 3.6 + (i % 2) * 0.3, 1.1 * math.sin(a))
        tube("Limb", p0, p1, 0.09 - i * 0.008, "bark", 7)
        p2 = (1.5 * math.cos(a + 0.4), 4.3, 1.5 * math.sin(a + 0.4))
        tube("Branch", p1, p2, 0.05, "bark", 6)
        limbs.append((p1, p2))
    tube("Stub", (0.0, 2.0, 0.0), (0.45, 2.3, -0.2), 0.06, "bark", 6)
    ob("StubEnd", (0.45, 2.3, -0.2), (0.05, 0.05, 0.05), "wood", yaw=24, roll=-34)
    tube("Top", (0.0, 3.2, 0.0), (0.0, 4.6, 0.1), 0.08, "bark", 7)
    # crown: one big core, a ring of clumps round it, a top cluster
    DX, DZ = 0.06, 0.03  # shift the crown so the tree's visual box stays centered
    leaves((DX, 3.85, DZ), 1.35, 71, n=6, squash=0.85)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        r = 1.15  # overlapping the core: every clump holds on (Q2 grounding)
        leaves((r * math.cos(a) + DX, 3.45 + (i % 3) * 0.2, r * math.sin(a) + DZ), 0.7, 80 + i, n=4, squash=0.8)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.9
        leaves((0.6 * math.cos(a) + DX, 4.75, 0.6 * math.sin(a) + DZ), 0.55, 90 + i, n=3, squash=0.75)
    # mushrooms and fallen leaves at the foot
    for (x, z) in ((0.32, 0.18), (0.36, 0.1)):
        tube("Mushroom", (x, 0.0, z), (x, 0.06, z), 0.012, "cream", 6)
        lathe("MushroomCap", [(0.035, 0.055), (0.03, 0.075), (0.0, 0.085)], "beige", 8, c=(x, z))
    for k in range(8):
        a = k * 0.8
        ob("FallenLeaf", (0.7 * math.cos(a), 0.022, 0.7 * math.sin(a)), (0.03, 0.003, 0.02), "orange" if k % 2 else "yellow", yaw=a * 70)  # over the lawn (y 0.01), not in it


def rock():
    """A boulder on the old collision hull: the hull's faces, chipped (a second skin of jittered
    facets), a split running across it, moss and lichen on top, two smaller stones and grass
    tufts round its foot."""
    col = bpy.data.objects["RockHull-convcolonly"]
    mw = col.matrix_world
    gp = [(v.x, v.z, -v.y) for v in (mw @ vv.co for vv in col.data.vertices)]
    cx = sum(p[0] for p in gp) / len(gp)
    cz = sum(p[2] for p in gp) / len(gp)
    rnd = random.Random(99)
    ctr = Vector((cx, sum(p[1] for p in gp) / len(gp), cz))
    # (Q2 fix round: the hull with small spikes read as one smooth pebble with crystals on it.)
    # The body, 2 % inside the hull, and over it chunks: each a hull of one corner's nearest
    # corners and a point inside, pushed 2-4 cm out -- ledges and strata, the tones varying.
    _hull("Rock", [tuple(ctr + (Vector((p[0], max(p[1], 0.0), p[2])) - ctr) * 0.98) for p in gp], "rock", False)
    gv = [Vector((p[0], max(p[1], 0.0), p[2])) for p in gp]
    tones = ("rock", "rock_dk", "rock_lt", "rock")
    for k in range(10):
        p = gv[rnd.randrange(len(gv))]
        near = sorted(gv, key=lambda q: (q - p).length)[:5]
        mid = sum(near, Vector()) / len(near)
        inner = mid + (ctr - mid) * 0.35
        push = 1.0 + rnd.uniform(0.02, 0.04) / max((mid - ctr).length, 0.1)
        pts = [tuple(ctr + (q - ctr) * push) for q in near] + [tuple(inner)]
        pts = [(q[0], max(q[1], 0.004), q[2]) for q in pts]
        _hull("Chunk", pts, "rock_lt" if p.y > 0.9 else tones[k % 4], False)
    ob("Split", (0.1, 0.75, -0.62), (0.006, 0.35, 0.03), "dark", roll=14, yaw=10)
    ob("Split", (0.25, 0.5, -0.6), (0.005, 0.18, 0.025), "dark", roll=-30, yaw=10)
    top = max(p[1] for p in gp)
    tops = [p for p in gp if p[1] > top - 0.15]
    tx = sum(p[0] for p in tops) / len(tops)
    tz = sum(p[2] for p in tops) / len(tops)
    blob("Moss", (tx, top - 0.06, tz), 0.32, "moss", 7, squash=0.3)
    blob("Moss", (tx + 0.25, top - 0.15, tz - 0.2), 0.2, "moss", 8, squash=0.3)
    spots = []
    for p in sorted(gp, key=lambda q: -q[1]):
        if p[1] > 0.4 and all((Vector(p) - Vector(q)).length > 0.2 for q in spots):
            spots.append(p)
    for p in spots[1:6]:
        ball("Lichen", p, 0.04, "lichen", 2, 6)  # on the hull's own corners, 20 cm apart
    blob("Stone", (0.7, 0.03, 0.45), 0.14, "rock_dk", 3, squash=0.7)
    blob("Stone", (-0.66, 0.025, -0.5), 0.1, "rock", 4, squash=0.7)
    for (x, z, sd) in ((0.8, -0.2, 1), (-0.8, 0.3, 2), (0.1, 0.8, 3), (-0.2, -0.8, 4)):
        tuft("Weeds", (x, 0.0, z), 0.28, sd)


def shrub():
    """A round garden shrub: three overlapping mounds of leaf clumps, twigs poking out, a few red
    berries, dead leaves under it and a crisp packet caught in it."""
    tube("Stem", (0.0, 0.0, 0.0), (0.0, 0.3, 0.0), 0.035, "bark", 6)
    for k in range(5):
        a = k * 1.25
        tube("Twig", (0.0, 0.2, 0.0), (0.42 * math.cos(a), 0.35 + (k % 2) * 0.2, 0.42 * math.sin(a)), 0.012, "bark", 5)
    clumps = (((-0.12, 0.38, 0.0), 0.36, 101, 6), ((0.2, 0.32, -0.08), 0.3, 102, 5), ((0.0, 0.42, 0.18), 0.3, 103, 5))
    for (c, r, sd, n) in clumps:
        leaves(c, r, sd, n=n, squash=0.85)
    for k in range(5):
        a = k * 1.25
        e = (0.42 * math.cos(a), 0.35 + (k % 2) * 0.2, 0.42 * math.sin(a))
        tube("Twig", e, (0.5 * math.cos(a), e[1] + 0.08, 0.5 * math.sin(a)), 0.008, "bark_dk", 4)
    rnd = random.Random(104)
    for k in range(9):
        (c, r, sd, n) = clumps[k % 3]
        a = rnd.uniform(0, 6.28)
        ball("Berry", (c[0] + 0.7 * r * math.cos(a), c[1] + 0.15 * r, c[2] + 0.7 * r * math.sin(a)), 0.02, "flower_r", 2, 6)
    for k in range(7):
        a = k * 0.9
        ob("FallenLeaf", (0.42 * math.cos(a), 0.022, 0.42 * math.sin(a)), (0.03, 0.003, 0.02), "orange" if k % 2 else "bark", yaw=a * 70)
    ob("CrispPacket", (0.3, 0.01, -0.34), (0.05, 0.01, 0.07), "wrapper", yaw=40)


def news_box():
    """A newspaper vending box on a pedestal: a bolted foot plate, the body with a sloped lid on
    hinges, a framed window with today's paper behind it, a coin mechanism with slot and return
    button, a brand plate, a pull handle, stickers, rust, a dent and a paper jammed in the lid."""
    ob("FootPlate", (0.0, 0.006, 0.0), (0.2, 0.006, 0.17), "steel_dk")
    for (x, z) in ((-0.16, -0.13), (0.16, -0.13), (-0.16, 0.13), (0.16, 0.13)):
        bolt("Bolt", (x, 0.012, z), 0.01)
    ob("Pedestal", (0.0, 0.18, 0.0), (0.07, 0.17, 0.07), "news_blue")
    ob("PedestalCollar", (0.0, 0.34, 0.0), (0.1, 0.02, 0.1), "steel_dk")
    ob("Body", (0.0, 0.69, 0.0), (0.245, 0.33, 0.215), "news_blue")
    _hull("Lid", [(x, y, z) for x in (-0.255, 0.255) for (y, z) in ((1.02, -0.235), (1.02, 0.225), (1.07, -0.235), (1.1, 0.225))], "news_blue", False)
    ob("LidLip", (0.0, 1.035, -0.24), (0.25, 0.02, 0.006), "steel")
    for x in (-0.15, 0.15):
        tube("Hinge", (x - 0.05, 1.03, 0.228), (x + 0.05, 1.03, 0.228), 0.012, "steel", 6)
    # window with frame, the paper behind it
    # the window: a frame of four strips round today's paper (the glass is the paper's glare
    # stripes; an opaque pane would hide it). Faces 6 mm or more apart (Q2: a 2 mm stack chased).
    for (x, y, hx, hy) in ((0.0, 0.975, 0.19, 0.015), (0.0, 0.665, 0.19, 0.015), (-0.175, 0.82, 0.015, 0.14), (0.175, 0.82, 0.015, 0.14)):
        ob("WindowFrame", (x, y, -0.222), (hx, hy, 0.007), "steel")
    ob("Paper", (0.0, 0.82, -0.2215), (0.16, 0.14, 0.0015), "paper")
    ob("Headline", (0.0, 0.92, -0.2305), (0.13, 0.025, 0.0015), "black")
    ob("Photo", (-0.07, 0.8, -0.2305), (0.06, 0.06, 0.0015), "rock_dk")
    for k in range(5):
        ob("Column", (0.08, 0.86 - k * 0.03, -0.2305), (0.055, 0.005, 0.0015), "dark")
    ob("Handle", (0.0, 0.62, -0.235), (0.11, 0.015, 0.015), "chrome")
    # coin mech, brand plate
    ob("CoinPlate", (0.12, 0.5, -0.221), (0.07, 0.07, 0.006), "chrome")
    ob("CoinSlot", (0.12, 0.53, -0.2315), (0.003, 0.025, 0.0015), "black")
    tube("Return", (0.12, 0.47, -0.227), (0.12, 0.47, -0.24), 0.014, "news_red", 8)
    ob("Brand", (-0.08, 0.48, -0.221), (0.12, 0.05, 0.006), "news_red")
    ob("BrandBar", (-0.08, 0.48, -0.2315), (0.09, 0.012, 0.0015), "white")
    # wear
    ob("Rust", (-0.15, 0.39, -0.2235), (0.06, 0.025, 0.002), "rust")
    ob("Rust", (0.2535, 0.45, 0.1), (0.002, 0.06, 0.05), "rust")
    ball("Dent", (0.2, 0.75, -0.19), 0.05, "news_blue")
    ob("Sticker", (0.2535, 0.85, -0.05), (0.002, 0.04, 0.04), "graffiti")
    ob("Sticker", (-0.2535, 0.65, 0.05), (0.002, 0.03, 0.05), "yellow")
    ob("JammedPaper", (0.0, 1.05, -0.2), (0.12, 0.004, 0.06), "paper", pitch=12)
    tuft("Weeds", (0.17, 0.0, 0.16), 0.2, 17)


def _board_kit(frame_w, board_x, board_y, base_y, base_z, cap_y, cap_z, welcome):
    """Shared by billboard and welcome sign: Base (block, BoardKit scales it), Board (the paint
    face BoardKit colours, z -0.30 .. -0.25: its labels stand at -0.33), the frame round it."""
    x0, x1 = -5.0, 5.0
    if welcome:
        ob("Base", (0.0, base_y / 2, 0.0), (5.0, base_y / 2, base_z), "city_brick")
        ob("BaseCap", (0.0, base_y + 0.1, 0.0), (5.1, 0.1, cap_z), "city_concrete")
        ob("BaseCapDrip", (0.0, base_y - 0.02, 0.0), (5.06, 0.02, cap_z - 0.04), "stone_dk")
    else:
        ob("Base", (0.0, base_y / 2, 0.0), (5.0, base_y / 2, base_z), "city_concrete")
        ob("BaseCap", (0.0, base_y + 0.1, 0.0), (5.1, 0.1, cap_z), "city_concrete")
    ob("Board", (0.0, board_y[0] / 2 + board_y[1] / 2, -0.275), (board_x, (board_y[1] - board_y[0]) / 2, 0.025), "board_white")
    # frame: a deep box round the board, its face trims proud
    fy0, fy1 = board_y[0] - 0.25, board_y[1] + 0.25
    fw = frame_w
    # the face trims sit on the back box's front (a 5 cm gap left the frame, board and all, held up
    # by nothing: prop_audit grounding)
    ob("FrameBack", (0.0, (fy0 + fy1) / 2, 0.025), (fw, (fy1 - fy0) / 2, 0.225), "bb_steel")
    for (cx, cy, hx, hy) in ((0.0, fy1 - 0.125, fw, 0.125), (0.0, fy0 + 0.125, fw, 0.125),
                             (-fw + 0.125 * (fw - board_x) / 0.25, (fy0 + fy1) / 2, (fw - board_x) / 2, (fy1 - fy0) / 2 - 0.25),
                             (fw - 0.125 * (fw - board_x) / 0.25, (fy0 + fy1) / 2, (fw - board_x) / 2, (fy1 - fy0) / 2 - 0.25)):
        ob("FrameFace", (cx, cy, -0.24), (hx, hy, 0.04), "white" if welcome else "bb_steel")
    ob("FrameLip", (0.0, fy1 - 0.02, -0.29), (fw, 0.02, 0.012), "steel_dk")
    ob("FrameLip", (0.0, fy0 + 0.02, -0.29), (fw, 0.02, 0.012), "steel_dk")
    return fy0, fy1


def billboard():
    """A roadside billboard: a concrete base with poster scraps and tags, three I-beam posts on
    base plates, a catwalk with railing under the board, the framed board (Board: BoardKit paints
    it) with peeling corners, rear truss bracing, and three gooseneck flood lamps over the top."""
    fy0, fy1 = _board_kit(5.0, 4.75, (3.25, 6.75), 2.0, 0.4, 2.2, 0.5, False)
    # base dressing: poster scraps, tags, rust from the plates, weeds
    for k, (x, c) in enumerate(((-3.5, "paper"), (-3.0, "yellow"), (1.8, "paper"), (3.6, "sign_blue"))):
        ob("BaseScrap", (x, 1.1 + (k % 2) * 0.3, -0.404), (0.3, 0.4, 0.003), c, spin=(0, 0, (k - 1.5) * 4))
    for k, c in enumerate(("graffiti", "graffiti2", "graffiti")):
        ob("BaseTag", (-1.0 + k * 0.35, 0.8 + (k % 2) * 0.2, -0.409), (0.25, 0.04, 0.002), c, roll=10 - k * 12)
    for k, c in enumerate(("graffiti2", "graffiti")):
        ob("BaseTag", (1.0 + k * 0.4, 0.6 + k * 0.25, 0.404), (0.3, 0.05, 0.002), c, roll=-8 + k * 14)
    # posts: I-beams from the cap to the frame, with base plates and bolts
    for x in (-4.3, 0.0, 4.3):
        ob("PostWeb", (x, 2.7, 0.05), (0.03, 0.5, 0.15), "bb_steel")
        for z in (-0.1, 0.2):
            ob("PostFlange", (x, 2.7, z), (0.14, 0.5, 0.015), "bb_steel")
        ob("PostPlate", (x, 2.21, 0.05), (0.22, 0.01, 0.22), "steel_dk")
        for (bx, bz) in ((-0.17, -0.12), (0.17, -0.12), (-0.17, 0.22), (0.17, 0.22)):
            bolt("Bolt", (x + bx, 2.22, bz), 0.015)
        ob("Rust", (x, 2.0, -0.403), (0.05, 0.12, 0.002), "rust")
    # catwalk under the board, with railing posts and a rail
    ob("Catwalk", (0.0, 2.95, -0.45), (4.95, 0.02, 0.15), "steel")
    for k in range(25):
        ob("Grating", (-4.8 + k * 0.4, 2.975, -0.45), (0.01, 0.006, 0.14), "steel_dk")
    for x in (-4.3, 0.0, 4.3):
        tube("CatwalkStay", (x, 2.93, -0.55), (x, 2.4, -0.1), 0.022, "bb_steel", 6)
    for k in range(9):
        x = -4.8 + k * 1.2
        tube("RailPost", (x, 2.97, -0.58), (x, 3.25, -0.58), 0.015, "bb_steel", 6)
    tube("Rail", (-4.8, 3.25, -0.58), (4.8, 3.25, -0.58), 0.018, "bb_steel", 6)
    # peeling corners and a torn strip on the board face (just proud of it)
    for (x, y, rr) in ((-4.55, 6.55, 30), (4.5, 3.45, -20), (2.1, 6.6, 8)):
        ob("Peel", (x, y, -0.306), (0.18, 0.12, 0.003), "board_white", spin=(0, 0, rr))
    # rear bracing truss
    for x in (-3.5, -1.2, 1.2, 3.5):
        tube("Truss", (x, fy0 + 0.2, 0.27), (x + 0.9, fy1 - 0.2, 0.27), 0.03, "bb_steel", 6)
        tube("Truss", (x + 0.9, fy0 + 0.2, 0.27), (x, fy1 - 0.2, 0.27), 0.03, "bb_steel", 6)
    # a rear service ladder up the middle post to the top of the frame, on standoffs
    for dx in (-0.22, 0.22):
        tube("Ladder", (dx, 2.2, 0.56), (dx, fy1 + 0.3, 0.56), 0.02, "bb_steel", 6)
    for k in range(int((fy1 + 0.2 - 2.4) / 0.3)):
        y = 2.45 + k * 0.3
        tube("Rung", (-0.22, y, 0.56), (0.22, y, 0.56), 0.014, "bb_steel", 6)
    for y in (3.4, 5.2, 6.9):
        for dx in (-0.22, 0.22):
            tube("LadderStay", (dx, y, 0.25), (dx, y, 0.56), 0.015, "bb_steel", 6)
    # flood lamps: goosenecks over the top edge, heads facing the board
    for x in (-3.3, 0.0, 3.3):
        tube("LampArm", (x, fy1, 0.0), (x, fy1 + 0.25, -0.15), 0.025, "bb_steel", 6)
        tube("LampArm", (x, fy1 + 0.25, -0.15), (x, fy1 + 0.2, -0.4), 0.025, "bb_steel", 6)
        ob("LampHead", (x, fy1 + 0.14, -0.45), (0.18, 0.07, 0.1), "bb_steel", pitch=35)
        ob("LampLens", (x, fy1 + 0.09, -0.41), (0.15, 0.005, 0.08), "flood", pitch=35)
    for k in range(6):
        tuft("Weeds", (-4.6 + k * 1.8, 0.0, -0.46), 0.3, 30 + k)


def welcome_sign():
    """The town welcome sign: a brick base with a stone cap and drip, two brick pillars with stone
    caps and ball finials, the board (Board: BoardKit paints it) in a white moulded frame, a
    painted crest on top, two uplights on the base, ivy up one pillar, flowers along the base."""
    fy0, fy1 = _board_kit(4.6, 4.1, (3.3, 6.7), 2.4, 0.5, 2.6, 0.6, True)
    for s in (-1, 1):
        x = s * 4.6
        ob("Pillar", (x, 4.9, 0.0), (0.4, 2.5, 0.4), "city_brick")  # up into its cap (a 5 cm gap floated the cap)
        ob("PillarBand", (x, 3.0, 0.0), (0.43, 0.06, 0.43), "city_concrete")
        ob("PillarCap", (x, 7.55, 0.0), (0.55, 0.15, 0.55), "city_concrete")
        _hull("PillarCapTop", [(x + dx, 7.7, dz) for dx in (-0.45, 0.45) for dz in (-0.45, 0.45)] + [(x, 7.85, 0.0)], "stone", False)
        ball("Finial", (x, 7.97, 0.0), 0.12, "stone", 4, 10)
        ob("PillarPlaque", (x, 5.0, -0.405), (0.22, 0.28, 0.006), "brass")
        ob("PlaqueInk", (x, 5.05, -0.412), (0.15, 0.03, 0.002), "dark")
    # the crest on top of the frame: a painted shield on a scroll
    _hull("Crest", [(-0.5, fy1, -0.15), (0.5, fy1, -0.15), (-0.55, fy1 + 0.55, -0.15), (0.55, fy1 + 0.55, -0.15), (0.0, fy1 - 0.0, -0.1),
                    (-0.5, fy1, 0.05), (0.5, fy1, 0.05), (-0.55, fy1 + 0.55, 0.05), (0.55, fy1 + 0.55, 0.05)], "green", False)
    ob("CrestBand", (0.0, fy1 + 0.3, -0.16), (0.42, 0.06, 0.012), "yellow")
    ob("CrestStar", (0.0, fy1 + 0.45, -0.165), (0.07, 0.07, 0.008), "white", roll=45)
    # uplights on the base cap, heads at the board
    for x in (-2.0, 2.0):
        ob("UplightFoot", (x, 2.62, -0.45), (0.08, 0.02, 0.08), "steel_dk")
        ob("UplightCan", (x, 2.72, -0.47), (0.08, 0.08, 0.08), "steel_dk", pitch=-30)
        ob("UplightLens", (x, 2.76, -0.405), (0.065, 0.065, 0.006), "flood", pitch=-30)
    # ivy up the left pillar, flowers along the front of the base, weeds
    rnd = random.Random(55)
    for i in range(10):
        y = 0.3 + i * 0.55
        x = -4.25 - 0.08 * math.sin(i * 1.3)
        ob("Vine", (x, y, -0.41), (0.025, 0.3, 0.012), "moss", roll=22 * math.sin(i * 1.7))
        blob("Leaf", (x + 0.06 * math.cos(i * 2.1), y + 0.1, -0.42), 0.08, "leaf", 200 + i, squash=0.6)
    for i in range(14):
        x = -4.3 + i * 0.66
        tube("FlowerStem", (x, 0.0, -0.58), (x, 0.28, -0.58), 0.006, "leaf", 4)
        ball("Flower", (x, 0.3, -0.58), 0.045, ("flower_r", "flower_y", "flower_w")[i % 3], 2, 6)
        blob("Leaf", (x, 0.03, -0.58), 0.12, "leaf_dk", 300 + i, squash=0.6)
    for i in range(14):
        x = -4.3 + i * 0.66
        blob("Leaf", (x, 0.03, 0.58), 0.12, "leaf_dk", 400 + i, squash=0.6)


def _wall_dress_common(W, rnd):
    """Shared inner-face wear on a border wall panel (-Z faces the arena): moss along the footing
    and a few chipped bricks; the dirty-wall shader does the grime."""
    for k in range(3):
        x = -W + 0.7 + k * (2 * W - 1.4) / 2 + rnd.uniform(-0.2, 0.2)
        ob("MossFoot", (x, 0.085, -0.111), (rnd.uniform(0.2, 0.4), 0.06, 0.002), "moss")
    # (Placed clear of every dressing: a chip under a poster or the sign would share its plane.)
    for (x, y) in ((-1.7, 4.9), (1.7, 1.2), (-0.2, 5.2), (0.3, 3.4)):
        ob("BrickChip", (x + rnd.uniform(-0.05, 0.05), y, -0.083), (0.1, 0.03, 0.0015), "rust")


def fence_panel():
    """GPF: a border wall panel, 3.8 m between piers -- opaque, at the old fence's height: a
    concrete footing, a 16 cm brick wall with a concrete string course at 3 m and a saddleback
    concrete coping (5.9 m), weep holes, moss and chipped bricks on the inner face. Three
    dressings, one shown per panel by ArenaBorder (DressA ivy, DressB posters and tags, DressC a
    warning sign, a crack and a rendered patch), all flat on the inner face (no more than 1 cm
    proud: nothing pokes into the arena). Origin at the base centre, the inner face towards -Z."""
    W = 1.9
    rnd = random.Random(801)
    ob("Footing", (0.0, 0.25, 0.0), (W, 0.25, 0.1), "city_concrete")
    ob("Wall", (0.0, 3.075, 0.0), (W, 2.575, 0.08), "city_brick")
    ob("Course", (0.0, 2.975, 0.0), (W - 0.01, 0.075, 0.095), "city_concrete")  # ends 1 cm in: never on the wall end's plane
    ob("Coping", (0.0, 5.7, 0.0), (W, 0.05, 0.1), "city_concrete")
    _hull("CopingRidge", [(x, 5.75, z) for x in (-W, W) for z in (-0.1, 0.1)] + [(x, 5.9, 0.0) for x in (-W, W)], "city_concrete", False)
    for k in range(4):
        x = -W + 0.45 + k * (2 * W - 0.9) / 3
        ob("WeepHole", (x, 0.33, -0.104), (0.04, 0.03, 0.002), "dark")
        ob("WeepStain", (x, 0.235, -0.106), (0.03, 0.055, 0.001), "rust")
    _wall_dress_common(W, rnd)
    # DressA: ivy climbing from the footing, flat leaf cards on the face.
    for (x0, h, sd) in ((-1.2, 3.6, 11), (0.9, 2.4, 12)):
        r = random.Random(sd)
        x = x0
        for k in range(int(h / 0.35)):
            y = 0.5 + k * 0.35
            nx = x + r.uniform(-0.12, 0.12)
            if y < 3.08 and y + 0.38 > 2.88:
                x = nx  # behind the string course (its face is proud of the wall's)
                continue
            ob("DressA", ((x + nx) / 2, y + 0.175, -0.086 - 0.006 * (k % 2)), (0.012, 0.19, 0.003), "moss", roll=math.degrees(math.atan2(nx - x, 0.35)))
            for s in (-1, 1):
                ob("DressA", (nx + s * r.uniform(0.06, 0.16), y + r.uniform(0.0, 0.3), -0.1 - 0.007 * ((k + s) % 2)),
                   (r.uniform(0.06, 0.1), r.uniform(0.04, 0.07), 0.002), ("leaf_dk", "leaf", "leaf_lt")[(k + s) % 3], roll=r.uniform(-40, 40))
            x = nx
    # DressB: posters pasted over each other, a torn one, and spray tags.
    for (x, y, w, h, c, rr) in ((-0.9, 1.7, 0.32, 0.45, "paper", -3), (-0.25, 1.85, 0.3, 0.42, "yellow", 4), (0.75, 1.6, 0.34, 0.24, "sign_blue", 1)):
        ob("DressB", (x, y, -0.091), (w, h, 0.002), c, roll=rr)
        ob("DressB", (x, y + h * 0.55, -0.098), (w * 0.8, 0.05, 0.001), "dark", roll=rr)
        ob("DressB", (x - w * 0.2, y - h * 0.3, -0.098), (w * 0.5, 0.025, 0.001), "red", roll=rr)
    ob("DressB", (-0.15, 1.6, -0.1), (0.12, 0.09, 0.001), "rust", roll=20)  # torn back to the brick
    for k, (x, y, c) in enumerate(((1.0, 3.7, "graffiti"), (1.1, 3.55, "graffiti2"), (-1.5, 0.95, "graffiti"))):
        for j in range(4):
            ob("DressB", (x + j * 0.14, y + 0.05 * math.sin(j * 1.7), -0.091 - 0.006 * (k % 2)), (0.07, 0.022, 0.002), c, roll=30 * math.sin(j * 2.3 + k))
    # DressC: a NO ENTRY enamel sign on bolts with a rust run, a stepped crack, a rendered patch.
    ob("DressC", (0.2, 2.2, -0.09), (0.3, 0.2, 0.006), "white")
    ob("DressC", (0.2, 2.2, -0.102), (0.26, 0.16, 0.0015), "red")
    ob("DressC", (0.2, 2.2, -0.109), (0.18, 0.035, 0.0015), "white")
    for (bx, by) in ((-0.085, 0.15), (0.485, 0.15), (-0.085, -0.15), (0.485, -0.15)):
        ob("DressC", (bx, 2.2 + by, -0.102), (0.012, 0.012, 0.002), "steel_dk")
    ob("DressC", (0.485, 1.72, -0.089), (0.015, 0.28, 0.002), "rust")
    cx, cy = -1.1, 4.6
    for k in range(6):
        ob("DressC", (cx + k * 0.09, cy - k * 0.13, -0.09), (0.05, 0.006, 0.002), "dark")
        ob("DressC", (cx + k * 0.09 + 0.045, cy - k * 0.13 - 0.065, -0.096), (0.006, 0.07, 0.002), "dark")
    ob("DressC", (1.1, 4.1, -0.088), (0.35, 0.3, 0.003), "city_concrete")  # rendered over a hole


def fence_post():
    """GPF: a border wall pier: a concrete plinth, a brick shaft, a concrete band at the string
    course, a cap with a pyramid top and a ball finial (6.4 m). Footprint 0.42 m: its inner face
    stays outside the ring like the old post's."""
    ob("PierBase", (0.0, 0.3, 0.0), (0.2, 0.3, 0.2), "city_concrete")
    ob("Pier", (0.0, 3.275, 0.0), (0.18, 2.675, 0.18), "city_brick")
    ob("PierBand", (0.0, 2.975, 0.0), (0.195, 0.095, 0.195), "city_concrete")  # 2 cm past the wall's string course both ways: no shared top or bottom plane
    ob("PierCap", (0.0, 6.025, 0.0), (0.21, 0.075, 0.21), "city_concrete")
    _hull("PierTop", [(dx, 6.1, dz) for dx in (-0.19, 0.19) for dz in (-0.19, 0.19)] + [(0.0, 6.3, 0.0)], "city_concrete", False)
    ball("Finial", (0.0, 6.33, 0.0), 0.05, "stone", 3, 8)
    ob("Moss", (0.0, 0.66, -0.186), (0.12, 0.05, 0.002), "moss")
    ob("RustRun", (0.08, 2.4, -0.186), (0.015, 0.3, 0.002), "rust")


def gate():
    """GPF: the closed road gate (12 m), solid: two sliding leaves of painted corrugated steel in
    dark frames (ribs on both faces), a hazard-striped kick plate, a ROAD CLOSED plate and a NO
    ENTRY disc, a centre latch with a padlocked chain, barbed wire coiled along the top, wheels on
    a ground rail, brick end piers with concrete caps (the wall's), rust runs and a tag."""
    for s in (-1, 1):
        x = s * 5.85
        ob("EndBase", (x, 0.32, 0.0), (0.15, 0.32, 0.235), "city_concrete")  # off the border post base's top and front planes where they meet
        ob("EndPier", (x, 3.26, 0.0), (0.14, 2.64, 0.23), "city_brick")  # its hidden foot off the border pier's (0.6)
        ob("EndCap", (x, 5.975, 0.0), (0.15, 0.075, 0.25), "city_concrete")
        x0, x1 = (0.03, 5.72) if s > 0 else (-5.72, -0.03)  # the outer stile runs into the pier: no slit
        xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
        for (y, h) in ((0.3, 0.07), (5.6, 0.07), (2.95, 0.05)):
            ob("LeafRail", (xc, y, 0.0), (hw, h, 0.05), "fence_frame")
        for xx in (x0 + 0.05, x1 - 0.05):
            ob("LeafStile", (xx, 2.95, 0.0), (0.05, 2.65, 0.05), "fence_frame")
        ob("Sheet", (xc, 2.95, 0.0), (hw - 0.1, 2.58, 0.02), "city_metal_paint")
        n = int((x1 - x0 - 0.3) / 0.16)
        for i in range(n):
            bx = x0 + 0.2 + i * (x1 - x0 - 0.4) / (n - 1)
            for z in (-0.028, 0.028):
                ob("Rib", (bx, 2.95, z), (0.025, 2.56, 0.008), "city_metal_paint")
        ob("KickPlate", (xc, 0.62, -0.042), (hw - 0.1, 0.22, 0.006), "black")
        for i in range(int((x1 - x0 - 0.3) / 0.4)):
            ob("Hazard", (x0 + 0.35 + i * 0.4, 0.62, -0.0495), (0.1, 0.2, 0.0015), "sig_yellow")
        for xx in (x0 + 0.6, x1 - 0.6):
            ob("WheelFork", (xx, 0.18, 0.0), (0.04, 0.06, 0.06), "steel_dk")
            tube("Wheel", (xx - 0.03, 0.12, 0.0), (xx + 0.03, 0.12, 0.0), 0.12, "black", 12)
        ob("RustRun", (xc + s * 1.3, 4.2, -0.039), (0.04, 0.6, 0.002), "rust")
        ob("RustRun", (xc - s * 1.9, 1.6, -0.039), (0.03, 0.35, 0.002), "rust")
    ob("GroundRail", (0.0, 0.015, 0.0), (5.7, 0.015, 0.06), "steel_dk")
    # barbed wire: a coil of loops along the top rail, on arms
    for k in range(60):
        x = -5.6 + k * 11.2 / 59
        a0, a1 = k * 1.3, k * 1.3 + 1.3
        tube("Barb", (x, 5.85 + 0.15 * math.sin(a0), 0.12 * math.cos(a0)), (x + 0.19, 5.85 + 0.15 * math.sin(a1), 0.12 * math.cos(a1)), 0.006, "chain", 4)
    for x in (-5.6, -1.5, 1.5, 5.6):
        tube("BarbArm", (x, 5.67, 0.0), (x, 5.85, 0.0), 0.012, "steel_dk", 4)
    # the meeting stile over the seam between the leaves, then the latch, chain and padlock
    ob("MeetStile", (0.0, 2.95, -0.062), (0.07, 2.62, 0.008), "fence_frame")
    ob("Latch", (0.0, 2.9, -0.085), (0.16, 0.05, 0.015), "steel")
    path = [(-0.11 + 0.22 * t / 8, 2.86 - 0.19 * math.sin(math.pi * t / 8), -0.105) for t in range(9)]
    for k in range(8):
        tube("ChainLink", path[k], path[k + 1], 0.008, "chain", 4)
    tube("Shackle", (0.0, 2.67, -0.105), (0.0, 2.63, -0.105), 0.008, "chrome", 4)
    ob("Padlock", (0.0, 2.59, -0.105), (0.04, 0.05, 0.015), "brass")
    # ROAD CLOSED plate (left leaf) and a NO ENTRY disc (right leaf), on the ribs
    ob("ClosedPlate", (-3.0, 3.6, -0.042), (0.55, 0.22, 0.006), "white")
    ob("ClosedBar", (-3.0, 3.6, -0.0495), (0.48, 0.07, 0.0015), "red")
    for y in (3.85, 3.35):
        ob("ClosedBorder", (-3.0, y, -0.0495), (0.53, 0.015, 0.0015), "red")
    tube("NoEntry", (3.0, 3.6, -0.036), (3.0, 3.6, -0.046), 0.32, "red", 20)
    ob("NoEntryBar", (3.0, 3.6, -0.0475), (0.22, 0.05, 0.0015), "white")
    for k, c in enumerate(("graffiti2", "graffiti")):
        for j in range(5):
            ob("Tag", (1.4 + j * 0.16 + k * 0.05, 1.5 + 0.06 * math.sin(j * 1.9 + k) + k * 0.1, -0.0395 - 0.002 * k), (0.08, 0.025, 0.0015), c, roll=25 * math.sin(j * 2.1 + k))


# ------------------------------------------------------------------------------------------------
# GPF: park decoration. New props (no earlier .blend): their collision is built here, as one
# Collision-colonly mesh (every part's convex hull in one trimesh: one StaticBody3D, the street
# kit's rule), or none for the low, walk-through ones (flower bed, hedge).
COLORS.update({
    "bronze": (0.22, 0.42, 0.36), "bronze_dk": (0.12, 0.24, 0.20), "bronze_hi": (0.42, 0.62, 0.52),
    "paint_white": (0.88, 0.87, 0.82), "flower_p": (0.55, 0.25, 0.75), "flower_o": (0.98, 0.52, 0.15),
    "dropping": (0.93, 0.93, 0.88), "pigeon": (0.42, 0.44, 0.50), "lantern": (0.06, 0.08, 0.07), "shingle": (0.42, 0.13, 0.10), "shingle_dk": (0.26, 0.08, 0.07),
    "bin_green": (0.10, 0.26, 0.14), "bag_black": (0.03, 0.03, 0.035), "flower_pk": (0.92, 0.45, 0.62),
})


def col_parts(parts):
    """One collision-only trimesh (Collision-colonly) from convex parts, each a list of Godot points."""
    bm = bmesh.new()
    for pts in parts:
        b2 = bmesh.new()
        for p in pts:
            b2.verts.new(g2b(p))
        bmesh.ops.convex_hull(b2, input=b2.verts[:])
        for v in [v for v in b2.verts if not v.link_faces]:
            b2.verts.remove(v)
        me2 = bpy.data.meshes.new("tmp")
        b2.to_mesh(me2)
        b2.free()
        bm.from_mesh(me2)
        bpy.data.meshes.remove(me2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # GPF fix round 2: every face twice, once turned inward. Jolt ignores the back faces of a
    # concave (trimesh) shape, so a part's inside is hollow to rays and shape queries: an eye or a
    # stand test inside a solid part (the gazebo's king post under its roof) saw out through it.
    for f in list(bm.faces):
        bm.faces.new([bm.verts.new(v.co) for v in reversed(f.verts)])  # fresh verts: bmesh refuses a face over existing ones
    me = bpy.data.meshes.new("Collision")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Collision-colonly", me)
    S["coll"].objects.link(o)
    o.display_type = "WIRE"
    return o


def box_pts(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def park_lamp():
    """A park lantern post (3.6 m): a fluted cast-iron foot with bolts, a slim post with collars and
    a ladder bar, a four-pane lantern glowing warm in a cage, a pointed hood, a finial; a lost-cat
    flyer, a sticker and rust from the foot. Solid (the pole). LampLight in the scene (tod_street)."""
    lathe("Foot", [(0.16, 0.0), (0.16, 0.04), (0.13, 0.07), (0.12, 0.35), (0.09, 0.42), (0.075, 0.48)], "pole", 12)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        ob("Flute", (0.122 * math.cos(a), 0.21, 0.122 * math.sin(a)), (0.01, 0.12, 0.01), "pole_hi", yaw=-math.degrees(a))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        bolt("AnchorBolt", (0.145 * math.cos(a), 0.04, 0.145 * math.sin(a)), 0.01)
    lathe("Post", [(0.07, 0.46), (0.055, 1.6), (0.045, 3.0), (0.045, 3.05)], "pole", 10)
    for y in (0.5, 1.4, 2.9):
        lathe("Collar", [(0.07 - y * 0.008, y - 0.025), (0.08 - y * 0.008, y), (0.07 - y * 0.008, y + 0.025)], "pole_hi", 10)
    tube("LadderBar", (-0.14, 2.75, 0.0), (0.14, 2.75, 0.0), 0.012, "pole", 6)
    for s in (-1, 1):
        ball("BarEnd", (s * 0.14, 2.75, 0.0), 0.02, "pole_hi", 2, 6)
    lathe("Spider", [(0.045, 3.03), (0.1, 3.12), (0.1, 3.15)], "pole_hi", 10)
    lathe("Tray", [(0.13, 3.15), (0.15, 3.18), (0.15, 3.2)], "lantern", 4, twist=45)
    lathe("LampGlass", [(0.11, 3.2), (0.15, 3.48)], "lamp_glow", 4, twist=45)
    for i in range(4):
        a = i * math.pi / 2
        tube("Cage", (0.115 * math.cos(a), 3.2, 0.115 * math.sin(a)), (0.155 * math.cos(a), 3.48, 0.155 * math.sin(a)), 0.01, "lantern", 6)
    tube("Mantle", (0.0, 3.22, 0.0), (0.0, 3.3, 0.0), 0.025, "lamp_glow", 8)
    lathe("Hood", [(0.17, 3.48), (0.17, 3.5), (0.05, 3.62), (0.0, 3.64)], "lantern", 4, twist=45)
    ball("Finial", (0.0, 3.66, 0.0), 0.025, "pole_hi", 2, 6)
    ob("Flyer", (0.0, 1.45, -0.06), (0.06, 0.08, 0.002), "paper")
    ob("FlyerInk", (0.0, 1.49, -0.0635), (0.04, 0.012, 0.0015), "dark")
    ob("FlyerPhoto", (0.0, 1.42, -0.0635), (0.03, 0.025, 0.0015), "orange")
    ob("Sticker", (0.052, 2.1, 0.0), (0.002, 0.025, 0.025), "graffiti2")
    ob("RustRun", (0.124, 0.22, 0.0), (0.003, 0.1, 0.012), "rust")
    tuft("Weeds", (0.17, 0.0, 0.08), 0.2, 41)
    tuft("Weeds", (-0.16, 0.0, -0.09), 0.17, 42)
    # the pole's collision tops out in a point (GPF fix round 2): a flat 24 cm cap was a perch the
    # sightline probe could stand on, 3.6 m up over the park
    col_parts([box_pts(-0.12, 0.12, 0.0, 3.15, -0.12, 0.12) + [(0.0, 3.66, 0.0)]])


def flower_bed():
    """A raised flower bed (2.4 x 1.2 m, knee-low, walk-through): dressed stone kerbs, dark soil,
    rows of tulips (red, yellow, white) and marigolds over leafy clumps, a little KEEP OFF stake,
    a trodden corner with a footprint and weeds."""
    W, D = 1.2, 0.6
    for (cx, cz, hx, hz) in ((0.0, -D + 0.06, W, 0.06), (0.0, D - 0.06, W, 0.06), (-W + 0.06, 0.0, 0.06, D - 0.12), (W - 0.06, 0.0, 0.06, D - 0.12)):
        ob("Kerb", (cx, 0.11, cz), (hx, 0.11, hz), "city_stone")
    for k in range(5):
        ob("KerbJoint", (-W + 0.4 * (k + 1), 0.222, -D + 0.06), (0.006, 0.0025, 0.06), "stone_dk")
    ob("Soil", (0.0, 0.1, 0.0), (W - 0.12, 0.1, D - 0.12), "soil")  # down to the ground: it lies on the floor (prop_audit solid_look)
    rnd = random.Random(611)
    for i in range(7):
        for j in range(3):
            x = -W + 0.3 + i * 0.3 + rnd.uniform(-0.04, 0.04)
            z = -D + 0.25 + j * 0.35 + rnd.uniform(-0.04, 0.04)
            if i == 6 and j == 0:
                continue  # the trodden corner
            blob("Leaf", (x, 0.2, z), 0.09, "leaf_dk" if (i + j) % 2 else "leaf", 620 + i * 3 + j, squash=0.6)
            h = rnd.uniform(0.3, 0.42)
            tube("FlowerStem", (x, 0.2, z), (x, h, z), 0.006, "leaf", 4)
            c = ("flower_r", "flower_y", "flower_w", "flower_p")[(i + 2 * j) % 4]
            lathe("Tulip", [(0.0, h - 0.01), (0.03, h + 0.02), (0.028, h + 0.07), (0.0, h + 0.06)], c, 6, c=(x, z))
    for k in range(6):
        x = -W + 0.25 + k * 0.38
        ball("Marigold", (x, 0.24, -D + 0.17), 0.035, "flower_o", 2, 6)
    # KEEP OFF stake and the trodden corner
    tube("Stake", (W - 0.3, 0.18, D - 0.25), (W - 0.3, 0.55, D - 0.25), 0.012, "city_wood", 5)
    ob("StakeSign", (W - 0.3, 0.52, D - 0.262), (0.12, 0.06, 0.006), "white")
    ob("StakeInk", (W - 0.3, 0.52, D - 0.2715), (0.09, 0.015, 0.0015), "red")
    ob("Footprint", (W - 0.32, 0.201, -D + 0.25), (0.05, 0.002, 0.1), "dark", yaw=20)
    for (x, z, sd) in ((-W - 0.03, -D + 0.2, 631), (W + 0.03, D - 0.2, 632), (0.4, -D - 0.03, 633), (-0.4, D + 0.03, 634)):
        tuft("Weeds", (x, 0.0, z), 0.18, sd)


def hedge():
    """A clipped box hedge (3 x 0.95 x 0.8 m, walk-through foliage): woody stems at the foot, the
    hedge built of overlapping leaf lumps trimmed square, darker low down and lighter on top, a
    bald gap, a crisp packet and a can caught in it, dead leaves underneath."""
    rnd = random.Random(651)
    for k in range(7):
        x = -1.3 + k * 0.43
        tube("Stem", (x, 0.0, 0.0), (x + rnd.uniform(-0.05, 0.05), 0.25, rnd.uniform(-0.05, 0.05)), 0.025, "bark", 5)
    for i in range(9):
        for (y, tone, r) in ((0.32, "leaf_dk", 0.3), (0.62, "leaf", 0.28), (0.82, "leaf_lt", 0.2)):
            x = -1.25 + i * 0.31 + rnd.uniform(-0.03, 0.03)
            if i == 5 and y > 0.7:
                continue  # a bald gap on top
            for z in (-0.14, 0.14):
                clump("Hedge", (x, y, z + rnd.uniform(-0.02, 0.02)), r, tone, 660 + i * 7 + int(y * 10) + (1 if z > 0 else 0), squash=0.8)
    ob("CrispPacket", (0.6, 0.55, -0.4), (0.05, 0.07, 0.01), "wrapper", yaw=15, roll=60)
    tube("CanStuck", (-0.8, 0.4, -0.38), (-0.75, 0.48, -0.42), 0.033, "can_red", 8)
    for k in range(8):
        a = k * 0.8
        ob("FallenLeaf", (-1.2 + k * 0.34, 0.022, -0.45 if k % 2 else 0.45), (0.03, 0.003, 0.02), "orange" if k % 2 else "bark", yaw=a * 70)


def picnic_table():
    """A picnic table (1.8 x 0.78 x 1.6 m, solid): A-frame legs and cross braces, a plank top with
    gaps and bolt heads, the bench planks either side, carved initials, a paper cup, a ketchup smear,
    a bird dropping; weeds at the feet."""
    L = 0.9
    for s in (-1, 1):
        x = s * 0.68
        for zs in (-1, 1):
            tube("Leg", (x, 0.02, zs * 0.61), (x, 0.74, zs * 0.12), 0.045, "city_wood_dark", 6)  # a slanted tube dips its rim 2 cm
        ob("SeatBearer", (x, 0.42, 0.0), (0.04, 0.035, 0.8), "city_wood_dark")
        ob("TopBearer", (x, 0.715, 0.0), (0.04, 0.03, 0.4), "city_wood_dark")
        tube("Brace", (x * 0.98, 0.43, 0.0), (0.0, 0.7, 0.0), 0.03, "city_wood_dark", 6)
    for k in range(5):
        z = -0.32 + k * 0.16
        ob("TopPlank", (0.0, 0.765, z), (L, 0.02, 0.07), "city_oak")
        for s in (-1, 1):
            bolt("Bolt", (s * 0.68, 0.785, z), 0.008)
    for zs in (-1, 1):
        for k in range(2):
            z = zs * (0.62 + k * 0.15 - 0.075)
            ob("SeatPlank", (0.0, 0.47, z), (L, 0.02, 0.065), "city_oak")
    for k in range(4):
        ob("Carving", (-0.3 + k * 0.05, 0.786, 0.05), (0.018, 0.002, 0.004), "dark", yaw=30 + k * 35)
    lathe("Cup", [(0.0, 0.785), (0.03, 0.785), (0.04, 0.88), (0.0, 0.88)], "white", 10, c=(0.4, -0.2))
    ob("Ketchup", (-0.5, 0.786, -0.2), (0.06, 0.002, 0.03), "red", yaw=40)
    ob("Dropping", (0.2, 0.491, 0.62), (0.025, 0.002, 0.02), "dropping")
    for (x, z, sd) in ((-0.7, 0.68, 671), (0.7, -0.68, 672)):
        tuft("Weeds", (x, 0.0, z), 0.2, sd)
    col_parts([box_pts(-0.9, 0.9, 0.0, 0.785, -0.4, 0.4), box_pts(-0.9, 0.9, 0.0, 0.49, -0.76, 0.76)])


def statue():
    """The town founder on a stone plinth (3.6 m, solid): a stepped base, a column with a brass
    plaque and a carved band, the bronze (verdigris) figure -- a portly man in a frock coat, one
    hand on his lapel, the other pointing a rolled scroll, a top hat -- streaked green where the
    rain runs, pigeon droppings and a pigeon on the hat, a spray tag on the plinth. The collision
    tops out in points (the figure, the hat): nothing up there to stand on."""
    ob("Step", (0.0, 0.1, 0.0), (0.7, 0.1, 0.7), "city_stone")
    ob("Step", (0.0, 0.28, 0.0), (0.58, 0.08, 0.58), "city_stone")
    ob("Column", (0.0, 1.0, 0.0), (0.45, 0.64, 0.45), "city_stone")
    ob("Band", (0.0, 1.55, 0.0), (0.48, 0.05, 0.48), "stone_dk")
    ob("Cap", (0.0, 1.68, 0.0), (0.47, 0.08, 0.47), "city_stone")
    ob("Plaque", (0.0, 1.05, -0.456), (0.26, 0.16, 0.006), "brass")
    for k in range(3):
        ob("PlaqueInk", (0.0, 1.13 - k * 0.07, -0.4635), (0.2 - k * 0.04, 0.012, 0.0015), "dark")
    for j in range(4):
        ob("Tag", (-0.25 + j * 0.13, 0.55 + 0.04 * math.sin(j * 2.0), -0.457), (0.065, 0.025, 0.002), "graffiti", roll=25 * math.sin(j * 1.7))
    # the figure (bronze): legs, frock coat, waistcoat, head and hat, arms
    y0 = 1.76
    for s in (-1, 1):
        tube("Leg", (s * 0.12, y0, 0.02), (s * 0.11, y0 + 0.62, 0.0), 0.085, "bronze", 8)
        ob("Shoe", (s * 0.12, y0 + 0.04, -0.06), (0.07, 0.04, 0.13), "bronze_dk")
    lathe("Coat", [(0.0, y0 + 0.45), (0.3, y0 + 0.45), (0.3, y0 + 0.75), (0.32, y0 + 1.05), (0.27, y0 + 1.3), (0.15, y0 + 1.4), (0.0, y0 + 1.42)], "bronze", 12)
    ob("Waistcoat", (0.0, y0 + 1.05, -0.27), (0.13, 0.22, 0.03), "bronze_hi")
    for k in range(4):
        ball("Button", (0.0, y0 + 0.9 + k * 0.08, -0.305), 0.015, "bronze_dk", 2, 6)
    tube("Neck", (0.0, y0 + 1.38, 0.0), (0.0, y0 + 1.5, 0.0), 0.07, "bronze", 8)
    ball("Head", (0.0, y0 + 1.6, -0.02), 0.13, "bronze", 4, 10)
    ball("Nose", (0.0, y0 + 1.6, -0.15), 0.03, "bronze_hi", 2, 6)
    ob("Moustache", (0.0, y0 + 1.55, -0.14), (0.07, 0.015, 0.02), "bronze_dk")
    lathe("HatBrim", [(0.0, y0 + 1.68), (0.2, y0 + 1.68), (0.2, y0 + 1.71), (0.0, y0 + 1.71)], "bronze_dk", 12)
    lathe("Hat", [(0.12, y0 + 1.7), (0.13, y0 + 1.95), (0.0, y0 + 1.95)], "bronze_dk", 12)
    tube("ArmL", (-0.3, y0 + 1.25, 0.0), (-0.18, y0 + 1.0, -0.25), 0.065, "bronze", 8)  # hand on the lapel
    ball("HandL", (-0.12, y0 + 1.05, -0.3), 0.05, "bronze_hi", 2, 6)
    tube("ArmR", (0.3, y0 + 1.25, 0.0), (0.55, y0 + 1.35, -0.38), 0.065, "bronze", 8)  # pointing the scroll
    ball("HandR", (0.58, y0 + 1.36, -0.42), 0.05, "bronze_hi", 2, 6)
    tube("Scroll", (0.55, y0 + 1.36, -0.45), (0.72, y0 + 1.4, -0.56), 0.03, "bronze_hi", 8)
    # verdigris rain streaks, droppings, a pigeon on the hat
    for k in range(5):
        a = k * 1.3
        ob("Streak", (0.31 * math.cos(a), y0 + 0.75, 0.31 * math.sin(a)), (0.012, 0.18, 0.004), "bronze_hi", yaw=-math.degrees(a) + 90)
    for (x, y, z) in ((0.08, y0 + 1.955, 0.03), (-0.2, y0 + 1.36, 0.05), (0.25, y0 + 1.36, 0.06)):
        ob("Dropping", (x, y, z), (0.03, 0.004, 0.025), "dropping")
    blob("Pigeon", (0.0, y0 + 1.97, 0.0), 0.08, "pigeon", 690, squash=0.8)  # sat into the crown
    ball("PigeonHead", (0.0, y0 + 2.03, -0.07), 0.035, "pigeon", 2, 6)
    tuft("Weeds", (0.72, 0.0, 0.3), 0.2, 691)
    tuft("Weeds", (-0.3, 0.0, 0.72), 0.18, 692)
    # collision: the plinth (its top under the figure's feet), the figure to a point at the hat
    col_parts([box_pts(-0.7, 0.7, 0.0, 0.2, -0.7, 0.7), box_pts(-0.47, 0.47, 0.2, 1.76, -0.47, 0.47),
               box_pts(-0.42, 0.42, 1.76, 1.8, -0.42, 0.42) + [(0.0, y0 + 2.1, 0.0)]])


def gazebo():
    """A hexagonal bandstand gazebo (4.8 m across): a deck flush with the lawn (5.5 cm: the floor
    under it is the collision, so standing on it raises no eye), six turned posts in white paint with
    fretwork brackets, a central king post with a gig poster and a lantern on an iron arm (LampLight
    in the scene), lattice rails on four sides (two entrances, low and walk-through), a steep
    shingled roof (60 degrees: nothing to stand on) with a fascia, a finial and a weather vane, a
    wasp nest, tags on a post, leaves on the deck.
    GPF fix round 1: the king post (inradius 0.33) stands where a park tree's trunk (r 0.25) stood,
    so a gazebo placed on that tree's spot blocks every line the trunk blocked; R 2.0 keeps the
    posts out of park_path_walk's lanes with the gazebo there."""
    R = 2.0
    P = [(R * math.cos(math.pi / 6 + k * math.pi / 3), R * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    # deck: a concrete footing and a plank top, flush with the lawn (no collision of its own)
    deck = [(x * 1.06, z * 1.06) for (x, z) in P]
    _hull("Deck", [(x, 0.0, z) for (x, z) in deck] + [(x * 0.98, 0.035, z * 0.98) for (x, z) in deck], "city_concrete", False)
    _hull("DeckTop", [(x * 0.95, 0.03, z * 0.95) for (x, z) in deck] + [(x * 0.93, 0.055, z * 0.93) for (x, z) in deck], "city_wood", False)
    for k in range(8):
        a = k * 0.9
        ob("DeckLeaf", (1.25 * math.cos(a), 0.057, 1.15 * math.sin(a)), (0.03, 0.002, 0.02), "orange" if k % 2 else "bark", yaw=a * 70)
    EAVE = 2.7
    for k, (x, z) in enumerate(P):
        lathe("Post", [(0.09, 0.04), (0.09, 0.3), (0.06, 0.4), (0.06, 2.4), (0.08, 2.5), (0.08, EAVE + 0.03)], "paint_white", 8, c=(x, z))  # into the deck and the roof: no shared plane
        # fretwork brackets towards the neighbors
        for j in (-1, 1):
            (nx, nz) = P[(k + j) % 6]
            dx, dz = (nx - x), (nz - z)
            L = math.hypot(dx, dz)
            ux, uz = dx / L, dz / L
            tube("Bracket", (x, 2.3, z), (x + ux * 0.45, EAVE - 0.05, z + uz * 0.45), 0.025, "paint_white", 5)
    for k in range(6):
        (x0, z0), (x1, z1) = P[k], P[(k + 1) % 6]
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        yaw = -math.degrees(math.atan2(z1 - z0, x1 - x0))
        L = math.hypot(x1 - x0, z1 - z0) / 2 - 0.08
        ob("Beam", (mx, EAVE - 0.09, mz), (L + 0.08, 0.075, 0.06), "paint_white", yaw=yaw)
        ob("Fascia", (mx * 1.2, EAVE - 0.04, mz * 1.2), (L + 0.3, 0.08, 0.02), "city_paintwood_red", yaw=yaw)
        # A scalloped fretwork valance hung under the fascia (2026-12-01: the smaller player's low
        # sightlines slipped under the old eave onto SpawnD, TagSpotA and TeamZoneA from 25-40 m).
        # Hung 5 mm behind the fascia and up behind it (it holds the valance up).
        vf = 1.1785
        ob("Valance", (mx * vf, EAVE - 0.25, mz * vf), (L + 0.24, 0.19, 0.012), "paint_white", yaw=yaw)
        ux, uz = math.cos(math.radians(-yaw)), math.sin(math.radians(-yaw))
        for i in range(7):
            t = -L - 0.12 + (i + 0.5) * (2 * L + 0.24) / 7
            ob("Scallop", (mx * vf + ux * t, EAVE - 0.44, mz * vf + uz * t), (0.07, 0.025, 0.011), "paint_white", yaw=yaw)
            ob("Fret", (mx * vf + ux * t, EAVE - 0.29, mz * vf + uz * t), (0.035, 0.06, 0.014), "city_paintwood_red", yaw=yaw, roll=45)
        if k in (1, 4):
            continue  # the entrances (south and north)
        ob("RailTop", (mx, 0.95, mz), (L, 0.03, 0.04), "paint_white", yaw=yaw)
        ob("RailFoot", (mx, 0.2, mz), (L, 0.03, 0.04), "paint_white", yaw=yaw)
        n = 7
        for i in range(n):
            t = -L + (i + 0.5) * 2 * L / n
            px, pz = mx + t * math.cos(math.radians(-yaw)), mz + t * math.sin(math.radians(-yaw))
            nx, nz = -math.sin(math.radians(-yaw)), math.cos(math.radians(-yaw))  # the rail's normal
            ob("Lattice", (px + nx * 0.009, 0.575, pz + nz * 0.009), (0.02, 0.34, 0.008), "paint_white", yaw=yaw, roll=35)  # the two slat sets a layer apart
            ob("Lattice", (px - nx * 0.009, 0.575, pz - nz * 0.009), (0.02, 0.34, 0.008), "paint_white", yaw=yaw, roll=-35)
    # roof: a steep hex pyramid (60 degrees), shingled, with a finial and a weather vane
    RO = R * 1.2
    ro = [(RO * math.cos(math.pi / 6 + k * math.pi / 3), RO * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    apex = EAVE + RO * 0.866 * math.tan(math.radians(60))  # 60 degrees over the flats: lib.CREST's fall
    _hull("RoofDeck", [(x, EAVE, z) for (x, z) in ro] + [(x, EAVE + 0.06, z) for (x, z) in ro] + [(0.0, apex, 0.0)], "shingle", False)
    for k in range(1, 6):  # shingle courses: thin bands round the cone
        f = k / 6.0
        y = EAVE + 0.06 + (apex - EAVE - 0.06) * f
        fb = f - 0.06 / (apex - EAVE - 0.06)
        lathe("Course", [(RO * (1 - fb) + 0.02, y - 0.06), (RO * (1 - f) + 0.004, y)], "shingle_dk", 6)  # a shingle row's lip
    for k in range(6):
        (x0, z0), (x1, z1) = ro[k], ro[(k + 1) % 6]
        tube("Hip", (x0, EAVE + 0.06, z0), (0.0, apex, 0.0), 0.04, "city_paintwood_red", 5)
    lathe("Finial", [(0.08, apex - 0.1), (0.08, apex + 0.05), (0.03, apex + 0.25), (0.0, apex + 0.3)], "brass", 8)
    tube("VaneRod", (0.0, apex + 0.25, 0.0), (0.0, apex + 0.75, 0.0), 0.012, "steel_dk", 5)
    ob("VaneArrow", (0.05, apex + 0.6, 0.0), (0.28, 0.008, 0.008), "steel_dk")
    ob("VaneTail", (-0.2, apex + 0.6, 0.0), (0.06, 0.07, 0.004), "steel_dk")
    _hull("VaneCock", [(0.08, apex + 0.6, -0.004), (0.08, apex + 0.6, 0.004), (0.2, apex + 0.75, 0.0), (0.25, apex + 0.6, 0.0)], "steel_dk", False)
    # the king post: an octagonal column (vertex radius 0.36) with a base moulding and a capital,
    # a gig poster, and a lantern on an iron arm off its +X face
    KP = 0.36
    lathe("KingPost", [(KP + 0.06, 0.04), (KP + 0.06, 0.2), (KP, 0.26), (KP, 2.45), (KP + 0.05, 2.5), (KP + 0.05, EAVE + 0.03)], "paint_white", 8)  # flats face the axes
    ob("Poster", (0.0, 1.45, -KP * 0.924 - 0.003), (0.17, 0.24, 0.002), "paper")
    ob("PosterInk", (0.0, 1.58, -KP * 0.924 - 0.0055), (0.13, 0.045, 0.0015), "red")
    ob("PosterInk", (0.0, 1.38, -KP * 0.924 - 0.0055), (0.1, 0.02, 0.0015), "dark")
    for k in range(4):
        bolt("PosterTack", (-0.15 + 0.3 * (k % 2), 1.23 + 0.44 * (k // 2), -KP * 0.924 - 0.004), 0.006, "-z", "brass")
    tube("LanternArm", (KP * 0.924 - 0.02, 2.42, 0.0), (0.55, 2.42, 0.0), 0.014, "lantern", 6)
    tube("LanternStay", (KP * 0.924 - 0.02, 2.2, 0.0), (0.45, 2.42, 0.0), 0.01, "lantern", 6)
    tube("LanternChain", (0.55, 2.43, 0.0), (0.55, 2.33, 0.0), 0.008, "chain", 4)
    ob("LanternBody", (0.55, 2.2, 0.0), (0.1, 0.13, 0.1), "lantern")
    ob("LanternGlow", (0.55, 2.2, 0.0), (0.085, 0.1, 0.105), "lamp_glow")
    ob("LanternGlow", (0.55, 2.2, 0.0), (0.105, 0.1, 0.085), "lamp_glow")
    blob("WaspNest", ((P[2][0] + P[3][0]) / 2, EAVE - 0.22, (P[2][1] + P[3][1]) / 2), 0.1, "beige", 701, squash=1.2)
    for j in range(4):
        x, z = P[5]
        ob("Tag", (x + 0.057, 1.3 + j * 0.06, z), (0.002, 0.025, 0.04), "graffiti2" if j % 2 else "graffiti")
    for k in range(6):
        tuft("Weeds", (deck[k][0] * 1.03, 0.0, deck[k][1] * 1.03), 0.22, 710 + k)
    # collision: the six posts, the king post, the steep roof down to the valance's foot (the deck
    # is the floor's)
    kp = [(KP * math.cos(math.radians(22.5 + 45 * i)), KP * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]  # the lathe's vertices
    parts = [[(x, 0.0, z) for (x, z) in kp] + [(x, EAVE, z) for (x, z) in kp]]
    for (x, z) in P:
        parts.append(box_pts(x - 0.08, x + 0.08, 0.0, EAVE, z - 0.08, z + 0.08))
    parts.append([(x, EAVE - 0.16, z) for (x, z) in ro] + [(x * 0.99, EAVE - 0.45, z * 0.99) for (x, z) in ro] + [(0.0, apex, 0.0)])
    col_parts(parts)


def park_bin():
    """A park litter bin (0.6 x 0.95 m, clutter, walk-through like trash_can): a green-painted
    post-mounted basket of wooden slats in iron hoops, a black liner bag spilling over, a domed
    rain hood with a slot, a LITTER plate, a wasp on a lolly stick, a crushed can at the foot."""
    tube("Post", (0.0, 0.0, 0.0), (0.0, 0.3, 0.0), 0.04, "bin_green", 8)
    lathe("Basket", [(0.0, 0.3), (0.22, 0.3), (0.25, 0.78), (0.0, 0.78)], "bag_black", 10)
    for i in range(14):
        a = 2 * math.pi * i / 14
        x, z = math.cos(a), math.sin(a)
        tube("Slat", (0.225 * x, 0.3, 0.225 * z), (0.258 * x, 0.78, 0.258 * z), 0.022, "city_wood", 4)
    for y in (0.36, 0.72):
        r = 0.27 + (y - 0.3) * 0.06
        lathe("Hoop", [(r, y - 0.02), (r, y + 0.02)], "bin_green", 14)
    lathe("Hood", [(0.29, 0.8), (0.29, 0.84), (0.2, 0.92), (0.0, 0.95)], "bin_green", 14)
    ob("Slot", (0.0, 0.86, -0.255), (0.12, 0.035, 0.012), "dark", pitch=-30)
    ob("Plate", (0.0, 0.55, -0.285), (0.08, 0.035, 0.003), "white")
    ob("PlateInk", (0.0, 0.55, -0.2885), (0.06, 0.01, 0.0015), "dark")
    blob("BagLip", (0.12, 0.8, 0.2), 0.08, "bag_black", 731, squash=0.6)
    tube("LollyStick", (-0.12, 0.95, 0.1), (-0.18, 1.0, 0.16), 0.004, "beige", 4)
    lathe("Can", [(0.033, 0.0), (0.04, 0.03), (0.033, 0.06)], "can_red", 8, c=(0.22, -0.2))
    tuft("Weeds", (-0.1, 0.0, 0.15), 0.22, 732)


def bush():
    """A flowering park bush (1.6 x 1.3 m, soft foliage, walk-through): a few woody stems, a
    rounded mass of leaf lumps, pink and white blossom clusters picked out on the sunny side,
    fallen petals and a lost tennis ball under it."""
    for k in range(5):
        a = k * 1.25
        tube("Stem", (0.1 * math.cos(a), 0.0, 0.1 * math.sin(a)), (0.35 * math.cos(a), 0.45, 0.35 * math.sin(a)), 0.03, "bark", 5)
    leaves((0.0, 0.7, 0.0), 0.62, 741, n=9, squash=0.85)
    leaves((0.3, 0.55, -0.25), 0.42, 742, n=5, squash=0.85)
    leaves((-0.35, 0.5, 0.2), 0.4, 743, n=5, squash=0.85)
    rnd = random.Random(744)
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        ph = rnd.uniform(0.1, 1.0)
        r = 0.6
        c = (r * math.cos(a) * math.cos(ph), 0.72 + r * 0.8 * math.sin(ph), r * math.sin(a) * math.cos(ph))
        ball("BushBlossom", c, 0.05, "flower_pk" if i % 3 else "flower_w", 2, 6)
    for k in range(7):
        a = k * 0.9
        ob("Petal", (0.75 * math.cos(a), 0.017, 0.75 * math.sin(a)), (0.02, 0.003, 0.015), "flower_pk", yaw=a * 50)
    ball("TennisBall", (-0.6, 0.033, -0.45), 0.033, "flower_y", 3, 8)


# ------------------------------------------------------------------------------------------------
def _group(o):
    base = o.name.rsplit("_", 1)[0] if o.name.rsplit("_", 1)[-1].isdigit() else o.name
    if base in KEEP:
        return base
    if base.startswith(FOLIAGE):
        return "Foliage"
    if base.startswith(WATER):
        return "Water"
    return None


def _zf_by_dress(objs, group_of, **kw):
    """zf_resolve, except that the alternative dressings (DressA/B/C: only one is ever shown) are
    never set against each other: the rest with each dressing in turn."""
    dress = {}
    rest = []
    for o in objs:
        g = group_of(o) or ""
        (dress.setdefault(g, []) if g.startswith("Dress") else rest).append(o)
    if not dress:
        return zf_resolve(objs, passes=20, **kw)
    return sum(zf_resolve(rest + d, passes=20, **kw) for d in dress.values())


def finish_prop(name):
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    for o in vis:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
    zf_delete_ground_faces(vis)
    pushed = _zf_by_dress(vis, lambda o: _group(o))
    floats = float_report(name)
    smooth_pieces(vis)
    groups = {}
    for o in vis:
        groups.setdefault(_group(o) or ("SM_" + name), []).append(o)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    joined = []
    for g, objs in groups.items():
        with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=objs[0],
                                       selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
        o = objs[0]
        o.name = o.data.name = g
        joined.append(o)
    pushed += _zf_by_dress(joined, lambda o: o.name, split_materials=True)
    tris = 0
    for o in joined:
        if o.name not in KEEP or o.name.startswith("Dress"):  # BoardKit / TrafficSignal paint theirs
            flatten_colors(o)
        _box_uvs(o)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    # report the visual bounds (street_props_check: base on y 0, centered in XZ)
    pts = [o.matrix_world @ v.co for o in joined for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    # Blender (x, y, z) -> Godot (x, z, -y)
    gl = (lo[0], lo[2], -hi[1])
    gh = (hi[0], hi[2], -lo[1])
    blend = ROOT + "assets/source/street/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/street/%s.glb" % name, export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")
    mats = sum(len(o.data.materials) for o in joined)
    print("%s: %d tris, %d materials over %d meshes, %d z-fight pushes, %d floats; bounds %s .. %s size %s centre (%.3f, %.3f)"
          % (name, tris, mats, len(joined), pushed, len(floats or []), tuple(round(v, 3) for v in gl), tuple(round(v, 3) for v in gh),
             tuple(round(gh[i] - gl[i], 2) for i in range(3)), (gl[0] + gh[0]) / 2, (gl[2] + gh[2]) / 2))
    return tris


def build(name):
    start((0.0, 0.0, 0.0))
    if name not in PARK:  # the park kit (GPF) builds its own collision
        keep_collision(name)
    globals()[name]()
    return finish_prop(name)


def build_all():
    return {n: build(n) for n in PROPS}


def run(names):
    """Builds each named prop, printing only its float and summary lines (a failure prints the
    tail of its traceback and the run goes on)."""
    import io, contextlib, traceback
    for n in names:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                build(n)
        except Exception:
            print("FAIL", n, traceback.format_exc()[-600:])
        print("\n".join(l for l in buf.getvalue().splitlines() if "FLOAT" in l or "tris" in l))


def selfcheck(o, eps=0.005):
    """zfight_check's rule inside one joined mesh: faces of two different pieces (vertex islands),
    normals within 2 degrees, each on the other's plane within 5 mm, overlapping over 1 cm^2.
    (The pre-join pass misses pairs that only meet once pieces are merged, or a piece's facet
    lying on a lathe's facet.) Returns [(centre a, centre b, cm^2)]."""
    import collections
    me = o.data
    adj = collections.defaultdict(set)
    for p in me.polygons:
        for a in p.vertices:
            adj[a].update(p.vertices)
    isl, k = {}, 0
    for v in range(len(me.vertices)):
        if v in isl:
            continue
        st = [v]
        isl[v] = k
        while st:
            a = st.pop()
            for b in adj[a]:
                if b not in isl:
                    isl[b] = k
                    st.append(b)
        k += 1
    fs = [(p.normal.copy(), p.center.copy(), [me.vertices[v].co.copy() for v in p.vertices], isl[p.vertices[0]])
          for p in me.polygons if p.area > 1e-6]
    out = []
    for i in range(len(fs)):
        a = fs[i]
        for j in range(i + 1, len(fs)):
            b = fs[j]
            if a[3] == b[3] or a[0].dot(b[0]) < 0.9994:
                continue
            if abs(a[0].dot(b[1] - a[1])) > eps or abs(b[0].dot(a[1] - b[1])) > eps:
                continue
            ax = max(range(3), key=lambda q: abs(a[0][q]))
            u, w = [q for q in range(3) if q != ax]
            ov = _zf_overlap([(p[u], p[w]) for p in a[2]], [(p[u], p[w]) for p in b[2]])
            if ov > 1e-4:
                out.append((tuple(round(x, 3) for x in g2b_inv(a[1])), tuple(round(x, 3) for x in g2b_inv(b[1])), round(ov * 1e4, 1)))
    return out


def g2b_inv(v):
    return (v.x, v.z, -v.y)


def selfcheck_all(names=None):
    for n in names or PROPS:
        bpy.ops.wm.open_mainfile(filepath=ROOT + "assets/source/street/%s.blend" % n)
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.name.endswith("colonly"):
                r = selfcheck(o)
                if r:
                    print(n, o.name, len(r), r[:4])
