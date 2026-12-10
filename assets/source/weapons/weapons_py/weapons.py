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
# Rounded edges (keter, 2026-12-10: "smoothing models out a lot more", still gritty and tough): a
# gun's bevels get this many segments, so a 90-degree edge turns in 30-degree steps and shades round
# (under WEAPON_ROUND_DEG) instead of showing one flat chamfer. The rifle first; the other guns join
# with their gap pass (audit.py lists their slits), keeping one flat chamfer until then.
BEVEL_SEGMENTS = {"ar": 3}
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


def arc_band(cx, cy, z0, z1, r0, r1, a0, a1, m, n=14, p="Body"):
    """A curved strip round the z axis from a0 to a1 degrees, between radii r0 and r1, as ONE smooth
    swept piece (ring() beads a small arc: every block of it gets its own bevel)."""
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        rings.append([bm.verts.new(g2b((cx + r * math.cos(t), cy + r * math.sin(t), z)))
                      for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for q0, q1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((q0[k], q0[(k + 1) % 4], q1[(k + 1) % 4], q1[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Arc")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(m))
    ob = bpy.data.objects.new(_name("P"), me)
    S["coll"].objects.link(ob)
    ob["nonconvex"] = 1
    ob["bevel"] = 0.0005
    return part(p, ob)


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
def grip_with_grooves(c, h, pitch, cap=False, up=0.0):
    """A pistol grip with three finger grooves seated in its front face (and a cap under it), all
    turned with the grip about its centre so the grooves stay on the face. `up` lengthens only its top,
    so a tilted grip's front corner is buried in the receiver, bevel and all."""
    part("Body", obox("P", (c[0], c[1] + up * 0.5, c[2]), (h[0], h[1] + up * 0.5, h[2]), "grip", pitch=pitch, pivot=c))
    for k in range(3):
        g = (c[0], c[1] + h[1] * (0.35 - 0.42 * k), c[2] - h[2] + 0.002)
        part("Body", obox("P", g, (h[0] + 0.001, 0.004, 0.004), "gun_dk", pitch=pitch, pivot=c))
    if cap:
        part("Body", obox("P", (c[0], c[1] - h[1], c[2]), (h[0] + 0.002, 0.005, h[2] + 0.004), "gun_dk", pitch=pitch, pivot=c))


def curved_mag(top, a0, a1, length, w, d0, d1, ch, m, acc, n=10, rib=True):
    """A banana magazine as ONE smooth swept piece (no stacked blocks): a cut-corner section
    (half-width w, half-depth d0 -> d1) swept from `top` down an arc that tilts forward from a0 to
    a1 degrees; optional side ribs swept along the same arc; a base plate in `acc` at the end."""
    import bmesh as _bm
    def frames():
        y, z = top[1], top[2]
        out = []
        step = length / n
        for i in range(n + 1):
            t = i / n
            a = math.radians(a0 + (a1 - a0) * t)
            out.append(((top[0], y, z), (0.0, -math.cos(a), -math.sin(a)), (0.0, -math.sin(a), math.cos(a)), t))
            am = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
            y += -math.cos(am) * step
            z += -math.sin(am) * step
        return out
    def sweep(xo, hw, hd, chh, mk, i0=0, i1=None, bevel=0.0015):
        bm = _bm.new()
        rings = []
        for (c, T, N, t) in frames()[i0:i1]:
            dd = hd(t)
            prof = [(-hw + chh, -dd), (hw - chh, -dd), (hw, -dd + chh), (hw, dd - chh),
                    (hw - chh, dd), (-hw + chh, dd), (-hw, dd - chh), (-hw, -dd + chh)]
            rings.append([bm.verts.new(g2b((c[0] + xo + px, c[1] + N[1] * pn, c[2] + N[2] * pn))) for (px, pn) in prof])
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(8):
                bm.faces.new((r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        _bm.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new("Mag")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat(mk))
        ob = bpy.data.objects.new(_name("P"), me)
        S["coll"].objects.link(ob)
        ob["nonconvex"] = 1
        ob["bevel"] = bevel
        return part("Mag", ob)
    sweep(0.0, w, lambda t: d0 + (d1 - d0) * t, ch, m)
    if rib:
        for sx in (-1, 1):
            sweep(sx * (w - 0.001), 0.0025, lambda t: 0.4 * (d0 + (d1 - d0) * t), 0.001, "gun", 1, -1, bevel=0.0003)  # ribs stop short of both ends; a bevel under their 1 mm corners
    c, T, N, _ = frames()[-1]
    part("Mag", obox("P", (c[0], c[1] + T[1] * 0.004, c[2] + T[2] * 0.004), (w + 0.002, 0.006, d1 + 0.003), acc, pitch=a1))


AR_VARIANT = "akm"   # 2026-12-08 remodel candidates: "akm" or "m4"; keter picks one


def ar():
    return ar_m4() if AR_VARIANT == "m4" else ar_akm()


def ar_m4():
    """Remodel candidate 2026-12-08: the AR-15 shape rebuilt chunkier from cut-corner sections, like
    the shotgun remodel: a fat round-cornered hand guard, flared magwell, A-frame front sight."""
    acc = "acc_ar"
    # Upper and lower receivers, the magwell flaring out at its mouth.
    loft([(-0.15, octp(0.028, 0.0, 0.046, 0.01)), (0.14, octp(0.028, 0.0, 0.046, 0.01))], "gun")
    loft([(-0.12, octp(0.027, -0.046, 0.002, 0.009)), (0.12, octp(0.027, -0.046, 0.002, 0.009))], "gun_lt")
    loft([(-0.112, octp(0.026, -0.05, -0.03, 0.006)), (-0.038, octp(0.026, -0.05, -0.03, 0.006))], "gun_lt")
    loft([(-0.116, octp(0.03, -0.072, -0.05, 0.007)), (-0.034, octp(0.03, -0.072, -0.05, 0.007))], "gun")
    bx((0.0288, 0.024, -0.03), (0.0012, 0.013, 0.05), "gun_lt")               # dust cover, seated on the upper
    tb((0.024, 0.032, 0.05), (0.04, 0.032, 0.05), 0.008, "gun_lt", sides=10)  # forward assist
    bx((-0.0285, -0.02, 0.05), (0.003, 0.006, 0.014), "gun_dk", pitch=30)     # selector
    bx((-0.0285, -0.03, -0.02), (0.003, 0.01, 0.006), "gun_dk")               # mag release
    for z in (-0.11, 0.1):
        screws_lr(-0.02, z, 0.027)
    bx((0.0278, -0.022, -0.06), (0.0015, 0.014, 0.02), "sticker")             # smiley
    bx((0.0305, -0.02, -0.06), (0.0015, 0.004, 0.004), "gun_dk")
    # Flat-top rail (stops ahead of the charging handle).
    bx((0.0, 0.051, -0.045), (0.017, 0.006, 0.13), "gun_dk")
    for k in range(8):
        bx((0.0, 0.0585, -0.16 + k * 0.032), (0.016, 0.0025, 0.008), "gun_lt")
    # Fat hand guard with vent slots, side and bottom rails, end caps.
    loft([(-0.15, octp(0.035, -0.041, 0.045, 0.015)), (-0.39, octp(0.035, -0.041, 0.045, 0.015))], acc)
    for side in (-1, 1):
        for k in range(4):
            bx((side * 0.0355, 0.016, -0.2 - k * 0.045), (0.0015, 0.012, 0.012), "gun_dk")
        bx((side * 0.0365, -0.018, -0.27), (0.003, 0.005, 0.1), "gun_dk")
    bx((0.0, -0.041, -0.27), (0.012, 0.004, 0.09), "gun_dk")
    loft([(-0.388, octp(0.03, -0.034, 0.04, 0.012)), (-0.4, octp(0.03, -0.034, 0.04, 0.012))], "gun_dk")
    tape_band(-0.235, -0.21, 0.036, 0.044, 0.002, pad=0.007)
    bx((0.0415, -0.059, -0.2225), (0.0012, 0.012, 0.0115), "tape", roll=12)  # torn end peeling off the band's lower right corner
    # Barrel, A-frame front sight on the gas block, birdcage flash hider.
    tb((0.0, 0.01, -0.39), (0.0, 0.01, -0.53), 0.014, "gun_dk", sides=16)
    loft([(-0.42, octp(0.015, -0.006, 0.03, 0.006)), (-0.445, octp(0.015, -0.006, 0.03, 0.006))], "gun")
    part("Body", hull("P", [(x, y, z) for x in (-0.012, 0.012) for (y, z) in
                            ((0.028, -0.418), (0.028, -0.447), (0.06, -0.428), (0.06, -0.437))], "gun", collide=False))
    bx((0.0, 0.073, -0.4325), (0.0025, 0.015, 0.003), "gun_lt")               # post, tip at 0.088
    for x in (-0.011, 0.011):
        bx((x, 0.07, -0.4325), (0.002, 0.018, 0.0055), "gun")                  # ears
    tb((0.0, 0.01, -0.525), (0.0, 0.01, -0.575), 0.019, "gun", sides=14)
    for k in range(3):
        bx((0.0, 0.01, -0.538 - k * 0.013), (0.0195, 0.0045, 0.003), "gun_dk")
    tb((0.0, 0.01, -0.574), (0.0, 0.01, -0.58), 0.009, "gun_dk", sides=12)    # bore
    # Grip with finger grooves, trigger guard, trigger.
    grip_with_grooves((0.0, -0.08, 0.07), (0.02, 0.052, 0.026), -15)
    bx((0.0, -0.062, 0.0), (0.004, 0.003, 0.034), "gun_dk")
    bx((0.0, -0.054, -0.032), (0.004, 0.008, 0.003), "gun_dk")
    bx((0.0, -0.052, 0.018), (0.003, 0.012, 0.004), "gun_lt", pitch=-20)      # trigger
    # Buffer tube and a chunky collapsible stock, cheek riser, butt pad, sling loop.
    tb((0.0, 0.0, 0.13), (0.0, 0.0, 0.25), 0.02, "gun", sides=14)
    tb((0.0, 0.0, 0.138), (0.0, 0.0, 0.148), 0.024, "gun_lt", sides=14)
    loft([(0.185, octp(0.028, -0.075, 0.03, 0.012)), (0.286, octp(0.028, -0.09, 0.03, 0.012))], acc)
    ribs((0.0, -0.066, 0.24), (0.0305, 0.003, 0.03), 3, 0.014, "gun_dk", axis="y")
    loft([(0.284, octp(0.03, -0.093, 0.033, 0.013)), (0.298, octp(0.03, -0.093, 0.033, 0.013))], "grip")
    bx((0.0285, -0.01, 0.235), (0.0015, 0.012, 0.03), "sticker_pink")
    tb((-0.034, -0.05, 0.21), (-0.024, -0.05, 0.21), 0.007, "gun_lt", sides=8)
    # Magazine (out and in on reload): one smooth gentle curve, ribbed, accent base plate, origin at its top.
    curved_mag((0.0, -0.036, -0.075), 6.0, 18.0, 0.135, 0.019, 0.03, 0.028, 0.006, "gun_dk", acc)
    bx((0.0, -0.036, -0.07), (0.006, 0.004, 0.018), "brass", p="Mag")
    # Charging handle (racked on an empty reload): a T at the back of the upper.
    bx((0.0, 0.05, 0.13), (0.03, 0.006, 0.008), "gun_dk", p="Charge")
    bx((0.0, 0.05, 0.11), (0.006, 0.005, 0.02), "gun_dk", p="Charge")
    sights((0.0, 0.088, 0.07), (0.0, 0.088, -0.4325))
    muzzle(-0.58, 0.01)
    return {"Mag": (0.0, -0.04, -0.075), "Charge": (0.0, 0.05, 0.12)}


def ar_akm():
    """Remodeled 2026-12-08 as a chunky AKM (references: creation-reference weapons/akm): stamped
    receiver with a ribbed dust cover, rifle-blue furniture, gas tube over the barrel, the front
    sight tower out at the muzzle, a slanted brake and a long curved magazine. The grip, the
    magazine's pivot, the hand-guard and the sight line stay where the hands and aiming expect them."""
    acc = "acc_ar"
    # Receiver: a cut-corner box, the dust cover a rounder shell on top with a rib down its middle.
    loft([(-0.162, octp(0.027, -0.04, 0.03, 0.008)), (0.13, octp(0.027, -0.04, 0.03, 0.008))], "gun")
    loft([(-0.1, octp(0.024, 0.024, 0.052, 0.012)), (0.122, octp(0.024, 0.024, 0.05, 0.012))], "gun_lt")
    bx((0.0, 0.0513, 0.01), (0.005, 0.0025, 0.1), "gun")                      # dust cover rib
    bx((0.0, 0.048, 0.12), (0.008, 0.005, 0.008), "gun_dk")                  # cover latch at the back
    # Rear sight block ahead of the cover; its leaf is gone: the red dot replaces it.
    loft([(-0.165, octp(0.015, 0.02, 0.057, 0.006)), (-0.1, octp(0.015, 0.02, 0.057, 0.006))], "gun")
    bx((0.0, 0.0585, -0.13), (0.008, 0.0025, 0.014), "gun_dk")                # the leaf's empty seat
    red_dot()
    # Rivets and the trunnion plates, both sides.
    for side in (-1, 1):
        bx((side * 0.0275, -0.012, -0.12), (0.0015, 0.02, 0.022), "gun_dk")   # front trunnion plate
        for z in (-0.135, -0.105):
            screw((side * 0.0295, -0.025, z), "x", r=0.004)                    # on the plate
        for z in (0.0, 0.11):
            screw((side * 0.027, -0.025, z), "x", r=0.004)
        screw((side * 0.0295, 0.0, -0.12), "x", r=0.004)
    # Right side: the long safety lever and the charging handle's slot.
    bx((0.0285, 0.009, 0.045), (0.0015, 0.006, 0.055), "gun_dk", pitch=-3)   # below the handle's path (its clearance)
    bx((0.0305, 0.0, 0.1), (0.002, 0.01, 0.006), "gun_dk")                    # its thumb tab
    bx((0.0275, 0.022, 0.068), (0.0012, 0.0035, 0.054), "gun_dk")               # slot the handle runs in
    # Rifle-blue furniture: a fat lower hand guard and an upper guard round the gas tube.
    loft([(-0.165, octp(0.03, -0.037, 0.017, 0.011)), (-0.34, octp(0.03, -0.037, 0.017, 0.011))], acc)
    up = [(-0.017, 0.0145), (0.017, 0.0145), (-0.017, 0.038), (0.017, 0.038), (-0.008, 0.047), (0.008, 0.047)]  # flat foot on the lower guard: no slit
    loft([(-0.157, up), (-0.31, up)], acc)
    for z in (-0.205, -0.295, -0.316):                                         # finger grooves, clear of the tape
        bx((0.0, -0.0385, z), (0.02, 0.002, 0.006), "gun_dk")
    loft([(-0.158, octp(0.034, -0.042, 0.023, 0.013)), (-0.174, octp(0.034, -0.042, 0.023, 0.013))], "gun_dk")
    loft([(-0.334, octp(0.033, -0.041, 0.03, 0.013)), (-0.35, octp(0.033, -0.041, 0.03, 0.013))], "gun_dk")   # up round the gas tube
    # Duct tape wrapped tight round each guard (1.5 mm proud, following their cut corners; a fine
    # bevel so the soft edge does not dip under the guard and leave the band's edge ragged).
    loft([(-0.268, octp(0.0315, -0.0385, 0.0185, 0.0115)), (-0.248, octp(0.0315, -0.0385, 0.0185, 0.0115))], "tape", bevel=0.0008)
    upt = [(-0.0185, 0.0165), (0.0185, 0.0165), (-0.0185, 0.0385), (0.0185, 0.0385), (-0.0085, 0.0485), (0.0085, 0.0485)]
    loft([(-0.268, upt), (-0.248, upt)], "tape", bevel=0.0008)
    bx((-0.0275, -0.044, -0.258), (0.0012, 0.012, 0.0098), "tape", roll=-12)  # torn end peeling off the band's lower left corner, as wide as it
    # Barrel, gas tube and block, cleaning rod, front sight tower, slanted brake.
    tb((0.0, 0.0, -0.15), (0.0, 0.0, -0.545), 0.013, "gun_dk", sides=16)
    tb((0.0, 0.034, -0.305), (0.0, 0.034, -0.41), 0.0095, "gun", sides=12)
    for k in range(3):
        bx((0.0, 0.034, -0.33 - k * 0.022), (0.0101, 0.003, 0.004), "gun_dk")   # vent holes
    loft([(-0.4, octp(0.014, -0.014, 0.046, 0.006)), (-0.43, octp(0.014, -0.014, 0.046, 0.006))], "gun")
    tb((0.0, -0.0152, -0.342), (0.0, -0.0152, -0.5), 0.004, "gun_lt", sides=8)   # cleaning rod, snug under the barrel
    loft([(-0.485, octp(0.015, -0.03, 0.022, 0.006)), (-0.515, octp(0.015, -0.03, 0.022, 0.006))], "gun")
    # Front sight (references: creation-reference weapons/akm/iron-sights): a narrow A-frame you can see
    # through from the side, one short post, and low ears curving round it, open at the top.
    for z0, z1 in ((-0.488, -0.4965), (-0.512, -0.5035)):
        part("Body", hull("P", [(x, y, z + d) for x in (-0.006, 0.006) for (y, z) in ((0.018, z0), (0.056, z1))
                                for d in (-0.0025, 0.0025)], "gun", collide=False))
    bx((0.0, 0.0585, -0.5), (0.0065, 0.0055, 0.0065), "gun")                  # head the post and ears stand on
    screw((0.0065, 0.0575, -0.5), "x", r=0.003)
    bx((0.0, 0.0693, -0.5), (0.003, 0.0067, 0.003), "gun_dk")                 # post, tip at 0.076
    arc_band(0.0, 0.076, -0.504, -0.496, 0.011, 0.0135, 155.0, 385.0, "gun")
    pts = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        x, y = math.cos(t), math.sin(t)
        pts.append((0.017 * x, 0.017 * y, -0.528))
        pts.append((0.017 * x, 0.017 * y, -0.566 - 0.01 * (0.5 - 0.5 * y)))   # longer at the bottom
    part("Body", hull("P", pts, "gun", collide=False))
    tb((0.0, 0.0, -0.566), (0.0, 0.0, -0.578), 0.0075, "gun_dk", sides=12)    # bore
    bx((0.0, 0.0175, -0.547), (0.004, 0.001, 0.012), "gun_dk")                # brake port on top
    # Trigger guard, trigger, chunky grip with grooves.
    # The guard is a closed loop: up into the receiver in front, back into the grip (no floating bar),
    # and the trigger hangs free inside it with clearance over the bar (it no longer pokes into it).
    bx((0.0, -0.0605, 0.0025), (0.0045, 0.0035, 0.0375), "gun_dk")           # bottom bar, its back end in the grip
    bx((0.0, -0.0485, -0.033), (0.0045, 0.0135, 0.004), "gun_dk")            # front upright
    bx((0.0, -0.045, -0.006), (0.003, 0.008, 0.004), "gun_lt", pitch=-20)    # trigger, 4 mm over the bar
    grip_with_grooves((0.0, -0.08, 0.062), (0.02, 0.055, 0.026), -18, cap=True, up=0.01)  # top corners over 1 cm up into the receiver
    # Fixed stock dropping away from the receiver, butt plate, sling loop, stickers.
    loft([(0.115, octp(0.022, -0.036, 0.028, 0.008)), (0.2, octp(0.021, -0.055, 0.02, 0.008)),
          (0.295, octp(0.026, -0.1, 0.018, 0.01))], acc)
    loft([(0.286, octp(0.027, -0.103, 0.021, 0.01)), (0.3, octp(0.027, -0.103, 0.021, 0.01))], "gun_dk")
    tb((-0.03, -0.075, 0.27), (-0.015, -0.075, 0.27), 0.007, "gun_lt", sides=8)
    bx((0.025, -0.04, 0.24), (0.0015, 0.016, 0.028), "sticker", pitch=-10)
    bx((0.0275, -0.04, 0.24), (0.0015, 0.004, 0.004), "gun_dk")
    bx((0.0278, -0.012, -0.05), (0.0015, 0.012, 0.016), "sticker_pink")       # receiver sticker
    # Magazine (out and in on reload): one smooth banana curve with side ribs, origin at its top.
    curved_mag((0.0, -0.034, -0.074), 8.0, 34.0, 0.16, 0.017, 0.032, 0.027, 0.006, "gun_dk", acc)
    bx((0.0, -0.03, -0.072), (0.006, 0.004, 0.018), "brass", p="Mag")         # top round, up in the receiver
    # Charging handle on the right (racked on an empty reload): a stalk and a round knob.
    bx((0.0359, 0.022, 0.03), (0.0081, 0.004, 0.005), "gun_dk", p="Charge")   # stem down into its slot
    tb((0.042, 0.022, 0.03), (0.052, 0.022, 0.03), 0.0075, "gun_dk", sides=10, p="Charge")
    sights((0.0, RD_Y, 0.07), (0.0, RD_Y, RD_LENS_Z))   # the dot's line; SightFront on the lens
    muzzle(-0.578, 0.0)
    return {"Mag": (0.0, -0.04, -0.075), "Charge": (0.036, 0.022, 0.03)}


# Red dot (docs/decisions/2026-12-10-ak-red-dot.md; references: creation-reference weapons/akm/red-dot):
# a chunky open reflex sight on an AK side-rail mount that arches over the dust cover from the left,
# set well back over the cover so its window frames a good share of the screen when aiming. The dot's
# line sits RD_Y high, 3 cm over the front post tip (0.076), and the window's floor RD_BOT is high
# enough that the post shows in the lower third of the window (lower-third co-witness). The glass is
# its own part, "Lens": Godot draws it as tinted glass for others and with the dot shader in your own
# view (player/view_lens.gdshader).
RD_Y = 0.106        # the sight line: where the window's straight sides meet its round top
RD_LENS_Z = 0.045   # the glass
RD_R = 0.022        # the window: straight sides from RD_BOT up to RD_Y, a round top of this radius
RD_BOT = 0.09
RD_W = 0.0065       # the frame's thickness round the window


def red_dot():
    hood_z0, hood_z1 = RD_LENS_Z - 0.008, RD_LENS_Z + 0.008
    ro = RD_R + RD_W
    sill = 0.0705   # the hood's feet, sunk into the saddle (its top at 0.074): no slit under them
    # Everything seats in its neighbor (keter, 2026-12-10: no gaps): the clamp and the arm press into
    # the receiver and dust cover, the saddle sits down over the cover, the hood and emitter stand in it.
    # Clamp on the receiver's left side rail (hidden inside it), its throw lever and blue tab.
    bx((-0.0335, -0.004, 0.052), (0.0075, 0.016, 0.03), "gun")                    # clamp block, x -0.041..-0.026
    for z in (0.034, 0.07):
        screw((-0.041, -0.004, z), "x", r=0.0042)
    bx((-0.0428, -0.017, 0.05), (0.002, 0.0035, 0.026), "gun_dk", pitch=-8)       # throw lever, lying back
    tb((-0.0425, -0.017, 0.074), (-0.0475, -0.017, 0.074), 0.005, "acc_ar", sides=10)   # its blue tab
    # The arm climbs hugging the receiver and the dust cover's side, up into the saddle.
    part("Body", hull("P", [(x, y, z) for z in (0.026, 0.078) for (x, y) in
                            ((-0.026, 0.004), (-0.038, 0.004), (-0.019, 0.029), (-0.017, 0.046),
                             (-0.017, 0.056), (-0.038, 0.056))], "gun", collide=False))
    for z in (0.04, 0.064):                                                        # lightening cuts on the arm
        bx((-0.0383, 0.0275, z), (0.0012, 0.0155, 0.007), "gun_dk")
    tape_wrap = [(-0.0398, 0.012), (-0.0398, 0.02), (-0.0255, 0.012), (-0.0255, 0.02)]
    part("Body", hull("P", [(x, y, z) for z in (0.049, 0.055) for (x, y) in tape_wrap], "tape", collide=False))  # tape round the arm
    # Saddle: one chunky plate straddling the dust cover (its top 0.052), the optic's base.
    def saddle(hw):  # its cheeks run down and in onto the cover's sides, so nothing overhangs a slit
        return [(-0.0245, 0.036), (0.0245, 0.036), (-hw, 0.05), (hw, 0.05), (-hw, 0.0715), (hw, 0.0715),
                (-hw + 0.0025, 0.074), (hw - 0.0025, 0.074)]
    # Wide enough that the hood's posts stand on its flat top, clear of the edge's slope (no clipping).
    loft([(0.022, saddle(0.0355)), (0.084, saddle(0.0335))], "gun_lt")
    bx((0.0, 0.06, 0.06), (0.0367, 0.0025, 0.0025), "gun_dk")                     # recoil lug through it
    bx((0.024, 0.0732, 0.0315), (0.006, 0.002, 0.006), "gun")                      # chipped paint, bare metal
    # Hood: a deep sill, two side posts and a round top: a tough, chunky window.
    # The posts stand a touch proud of the round top and run up past its ends, so the joint is a
    # clean step, not a bevelled groove between two butted pieces.
    p0, p1, top = RD_R - 0.0012, ro + 0.0015, RD_Y + 0.0035
    for sx in (-1, 1):
        bx((sx * (p0 + p1) * 0.5, (sill + top) * 0.5, RD_LENS_Z),
           ((p1 - p0) * 0.5, (top - sill) * 0.5, (hood_z1 - hood_z0) * 0.5 + 0.003), "gun")   # past the lip in front
        screw((sx * (p1 + 0.0002), 0.084, RD_LENS_Z), "x", r=0.0032)
    bx((0.0, (sill + RD_BOT) * 0.5, RD_LENS_Z), (RD_R + 0.0005, (RD_BOT - sill) * 0.5, (hood_z1 - hood_z0) * 0.5), "gun")
    bx((0.0, 0.0785, hood_z0 - 0.0006), (0.012, 0.006, 0.0008), "sticker")      # warning sticker on the sill's face, down to the saddle
    arc_band(0.0, RD_Y, hood_z0, hood_z1, RD_R, ro, 0.0, 180.0, "gun", n=18)
    arc_band(0.0, RD_Y, hood_z0 - 0.0015, hood_z0, RD_R - 0.0015, ro + 0.001, -2.0, 182.0, "gun_dk", n=18)   # front lip
    arc_band(0.0, RD_Y, hood_z0, hood_z0 + 0.006, ro - 0.0005, ro + 0.0016, 62.0, 118.0, "tape", n=6)   # tape on the hood, butted to the lip
    # The emitter block behind the window, kept low under the line of sight: brightness buttons on
    # the left, battery cap and blue windage turret on the right.
    def emitter(hw, top):  # flat-footed, standing in the saddle
        return [(-hw, 0.071), (hw, 0.071), (-hw, top - 0.004), (hw, top - 0.004), (-hw + 0.004, top), (hw - 0.004, top)]
    loft([(hood_z1 - 0.001, emitter(0.025, 0.081)), (0.079, emitter(0.022, 0.079))], "gun")
    bx((-0.0238, 0.0755, hood_z1 + 0.0105), (0.0016, 0.0028, 0.0085), "gun_dk")   # + / - rocker button
    tb((0.021, 0.0755, hood_z1 + 0.01), (0.027, 0.0755, hood_z1 + 0.01), 0.005, "acc_ar", sides=12)
    tb((0.0228, 0.0755, hood_z1 + 0.01), (0.0258, 0.0755, hood_z1 + 0.01), 0.0063, "gun_dk", sides=12)   # its grip band
    tb((0.0, 0.0755, 0.078), (0.0, 0.0755, 0.0815), 0.0042, "gun_lt", sides=12)   # battery cap on the back
    bx((0.0, 0.0755, 0.0817), (0.003, 0.0006, 0.0015), "gun_dk")                  # its coin slot
    # The glass: one D-shaped pane seated in the hood's posts, sill and top.
    pts = []
    for i in range(17):
        t = math.pi * i / 16
        for z in (RD_LENS_Z - 0.0015, RD_LENS_Z + 0.0015):
            pts.append((math.cos(t) * (RD_R + 0.0005), RD_Y + math.sin(t) * (RD_R + 0.0005), z))
    for sx in (-1, 1):
        for z in (RD_LENS_Z - 0.0015, RD_LENS_Z + 0.0015):
            pts.append((sx * (RD_R + 0.0005), RD_BOT - 0.0005, z))
    part("Lens", hull("P", pts, "lens", collide=False))


def octp(hw, y0, y1, ch):
    """A box cross-section (x, y) of half-width hw from y0 to y1 with its four corners cut by ch."""
    return [(sx * (hw - ch), y) for sx in (-1, 1) for y in (y0, y1)] + \
           [(sx * hw, y) for sx in (-1, 1) for y in (y0 + ch, y1 - ch)]


def loft(sections, m, p="Body", bevel=None):
    """One convex piece through cross-sections [(z, [(x, y), ...]), ...]: tapered stocks, rounded
    receivers and hand guards that boxes cannot make."""
    ob = part(p, hull("P", [(x, y, z) for (z, prof) in sections for (x, y) in prof], m, collide=False))
    if bevel is not None:
        ob["bevel"] = bevel
    return ob


def shotgun():
    """Remodeled 2026-12-08: every piece seats in its neighbor (the stock, trigger guard and sling
    loop floated), cut-corner cross-sections shade round, the top is narrow and low so the aimed gun
    covers less of the view, and the gun is 7 cm shorter."""
    acc = "acc_shotgun"
    # Receiver, with the loading port a real slot up into it (dark walls), so a shell pushed in on reload
    # goes into an opening instead of through a solid plate; ahead of the slot the receiver hides it.
    receiver = loft([(-0.13, octp(0.03, -0.05, 0.052, 0.013)), (0.13, octp(0.03, -0.05, 0.052, 0.013))], "gun")
    carve(receiver, [obox("Cut", (0.0, -0.035, -0.03), (0.0135, 0.02, 0.05), "gun_dk")])
    bx((0.0, 0.0535, -0.035), (0.008, 0.003, 0.075), "gun_lt")               # top rib, stopping short of the eye when aimed
    for side in (-1, 1):                                                      # engraved side panel
        bx((side * 0.0305, 0.0, 0.0), (0.0012, 0.026, 0.09), "gun_lt")
        for z in (-0.078, 0.078):
            screw((side * 0.0317, 0.02, z), "x")
            screw((side * 0.0317, -0.02, z), "x")
    bx((0.0318, 0.008, -0.03), (0.0012, 0.014, 0.04), "gun_dk")              # ejection port, proud of the panel
    tb((0.0, 0.02, -0.12), (0.0, 0.02, -0.6), 0.02, "gun_dk", sides=16)      # barrel
    tb((0.0, 0.02, -0.585), (0.0, 0.02, -0.61), 0.024, "gun", sides=16)      # muzzle ring
    tb((0.0, -0.019, -0.12), (0.0, -0.019, -0.54), 0.018, "gun", sides=14)   # tube magazine, seated under the barrel
    tb((0.0, -0.019, -0.535), (0.0, -0.019, -0.56), 0.0205, "gun_dk", sides=12)
    knurl((0.0, -0.019, -0.538), (0.0, -0.019, -0.556), 0.0225, 3)
    # Heat shield wrapped over the barrel, with slots.
    loft([(-0.48, octp(0.023, 0.02, 0.046, 0.009)), (-0.17, octp(0.023, 0.02, 0.046, 0.009))], "gun_lt")
    for k in range(7):
        bx((0.0, 0.0463, -0.445 + k * 0.04), (0.01, 0.001, 0.008), "gun_dk")
    # Barrel band: one clamp round the barrel and the magazine, the sling loop hung under it.
    loft([(-0.512, octp(0.026, -0.042, 0.045, 0.014)), (-0.49, octp(0.026, -0.042, 0.045, 0.014))], "gun_dk")
    screws_lr(0.0, -0.501, 0.026)
    tb((-0.012, -0.046, -0.501), (0.012, -0.046, -0.501), 0.007, "gun_lt", sides=10)
    bx((0.0, 0.05, -0.59), (0.004, 0.012, 0.006), "gun_dk")                  # bead post
    bl((0.0, 0.066, -0.59), 0.006, "brass", rings=4, sides=8)                # bead, top at 0.072 (clear over the rib)
    tape_band(-0.45, -0.425, 0.023, 0.044, 0.002)                            # duct tape round the barrel, shield and magazine
    # Side saddle: four spare shells standing in an elastic carrier on the left.
    bx((-0.033, -0.002, -0.02), (0.004, 0.022, 0.064), "gun_dk")
    for k in range(4):
        z = 0.025 - k * 0.03
        tb((-0.046, -0.03, z), (-0.046, 0.02, z), 0.011, "shell_red", sides=10)
        tb((-0.046, 0.02, z), (-0.046, 0.028, z), 0.0115, "brass", sides=10)
    bx((-0.047, -0.006, -0.02), (0.0115, 0.006, 0.061), "grip")              # the elastic over them
    # Grip, seated in the receiver; trigger guard closed at both ends.
    ob = bx((0.0, -0.085, 0.097), (0.019, 0.052, 0.026), "grip", pitch=-18)
    ob["bevel"] = 0.009
    for side in (-1, 1):                                                      # checkered side panels
        bx((side * 0.0195, -0.09, 0.0986), (0.0012, 0.032, 0.015), "gun_dk", pitch=-18)
    bx((0.0, -0.079, 0.04), (0.004, 0.003, 0.037), "gun_dk")                 # trigger guard: bottom bar
    bx((0.0, -0.064, 0.006), (0.004, 0.018, 0.003), "gun_dk")                # and its front upright into the receiver
    bx((0.0, -0.059, 0.045), (0.003, 0.012, 0.004), "gun_lt", pitch=-20)     # trigger
    tb((-0.032, 0.026, 0.1), (0.032, 0.026, 0.1), 0.005, "acc_gl", sides=10)  # safety button
    # Stock: one tapered piece from inside the receiver, dropping to the pad.
    loft([(0.11, octp(0.026, -0.046, 0.044, 0.011)), (0.2, octp(0.026, -0.072, 0.034, 0.011)),
          (0.355, octp(0.028, -0.105, 0.022, 0.012))], acc)
    ribs((0.0268, -0.035, 0.25), (0.0015, 0.026, 0.004), 4, 0.02, "wood_gun_dk")
    loft([(0.35, octp(0.03, -0.109, 0.026, 0.013)), (0.375, octp(0.03, -0.109, 0.026, 0.013))], "grip")  # recoil pad
    ribs((0.0, -0.04, 0.376), (0.024, 0.004, 0.002), 5, 0.022, "gun_dk", axis="y")
    bx((-0.0265, -0.025, 0.21), (0.0015, 0.018, 0.022), "sticker_pink")
    # Pump (racks between shots): a hand guard round the magazine, ribbed, origin at its center.
    loft([(-0.37, octp(0.031, -0.056, -0.005, 0.014)), (-0.23, octp(0.031, -0.056, -0.005, 0.014))], acc, p="Pump")
    for k in range(5):
        loft([(-0.3635 + k * 0.03, octp(0.0325, -0.0575, -0.0035, 0.0145)),
              (-0.3565 + k * 0.03, octp(0.0325, -0.0575, -0.0035, 0.0145))], "wood_gun_dk", p="Pump", bevel=0.001)
    # A shell pushed into the loading port on reload (hidden at rest).
    tb((0.0, -0.1, 0.03), (0.0, -0.1, -0.03), 0.011, "shell_red", sides=10, p="Shell")
    tb((0.0, -0.1, 0.03), (0.0, -0.1, 0.038), 0.0115, "brass", sides=10, p="Shell")
    sights((0.0, 0.072, 0.06), (0.0, 0.072, -0.59))
    muzzle(-0.61, 0.02)
    return {"Pump": (0.0, -0.03, -0.3), "Shell": (0.0, -0.1, 0.0)}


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
        m.segments = BEVEL_SEGMENTS.get(S.get("wid"), 1)
        m.limit_method = "ANGLE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    mats = []
    bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        # Curved pieces smooth (art audit): under 40 degrees, so the rounded bevels (BEVEL_SEGMENTS)
        # and 10- and 12-sided barrels, scopes and drums shade round; sharper turns stay crisp.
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
    S["wid"] = wid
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
    check_glb(OUT + wid + ".glb")
    print("%s: %d tris, parts %s" % (wid, tris, sorted(S["parts"].keys())))
    return tris


def build_all():
    return {w: build(w) for w in WEAPONS}


if __name__ == "__main__":
    build_all()
