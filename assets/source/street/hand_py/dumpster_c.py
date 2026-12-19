# dumpster_c: burnt out. Red once, as the soot line low down still shows; above it bare steel gone to
# rust, the walls buckled by the heat. The left lid has melted into the mouth and over the front, the
# right one to a rag on its hinge; springs, charred lumber and a bicycle wheel are left in the ash.
# One caster is off, so it has dropped onto that corner.
exec(open(ROOT + "assets/source/street/hand_py/dumpster.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"d_red": "maroon", "d_soot": "black", "d_burnt": "soil", "d_bloom": "black", "d_ash": "steel_dk", "d_melt": "black", "d_char": "black", "d_wire": "steel_dk", "d_zinc": "steel"}))


def d_burn(objs, seed):
    """What fire leaves: paint low down, a soot line over it, then rust with lighter blooms."""
    line = lambda p: p.y - 0.5 + 0.34 * N3(p, 1.3, seed) + 0.09 * N3(p, 4.5, seed + 2) + 0.05 * N3(p, 13, seed + 4)
    for o in objs:
        densify(o, 0.06)
        paint_rules(o, [("d_soot", lambda p, n: line(p) + 0.1, ["d_red"]),
                        ("d_burnt", lambda p, n: line(p) - 0.09 - 0.05 * N3(p, 8, 1), ["d_red", "d_soot"]),
                        ("d_bloom", lambda p, n: p.y - d_top(p.z) + 0.1 + 0.3 * N3(p, 2.4, seed + 17) + 0.08 * N3(p, 8, seed + 8), ["d_burnt"]),
                        ("stain", lambda p, n: N3(p, 2.6, seed + 7) + 0.35 * N3(p, 8, seed + 8) - 0.36 if line(p) > 0.12 else -1.0, ["d_burnt"]),
                        ("stain", lambda p, n: 0.2 + 0.07 * N3(p, 3, seed + 9) + 0.03 * N3(p, 9, seed) - p.y + 0.03, ["d_red", "d_soot"]),
                        ("rust", lambda p, n: 0.2 + 0.07 * N3(p, 3, seed + 9) + 0.03 * N3(p, 9, seed) - p.y, ["d_red", "d_soot", "stain"])],
                    inner="d_in" if o.name.startswith("Body") else None)


def d_timber(a, b, w, h, seed):
    """A charred board: alligatored, thinner at its burnt ends, ash on its upper side."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0))).normalized()
    v = u.cross(d)
    rings = []
    for k in range(13):
        f = k / 12
        e = min(1.0, 0.6 + 4 * f, 0.6 + 4 * (1 - f))
        c = a + (b - a) * f
        rings.append([tuple(c + u * x * w / 2 * e * (1 + 0.35 * N3(c * 5 + Vector((x, y, 0)), 2, seed)) + v * y * h / 2 * e * (1 + 0.3 * N3(c * 6 + Vector((y, x, 3)), 2, seed))) for (x, y) in ((-1, -0.6), (-0.8, -1), (0.8, -1), (1, -0.6), (1, 0.6), (0.8, 1), (0, 1.08), (-0.8, 1), (-1, 0.6))])
    o = loft_rings("Timber", rings, "d_char", sharp=30)
    densify(o, 0.05)
    paint_rules(o, [("d_ash", lambda p, n: n.y - 0.75 + 0.9 * N3(p, 9, seed), ["d_char"])])


def dumpster_c():
    at()
    body = d_body("d_red", t=0.031, rim="d_soot")
    for s in (-1, 1):
        for (xa, xb) in ((0.88, 0.63), (0.4, 0.57)):
            for m in (-1, 1):
                body.append(d_rib((m * xa, 0.235, s * D_Z), (m * xb, d_top(s * D_Z) - 0.055, s * D_Z), (0, 0, s), "d_red", 0.042))
        body.append(d_sleeve(s, 0.62, 0.84, "d_red"))
        body.append(d_rib((s * D_X, 0.232, 0.0), (s * D_X, 0.63, 0.0), (s, 0, 0), "d_red", 0.06))
        body.append(d_rib((s * D_X, 0.83, 0.0), (s * D_X, d_top(0) - 0.05, 0.0), (s, 0, 0), "d_red", 0.06))
        for z in (-0.42, 0.42):     # the tires burnt off: bare hubs; the right front one is gone
            gone = (s, z) == (1, -0.42)
            d_caster(s * 0.78, z, {(-1, -0.42): 60, (1, -0.42): 35, (-1, 0.42): -30, (1, 0.42): 80}[(s, z)], r=0.062, wheel=False, leg=0.07 if gone else 0.048)
            if not gone:
                with sub((s * 0.78, 0, z), yaw={(-1, -0.42): 60, (-1, 0.42): -30, (1, 0.42): 80}[(s, z)]):
                    revolve("CasterRim", [(-0.016, 0.0), (-0.016, 0.02), (-0.02, 0.032), (-0.012, 0.032), (-0.006, 0.026), (0.006, 0.026), (0.012, 0.032), (0.02, 0.032), (0.016, 0.02), (0.016, 0.0)], (0, 0.062, 0.018), "x", "rust", 24)
    d_fill(lambda x, z: d_top(z) - (0.17 if x > 0 else 0.27) + 0.06 * math.exp(-((x - 0.55) / 0.3) ** 2 - ((z - 0.1) / 0.3) ** 2), seed=15, x0=-0.9, x1=0.9)
    d_hinge((0.22, 0.78), "d_iron", "d_melt")
    heat = d_dents([((0.0, 1.05, -0.56), 0.5, (0, -0.02, 0.05)), ((-0.6, 0.8, -0.56), 0.3, (0, 0, -0.006)), ((0.96, 0.95, -0.1), 0.45, (-0.05, 0, 0)), ((-0.96, 0.9, 0.1), 0.4, (-0.012, 0, 0)), ((-0.1, 1.0, 0.56), 0.5, (0, 0, -0.035)), ((0.95, 1.1, -0.55), 0.25, (-0.02, -0.03, 0.02))])
    d_press(lambda p: heat(p) + Vector((0.012 * N3(p, 2.6, 3) * (abs(p.x) > 0.9), 0.0, 0.012 * N3(p, 2.6, 6) * (abs(p.z) > 0.5))) * max(0.0, min(1.0, (p.y - 0.45) / 0.3)), skip=("Bag", "Caster", "Hinge"))
    d_burn(body, 5)
    for o in bpy.data.objects:
        if o.name.startswith("Fill"):
            densify(o, 0.05)
            paint_rules(o, [("d_ash", lambda p, n: N3(p, 3.2, 2) + 0.4 * N3(p, 9, 5) - 0.16 if n.y > 0.2 else -1.0, ["d_fill"])])
    # the sign that would have helped, hanging by one rivet
    with sub((0.215, 0.89, 0.0), roll=-13):
        d_plate(-0.2, -0.075, 0.44, 0.21, [("NO HOT", 0.045, 0.072, 0.004), ("ASHES", -0.045, 0.072, 0.004)], ink="d_tie", z=-D_Z - 0.004)
    for o in bpy.data.objects:
        if o.name.startswith("Plate") and not o.name.startswith(("PlateText", "PlateRivet")):
            fine(o, lambda p: 0.1, 0.03, 1.0)
            paint_rules(o, [("d_soot", lambda p, n: p.y + 0.7 * p.x - 0.93 + 0.12 * N3(p, 5, 2) + 0.05 * N3(p, 15, 3), ["d_paper", "stain"])])
    # --- the lids ----------------------------------------------------------------------------------------------
    shut = d_shut()
    bump = lambda t: math.sin(math.pi * max(0.0, min(1.0, t))) ** 1.5

    def melted(u, v, h):
        v0 = 1.165
        x, y, z = shut(u, min(v, v0), h * (0.6 if v < v0 else 1.0))
        s = (u + 0.97) / 0.95
        y -= 0.17 * bump(s) * bump((v - 0.12) / 0.98) + 0.015 * bump(v / 1.1) * N3((u, v, 0), 5, 2)
        if v > v0:        # what ran over the front and set there
            w = v - v0
            z -= 0.03 * (1 - math.exp(-w / 0.015))
            y -= max(0.0, w - 0.012) * 0.97
            z += min(0.004, w * 0.03)
        return (x, y, z)
    drip = lambda u: 1.205 + sum(a * math.exp(-((u - c) / w) ** 2) for (c, w, a) in ((-0.86, 0.035, 0.11), (-0.66, 0.06, 0.27), (-0.5, 0.03, 0.1), (-0.36, 0.045, 0.19), (-0.08, 0.04, 0.06))) + 0.02 * N3((u, 0, 0), 14, 3)
    torn = [lambda u, v: math.hypot((u + 0.62) / 0.17, (v - 0.72) / 0.22) - 1 - 0.45 * N3((u, v, 0), 6, 1), lambda u, v: math.hypot((u + 0.25) / 0.1, (v - 0.4) / 0.13) - 1 - 0.5 * N3((u, v, 0), 7, 4),
            lambda u, v: drip(u) - v]
    a = d_lid("LidMelt", -0.97, -0.02, melted, "d_melt", L=1.6, drop=(0.012, 0.03), front=0.0, cuts=torn, rows=24, t=0.009)
    rag = lambda u: 0.72 + 0.16 * math.sin(u * 7) + 0.1 * N3((u, 0, 0), 6, 9) + 0.04 * N3((u, 0, 0), 19, 2)
    b = d_lid("LidRag", 0.04, 0.92, lambda u, v, h: tuple(Vector(d_hung(u, v, h * 0.8)) + Vector((0, 0, 0.005 + 0.007 * math.sin(u * 11 + v * 4) * min(1, v * 3)))), "d_melt", L=1.19, front=0.0, drop=(0.015, 0.015),
              cuts=[lambda u, v: rag(u) - v, lambda u, v: math.hypot((u - 0.62) / 0.09, (v - 0.42) / 0.13) - 1 - 0.5 * N3((u, v, 0), 8, 6)], rows=18)
    for o in (a, b):
        densify(o, 0.06)
        paint_rules(o, [("d_ash", lambda p, n: 0.7 * N3(p, 3.4, 4) + 0.4 * N3(p, 11, 5) - 0.3 if n.y > 0.5 else -1.0, ["d_melt"])])
    # --- what the fire left --------------------------------------------------------------------------------------
    d_timber((0.1, 1.0, 0.4), (0.82, 1.3, -0.1), 0.1, 0.045, 1)
    d_timber((0.1, 1.02, -0.3), (0.86, 1.16, 0.36), 0.09, 0.045, 2)
    d_timber((0.16, 1.2, 0.3), (0.34, 1.0, -0.48), 0.07, 0.07, 3)
    d_timber((0.62, 1.0, -0.46), (0.88, 1.32, 0.42), 0.08, 0.04, 4)
    with sub((0.5, 1.07, -0.28), yaw=14, pitch=-12, roll=-6):      # a seat's springs on their wire frame
        for y in (0.0, 0.13):
            loop = [(x, y, z) for (x, z) in rrect(-0.24, 0.24, -0.15, 0.15, 0.04, 4)]
            sweep_tube("SpringWire", loop + loop[:1], 0.005, "d_wire", 6)
        for i in range(4):
            for j in range(2):
                x, z = -0.17 + 0.113 * i, -0.08 + 0.16 * j
                lean = 0.03 * math.sin(i * 2.3 + j)
                rr = lambda k: 0.047 * (0.72 + 0.28 * abs(k / 18 - 1))
                sweep_tube("Spring", [(x + lean * k / 36 + rr(k) * math.cos(math.pi * k / 6), 0.13 * k / 36, z + rr(k) * math.sin(math.pi * k / 6)) for k in range(37)], 0.0045, "rust" if (i + j) % 3 else "stain", 5)
    with sub((0.62, 1.25, 0.25), yaw=-62, pitch=14, roll=0):      # a bicycle wheel
        hoop("BikeRim", [(-0.012, 0.2), (-0.014, 0.214), (-0.009, 0.215), (-0.006, 0.206), (0.006, 0.206), (0.009, 0.215), (0.014, 0.214), (0.012, 0.2)], (0, 0, 0), "x", "d_wire", 48,
             deform=lambda p, i, k: (p[0] + 0.02 * math.sin(2 * math.atan2(p[1], p[2])), p[1], p[2]))
        tb("BikeHub", (-0.03, 0, 0), (0.03, 0, 0), 0.014, "d_wire", 14)
        for k in range(18):
            if k in (4, 5, 11):
                continue
            g = 2 * math.pi * k / 18
            e = 0.02 * math.sin(2 * math.atan2(math.sin(g), math.cos(g)))
            tb("BikeSpoke", (0.022 * (1 if k % 2 else -1), 0.012 * math.sin(g), 0.012 * math.cos(g)), (e, 0.203 * math.sin(g), 0.203 * math.cos(g)), 0.0022, "d_wire", 5)
    with sub((0.26, 1.1, 0.14), yaw=20, roll=28):      # a paint can, its label burnt off
        hoop("PaintCan", [(0.0, 0.0005), (0.0, 0.07), (0.006, 0.073), (0.012, 0.07), (0.16, 0.07), (0.166, 0.0735), (0.172, 0.07), (0.17, 0.062), (0.16, 0.066), (0.07, 0.066), (0.07, 0.0005)], (0, 0, 0), "y", "stain", 28)
    # --- it sits on three legs: everything so far goes down with the corner ---------------------------------------
    d_press(lambda p: Vector((p.x, p.y - 0.02 * p.x / 0.78 + 0.02 * p.z / 0.42 - 0.03, p.z)), skip=("none",), L=0)
    # the caster that came off, soot and ash washed out from under
    with sub((1.2, 0.0, -0.5), yaw=20):
        revolve("LooseTire", [(0.0, 0.0), (0.0, 0.036), (-0.002 + 0.004, 0.056), (0.008, 0.062), (0.042, 0.062), (0.048, 0.056), (0.048, 0.036), (0.042, 0.033), (0.042, 0.015), (0.056, 0.014), (0.056, 0.0)], (0, 0, 0), "y", "d_tire", 28)
    blot("Soot", (0.52, 0.0, -0.68), 0.5, 0.32, 5.1, "d_wet", 0.03, 0.4)
    blot("AshHeap", (0.5, 0.0, -0.72), 0.22, 0.13, 8.3, "d_ash", 0.055, 0.5, sides=48)
    d_timber((0.1, 0.06, -0.92), (0.62, 0.085, -0.78), 0.08, 0.04, 7)
    d_can((0.2, 0.0, -0.7), 15, "rust", 0.5)
    for (x, z, k, h, sd) in ((-1.0, 0.3, 8, 0.18, 31), (-0.5, 0.62, 7, 0.16, 32)):
        weeds((x, 0.0, z), k, h, 4400 + sd)
    d_col()
