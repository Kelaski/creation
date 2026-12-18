# tree: the old oak. A fat ridged trunk spreading into roots, a hollow with an owl who has seen
# everything, a carved heart with a correction, a limb sawn off and healed over, a nesting box for rent.
COLORS.update(roles({"bark": "wood_dk", "leaf_dk": "green_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "tr_moss": "moss", "tr_in": "black", "tr_cut": "cardboard", "tr_ring": "wood", "tr_carve": "wood_lt", "tr_owl": "stone_dk", "tr_owl2": "wall_cream", "tr_eye": "amber", "tr_beak": "caramel",
                     "tr_box": "red_dk", "tr_roof": "steel_dk", "tr_wh": "paper", "cream": "wall_cream", "beige": "rust", "tr_lf": "caramel"}))


def tree():
    at()
    limb3("Trunk", [(0, -0.015, 0), (0.02, 0.5, 0.0), (-0.03, 1.4, 0.02), (0.03, 2.4, -0.02), (0.02, 3.3, 0.0), (0.0, 4.3, 0.05)], 0.245, 0.09, 3, sides=30, ridge=0.075, k=7, flare=[(20, 0.34), (95, 0.26), (160, 0.36), (232, 0.24), (300, 0.33)], flare_h=0.17, moss="tr_moss", moss_at=0.28)
    for (a, r, y0, e, sd) in ((0.6, 0.095, 2.35, 3.55, 1), (2.15, 0.085, 2.6, 3.8, 2), (3.6, 0.1, 2.2, 3.4, 3), (5.2, 0.08, 2.75, 3.75, 4)):
        c, s = math.cos(a), math.sin(a)
        limb3("Limb", [(0.0, y0, 0.0), (0.35 * c, y0 + 0.28, 0.35 * s), (0.85 * c, e - 0.35, 0.85 * s), (1.25 * c, e, 1.25 * s)], r, 0.035, 10 + sd, sides=14, ridge=0.08)
        for (b, l) in ((0.6, 0.65), (-0.7, 0.55)):
            c2, s2 = math.cos(a + b), math.sin(a + b)
            limb3("Branch", [(0.7 * c, e - 0.46, 0.7 * s), (0.7 * c + 0.3 * l * c2, e - 0.25, 0.7 * s + 0.3 * l * s2), (0.7 * c + l * c2, e + 0.15, 0.7 * s + l * s2)], 0.04, 0.014, 20 + sd, sides=9)
    # sawn limb, healed round its edge
    limb3("Limb", [(0.0, 1.75, 0.0), (0.16, 1.95, -0.14), (0.25, 2.06, -0.22)], 0.1, 0.088, 31, sides=18, ridge=0.06)
    d = Vector((0.09, 0.11, -0.08)).normalized()
    c = Vector((0.25, 2.06, -0.22))
    tb("LimbCut", tuple(c - d * 0.02), tuple(c + d * 0.012), 0.074, "tr_cut", 22)
    for (r, h) in ((0.05, 0.0185), (0.028, 0.0255)):
        tb("LimbRing", tuple(c - d * (0.03 + r)), tuple(c + d * h), r, "tr_ring" if r > 0.04 else "tr_cut", 20)
    # the hollow and its tenant (front, -z)
    with sub((-0.02, 1.52, -0.2)):
        hoop("HollowLip", [(0.03, 0.075), (0.0, 0.085), (-0.028, 0.1), (-0.026, 0.12), (0.0, 0.138), (0.05, 0.13)], (0, 0, 0), "z", "bark", 26, deform=lambda p, i=0, k=0: (p[0] * (1 + 0.08 * math.sin(i * 1.7)), p[1] * 1.3, p[2]))
        tb("Hollow", (0, 0, 0.03), (0, 0, -0.004), 0.095, "tr_in", 24)
        ball3("Owl", (0, -0.045, -0.005), 0.066, "tr_owl", 18, 1.15)
        ball3("OwlHead", (0, 0.035, -0.012), 0.058, "tr_owl", 18, 0.85)
        for s in (-1, 1):
            tb("OwlFace", (s * 0.023, 0.037, -0.045), (s * 0.025, 0.037, -0.0665), 0.0285, "tr_owl2", 20, r1=0.026)
            tb("OwlEye", (s * 0.023, 0.037, -0.06), (s * 0.024, 0.037, -0.0735), 0.0165, "tr_eye", 18)
            tb("OwlPupil", (s * 0.023, 0.037, -0.07), (s * 0.0235, 0.037, -0.0805), 0.0075, "tr_in", 14)
            rb("OwlLid", s * 0.023 - 0.021, s * 0.023 + 0.021, 0.044, 0.062, -0.085, -0.06, 0.005, "tr_owl")     # unimpressed
            tb("OwlEar", (s * 0.038, 0.07, -0.015), (s * 0.052, 0.112, -0.016), 0.015, "tr_owl", 10, r1=0.002)
        tb("OwlBeak", (0, 0.027, -0.06), (0, 0.006, -0.083), 0.009, "tr_beak", 10, r1=0.002)
        for k in range(5):
            tb("OwlBib", (-0.028 + 0.014 * k, -0.035 - 0.012 * (k % 2), -0.052), (-0.028 + 0.014 * k, -0.047 - 0.012 * (k % 2), -0.0735 + 0.004 * abs(k - 2)), 0.0065, "tr_owl2", 8)
    # carved: a heart, A + B, the B struck out
    def bark_at(u, v, w):
        a = -math.pi / 2 + 0.95 + u / 0.215
        return (-0.02 + (0.2 + w) * math.cos(a), 1.22 + v, 0.01 + (0.2 + w) * math.sin(a))
    H = [(0.0105 * 16 * math.sin(t) ** 3 * 0.62, 0.0105 * 0.62 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [2 * math.pi * i / 40 for i in range(40)]]
    sweep_tube("Carved", [bark_at(u, v, 0.012) for (u, v) in H], 0.0075, "tr_carve", 8, closed=True)
    text_on("Carved", "A+B", 0.06, lambda u, v, w: bark_at(-u, v + 0.008, w + 0.002), 0.018, "tr_carve", bold=0.05)
    sweep_tube("Carved", [bark_at(-0.066, -0.018, 0.026), bark_at(-0.025, 0.036, 0.026)], 0.0065, "tr_carve", 8)
    # nesting box, strapped on
    with sub((0.215, 1.5, 0.12), yaw=118):
        rb("NestBox", -0.075, 0.075, -0.12, 0.1, -0.075, 0.075, 0.006, "tr_box")
        rb("NestRoof", -0.1, 0.1, 0.0985, 0.121, -0.115, 0.1, 0.005, "tr_roof")
        tb("NestHole", (0, 0.035, -0.07), (0, 0.035, -0.0815), 0.026, "tr_in", 20)
        hoop("NestRing", [(-0.07, 0.025), (-0.07, 0.036), (-0.0855, 0.034), (-0.0855, 0.026)], (0, 0.035, 0), "z", "tr_wh", 22)
        tb("NestPerch", (0, -0.015, -0.07), (0, -0.015, -0.125), 0.0065, "tr_ring", 10)
        rb("NestSign", -0.058, 0.058, -0.1, -0.045, -0.083, -0.07, 0.002, "tr_wh")
        text_mesh("NestText", "TO LET", 0.03, lambda u, v, w: (-u, -0.0725 + v, -0.083 - w), 0.0065, "tr_in", bold=0.05, res=2)
    # crown
    foliage("Crown", [((0.0, 3.95, 0.0), (1.2, 0.95, 1.2)), ((1.02, 3.6, 0.55), 0.78), ((-0.2, 3.62, 1.12), 0.76), ((-1.12, 3.5, -0.3), 0.8), ((0.25, 3.5, -1.12), 0.78), ((1.1, 3.75, -0.5), 0.62), ((-0.98, 3.85, 0.72), 0.62),
                      ((-0.75, 3.75, -0.98), 0.6), ((0.45, 4.62, 0.3), 0.64), ((-0.5, 4.55, -0.2), 0.62), ((0.12, 4.5, -0.6), 0.5)], 72)
    toadstools([(0.46, 0.2, 0.085), (0.52, 0.12, 0.055), (0.43, 0.28, 0.045)], 3)
    for k in range(9):
        a = k * 0.75
        leaf3("FallenLeaf", (0.75 * math.cos(a) * (1 + 0.15 * (k % 3)), 0.024, 0.75 * math.sin(a)), a * 70, 5, 0.1, 0.055, "tr_lf", 0.4, 0.3, n=4)
    recenter(1.9, 3.2)
    cyl_col = [(0.25 * math.cos(2 * math.pi * i / 12), y, 0.25 * math.sin(2 * math.pi * i / 12)) for y in (0.0, 3.2) for i in range(12)]
    col_parts([cyl_col])
