# Sign carriers (ruling R15): one small detailed prop per sign style, each saved as
# assets/source/buildings/signs/<style>.blend and exported to assets/models/buildings/signs/<style>.glb
# (imported with assets/models/street/street_post_import.gd: collision on L_WALL, mask 0, no_wallrun).
# Coordinates are the carrier's own Godot frame: origin at the mount point (ground for yard, mailbox,
# monument and pole; the wall / awning edge / roof edge for the others), readable side towards -Z,
# +Y up. The "Face" empty marks the printable face: its center, readable side its local -Z, text up
# its local +Y, size in its face_size custom property (glTF extras). Meshes named Paint* take the
# building's sign color in Godot. Only monument and pole carry collision (-convcol).
# Run each style with: exec(open(".../signs.py").read()); build_all()  (or one: build("pole")).
# (Q2 fix round: through kit.py, which runs lib.py, so the carriers reach the shared city
# materials -- the posts are real wood now. street_post_import.gd swaps city_* for the .tres.)
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/interior_py/kit.py")).read())
FRONT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))  # a face reading towards -Z


def tuft(base, c, h, seed):
    """Weeds, finer than lib.tuft's (Q2 fix round: its 3 x 8 cm blades read as chunky crystals):
    seven 1 x 3 cm blades spread round, the foot sunk 4 mm."""
    rnd = random.Random(seed)
    for i in range(7):
        a = i * 51.4 + rnd.uniform(-12, 12)
        hb = h * rnd.uniform(0.3, 0.55)
        obox(base, (c[0], c[1] + hb - 0.004, c[2]), (0.005, hb, 0.015), "weeds",
             yaw=a, roll=rnd.uniform(-22, 22), pivot=(c[0], c[1], c[2]))


def ribbon(base, pts, z, w, mkey):
    """A flat strip of width w along the polyline pts (x, y) in the plane z, facing -Z: one piece,
    so its joints never overlap themselves (a chain of boxes does, and the z-fight pass then
    pushes the boxes apart)."""
    name = _name(base)
    bm = bmesh.new()
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0.0)).normalized()
        n = Vector((-d.y, d.x, 0.0)) * (w * 0.5 * (1.0 - 0.5 * i / max(len(pts) - 1, 1)))  # tapering
        left.append(bm.verts.new(g2b((x + n.x, y + n.y, z))))
        right.append(bm.verts.new(g2b((x - n.x, y - n.y, z))))
    faces = [bm.faces.new((left[i], right[i], right[i + 1], left[i + 1])) for i in range(len(pts) - 1)]
    bm.normal_update()
    if faces and faces[0].normal.y < 0:  # Godot -Z is Blender +Y
        for f in faces:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mkey))
    o = bpy.data.objects.new(name, me)
    S["coll"].objects.link(o)
    return o


# ------------------------------------------------------------------------------------------------
def mailbox():
    """A chunky rural mailbox on a bent wooden post at the front path; the name on its -X side."""
    # Post: a sunk footing, the lower post plumb, the upper post bent over a few degrees.
    blob("Footing", (0.0, 0.0, 0.0), 0.22, "concrete", 1, squash=0.3)
    obox("Post", (0.0, 0.32, 0.0), (0.065, 0.32, 0.065), "city_oak")
    obox("Post", (0.0, 0.8, 0.0), (0.065, 0.18, 0.065), "city_oak", roll=-5.0, pitch=3.0, pivot=(0.0, 0.62, 0.0))
    # house number tiles nailed down the post's front, a reflector disc above them
    for k, c in enumerate(("brass", "brass", "brass")):
        obox("NumberTile", (0.0, 0.55 - k * 0.09, -0.072), (0.03, 0.038, 0.006), c)
        obox("NumberInk", (0.0, 0.55 - k * 0.09, -0.0855), (0.012, 0.025, 0.0015), "dark")
    tube("Reflector", (0.0, 0.7, -0.066), (0.0, 0.7, -0.08), 0.03, "flag", 8)
    obox("PostCrack", (0.068, 0.45, 0.0), (0.004, 0.12, 0.02), "wood_dk")
    # Support plank and two diagonal braces under the box.
    top = 0.98
    obox("Plank", (0.03, top - 0.03, 0.0), (0.16, 0.03, 0.5), "city_oak", roll=-5.0, pivot=(0.0, top, 0.0))
    for s in (-1, 1):
        tube("Brace", (0.0, 0.72, 0.0), (0.04, top - 0.06, s * 0.34), 0.022, "city_walnut", 6)
    # The box: a flat-sided body with an arched top, its door at -Z, slightly sagging (roll).
    L, W, HW = 0.5, 0.21, 0.30  # half length (z), half width (x), straight side height
    pts = []
    for z in (-L, L):
        pts += [(-W, top, z), (W, top, z)]
        for i in range(9):
            t = math.pi * i / 8
            pts.append((W * math.cos(t), top + HW + W * math.sin(t), z))
    R = _rot(roll=-4.0)
    pv = Vector((0.0, top, 0.0))
    body = [tuple(pv + R @ (Vector(p) - pv)) for p in pts]
    _hull("PaintBody", body, "paint", False)
    # Rust and peeled paint on the body, a dent on the arch.
    obox("Rust", (0.11, top + 0.08, 0.40), (0.105, 0.05, 0.085), "rust", roll=-4.0, pivot=(0.0, top, 0.0))
    obox("Peel", (0.214, top + 0.14, -0.25), (0.004, 0.06, 0.12), "peel", roll=-4.0, pivot=(0.0, top, 0.0))
    obox("Peel", (0.214, top + 0.08, 0.0), (0.004, 0.04, 0.07), "peel", roll=-4.0, pivot=(0.0, top, 0.0))
    ball("Dent", (0.06, top + HW + 0.2, 0.1), 0.05, "rust")
    # The door: hinged at the bottom, hanging open, with a latch tab; the dark inside.
    obox("Inside", (0.0, top + 0.25, -L + 0.01), (W - 0.02, 0.22, 0.01), "dark", roll=-4.0, pivot=(0.0, top, 0.0))
    obox("PaintDoor", (0.0, top + 0.24, -L - 0.02), (W + 0.01, 0.24, 0.012), "paint", pitch=-38.0, pivot=(0.0, top + 0.01, -L - 0.01))
    obox("Latch", (0.0, top + 0.47, -L - 0.04), (0.04, 0.03, 0.012), "steel", pitch=-38.0, pivot=(0.0, top + 0.01, -L - 0.01))
    # The red flag on the +X side (raised), on a pivot bolt.
    ball("FlagBolt", (W + 0.02, top + 0.2, 0.25), 0.025, "steel")
    obox("FlagArm", (W + 0.035, top + 0.38, 0.25), (0.012, 0.2, 0.025), "flag", roll=-8.0, pivot=(W + 0.035, top + 0.2, 0.25))
    obox("Flag", (W + 0.035, top + 0.56, 0.18), (0.012, 0.07, 0.09), "flag", roll=-8.0, pivot=(W + 0.035, top + 0.2, 0.25))
    # Weeds round the foot, a newspaper nobody picked up.
    tuft("Weeds", (0.12, 0.0, 0.1), 0.35, 2)
    tuft("Weeds", (-0.15, 0.0, -0.12), 0.28, 3)
    obox("Newspaper", (0.25, 0.03, -0.3), (0.12, 0.03, 0.06), "white", yaw=30.0)
    # The name: on the -X side of the body, readable from -X (Q1: the door, local -Z, faces the
    # road now, so the side that faced the street before, house_north's +Z, is local -X).
    fx = -W - 0.004
    cR = _rot(roll=-4.0)
    c = Vector((fx, top + 0.15, 0.0))
    c = tuple(pv + cR @ (c - pv))
    gz = tuple(cR @ Vector((1, 0, 0)))
    gy = tuple(cR @ Vector((0, 1, 0)))
    gx = tuple(Vector(gy).cross(Vector(gz)))
    face(c, gx, gy, gz, 0.9, 0.24)


# ------------------------------------------------------------------------------------------------
def yard():
    """A realtor's yard sign: a leaning white post with a crossbar, the board hanging crooked."""
    lean = 5.0  # the post was knocked: everything above ground leans
    pv = (0.0, 0.0, 0.0)
    blob("Dirt", (0.0, 0.0, 0.0), 0.2, "dirt", 4, squash=0.25)
    obox("Post", (0.0, 0.95, 0.0), (0.05, 0.95, 0.05), "city_paintwood", roll=-lean, pivot=pv)
    obox("PostCap", (0.0, 1.93, 0.0), (0.07, 0.03, 0.07), "city_paintwood", roll=-lean, pivot=pv)
    obox("PostDirt", (0.0, 0.12, 0.0), (0.062, 0.12, 0.062), "dirt", roll=-lean, pivot=pv)  # 1.2 cm proud (Q2: 2 mm chased the post)
    obox("PeelPost", (0.051, 1.2, 0.0), (0.003, 0.15, 0.03), "city_oak", roll=-lean, pivot=pv)
    # Crossbar out along +X, its end a little lower (sagging), a brace in the corner.
    obox("Crossbar", (0.62, 1.8, 0.0), (0.62, 0.035, 0.035), "city_paintwood", roll=-lean - 2.0, pivot=pv)
    tube("Brace", tuple(_rot(roll=-lean) @ Vector((0.0, 1.5, 0.0))), tuple(_rot(roll=-lean) @ Vector((0.3, 1.78, 0.0))), 0.018, "city_paintwood", 6)
    end = _rot(roll=-lean - 2.0) @ Vector((1.2, 1.8, 0.0))
    ball("Finial", tuple(end), 0.045, "white")
    # Two hooks: the inner one holds, the outer one has slipped, so the board hangs crooked.
    hooks = [_rot(roll=-lean - 2.0) @ Vector((x, 1.765, 0.0)) for x in (0.25, 1.05)]
    tube("Hook", tuple(hooks[0]), tuple(hooks[0] + Vector((0, -0.14, 0))), 0.012, "steel", 6)
    tube("Hook", tuple(hooks[1]), tuple(hooks[1] + Vector((0, -0.24, 0))), 0.012, "steel", 6)
    bc = Vector(((hooks[0].x + hooks[1].x) * 0.5, hooks[0].y - 0.14 - 0.4, 0.0))
    tilt = -7.0
    obox("PaintBoard", tuple(bc), (0.55, 0.36, 0.015), "paint", roll=tilt)
    obox("BoardTrim", tuple(bc + Vector((0, 0, 0.012))), (0.57, 0.38, 0.01), "white", roll=tilt)
    obox("Peel", tuple(bc + _rot(roll=tilt) @ Vector((0.42, -0.28, -0.017))), (0.08, 0.05, 0.002), "peel", roll=tilt + 10.0)
    obox("Peel", tuple(bc + _rot(roll=tilt) @ Vector((-0.46, 0.27, -0.017))), (0.05, 0.04, 0.002), "peel", roll=tilt - 15.0)
    # A rider plate on the crossbar (its letters long gone) and a flyer box on the post.
    obox("Rider", tuple(_rot(roll=-lean - 2.0) @ Vector((0.65, 1.95, 0.0))), (0.3, 0.1, 0.012), "white", roll=-lean - 2.0)
    obox("FlyerBox", tuple(_rot(roll=-lean) @ Vector((0.0, 0.9, -0.09))), (0.11, 0.14, 0.04), "steel_dk", roll=-lean)
    obox("Flyers", tuple(_rot(roll=-lean) @ Vector((0.0, 1.0, -0.1))), (0.09, 0.03, 0.03), "white", roll=-lean + 12.0)
    tuft("Weeds", (0.12, 0.0, 0.08), 0.3, 5)
    tuft("Weeds", (-0.1, 0.0, -0.06), 0.25, 6)
    R = _rot(roll=tilt)
    face(tuple(bc + Vector((0, 0, -0.018))), tuple(R @ Vector((1, 0, 0))), tuple(R @ Vector((0, 1, 0))), (0, 0, 1), 0.98, 0.6)


# ------------------------------------------------------------------------------------------------
def monument():
    """A brick monument sign on a lawn: plinth, two capped pillars, a framed panel between them."""
    # Collision: the plinth, the two pillars, the panel (convex pieces, L_WALL in Godot).
    box("Plinth", -1.6, 1.6, 0.0, 0.45, -0.3, 0.3, "brick", collide=True)
    for s in (-1, 1):
        x0, x1 = (1.05, 1.6) if s > 0 else (-1.6, -1.05)
        box("Pillar", x0, x1, 0.45, 1.85, -0.3, 0.3, "brick", collide=True)
    box("PaintPanel", -1.05, 1.05, 0.55, 1.55, -0.12, 0.12, "paint", collide=True)
    # Brick courses on the plinth and pillars (thin mortar lines, staggered head joints).
    for i in range(1, 5):
        y = i * 0.1
        box("Mortar", -1.61, 1.61, y - 0.008, y + 0.008, -0.31, 0.31, "mortar", collide=False)  # 1 cm proud (Q2: 5 mm chased)
    for s in (-1, 1):
        x0, x1 = (1.05, 1.6) if s > 0 else (-1.6, -1.05)
        for i in range(14):
            y = 0.45 + (i + 1) * 0.1
            box("Mortar", x0 - 0.01, x1 + 0.01, y - 0.008, y + 0.008, -0.31, 0.31, "mortar", collide=False)
            jx = (x0 + x1) * 0.5 + (0.1 if i % 2 else -0.1)
            box("Mortar", jx - 0.008, jx + 0.008, y - 0.092, y - 0.008, -0.31, -0.29, "mortar", collide=False)
    # A few bricks gone dark or missing, mortar crumbling.
    for (x, y) in ((1.3, 0.85), (-1.4, 1.35), (0.6, 0.25), (-0.4, 0.15)):
        box("BrickDark", x - 0.1, x + 0.1, y - 0.045, y + 0.045, -0.317, -0.29, "brick_dk", collide=False)
    blob("Rubble", (1.75, 0.0, -0.2), 0.12, "brick", 7, squash=0.6)
    blob("Rubble", (1.62, 0.0, -0.42), 0.07, "brick_dk", 8, squash=0.6)
    # Pyramid stone caps (solid, ~54 deg: too steep to stand on, so no perch: ruling R16); the left
    # one has its ball finial, the right one only a stub, its ball fallen on the lawn.
    for cx in (-1.325, 1.325):
        hull("Cap", [(cx + dx, 1.85, dz) for dx in (-0.36, 0.36) for dz in (-0.39, 0.39)] + [(cx, 2.33, 0.0)], "stone", collide=True)
        obox("CapCrack", (cx + 0.12, 2.0, -0.2), (0.012, 0.1, 0.004), "dark", roll=-35.0, pitch=-40.0)
    ball("Finial", (-1.325, 2.42, 0.0), 0.12, "stone")
    obox("FinialStub", (1.325, 2.35, 0.0), (0.06, 0.04, 0.06), "stone_dk")
    ball("FinialFallen", (1.95, 0.12, -0.55), 0.12, "stone")
    # The panel's frame (raised moulding) and a coping stone over it, cracked in two.
    # (Q2: the frame was flush with the panel's back, top, bottom and ends -- four chases; it now
    # runs 1 cm past back, top and bottom, and stops 1.5 cm short of its ends.)
    box("Frame", -1.035, 1.035, 1.47, 1.56, -0.16, 0.13, "stone", collide=False)
    box("Frame", -1.035, 1.035, 0.54, 0.63, -0.16, 0.13, "stone", collide=False)
    box("Frame", -1.035, -0.97, 0.63, 1.47, -0.16, 0.13, "stone", collide=False)
    box("Frame", 0.97, 1.035, 0.63, 1.47, -0.16, 0.13, "stone", collide=False)
    # The coping over the panel is pitched (solid, ~52 deg, no perch), cracked across with a step.
    hull("Coping", [(x, 1.55, dz) for x in (-1.05, 0.02) for dz in (-0.18, 0.18)] + [(x, 1.78, 0.0) for x in (-1.05, 0.02)], "stone", collide=True)
    hull("Coping", [(x, 1.53, dz) for x in (0.02, 1.05) for dz in (-0.18, 0.18)] + [(x, 1.76, 0.0) for x in (0.02, 1.05)], "stone", collide=True)
    # Bird droppings down the panel's frame (a pigeon's favorite: short, they stop above the text
    # box -- a peel patch and longer streaks crossed the letters), a vine up the left pillar, weeds.
    for (x, l) in ((-0.3, 0.06), (0.15, 0.08), (0.7, 0.05)):
        box("Dropping", x - 0.02, x + 0.02, 1.47 - l, 1.47, -0.165, -0.16, "dropping", collide=False)
    for i in range(7):
        y = 0.2 + i * 0.24
        obox("Vine", (-1.55 + 0.05 * math.sin(i), y, -0.32), (0.03, 0.14, 0.012), "moss", roll=25.0 * math.sin(i * 1.7))
        ball("Leaf", (-1.5 + 0.08 * math.cos(i * 2.1), y + 0.08, -0.33), 0.05, "weeds", 2, 6)
    for (x, z, sd) in ((-1.2, -0.42, 9), (0.3, -0.4, 10), (1.3, -0.4, 11), (-0.6, 0.4, 12)):
        tuft("Weeds", (x, 0.0, z), 0.3, sd)
    face((0.0, 1.05, -0.165), *FRONT, 1.86, 0.78)


# ------------------------------------------------------------------------------------------------
def pole():
    """A roadside pole sign: a cracked footing, a slightly bent steel pole, a lit cabinet sign with
    a bulb row, and a letter board under it with a missing letter tile."""
    # Collision: the footing, the pole, the cabinet.
    hull("Footing", cyl_pts(0.0, 0.0, 0.38, 0.0, 0.35, 12), "concrete", collide=True)
    hull("Pole", cyl_pts(0.0, 0.0, 0.14, 0.35, 6.2, 10), "steel", collide=True)
    # The cabinet's collision takes its pitched hood: the top is too steep to stand on (no perch).
    hull("Cabinet", [(x, y, z) for x in (-1.55, 1.55) for (y, z) in ((4.5, -0.24), (4.5, 0.24), (6.05, -0.24), (6.05, 0.24), (6.42, 0.0))], "steel_dk", collide=True)
    # The footing cracked, a chunk broken off; rust bands and a bent upper section of pole.
    obox("FootingChunk", (0.33, 0.12, -0.25), (0.1, 0.1, 0.08), "concrete", yaw=30.0, roll=20.0)
    obox("Crack", (0.0, 0.2, -0.381), (0.01, 0.15, 0.004), "dark", roll=10.0)
    for y in (0.7, 2.1, 3.6):
        hull("RustBand", cyl_pts(0.0, 0.0, 0.147, y, y + 0.12, 10), "rust", collide=False)
    tube("PoleBent", (0.0, 6.1, 0.0), (0.08, 6.7, 0.02), 0.13, "steel", 10)
    obox("PoleCap", (0.09, 6.74, 0.02), (0.16, 0.03, 0.16), "steel_dk")
    # Cabinet: a painted face panel, a frame round it, a back, top cap, side brackets to the pole.
    box("PaintFace", -1.35, 1.35, 4.6, 5.95, -0.255, -0.24, "paint", collide=False)
    box("PaintBack", -1.35, 1.35, 4.6, 5.95, 0.24, 0.255, "paint", collide=False)
    for (x0, x1, y0, y1) in ((-1.5, 1.5, 6.0, 6.1), (-1.5, 1.5, 4.45, 4.55), (-1.5, -1.38, 4.55, 6.0), (1.38, 1.5, 4.55, 6.0)):
        box("Frame", x0, x1, y0, y1, -0.28, 0.28, "white", collide=False)
    hull("PaintHood", [(x, y, z) for x in (-1.58, 1.58) for (y, z) in ((6.05, -0.33), (6.05, 0.33), (6.1, -0.33), (6.1, 0.33), (6.45, 0.0))], "paint", collide=False)
    for s in (-1, 1):
        tube("Strut", (0.0, 3.7, 0.0), (s * 1.1, 4.45, 0.0), 0.04, "steel", 6)
    # Bulbs along the hood's front slope, one smashed (dark) and one missing (just the socket).
    for i in range(9):
        x = -1.2 + i * 0.3
        box("Socket", x - 0.03, x + 0.03, 6.2, 6.25, -0.2, -0.14, "steel_dk", collide=False)
        if i == 6:
            continue
        ball("Bulb", (x, 6.29, -0.19), 0.06, "dark" if i == 2 else "bulb")
    # Peeling paint and rust weeping from the frame's bottom corners.
    obox("Peel", (0.95, 5.75, -0.258), (0.22, 0.09, 0.002), "peel", roll=8.0)
    box("RustStreak", -1.36, -1.3, 4.3, 4.55, -0.29, -0.27, "rust", collide=False)
    box("RustStreak", 1.3, 1.36, 4.35, 4.55, -0.29, -0.27, "rust", collide=False)
    # Pigeons' work on the cap, a nest in the bent top.
    for x in (-0.9, -0.2, 0.5, 1.2):
        obox("Dropping", (x + 0.12, 6.17, -0.26), (0.05, 0.005, 0.05), "dropping", pitch=-49.0)
        box("Dropping", x - 0.015, x + 0.015, 5.9, 6.1, -0.285, -0.28, "dropping", collide=False)
    blob("Nest", (0.12, 6.79, 0.02), 0.18, "wood_dk", 13, squash=0.35)  # in the cap (Q1: 3.5 cm over it)
    # The letter board under the cabinet: a frame of rails with blank tiles, one slot empty and its
    # tile dangling by a corner.
    box("BoardBack", -1.2, 1.2, 3.75, 4.3, -0.04, 0.04, "white", collide=False)
    for y in (3.75, 4.02, 4.3):
        box("Rail", -1.25, 1.25, y - 0.015, y + 0.015, -0.07, 0.04, "steel_dk", collide=False)
    for i in range(10):
        x = -1.08 + i * 0.24
        if i == 6:
            obox("TileFallen", (x + 0.06, 3.62, -0.07), (0.09, 0.11, 0.008), "black", roll=38.0, pivot=(x - 0.09, 3.75, -0.07))
            continue
        y = 4.16 if i % 2 else 3.89
        box("Tile", x - 0.09, x + 0.09, y - 0.11, y + 0.11, -0.06, -0.045, "black", collide=False)
    # Q2 fix round: the cable conduit up the pole into the cabinet, a handhole, a ballast box
    # under the cabinet, bolts round the footing, a flyer stapled on.
    tube("Conduit", (0.0, 0.35, 0.165), (0.0, 4.5, 0.165), 0.025, "steel_dk", 6)
    for y in (1.0, 2.0, 3.0, 4.0):
        obox("ConduitStrap", (0.0, y, 0.15), (0.05, 0.015, 0.035), "steel")
    obox("Handhole", (0.0, 1.1, -0.15), (0.06, 0.1, 0.012), "steel_dk")
    for y in (1.02, 1.18):
        obox("HandholeScrew", (0.0, y, -0.165), (0.012, 0.012, 0.004), "steel")
    obox("Ballast", (0.0, 4.38, 0.15), (0.16, 0.1, 0.08), "steel_dk")
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        tube("FootBolt", (0.3 * math.cos(a), 0.34, 0.3 * math.sin(a)), (0.3 * math.cos(a), 0.375, 0.3 * math.sin(a)), 0.018, "steel_dk", 6)
    obox("Flyer", (0.0, 1.6, -0.152), (0.08, 0.11, 0.003), "paper", roll=4.0)
    tuft("Weeds", (0.3, 0.35, 0.2), 0.3, 14)
    tuft("Weeds", (-0.4, 0.0, -0.3), 0.35, 15)
    face((0.0, 5.275, -0.262), *FRONT, 2.6, 1.25)


# ------------------------------------------------------------------------------------------------
def wall():
    """A carved stone panel on a facade: moulded frame, a cornice with dentils, corbels under it,
    a chipped corner, a crack, moss and pigeon streaks. Origin on the wall, panel out to -Z."""
    W, H, D = 3.3, 0.75, 0.2  # half width, half height, depth
    box("Panel", -W, W, -H, H, -D, 0.0, "stone", collide=False)
    # Raised frame round the recessed field (the face).
    t = 0.14
    for (x0, x1, y0, y1) in ((-W, W, H - t, H), (-W, W, -H, -H + t), (-W, -W + t, -H + t, H - t), (W - t, W - 0.5, -H + t, H - t)):
        # (V2: in the panel's own flat stone, lit face-on like the field, the border never read --
        # the bottom one least, whose underside the ground cull had taken too: a darker stone.)
        box("Frame", x0, x1, y0, y1, -D - 0.07, -D, "stone_dk", collide=False)
    # The top-right corner chipped off: the frame stops short there, a chunk lies on the corbel.
    box("Frame", W - t, W, -H + t, H - 0.45, -D - 0.07, -D, "stone_dk", collide=False)
    obox("Chip", (W - 0.1, H - 0.18, -D - 0.04), (0.1, 0.16, 0.05), "stone_dk", roll=25.0)
    # Cornice: two stepped courses wider than the panel, dentils under the lower one.
    box("Cornice", -W - 0.12, W + 0.12, H, H + 0.1, -D - 0.12, 0.0, "stone", collide=False)
    box("Cornice", -W - 0.22, W + 0.22, H + 0.1, H + 0.2, -D - 0.2, 0.0, "stone", collide=False)
    for i in range(23):
        x = -W + 0.05 + i * 0.3
        if i == 15:
            continue  # one dentil fallen out
        box("Dentil", x - 0.06, x + 0.06, H - 0.07, H, -D - 0.11, -D - 0.07, "stone_dk", collide=False)
    # Corbels under each end.
    for s in (-1, 1):
        x = s * (W - 0.25)
        hull("Corbel", [(x + dx, y, z) for dx in (-0.16, 0.16) for (y, z) in ((-H, 0.0), (-H, -D - 0.16), (-H - 0.45, 0.0), (-H - 0.12, -D - 0.12))], "stone_dk", collide=False)
    # Crack across the face, moss from the cornice, pigeon streaks.
    # (Q2: the crack was three loose dashes out in the field, next to the name, which read as a
    # stray diagonal line; it is now one jagged crack running from the chipped corner down the
    # field's edge, a dark core on a pale broken lip.)
    crack = [(W - 0.12, H - 0.33), (W - 0.24, H - 0.45), (W - 0.2, H - 0.58), (W - 0.33, H - 0.72),
             (W - 0.3, H - 0.88), (W - 0.42, H - 1.02), (W - 0.38, H - 1.16), (W - 0.5, -H + t)]
    ribbon("CrackLip", [(x + 0.006, y - 0.006) for (x, y) in crack], -D - 0.008, 0.03, "stone")
    ribbon("Crack", crack, -D - 0.015, 0.013, "dark")
    for i in range(6):
        x = -W + 0.15 + i * 0.13
        obox("Moss", (x, H - 0.1 - 0.06 * (i % 3), -D - 0.075), (0.07, 0.12 + 0.05 * (i % 2), 0.01), "moss", roll=8.0 * (i - 3))
    # Q2 fix round: iron anchor rosettes pinning the panel to the facade, lime stains under the
    # cornice ends.
    for (ax, ay) in ((-W + 0.07, H - 0.07), (-W + 0.07, -H + 0.07), (W - 0.07, -H + 0.07)):
        tube("Anchor", (ax, ay, -D - 0.07), (ax, ay, -D - 0.1), 0.035, "rust", 8)
        ball("AnchorNut", (ax, ay, -D - 0.105), 0.018, "steel_dk", 2, 6)
    for x in (-W - 0.1, W + 0.1):
        box("LimeStain", x - 0.05, x + 0.05, -H - 0.3, H, -0.0095, -0.0065, "dropping", collide=False)
    for x in (-1.4, -0.3, 0.9, 2.3):
        box("Dropping", x - 0.025, x + 0.025, H - 0.5, H - 0.14, -D - 0.075, -D - 0.07, "dropping", collide=False)
        box("Dropping", x - 0.06, x + 0.06, H + 0.2, H + 0.21, -D - 0.2, -D - 0.08, "dropping", collide=False)
    # Two gooseneck lamps off the cornice top, reaching 1.4 m out and aiming back down at the face
    # (Q1: the building's sign spots stood 0.6 m under the panel on nothing and grazed it at 64 deg,
    # which the clustered renderer draws as stepped bands). A spot set in each LampGlass, aimed at
    # (x, -0.1, -D), meets the face at 46 deg.
    for x in (-1.65, 1.65):
        box("LampPlate", x - 0.08, x + 0.08, H + 0.2, H + 0.23, -0.35, -0.15, "steel_dk", collide=False)
        tube("LampArm", (x, H + 0.23, -0.25), (x, H + 0.45, -0.7), 0.025, "steel_dk", 6)
        tube("LampArm", (x, H + 0.45, -0.7), (x, H + 0.42, -1.3), 0.025, "steel_dk", 6)
        obox("Lamp", (x, H + 0.36, -1.36), (0.11, 0.1, 0.12), "steel_dk", pitch=-45.0)
        obox("LampGlass", (x, H + 0.282, -1.282), (0.08, 0.01, 0.08), "bulb", pitch=-45.0)  # on the head's mouth
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * (W - t) - 0.1, 2 * (H - t) - 0.06)


# ------------------------------------------------------------------------------------------------
def panel():
    """A modern light box on a facade: a painted tray in a steel rim, two neon tubes round it (the
    outer one broken at a corner), stepped square corners, stand-offs and a conduit behind.
    Origin on the wall, face out to -Z."""
    W, H, D = 2.9, 0.56, 0.2  # half width, half height, depth
    for x in (-2.2, 0.0, 2.2):
        for y in (-0.3, 0.3):
            tube("StandOff", (x, y, 0.0), (x, y, -0.08), 0.035, "steel", 8)
    box("PaintTray", -W, W, -H, H, -D, -0.07, "paint", collide=False)
    for (x0, x1, y0, y1) in ((-W - 0.05, W + 0.05, H, H + 0.05), (-W - 0.05, W + 0.05, -H - 0.05, -H), (-W - 0.05, -W, -H, H), (W, W + 0.05, -H, H)):
        box("Rim", x0, x1, y0, y1, -D - 0.06, -0.07, "steel_dk", collide=False)
    # The tubes stand off the tray on clips; the outer one ends short of the corner it lost.
    for (i, mk, gap) in ((0.09, "neon_pink", 0.5), (0.17, "neon_cyan", 0.0)):
        (x, y, z) = (W - i, H - i, -D - 0.035)
        for (a, b) in (((-x + 0.02, y), (x - 0.02 - gap, y)), ((-x + 0.02, -y), (x - 0.02, -y)), ((-x, -y + 0.02), (-x, y - 0.02)), ((x, -y + 0.02), (x, y - 0.02 - 0.5 * gap))):
            tube("Neon", (a[0], a[1], z), (b[0], b[1], z), 0.016, mk, 8)
        for k in range(-2, 3):
            for s in (-1, 1):
                box("NeonClip", k * 1.2 - 0.012, k * 1.2 + 0.012, s * y - 0.022, s * y + 0.022, -D - 0.018, -D, "chrome", collide=False)
        for s in (-1, 1):
            box("NeonClip", s * x - 0.022, s * x + 0.022, -0.012, 0.012, -D - 0.018, -D, "chrome", collide=False)
    tube("Conduit", (W - 0.4, H + 0.02, -0.04), (W - 0.4, H + 0.3, -0.04), 0.02, "steel", 6)
    box("Transformer", W - 0.62, W - 0.18, -H - 0.2, -H - 0.04, -0.16, 0.0, "steel_dk", collide=False)
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * (W - 0.26), 2 * (H - 0.24))


# ------------------------------------------------------------------------------------------------
def blade():
    """A vertical neon blade sign on a front corner: a painted box out from the wall on two arms,
    neon tubes round its -X face (one run broken and dangling), a bulb chevron on top. The face
    reads up the blade, towards -X. Origin on the wall at the blade's mid height."""
    X0, X1 = -0.18, 0.18   # thickness
    Z0, Z1 = -1.45, -0.35  # out from the wall
    Y0, Y1 = -2.5, 2.5
    box("PaintBlade", X0, X1, Y0, Y1, Z0, Z1, "paint", collide=False)
    box("Trim", X0 - 0.02, X1 + 0.02, Y1, Y1 + 0.08, Z0 - 0.02, Z1 + 0.02, "steel_dk", collide=False)
    box("Trim", X0 - 0.02, X1 + 0.02, Y0 - 0.08, Y0, Z0 - 0.02, Z1 + 0.02, "steel_dk", collide=False)
    box("Trim", X0 - 0.02, X1 + 0.02, Y0, Y1, Z0 - 0.06, Z0, "steel_dk", collide=False)
    # Wall plate and two arms with diagonal braces, bolts.
    box("WallPlate", -0.25, 0.25, Y0 + 0.3, Y1 - 0.3, -0.06, 0.0, "steel_dk", collide=False)
    for y in (Y1 - 0.5, Y0 + 0.5):
        box("Arm", -0.05, 0.05, y - 0.05, y + 0.05, Z1, -0.06, "steel", collide=False)
        tube("ArmBrace", (0.0, y - 0.45 * (1 if y > 0 else -1), -0.06), (0.0, y, Z1), 0.025, "steel", 6)
        for dx in (-0.15, 0.15):
            ball("Bolt", (dx, y, -0.07), 0.03, "steel")
    # Neon: an outer run (pink) and an inner run (cyan) round the -X face, on stand-off clips.
    x = X0 - 0.06
    o = [(Y1 - 0.12, Z1 - 0.1), (Y1 - 0.12, Z0 + 0.1), (Y0 + 0.12, Z0 + 0.1), (Y0 + 0.12, Z1 - 0.1)]
    for i in range(4):
        (ya, za), (yb, zb) = o[i], o[(i + 1) % 4]
        if i == 2:
            # The bottom run is broken: half of it hangs from its last clip.
            tube("Neon", (x, ya, za), (x, ya, (za + zb) * 0.5 - 0.05), 0.035, "neon_pink")
            tube("NeonBroken", (x, ya, (za + zb) * 0.5 + 0.1), (x - 0.05, ya - 0.45, zb + 0.05), 0.035, "dark")
            continue
        tube("Neon", (x, ya, za), (x, yb, zb), 0.035, "neon_pink")
    inner = [(Y1 - 0.24, Z1 - 0.2), (Y1 - 0.24, Z0 + 0.2), (Y0 + 0.24, Z0 + 0.2), (Y0 + 0.24, Z1 - 0.2)]
    for i in range(4):
        (ya, za), (yb, zb) = inner[i], inner[(i + 1) % 4]
        tube("NeonInner", (x + 0.01, ya, za), (x + 0.01, yb, zb), 0.025, "neon_cyan")
    for y in (Y1 - 0.12, Y0 + 0.12, 1.2, -1.2):
        for z in (Z1 - 0.1, Z0 + 0.1):
            box("Clip", X0 - 0.06, X0, y - 0.03, y + 0.03, z - 0.02, z + 0.02, "steel_dk", collide=False)
    # A chevron on top, pointing out at the street, ringed with bulbs (two dead).
    hull("PaintChevron", [(dx, y, z) for dx in (-0.12, 0.12) for (y, z) in ((Y1 + 0.08, Z1), (Y1 + 0.08, Z0 - 0.3), (Y1 + 0.75, Z1 - 0.35))], "paint", collide=False)
    for i in range(5):
        t = i / 4.0
        ball("Bulb", (-0.15, Y1 + 0.12 + 0.55 * t, Z0 - 0.25 + 0.8 * t), 0.05, "dark" if i in (1, 4) else "bulb")
    # Q2 fix round: the neon transformer in a box on the wall plate, its conduit to the blade.
    box("Transformer", -0.2, 0.2, -0.45, 0.05, -0.2, -0.06, "steel_dk", collide=False)
    box("TransformerLid", -0.21, 0.21, 0.05, 0.08, -0.21, -0.06, "steel", collide=False)
    box("Vent", -0.12, 0.12, -0.3, -0.1, -0.207, -0.2, "black", collide=False)
    tube("Conduit", (0.0, -0.45, -0.13), (0.0, -0.45, Z1), 0.02, "steel", 6)
    # Grime streaks and wires dangling from the underside.
    for z in (-0.6, -1.1):
        box("Grime", X0 - 0.004, X0, Y0, Y0 + 0.7, z - 0.03, z + 0.03, "dark", collide=False)
    tube("Wire", (0.0, Y0 - 0.08, -0.9), (0.06, Y0 - 0.6, -0.8), 0.012, "black", 5)
    tube("Wire", (0.05, Y0 - 0.08, -1.1), (-0.02, Y0 - 0.45, -1.2), 0.012, "black", 5)
    # The face: on -X, text running up the blade (text up towards -Z, away from the wall).
    face((X0 - 0.004, 0.0, (Z0 + Z1) * 0.5), (0, -1, 0), (0, 0, -1), (1, 0, 0), 4.4, 0.82)


# ------------------------------------------------------------------------------------------------
def awning():
    """A store fascia on an awning's front edge: a painted board with trim, a striped scalloped
    valance under it (torn, one scallop dangling), brackets back to the awning, a sagging end.
    Origin at the awning's front edge, at its underside; the board stands out at -Z."""
    W = 4.2
    box("PaintBoard", -W, W, -0.32, 0.55, -0.1, -0.02, "paint", collide=False)
    box("Trim", -W - 0.04, W + 0.04, 0.55, 0.62, -0.13, -0.02, "white", collide=False)
    box("Trim", -W - 0.04, W + 0.04, -0.38, -0.32, -0.13, -0.02, "white", collide=False)
    for s in (-1, 1):
        box("Trim", s * W - 0.04, s * W + 0.04, -0.32, 0.55, -0.13, -0.02, "white", collide=False)
        box("Bracket", s * (W - 0.4) - 0.04, s * (W - 0.4) + 0.04, 0.0, 0.05, -0.02, 0.5, "steel_dk", collide=False)
    # Valance: alternating stripes, scalloped, below the board.
    n = 20
    for i in range(n):
        x0 = -W + i * (2 * W / n)
        x1 = x0 + 2 * W / n
        if i in (4, 13):
            continue  # torn off
        key = "paint" if i % 2 == 0 else "fabric"
        name = "PaintStripe" if i % 2 == 0 else "Stripe"
        pts = []
        xm = (x0 + x1) * 0.5
        for k in range(7):
            t = math.pi * k / 6
            pts.append((xm + (x1 - x0) * 0.5 * math.cos(t), -0.62 - 0.12 * math.sin(t), -0.07))
        pts += [(x0, -0.38, -0.07), (x1, -0.38, -0.07)]
        pts = pts + [(p[0], p[1], p[2] - 0.02) for p in pts]
        if i % 2 == 0:
            pts = [(p[0], p[1], p[2] + 0.01) for p in pts]  # stripes alternate depth: no flush faces
        if i == 16:
            # One scallop hangs by a corner.
            R = _rot(roll=-30.0)
            pv = Vector((x0, -0.38, -0.08))
            pts = [tuple(pv + R @ (Vector(p) - pv)) for p in pts]
        _hull(name, pts, key, False)
    # Q2 fix round: screws along the trim, the valance laced to a bar, two tie ropes back to the
    # brackets.
    for i in range(15):
        x = -W + 0.25 + i * (2 * W - 0.5) / 14
        for y in (0.585, -0.35):
            box("Screw", x - 0.012, x + 0.012, y - 0.012, y + 0.012, -0.137, -0.13, "steel", collide=False)
    tube("ValanceBar", (-W, -0.4, -0.03), (W, -0.4, -0.03), 0.012, "steel_dk", 6)
    for sx in (-1, 1):
        tube("TieRope", (sx * (W - 0.4), 0.05, 0.45), (sx * (W - 0.2), 0.5, -0.03), 0.01, "fabric", 5)
    # Peeled patch and a rust stain on the board, a pigeon on the trim's work.
    obox("Peel", (-2.9, 0.35, -0.103), (0.35, 0.12, 0.002), "peel", roll=-6.0)
    obox("Peel", (3.3, -0.15, -0.103), (0.2, 0.1, 0.002), "peel", roll=10.0)
    for x in (-1.5, 0.4, 2.6):
        box("Dropping", x - 0.02, x + 0.02, 0.25, 0.55, -0.105, -0.1, "dropping", collide=False)
    face((0.0, 0.115, -0.104), *FRONT, 8.0, 0.6)


# ------------------------------------------------------------------------------------------------
def roof_letters():
    """Big letters on a roof edge (ruling R18): Godot builds one chunky tile per glyph on the Face
    (SignCarrier.build_letters); this is what they stand on. A painted base beam under the tiles,
    a steel frame and back stays into the roof all BEHIND the tiles (nothing between the street
    and the text), bolt struts from the frame to the tile backs, gooseneck lamps reaching over the
    top and aiming down at the letters (the end one hanging broken past the last letter), rust,
    droppings, a nest. Origin at the roof edge, the letters face -Z."""
    W = 2.15
    FZ = 0.42  # frame plane, behind the 0.14 m tiles
    # Base beam: a channel the tiles stand on, its fascia in the sign color.
    box("PaintBeam", -W - 0.05, W + 0.05, 0.0, 0.25, -0.06, 0.3, "paint", collide=False)
    n = 8
    for i in range(n + 1):
        x = -W + i * (2 * W / n)
        tube("Upright", (x, 0.25, FZ), (x, 1.32, FZ), 0.035, "steel", 6)
        box("FootPlate", x - 0.09, x + 0.09, 0.0, 0.03, FZ - 0.09, FZ + 0.12, "steel_dk", collide=False)
        tube("Upright", (x, 0.03, FZ), (x, 0.25, FZ), 0.035, "steel", 6)
        if i < n:
            xb = x + 2 * W / n
            tube("Diagonal", (x, 0.4, FZ + 0.04), (xb, 1.1, FZ + 0.04), 0.022, "steel", 6)
        tube("Stay", (x, 1.15, FZ + 0.03), (x, 0.0, 1.1), 0.025, "steel", 6)
        # Bolt struts from the frame to the tile backs.
        for y in (0.5, 0.95):
            tube("Strut", (x, y, FZ), (x, y, 0.12), 0.018, "steel_dk", 5)
    for y in (0.4, 1.1):
        tube("Rail", (-W, y, FZ + 0.04), (W, y, FZ + 0.04), 0.04, "steel", 8)
    # Rust on the beam fascia and rails, a nest on the end upright, droppings on the beam.
    for x in (-1.3, 0.2, 1.6):
        hull("Rust", [(x + dx, 0.11 + dy, -0.07 + dz) for dx in (-0.14, 0.14) for dy in (-0.06, 0.06) for dz in (-0.012, 0.012)], "rust", collide=False)
    hull("Rust", [(-0.6 + dx, 1.1 + dy, FZ + 0.04 + dz) for dx in (-0.12, 0.12) for dy in (-0.05, 0.05) for dz in (-0.05, 0.05)], "rust", collide=False)
    blob("Nest", (W, 1.42, FZ), 0.16, "wood_dk", 16, squash=0.35)
    for x in (-0.8, 0.9):
        box("Dropping", x - 0.04, x + 0.04, 0.25, 0.265, -0.05, -0.01, "dropping", collide=False)
    # Gooseneck lamps over the top, aimed down at the letters; the end one hangs by its cable. Each
    # rises from an upright's top (Q1 grounding: at x +-1.45 they stood between uprights, on nothing).
    for (x, broken) in ((-3 * W / 4, False), (0.0, False), (3 * W / 4, False), (W + 0.25, True)):
        xf = W if broken else x
        tube("LampArm", (xf, 1.32, FZ), (x, 1.72, FZ - 0.1), 0.025, "steel_dk", 6)
        if broken:
            tube("Cable", (x, 1.72, FZ - 0.1), (x + 0.04, 0.95, -0.15), 0.01, "black", 5)
            obox("Lamp", (x + 0.04, 0.85, -0.15), (0.1, 0.12, 0.1), "steel_dk", pitch=70.0)
            continue
        tube("LampArm", (x, 1.72, FZ - 0.1), (x, 1.69, -0.42), 0.025, "steel_dk", 6)
        # Its mouth turned back down at the letters (Q1: pitched +35 it looked out at the street);
        # the glass on the mouth. dome_depot.tscn's LetterLamps sit 8 cm under it.
        obox("Lamp", (x, 1.63, -0.48), (0.11, 0.1, 0.12), "steel_dk", pitch=-35.0)
        obox("LampGlass", (x, 1.54, -0.417), (0.08, 0.01, 0.08), "bulb", pitch=-35.0)
    # Q2 fix round: a junction box on the end upright feeding the lamps, guy wires to the roof.
    box("JunctionBox", -W - 0.12, -W + 0.12, 0.6, 0.85, FZ + 0.04, FZ + 0.16, "steel_dk", collide=False)
    tube("Conduit", (-W, 0.85, FZ + 0.1), (-W, 1.32, FZ + 0.06), 0.015, "steel", 5)
    for x in (-W, W):
        tube("GuyWire", (x, 1.3, FZ), (x * 1.2, 0.0, 1.6), 0.006, "steel", 4)
        box("GuyAnchor", x * 1.2 - 0.05, x * 1.2 + 0.05, 0.0, 0.03, 1.55, 1.65, "steel_dk", collide=False)
    face((0.0, 0.75, 0.0), *FRONT, 4.1, 1.0)


STYLES = {"mailbox": mailbox, "yard": yard, "monument": monument, "pole": pole, "wall": wall, "panel": panel,
          "blade": blade, "awning": awning, "roof_letters": roof_letters}
# The facade carriers (one per medium / large building): signs_facade.py.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/signs_facade.py")).read())
STYLES.update(FACADE)
# The rebuilt small map's themed carriers (one per building): signs_small.py.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/signs_small.py")).read())
STYLES.update(SMALL)
# The small map's signs shaped by hand (hand_py/sign_<style>.py, a function sign_<style>()) take over.
for _n in SMALL:
    _p = ROOT + "assets/source/buildings/hand_py/sign_%s.py" % _n
    if __import__("os").path.exists(_p):
        if "bldkit_loaded" not in globals():
            exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())
            bldkit_loaded = True
        exec(open(_p, encoding="utf-8").read())
        STYLES[_n] = globals()["sign_" + _n]


# Carriers whose origin is a wall or awning edge, not the ground: everything under it hangs in the
# air, so the ground-face cull must not run (V2: it took the wall panel's bottom border).
OFF_GROUND = ("wall", "panel", "blade", "awning") + tuple(FACADE) + tuple(SMALL)


def _paint(o, style):
    """Painted shading (style kit), except on the Paint* meshes: Godot gives those the building's
    sign color (SignCarrier.paint)."""
    if not o.name.startswith("Paint"):
        flatten_colors(o, None if style in OFF_GROUND or style == "roof_letters" else 0.0)


def build(style):
    start((0.0, 0.0, 0.0))
    STYLES[style]()
    finish(style, "signs/", ground=style not in OFF_GROUND, paint=lambda o: _paint(o, style))


def build_all():
    for s in STYLES:
        build(s)
