# Weapon models (docs/decisions/2026-12-02-weapon-models.md): five chunky TF2-style guns and the
# grenade round, each saved as assets/source/weapons/<id>.blend and exported to
# assets/models/weapons/<id>.glb.
# Frame: Godot coordinates (x right, y up), the gun pointing along -Z, origin in the receiver at the
# grip (where the placeholder boxes sat, so ViewModel / WorldModel hold positions still fit).
# Flat painted colors, no textures. Each gun's identity color is a painted part (rifle blue,
# shotgun orange, sniper green, launcher red, bat tan). Parts are convex hulls with a small bevel
# (applied on export) for the soft cartoon edge.
# Objects in each .glb: "Body" (everything that does not move), the moving parts the view model
# drives in code ("Pump", "Mag", "Charge", "Bolt", "Drum": origin at the part's own pivot; the
# reload-only "Shell" and "Round" are hidden in Godot until a reload shows them), and the "Muzzle"
# empty at the barrel tip.
# Run: exec(open(".../weapons.py").read()); build_all()   (or build("ar"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os

OUT = ROOT + "assets/models/weapons/"
WEAPONS = ["ar", "shotgun", "sniper", "gl", "bat", "grenade"]
BEVEL = 0.006
WEAPON_ROUND_DEG = 40.0

COLORS.update({
    "gun": (0.20, 0.21, 0.23), "gun_lt": (0.34, 0.35, 0.38), "gun_dk": (0.10, 0.10, 0.11),
    "grip": (0.13, 0.12, 0.12), "tape": (0.62, 0.62, 0.58), "brass": (0.80, 0.62, 0.26),
    "wood_gun": (0.52, 0.32, 0.17), "wood_gun_dk": (0.36, 0.21, 0.11), "bat_wood": (0.80, 0.64, 0.40),
    "acc_ar": (0.22, 0.42, 0.85), "acc_shotgun": (0.95, 0.52, 0.12), "acc_sniper": (0.28, 0.66, 0.32),
    "acc_gl": (0.82, 0.17, 0.14), "hazard": (0.95, 0.78, 0.10), "sticker": (0.96, 0.92, 0.55),
    "sticker_pink": (0.95, 0.45, 0.65), "lens": (0.30, 0.55, 0.75), "shell_red": (0.75, 0.14, 0.10),
    "nail": (0.62, 0.63, 0.64), "stripe": (0.95, 0.95, 0.92),
})

S["parts"] = {}


def part(name, ob):
    """Files a piece under a part (Body unless it moves)."""
    S["parts"].setdefault(name, []).append(ob)
    return ob


def bx(c, h, m, pitch=0.0, yaw=0.0, roll=0.0, p="Body"):
    return part(p, obox("P", c, h, m, yaw=yaw, pitch=pitch, roll=roll))


def tb(a, b, r, m, sides=12, p="Body"):
    return part(p, tube("P", a, b, r, m, sides=sides))


def cone(a, b, ra, rb, m, sides=12, p="Body"):
    """A tapered tube from radius ra at a to rb at b (along z only: guns point along -Z)."""
    pts = []
    for (e, r) in ((a, ra), (b, rb)):
        for i in range(sides):
            t = 2 * math.pi * i / sides
            pts.append((e[0] + r * math.cos(t), e[1] + r * math.sin(t), e[2]))
    return part(p, hull("P", pts, m, collide=False))


def bl(c, r, m, rings=6, sides=12, p="Body"):
    return part(p, ball("P", c, r, m, rings=rings, sides=sides))


def muzzle(z, y=0.0):
    empty("Muzzle", (0.0, y, z))


def sights(rear, front):
    """The sight line: rear aperture and front post tip, level, on the gun's centre line. ViewModel
    puts this line on the camera axis when aiming (docs/decisions/2026-12-02-weapon-models.md)."""
    empty("SightRear", rear)
    empty("SightFront", front)


def ring(cx, cy, z0, z1, r0, r1, m, gaps=(), step=20.0, p="Body"):
    """A hollow tube along z between radii r0 and r1, left open over each (a0, a1) gap in degrees
    (counter-clockwise from +x): one hull per short arc, so slots and ports are real openings."""
    cuts = sorted(gaps)
    # Walk the circle in small steps, keeping the steps outside every gap.
    def inside_gap(t):
        for g0, g1 in cuts:
            if g0 <= t <= g1 or g0 <= t - 360.0 <= g1 or g0 <= t + 360.0 <= g1:
                return True
        return False
    marks = sorted(set([i * step for i in range(int(360.0 / step))] + [e % 360.0 for g in cuts for e in g]))
    marks.append(360.0)
    for i in range(len(marks) - 1):
        t0, t1 = marks[i], marks[i + 1]
        if t1 - t0 < 0.01 or inside_gap((t0 + t1) * 0.5):
            continue
        pts = []
        for t in (t0, t1):
            for r in (r0, r1):
                for z in (z0, z1):
                    pts.append((cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t)), z))
        part(p, hull("P", pts, m, collide=False))


def tape_band(z0, z1, half_w, half_h, y=0.0, pad=0.003):
    """Duct tape wrapped round a part: a slightly larger grey box (pad past every face under it)."""
    bx((0.0, y, (z0 + z1) * 0.5), (half_w + pad, half_h + pad, abs(z1 - z0) * 0.5), "tape")


def carve(ob, cutters, bevel=0.0015):
    """Cuts every cutter out of `ob` in one clean surface (an exact Boolean, evaluated through the
    depsgraph, no operators): the cut walls take each cutter's material. The result is one
    non-convex piece (custom prop "nonconvex" for audit.py) with its own smaller bevel."""
    coll = bpy.data.collections.new("Cutters")
    for c in cutters:
        coll.objects.link(c)
    m = ob.modifiers.new("Carve", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.operand_type = "COLLECTION"
    m.collection = coll
    for k, v in (("solver", "EXACT"), ("material_mode", "TRANSFER"), ("use_self", False)):
        try:
            setattr(m, k, v)
        except (TypeError, AttributeError):
            pass
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(m)
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.collections.remove(coll)
    ob["nonconvex"] = 1
    ob["bevel"] = bevel
    return ob


def sector(cx, cy, z0, z1, a0, a1, r, m):
    """A pie-slice prism from the axis out to radius r between angles a0..a1 (deg, under 180)."""
    pts = []
    n = max(2, int((a1 - a0) / 10.0) + 1)
    for z in (z0, z1):
        pts.append((cx, cy, z))
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t), z))
    return hull("Cut", pts, m, collide=False)


def screw(c, axis="x", r=0.0045, m="gun_lt"):
    """A screw head standing 1.5 mm proud of a face, its axis along x, y or z."""
    d = {"x": (0.0015, 0, 0), "y": (0, 0.0015, 0), "z": (0, 0, 0.0015)}[axis]
    a = (c[0] - d[0], c[1] - d[1], c[2] - d[2])
    b = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
    tb(a, b, r, m, sides=8)


def screws_lr(y, z, x, r=0.0045, m="gun_lt"):
    """The same screw on both sides of a part (x = the side face's distance from the middle)."""
    screw((x, y, z), "x", r, m)
    screw((-x, y, z), "x", r, m)


def ribs(c, h, n, gap, m, axis="z", p="Body"):
    """n ribs (boxes of half-size h) spaced `gap` apart along an axis, centred on c."""
    for k in range(n):
        o = (k - (n - 1) * 0.5) * gap
        q = (c[0] + (o if axis == "x" else 0.0), c[1] + (o if axis == "y" else 0.0), c[2] + (o if axis == "z" else 0.0))
        bx(q, h, m, p=p)


def knurl(a, b, r, n, m="gun_lt", p="Body"):
    """n raised rings on a round part between a and b (along z)."""
    for k in range(n):
        z = a[2] + (b[2] - a[2]) * (k + 0.5) / n
        tb((a[0], a[1], z + 0.002), (a[0], a[1], z - 0.002), r, m, sides=12, p=p)


# ------------------------------------------------------------------------------------------------
def ar():
    acc = "acc_ar"
    # Upper and lower receiver, the lower a shade lighter, with the magwell flaring out.
    bx((0.0, 0.022, -0.01), (0.028, 0.022, 0.15), "gun")                     # upper, up to the handguard
    bx((0.0, -0.022, 0.0), (0.027, 0.022, 0.12), "gun_lt")
    bx((0.0, -0.05, -0.075), (0.026, 0.018, 0.036), "gun_lt")                # magwell
    bx((0.0, -0.066, -0.075), (0.029, 0.004, 0.04), "gun")                   # magwell lip
    bx((0.029, 0.02, -0.03), (0.002, 0.012, 0.045), "gun_dk")                # ejection port
    bx((0.031, 0.02, -0.03), (0.001, 0.014, 0.05), "gun_lt", roll=0)         # dust cover
    tb((0.024, 0.032, 0.05), (0.04, 0.032, 0.05), 0.007, "gun_lt", sides=8)  # forward assist
    bx((-0.03, -0.02, 0.05), (0.003, 0.006, 0.014), "gun_dk", pitch=30)      # selector
    bx((-0.029, -0.03, -0.02), (0.003, 0.01, 0.006), "gun_dk")               # mag release
    for z in (-0.12, 0.08):
        screws_lr(0.0, z, 0.029)
    # Top rail with teeth and a front sight post with ears (no rear sight: the post alone aims).
    bx((0.0, 0.05, -0.0525), (0.018, 0.008, 0.1375), "gun_dk")               # ends ahead of the charging handle
    for k in range(8):
        bx((0.0, 0.06, -0.17 + k * 0.032), (0.017, 0.003, 0.008), "gun_lt")
    bx((0.0, 0.055, -0.335), (0.008, 0.02, 0.008), "gun_dk")                 # front sight base
    bx((0.0, 0.08, -0.335), (0.0025, 0.008, 0.003), "gun_lt")                # post, tip at 0.088
    for x in (-0.011, 0.011):
        bx((x, 0.084, -0.335), (0.002, 0.012, 0.006), "gun_dk")              # ears
    # Handguard: accent shell with vents, side rails, screws, tape with a torn tail.
    bx((0.0, 0.004, -0.27), (0.034, 0.04, 0.11), acc)
    for side in (-1, 1):
        for k in range(4):
            bx((side * 0.035, 0.012, -0.33 + k * 0.04), (0.002, 0.016, 0.011), "gun_dk")
        bx((side * 0.036, -0.022, -0.27), (0.003, 0.005, 0.095), "gun_dk")
        screw((side * 0.035, -0.008, -0.2), "x")
        screw((side * 0.035, -0.008, -0.36), "x")
    bx((0.0, -0.038, -0.27), (0.012, 0.004, 0.09), "gun_dk")                 # bottom rail
    tape_band(-0.215, -0.185, 0.034, 0.04, 0.004, pad=0.007)                  # over the side and bottom rails
    bx((0.0, -0.062, -0.2), (0.0105, 0.022, 0.002), "tape", pitch=25)         # torn tape tail
    # Barrel, gas block and a slotted flash hider.
    tb((0.0, 0.01, -0.38), (0.0, 0.01, -0.50), 0.016, "gun_dk")
    bx((0.0, 0.02, -0.4), (0.014, 0.018, 0.014), "gun")
    tb((0.0, 0.01, -0.495), (0.0, 0.01, -0.56), 0.025, "gun", sides=12)
    for k in range(3):
        bx((0.0, 0.01, -0.51 - k * 0.017), (0.027, 0.006, 0.0035), "gun_dk")
        bx((0.0, 0.01, -0.51 - k * 0.017), (0.006, 0.027, 0.0035), "gun_dk")
    # Grip with finger grooves, trigger in its guard.
    bx((0.0, -0.08, 0.07), (0.02, 0.052, 0.026), "grip", pitch=-15)
    for k in range(3):
        bx((0.0, -0.065 - k * 0.022, 0.044 - k * 0.006), (0.021, 0.004, 0.006), "gun_dk", pitch=-15)
    bx((0.0, -0.06, 0.025), (0.004, 0.004, 0.035), "gun_dk")
    bx((0.0, -0.045, -0.01), (0.004, 0.018, 0.004), "gun_dk")
    bx((0.0, -0.05, 0.022), (0.003, 0.014, 0.004), "gun_lt", pitch=-20)       # trigger
    # Buffer tube, ribbed stock, cheek riser, butt pad, sling loop.
    tb((0.0, 0.0, 0.14), (0.0, 0.0, 0.24), 0.02, "gun", sides=12)
    tb((0.0, 0.0, 0.142), (0.0, 0.0, 0.15), 0.024, "gun_lt", sides=12)
    bx((0.0, -0.025, 0.25), (0.026, 0.056, 0.042), acc, pitch=-8)
    ribs((0.0, -0.06, 0.25), (0.027, 0.003, 0.03), 3, 0.014, "gun_dk", axis="y")
    bx((0.0, 0.035, 0.24), (0.02, 0.008, 0.035), "grip")
    bx((0.0, -0.03, 0.292), (0.028, 0.062, 0.006), "grip", pitch=-8)
    tb((0.0, -0.07, 0.2), (0.0, -0.07, 0.22), 0.008, "gun_lt", sides=8)
    # Stickers: a smiley on the lower, a "POOPVILLE ARMS" label on the stock.
    bx((0.029, -0.02, -0.03), (0.0015, 0.015, 0.022), "sticker")
    bx((0.0305, -0.018, -0.03), (0.0008, 0.004, 0.004), "gun_dk")
    bx((0.027, 0.005, 0.25), (0.0015, 0.012, 0.03), "sticker_pink", pitch=-8)
    # Magazine (out and in on reload): ribbed, curved, accent base plate, origin at its top.
    bx((0.0, -0.075, -0.075), (0.019, 0.04, 0.03), "gun_dk", pitch=10, p="Mag")
    bx((0.0, -0.13, -0.085), (0.019, 0.025, 0.028), "gun_dk", pitch=20, p="Mag")
    for k in range(3):
        bx((0.0, -0.07 - k * 0.025, -0.07 - k * 0.005), (0.0205, 0.003, 0.02), "gun", pitch=10 + k * 5, p="Mag")
    bx((0.0, -0.158, -0.095), (0.021, 0.006, 0.03), acc, pitch=20, p="Mag")
    bx((0.0, -0.036, -0.07), (0.006, 0.004, 0.018), "brass", p="Mag")        # top round
    # Charging handle (racked on an empty reload): a T at the back of the upper.
    bx((0.0, 0.048, 0.13), (0.03, 0.006, 0.008), "gun_dk", p="Charge")
    bx((0.0, 0.048, 0.11), (0.006, 0.005, 0.02), "gun_dk", p="Charge")
    sights((0.0, 0.088, 0.07), (0.0, 0.088, -0.335))
    muzzle(-0.56, 0.01)
    return {"Mag": (0.0, -0.04, -0.075), "Charge": (0.0, 0.048, 0.12)}


def loft(sections, m, sides=24, power=2.6, p="Body", bevel=0.0025, down=False):
    """One smooth skin through cross sections along a gun: each (center (x, y, z), half width, half
    height) is a rounded-rectangle ring (superellipse; power 2 is an oval, higher squarer), ends
    capped. `down`: the rings lie flat for a part running downward (a grip), and the half height
    is then front to back. A single surface, so no seams between its lengths."""
    bm = bmesh.new()
    rings = []
    for (c, hw, hh) in sections:
        ring_verts = []
        for i in range(sides):
            t = 2.0 * math.pi * (i + 0.5) / sides
            ct, st = math.cos(t), math.sin(t)
            x = hw * math.copysign(abs(ct) ** (2.0 / power), ct)
            y = hh * math.copysign(abs(st) ** (2.0 / power), st)
            at = (c[0] + x, c[1], c[2] + y) if down else (c[0] + x, c[1] + y, c[2])
            ring_verts.append(bm.verts.new(g2b(at)))
        rings.append(ring_verts)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Loft")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(m))
    ob = bpy.data.objects.new("Loft", me)
    S["coll"].objects.link(ob)
    ob["nonconvex"] = 1
    ob["bevel"] = bevel
    return part(p, ob)


def rod(z0, z1, y, r, m, x=0.0, p="Body", sides=20):
    """A round bar along z with softly rounded ends."""
    e = min(0.004, abs(z0 - z1) * 0.25)
    s = 1.0 if z1 > z0 else -1.0
    return loft([((x, y, z0), r * 0.82, r * 0.82), ((x, y, z0 + s * e), r, r),
                 ((x, y, z1 - s * e), r, r), ((x, y, z1), r * 0.82, r * 0.82)], m, sides=sides, power=2.0, p=p, bevel=0.0012)


def shotgun():
    # Slim and rounded (user, 2026-12-07: pieces must connect, smoother, less of the screen). Every
    # piece overlaps its neighbor (audit.py "floating"). Shells load through a gate on the left side
    # of the receiver, forward of the grip, where you can see them go in.
    acc = "acc_shotgun"
    # Receiver: one skin, rounded at both ends.
    loft([((0.0, -0.002, -0.162), 0.017, 0.027), ((0.0, -0.001, -0.150), 0.021, 0.032),
          ((0.0, -0.001, 0.070), 0.021, 0.032), ((0.0, -0.004, 0.092), 0.018, 0.027)], "gun", power=3.4)
    # Loading gate on the left face (a lip round a dark mouth), ejection port on the right.
    loft([((-0.0195, -0.006, -0.152), 0.0035, 0.015), ((-0.0215, -0.006, -0.143), 0.004, 0.018),
          ((-0.0215, -0.006, -0.097), 0.004, 0.018), ((-0.0195, -0.006, -0.088), 0.0035, 0.015)], "gun_lt", power=3.0)
    bx((-0.0258, -0.006, -0.12), (0.0008, 0.011, 0.025), "gun_dk")
    bx((0.0212, 0.008, -0.07), (0.0012, 0.010, 0.032), "gun_dk")
    tb((-0.0235, 0.012, 0.04), (0.0235, 0.012, 0.04), 0.0045, "acc_gl", sides=12)   # safety button
    for side in (-1, 1):
        screw((side * 0.021, -0.016, 0.045), "x", 0.004)
        screw((side * 0.021, 0.014, -0.115), "x", 0.004)
    # Engraved side panel with an orange flash, ridges along the top, vents on the barrel rib.
    loft([((-0.0210, 0.002, -0.074), 0.0016, 0.017), ((-0.0210, 0.002, 0.030), 0.0016, 0.017)], "gun_lt", power=4.0, bevel=0.001)
    bx((-0.0231, 0.002, -0.022), (0.0008, 0.011, 0.044), "gun")
    bx((-0.0243, 0.002, -0.026), (0.0006, 0.004, 0.030), acc, pitch=14)
    for k in range(6):
        bx((0.0, 0.0318, -0.085 + k * 0.022), (0.008, 0.0022, 0.006), "gun_lt")
    for k in range(6):
        bx((0.0, 0.0348, -0.20 - k * 0.045), (0.0025, 0.0008, 0.009), "gun_dk")
    for k in range(3):
        y, z = -0.058 - k * 0.018, 0.0768 + k * 0.0078
        loft([((0.0, y, z), 0.0182, 0.0225), ((0.0, y - 0.006, z + 0.0026), 0.0182, 0.0223)], "gun_dk", power=2.4, bevel=0.0012, down=True)
    # Barrel with a thin top rib, rounded muzzle band, tube magazine under it with a knurled cap.
    rod(-0.145, -0.635, 0.016, 0.0155, "gun_dk")
    rod(-0.608, -0.652, 0.016, 0.023, "gun")
    loft([((0.0, 0.0315, -0.150), 0.0045, 0.003), ((0.0, 0.0315, -0.612), 0.0045, 0.003)], "gun_lt", sides=12, bevel=0.001)
    rod(-0.145, -0.565, -0.018, 0.0125, "gun")
    rod(-0.552, -0.588, -0.018, 0.0155, "gun_dk")
    knurl((0.0, -0.018, -0.562), (0.0, -0.018, -0.582), 0.0163, 3)
    # Clamp holding barrel and magazine, taped up, with a torn tail.
    loft([((0.0, 0.0, -0.520), 0.0165, 0.034), ((0.0, 0.0, -0.494), 0.0165, 0.034)], "gun_dk", power=3.0)
    loft([((0.0, 0.0, -0.514), 0.0185, 0.036), ((0.0, 0.0, -0.500), 0.0185, 0.036)], "tape", power=3.0, bevel=0.0015)
    bx((0.0, -0.040, -0.502), (0.008, 0.010, 0.0015), "tape", pitch=-30)
    # Front sight: a post up from the muzzle band with a brass bead, top on the sight line.
    bx((0.0, 0.048, -0.632), (0.003, 0.017, 0.005), "gun_dk")
    bl((0.0, 0.065, -0.632), 0.005, "brass", rings=6, sides=12)
    # Grip: a rounded, swept handle into the receiver; trigger in a curved guard.
    loft([((0.0, -0.022, 0.058), 0.016, 0.022), ((0.0, -0.040, 0.068), 0.0165, 0.021),
          ((0.0, -0.078, 0.086), 0.016, 0.019), ((0.0, -0.112, 0.100), 0.018, 0.022),
          ((0.0, -0.120, 0.103), 0.015, 0.019)], "grip", power=2.4, down=True)
    guard = [(-0.026, -0.004), (-0.050, 0.004), (-0.060, 0.022), (-0.058, 0.050), (-0.046, 0.072)]
    for (y0, z0), (y1, z1) in zip(guard, guard[1:]):
        tb((0.0, y0, z0), (0.0, y1, z1), 0.0035, "gun_dk", sides=10)
        bl((0.0, y1, z1), 0.0035, "gun_dk", rings=4, sides=10)
    bx((0.0, -0.040, 0.032), (0.0025, 0.012, 0.0035), "gun_lt", pitch=-20)          # trigger
    # Stock: orange, one smooth skin from the receiver through the wrist to the butt; rubber pad.
    loft([((0.0, -0.006, 0.078), 0.0175, 0.0255), ((0.0, -0.014, 0.125), 0.0140, 0.0200),
          ((0.0, -0.022, 0.180), 0.0165, 0.0300), ((0.0, -0.030, 0.250), 0.0190, 0.0410),
          ((0.0, -0.034, 0.300), 0.0200, 0.0460)], acc, power=2.8)
    loft([((0.0, -0.0345, 0.296), 0.021, 0.047), ((0.0, -0.035, 0.314), 0.021, 0.047),
          ((0.0, -0.035, 0.320), 0.017, 0.041)], "grip", power=2.8)
    # Spare shells in a strap on the right of the stock (the side you don't see in your own view).
    bx((0.019, -0.026, 0.222), (0.004, 0.012, 0.036), "gun_dk")
    for k in range(3):
        z = 0.200 + k * 0.022
        tb((0.027, -0.046, z), (0.027, -0.008, z), 0.0085, "shell_red", sides=12)
        tb((0.027, -0.008, z), (0.027, -0.001, z), 0.009, "brass", sides=12)
    bx((-0.0168, -0.022, 0.215), (0.0016, 0.014, 0.020), "sticker_pink")
    # Pump (racks between shots): one rounded orange grip with soft grooves, origin at its center.
    loft([((0.0, -0.022, -0.416), 0.023, 0.018), ((0.0, -0.022, -0.402), 0.031, 0.0222),
          ((0.0, -0.022, -0.270), 0.031, 0.0222), ((0.0, -0.022, -0.256), 0.023, 0.018)], acc, power=2.6, p="Pump")
    for k in range(4):
        z = -0.378 + k * 0.031
        loft([((0.0, -0.022, z - 0.005), 0.0322, 0.023), ((0.0, -0.022, z + 0.005), 0.0322, 0.023)],
             "wood_gun_dk", power=2.6, p="Pump", bevel=0.0018)
    # The shell fed into the loading gate on reload (hidden at rest), nose forward.
    rod(-0.092, -0.146, -0.006, 0.010, "shell_red", x=-0.036, p="Shell")
    rod(-0.088, -0.100, -0.006, 0.0108, "brass", x=-0.036, p="Shell")
    sights((0.0, 0.070, 0.06), (0.0, 0.070, -0.632))
    muzzle(-0.652, 0.016)
    return {"Pump": (0.0, -0.022, -0.335), "Shell": (-0.036, -0.006, -0.119)}


def sniper():
    acc = "acc_sniper"
    # Receiver: solid ahead of the port; behind it only the lower half and the left cheek, so the bolt
    # housing above is a real tube with the ejection port and the handle's J-slot cut in its right side.
    bx((0.0, 0.0, -0.0725), (0.03, 0.04, 0.0975), "gun")                     # receiver, front (ends under the housing)
    bx((0.0, -0.016, 0.08), (0.03, 0.024, 0.05), "gun")                      # receiver, rear lower half
    bx((-0.024, 0.024, 0.08), (0.006, 0.016, 0.05), "gun")                   # receiver, rear left cheek
    # Bolt housing: one tube carved in one go, so the port and slots are clean cuts in one surface:
    # the bore behind the chamber (dark), the port (top right, z 0.03..0.11, ahead of the bolt face
    # when it is back), the slot the handle lifts through (-33..20 deg at z 0.071..0.089) and the slot
    # it slides back along (30..66 deg, z 0.11..0.19).
    housing = part("Body", tube("P", (0.0, 0.03, -0.12), (0.0, 0.03, 0.19), 0.022, "gun_lt", sides=16))
    carve(housing, [
        tube("Cut", (0.0, 0.03, 0.03), (0.0, 0.03, 0.2), 0.013, "black", sides=16),
        sector(0.0, 0.03, 0.03, 0.11, 20.0, 110.0, 0.03, "gun_dk"),
        sector(0.0, 0.03, 0.071, 0.089, -33.0, 21.0, 0.03, "gun_dk"),
        sector(0.0, 0.03, 0.109, 0.2, 30.0, 66.0, 0.03, "gun_dk"),
    ])
    for z in (-0.1, 0.1):
        screws_lr(-0.01, z, 0.03)
    bx((0.0, -0.01, -0.3), (0.034, 0.04, 0.16), acc)                         # forestock
    for side in (-1, 1):
        for k in range(5):
            bx((side * 0.035, -0.005, -0.4 + k * 0.045), (0.002, 0.02, 0.012), "gun_dk")
    # Bipod, folded under the forestock.
    bx((0.0, -0.054, -0.42), (0.022, 0.012, 0.016), "gun_dk")
    for x in (-0.013, 0.013):
        tb((x, -0.058, -0.41), (x, -0.058, -0.24), 0.007, "gun_lt", sides=8)
        bx((x, -0.058, -0.235), (0.008, 0.008, 0.008), "grip")
    # Fluted barrel and a ported muzzle brake.
    tb((0.0, 0.012, -0.3), (0.0, 0.012, -0.84), 0.018, "gun_dk", sides=12)
    for side in (-1, 1):
        bx((side * 0.0175, 0.012, -0.6), (0.0015, 0.004, 0.2), "gun")
        bx((0.0, 0.012 + side * 0.0175, -0.6), (0.004, 0.0015, 0.2), "gun")
    bx((0.0, 0.012, -0.87), (0.026, 0.022, 0.035), "gun")
    for k in range(3):
        bx((0.027, 0.012, -0.85 - k * 0.016), (0.002, 0.014, 0.004), "gun_dk")
        bx((-0.027, 0.012, -0.85 - k * 0.016), (0.002, 0.014, 0.004), "gun_dk")
    # Scope: tube, bells, lens rims, sunshade, turrets with knurling, rings with screws.
    tb((0.0, 0.085, -0.16), (0.0, 0.085, 0.04), 0.022, "gun_dk", sides=16)
    cone((0.0, 0.085, -0.16), (0.0, 0.085, -0.22), 0.022, 0.034, "gun_dk", sides=16)
    tb((0.0, 0.085, -0.22), (0.0, 0.085, -0.25), 0.035, "gun", sides=16)     # sunshade
    cone((0.0, 0.085, 0.04), (0.0, 0.085, 0.08), 0.022, 0.03, "gun_dk", sides=16)
    tb((0.0, 0.085, 0.078), (0.0, 0.085, 0.095), 0.031, "grip", sides=16)    # eyecup
    tb((0.0, 0.085, -0.251), (0.0, 0.085, -0.253), 0.03, "lens", sides=16)
    tb((0.0, 0.085, 0.096), (0.0, 0.085, 0.098), 0.024, "lens", sides=16)
    tb((0.0, 0.085, -0.07), (0.0, 0.122, -0.07), 0.013, "gun", sides=12)     # elevation turret
    tb((-0.034, 0.085, -0.07), (0.034, 0.085, -0.07), 0.011, "gun", sides=12)  # windage
    for k in range(3):
        tb((0.0, 0.106 + k * 0.006, -0.07), (0.0, 0.108 + k * 0.006, -0.07), 0.0145, "gun_lt", sides=12)
    tb((-0.04, 0.085, -0.04), (-0.025, 0.085, -0.04), 0.012, "gun_lt", sides=12)  # parallax knob
    for z in (-0.12, 0.01):
        bx((0.0, 0.055, z), (0.013, 0.018, 0.01), "gun")                     # mount
        tb((0.0, 0.085, z - 0.008), (0.0, 0.085, z + 0.008), 0.026, "gun", sides=14)  # ring
        screw((0.026, 0.085, z), "x", 0.004)
        screw((-0.026, 0.085, z), "x", 0.004)
    tape_band(-0.045, -0.025, 0.022, 0.022, 0.085)
    bx((0.0, -0.07, 0.09), (0.02, 0.05, 0.026), "grip", pitch=-12)           # grip
    for k in range(3):
        bx((0.0, -0.057 - k * 0.022, 0.066 - k * 0.005), (0.021, 0.004, 0.006), "gun_dk", pitch=-12)
    bx((0.0, -0.05, 0.045), (0.004, 0.004, 0.03), "gun_dk")
    bx((0.0, -0.045, 0.04), (0.003, 0.012, 0.004), "gun_lt", pitch=-20)     # trigger
    bx((0.0, -0.05, -0.04), (0.018, 0.03, 0.03), "gun_dk")                   # magazine box
    bx((0.0, -0.081, -0.04), (0.02, 0.004, 0.032), acc)
    bx((0.0, -0.02, 0.2), (0.028, 0.03, 0.07), acc, pitch=-5)                # stock wrist, under the bolt
    bx((0.0, -0.01, 0.29), (0.028, 0.045, 0.045), acc, pitch=-5)             # stock
    bx((0.0, -0.04, 0.24), (0.029, 0.012, 0.05), "gun_dk", pitch=-5)         # thumbhole shadow
    bx((0.0, 0.042, 0.27), (0.02, 0.012, 0.05), "grip")                      # cheek rest, behind the bolt
    tb((0.022, 0.03, 0.27), (0.034, 0.03, 0.27), 0.008, "gun_lt", sides=10)  # cheek knob
    bx((0.0, -0.02, 0.333), (0.031, 0.056, 0.01), "grip", pitch=-5)          # butt pad
    ribs((0.0, -0.02, 0.344), (0.029, 0.004, 0.002), 5, 0.02, "gun_dk", axis="y")
    bx((0.0352, -0.01, -0.175), (0.0015, 0.015, 0.022), "sticker")            # behind the vents
    bx((-0.0352, -0.012, -0.175), (0.0015, 0.012, 0.018), "sticker_pink")
    # Bolt (lifts and cycles after each shot and on reload): handle out to the right, origin at its
    # root on the bore line.
    tb((0.0, 0.03, 0.03), (0.0, 0.03, 0.1), 0.012, "gun_lt", sides=10, p="Bolt")
    tb((0.0, 0.03, 0.08), (0.06, 0.012, 0.08), 0.006, "gun_lt", sides=8, p="Bolt")
    bl((0.064, 0.01, 0.08), 0.013, "gun_dk", rings=4, sides=10, p="Bolt")
    tb((0.0, 0.03, 0.099), (0.0, 0.03, 0.107), 0.0115, "gun_dk", sides=10, p="Bolt")  # bolt shroud
    # A round pushed into the port on reload (hidden at rest).
    tb((0.0, 0.03, 0.03), (0.0, 0.03, -0.03), 0.0075, "brass", sides=8, p="Round")
    cone((0.0, 0.03, -0.03), (0.0, 0.03, -0.05), 0.0075, 0.003, "gun_lt", sides=8, p="Round")
    sights((0.0, 0.085, 0.098), (0.0, 0.085, -0.253))
    empty("ScopeLens", (0.0, 0.085, 0.1))
    muzzle(-0.905, 0.012)
    return {"Bolt": (0.0, 0.03, 0.06), "Round": (0.0, 0.03, 0.0)}


def gl():
    acc = "acc_gl"
    # Frame: ends behind the drum's rear face (z 0.003); the top strap and the hinge bridge forward
    # to the barrel round the drum, so no Body piece sits inside it.
    bx((0.0, 0.0, 0.0675), (0.04, 0.05, 0.0625), "gun")                      # frame, front face z 0.005
    for side in (-1, 1):
        bx((side * 0.041, 0.0, 0.07), (0.0012, 0.035, 0.05), "gun_lt")
        for z in (0.035, 0.105):
            screw((side * 0.041, 0.03, z), "x")
            screw((side * 0.041, -0.03, z), "x")
    tb((-0.045, 0.04, 0.014), (0.045, 0.04, 0.014), 0.007, "gun_lt", sides=10)  # cross pin
    bx((0.0, -0.045, 0.014), (0.016, 0.01, 0.008), "gun_dk")                 # latch, on the face
    bx((0.0, -0.058, 0.017), (0.008, 0.004, 0.0095), "acc_gl")               # latch tab
    # Barrel: heavy tube, heat holes, hazard stripes, a flared muzzle with bolts.
    tb((0.0, 0.02, -0.15), (0.0, 0.02, -0.48), 0.045, "gun_dk", sides=14)
    for k in range(3):
        tb((0.0, 0.02, -0.24 - k * 0.05), (0.0, 0.02, -0.26 - k * 0.05), 0.047, "hazard", sides=14)
    for k in range(4):
        tb((0.0, 0.064, -0.18 - k * 0.022), (0.0, 0.0675, -0.18 - k * 0.022), 0.006, "black", sides=8)
    cone((0.0, 0.02, -0.46), (0.0, 0.02, -0.52), 0.05, 0.058, acc, sides=14)
    for k in range(6):
        t = 2 * math.pi * k / 6
        screw((0.055 * math.cos(t), 0.02 + 0.055 * math.sin(t), -0.52), "z", 0.004)
    # Top strap: a solid bridge from the frame over the drum (just clear of it) onto the barrel, with
    # a rail on top; both sights stand on real bases, so nothing floats.
    bx((0.0, 0.0745, -0.07), (0.012, 0.0155, 0.13), "gun_dk")                # strap, z -0.2..0.06, clear of the drum swing
    bx((0.0, 0.068, 0.035), (0.016, 0.019, 0.03), "gun")                     # its foot, on the frame top
    screws_lr(0.068, 0.035, 0.016, 0.0035)
    ribs((0.0, 0.092, -0.045), (0.01, 0.002, 0.005), 5, 0.025, "gun_lt")
    # Rear sight: a block clamped on the strap with a notch between two ears (notch floor 0.119).
    bx((0.0, 0.1045, -0.13), (0.016, 0.0145, 0.008), "gun")                  # base, on the strap top 0.09
    for x in (-0.0105, 0.0105):
        bx((x, 0.1245, -0.13), (0.005, 0.0055, 0.007), "gun_dk")             # its ears, top 0.13
    # Front sight: a clamp band round the barrel, a post base standing on it and a guarded blade.
    tb((0.0, 0.02, -0.425), (0.0, 0.02, -0.445), 0.0485, "gun", sides=14)    # clamp band
    bx((0.0, 0.087, -0.435), (0.0075, 0.021, 0.008), "gun")                  # post base, from the band
    bx((0.0, 0.1205, -0.435), (0.0025, 0.0095, 0.003), "hazard")             # blade, tip at 0.13
    bx((0.0, 0.1, -0.435), (0.0125, 0.006, 0.0075), "gun_dk")               # guard bridge across the post
    for x in (-0.0095, 0.0095):
        bx((x, 0.114, -0.435), (0.003, 0.014, 0.0075), "gun_dk")             # guard ears, up from the bridge
    tb((-0.07, -0.075, 0.016), (-0.07, -0.075, -0.165), 0.011, "gun_lt", sides=10)  # drum hinge pin
    bx((-0.05, -0.068, 0.012), (0.024, 0.01, 0.007), "gun")                  # rear knuckle, on the frame
    bx((-0.045, -0.052, -0.156), (0.027, 0.03, 0.006), "gun")                # front knuckle, to the barrel
    # Grips, trigger, folding stock.
    bx((0.0, -0.04, -0.3), (0.016, 0.052, 0.02), "grip", pitch=8)
    for k in range(3):
        bx((0.0, -0.03 - k * 0.022, -0.295 - k * 0.003), (0.017, 0.003, 0.021), "gun_dk", pitch=8)
    bx((0.0, -0.008, -0.3), (0.03, 0.01, 0.03), "gun")                       # grip clamp
    bx((0.0, -0.075, 0.1), (0.021, 0.052, 0.028), "grip", pitch=-15)
    for k in range(3):
        bx((0.0, -0.062 - k * 0.022, 0.073 - k * 0.006), (0.022, 0.004, 0.006), "gun_dk", pitch=-15)
    bx((0.0, -0.055, 0.055), (0.004, 0.004, 0.035), "gun_dk")
    bx((0.0, -0.05, 0.05), (0.003, 0.012, 0.004), "gun_lt", pitch=-20)
    for x in (-0.018, 0.018):
        bx((x, 0.0, 0.18), (0.005, 0.02, 0.06), "gun")                       # stock struts
    bx((0.0, -0.02, 0.25), (0.03, 0.062, 0.02), acc)
    ribs((0.0, -0.02, 0.271), (0.028, 0.004, 0.002), 5, 0.022, "gun_dk", axis="y")
    bx((0.0415, 0.02, 0.06), (0.0015, 0.02, 0.025), "sticker_pink")
    bx((-0.0415, -0.02, 0.07), (0.0015, 0.014, 0.018), "sticker")
    # Drum (spins on each shot, turns a chamber per round loaded): six chambers round the z axis,
    # each with a grenade nose showing, a bright stripe along the outside and a tick on the rear face
    # (chamber 0's painted yellow, so each step reads from first person), origin at its center.
    c = (0.0, 0.02 - 0.042, -0.07)  # the top chamber on the bore (y 0.02)
    tb((c[0], c[1], c[2] + 0.07), (c[0], c[1], c[2] - 0.07), 0.068, acc, sides=16, p="Drum")
    for zz in (0.055, -0.055):
        tb((c[0], c[1], c[2] + zz + 0.006), (c[0], c[1], c[2] + zz - 0.006), 0.071, "gun_dk", sides=16, p="Drum")
    for k in range(6):
        t = 2 * math.pi * k / 6 + math.pi / 6  # chambers at 30, 90 (top), 150 ... deg
        x, y = c[0] + 0.042 * math.cos(t), c[1] + 0.042 * math.sin(t)
        tb((x, y, c[2] - 0.069), (x, y, c[2] - 0.073), 0.019, "gun_dk", sides=8, p="Drum")      # chamber mouth
        tb((x, y, c[2] - 0.072), (x, y, c[2] - 0.076), 0.014, "hazard" if k == 0 else "brass", sides=8, p="Drum")
        t2 = t + math.pi / 6
        x2, y2 = c[0] + 0.069 * math.cos(t2), c[1] + 0.069 * math.sin(t2)
        tb((x2, y2, c[2] + 0.05), (x2, y2, c[2] - 0.05), 0.0045, "gun_dk", sides=6, p="Drum")  # flutes
        mark = "hazard" if k == 0 else "stripe"
        xs, ys = c[0] + 0.0695 * math.cos(t), c[1] + 0.0695 * math.sin(t)
        bx((xs, ys, c[2]), (0.0025, 0.0065, 0.047), mark, roll=math.degrees(t), p="Drum")      # stripe
        xr, yr = c[0] + 0.064 * math.cos(t), c[1] + 0.064 * math.sin(t)
        bx((xr, yr, c[2] + 0.0705), (0.004, 0.004, 0.002), mark, roll=math.degrees(t), p="Drum")  # rear tick
    for k in range(6):                                                        # rear chamber mouths
        t = 2 * math.pi * k / 6 + math.pi / 6
        x, y = c[0] + 0.042 * math.cos(t), c[1] + 0.042 * math.sin(t)
        tb((x, y, c[2] + 0.069), (x, y, c[2] + 0.073), 0.018, "black", sides=8, p="Drum")
    tb((c[0], c[1], c[2] + 0.072), (c[0], c[1], c[2] - 0.078), 0.014, "gun_lt", sides=12, p="Drum")  # axle, clear of the frame
    # A grenade pushed into a chamber on reload (hidden at rest), pointing along -z.
    tb((0.0, 0.0, 0.03), (0.0, 0.0, -0.03), 0.017, "gun_dk", sides=12, p="Round")
    bl((0.0, 0.0, -0.03), 0.017, "brass", rings=4, sides=12, p="Round")
    tb((0.0, 0.0, 0.005), (0.0, 0.0, -0.005), 0.0175, "acc_gl", sides=12, p="Round")
    sights((0.0, 0.13, -0.13), (0.0, 0.13, -0.435))
    empty("DrumHinge", (-0.07, -0.075, -0.07))
    muzzle(-0.52, 0.02)
    return {"Drum": c, "Round": (0.0, 0.0, 0.0)}


def bat():
    # A taped-up wooden bat with nails through the end, a crack and a bottle-cap sticker.
    cone((0.0, 0.0, 0.03), (0.0, 0.0, -0.4), 0.021, 0.03, "bat_wood", sides=16)
    cone((0.0, 0.0, -0.4), (0.0, 0.0, -0.74), 0.03, 0.05, "bat_wood", sides=16)
    cone((0.0, 0.0, -0.74), (0.0, 0.0, -0.78), 0.05, 0.04, "bat_wood", sides=16)
    tb((0.0, 0.0, 0.03), (0.0, 0.0, 0.055), 0.03, "wood_gun_dk", sides=16)   # knob
    for k in range(5):                                                        # grip tape
        tb((0.0, 0.0, 0.02 - k * 0.04), (0.0, 0.0, -0.012 - k * 0.04), 0.024 + k * 0.0006, "grip", sides=16)
    bx((0.0, -0.03, -0.19), (0.008, 0.02, 0.002), "grip", pitch=20)          # loose tape end
    for k, a in enumerate((20, 110, 200, 290)):                               # grain streaks
        t = math.radians(a)
        r0, r1 = 0.03, 0.047
        bx((0.98 * r1 * math.cos(t), 0.98 * r1 * math.sin(t), -0.625 + k * 0.02), (0.002, 0.002, 0.07), "wood_gun", roll=a)
    tb((0.0, 0.0, -0.55), (0.0, 0.0, -0.59), 0.046, "tape", sides=16)        # duct tape band
    bx((0.0, 0.035, -0.57), (0.012, 0.012, 0.002), "tape", pitch=60)
    bx((0.04, 0.012, -0.67), (0.002, 0.003, 0.05), "wood_gun_dk", yaw=8)      # crack
    for k, (yaw, z) in enumerate(((0, -0.66), (60, -0.7), (130, -0.64), (190, -0.69), (250, -0.72), (310, -0.67), (35, -0.75))):
        t = math.radians(yaw)
        a = (0.03 * math.cos(t), 0.03 * math.sin(t), z)
        b = (0.085 * math.cos(t), 0.085 * math.sin(t), z + 0.012)
        tb(a, b, 0.004, "nail", sides=6)
        bl(b, 0.007, "nail", rings=3, sides=8)
    tb((0.0, 0.03, -0.32), (0.0, 0.033, -0.32), 0.012, "acc_gl", sides=12)    # bottle cap
    bx((0.033, 0.0, -0.32), (0.002, 0.012, 0.045), "sticker")                 # brand label
    muzzle(-0.8, 0.0)
    return {}


def grenade():
    # The launcher's round: a squat pill with a red band, rivets and a fuse cap, pointing along -Z.
    tb((0.0, 0.0, 0.05), (0.0, 0.0, -0.05), 0.1, "gun_dk", sides=18)
    bl((0.0, 0.0, -0.05), 0.1, "gun_dk", rings=6, sides=18)
    bl((0.0, 0.0, 0.05), 0.1, "gun_dk", rings=6, sides=18)
    tb((0.0, 0.0, 0.025), (0.0, 0.0, -0.025), 0.104, "acc_gl", sides=18)
    for k in range(8):
        t = 2 * math.pi * k / 8
        bl((0.105 * math.cos(t), 0.105 * math.sin(t), 0.0), 0.007, "gun_lt", rings=3, sides=6)
    tb((0.0, 0.0, -0.14), (0.0, 0.0, -0.17), 0.03, "hazard", sides=12)
    tb((0.0, 0.0, 0.13), (0.0, 0.0, 0.16), 0.045, "brass", sides=12)
    knurl((0.0, 0.0, 0.13), (0.0, 0.0, 0.16), 0.047, 2, "gun_dk")
    return {}


# ------------------------------------------------------------------------------------------------
def _join(name, objs, pivot):
    """Bevels every piece (modifier evaluated, no operators), joins them into one mesh object
    `name` with one material slot per material, its origin at `pivot` (Godot coords) or 0."""
    for o in objs:
        m = o.modifiers.new("Bevel", "BEVEL")
        # A small piece keeps its shape: the bevel is at most a quarter of its thinnest side.
        m.width = min(o.get("bevel", BEVEL), 0.25 * min(o.dimensions))
        m.segments = 1
        m.limit_method = "ANGLE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    mats = []
    bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        # Curved pieces smooth (art audit): under 40 degrees, so the 45-degree bevel chamfers of a
        # box stay crisp while 10- and 12-sided barrels, scopes and drums shade round.
        smooth_round(me, WEAPON_ROUND_DEG)
        src = o.data.materials
        for poly in me.polygons:
            mt = src[poly.material_index] if len(src) else None
            if mt not in mats:
                mats.append(mt)
            poly.material_index = mats.index(mt)
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    org = g2b(pivot) if pivot is not None else Vector((0.0, 0.0, 0.0))
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=-org)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mt in mats:
        out.materials.append(mt)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(name, out)
    ob.location = org
    S["coll"].objects.link(ob)
    return ob


def build(wid):
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    pivots = globals()[wid]()
    tris = 0
    for name, objs in S["parts"].items():
        ob = _join(name, objs, pivots.get(name))
        me = ob.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    blend = ROOT + "assets/source/weapons/%s.blend" % wid
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")  # no .blend1 backup beside the source
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=OUT + wid + ".glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    print("%s: %d tris, parts %s" % (wid, tris, sorted(S["parts"].keys())))
    return tris


def build_all():
    return {w: build(w) for w in WEAPONS}


if __name__ == "__main__":
    build_all()
