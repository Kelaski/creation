# stump: the old street elm's stump, let as a one-bedroom. A round door, a lit-no-more porch lamp, a chimney
# made of a pipe elbow, a washing line of acorn caps and a doormat that says what most of them think.
COLORS.update(roles({"bark": "wood_dk", "sm_cut": "cardboard", "sm_ring": "wood", "sm_moss": "moss", "sm_fun": "caramel", "sm_fun2": "wall_cream", "sm_door": "green_dk", "sm_wood": "wood_lt", "sm_in": "black", "sm_brass": "brass", "sm_glass": "glass_paint", "sm_pipe": "steel_dk", "sm_red": "red_dk", "sm_wh": "paper",
                     "sm_mat": "caramel", "cream": "wall_cream", "beige": "red_dk", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "sm_saw": "wall_mustard", "sm_rock": "stone_dk", "sm_gl": "green_dk"}))


def stump():
    at()
    fl = [(18, 0.36), (92, 0.3), (150, 0.4), (228, 0.34), (312, 0.3)]

    def R(a, y):
        n = N3((math.cos(a) * 3.2, y * 1.1, math.sin(a) * 3.2), 1.0, 5) + 0.5 * N3((math.cos(a) * 7, y * 2, math.sin(a) * 7), 1.0, 8)
        r = 0.3 + 0.02 * math.exp(-y / 0.1) + 0.042 * n
        for (d, f) in fl:
            r += f * max(0.0, math.cos(a - math.radians(d))) ** 11 * math.exp(-max(0.0, y) / 0.115)
        return r
    N = 88
    An = [2 * math.pi * i / N for i in range(N)]
    top = lambda a: 0.435 + 0.02 * math.sin(a + 1.0)        # sawn a little off level
    rings = [[(R(a, y) * math.cos(a), y if y < 0.3 else 0.3 + (y - 0.3) / 0.14 * (top(a) - 0.3), R(a, y) * math.sin(a)) for a in An] for y in (-0.012, 0.02, 0.05, 0.08, 0.115, 0.15, 0.19, 0.23, 0.27, 0.31, 0.35, 0.39, 0.42, 0.44)]
    rings.append([(p[0] * 0.95, p[1] + 0.006, p[2] * 0.95) for p in rings[-1]])
    o = loft_rings("Stump", rings, "bark", sharp=60)
    paint_rules(o, [("sm_moss", lambda p, *_n: N3(p, 4.0, 3) + 0.3 * N3(p, 12.0, 4) - 0.1 - 0.5 * p.y + 0.35 * p.z, ["bark"])])
    yt = lambda x, z: 0.44 + 0.0665 * (x * math.sin(1.0) * 1.0 + z * math.cos(1.0))
    loft_rings("StumpFace", [[(R(a, 0.44) * f * math.cos(a), yt(R(a, 0.44) * f * math.cos(a), R(a, 0.44) * f * math.sin(a)) + h, R(a, 0.44) * f * math.sin(a)) for a in An] for (f, h) in ((0.93, -0.03), (0.93, 0.012), (0.91, 0.0135))], "sm_cut", sharp=40)
    for (f, w) in ((0.78, 0.018), (0.6, 0.015), (0.43, 0.014), (0.27, 0.012), (0.12, 0.03)):
        P = [[(q * math.cos(a), yt(q * math.cos(a), q * math.sin(a)) + h, q * math.sin(a)) for (q, h) in ((R(a, 0.44) * f, 0.004), (R(a, 0.44) * f, 0.0205), (R(a, 0.44) * f - w, 0.0205), (R(a, 0.44) * f - w, 0.004))] for a in An[::2]]
        loft_rings("StumpRing", P + [P[0]], "sm_ring", cap=False, sharp=30)
    for (a, l) in ((0.5, 0.25), (2.9, 0.2), (4.3, 0.23)):        # drying cracks
        x1, z1 = l * math.cos(a), l * math.sin(a)
        with sub((x1 / 2, yt(x1 / 2, z1 / 2) + 0.013, z1 / 2), yaw=-math.degrees(a)):
            loft_rings("StumpCrack", [[(x, h, s * (0.0012 + 0.006 * (x / l + 0.5))) for (s, h) in ((-1, 0), (-1, 0.0145), (1, 0.0145), (1, 0))] for x in (-l / 2, 0, l / 2)], "sm_in", sharp=30)
    # front door (-z)
    fr = -math.pi / 2 + 0.28
    d0 = R(fr, 0.16)
    with sub(((d0 + 0.004) * math.cos(fr), 0.15, (d0 + 0.004) * math.sin(fr)), yaw=-math.degrees(fr) - 90):
        hoop("DoorFrame", [(0.05, 0.088), (-0.018, 0.088), (-0.022, 0.094), (-0.022, 0.104), (-0.016, 0.109), (0.05, 0.109)], (0, 0, 0), "z", "sm_rock", 36, deform=lambda p, i=0, k=0: tuple(Vector(p) * (1 + 0.025 * math.sin(i * 2.6))))
        tb("Door", (0, 0, 0.04), (0, 0, -0.006), 0.0885, "sm_door", 36)
        for x in (-0.05, -0.017, 0.017, 0.05):
            h = math.sqrt(0.0805 ** 2 - x * x)
            rb("DoorPlank", x - 0.0145, x + 0.0145, -h, h, -0.0135, -0.002, 0.002, "sm_door")
        for y in (-0.045, 0.045):
            rb("DoorStrap", -0.066, 0.03, y - 0.006, y + 0.006, -0.021, -0.01, 0.002, "sm_pipe")
        ball3("DoorKnob", (0.052, 0.0, -0.022), 0.0095, "sm_brass", 14)
        hoop("DoorWindow", [(-0.008, 0.016), (-0.022, 0.016), (-0.022, 0.024), (-0.008, 0.024)], (0, 0.012, 0), "z", "sm_brass", 24)
        tb("DoorPane", (0, 0.012, -0.008), (0, 0.012, -0.02), 0.0165, "sm_glass", 22)
        rb("DoorSign", -0.036, 0.036, -0.044, -0.022, -0.0275, -0.012, 0.002, "sm_wh")
        text_mesh("SignText", "NO", 0.0185, lambda u, v, w: (-u, -0.033 + v, -0.0275 - w), 0.006, "sm_red", bold=0.06, res=2)
        rb("Doorstep", -0.085, 0.085, -0.152, -0.108, -0.09, 0.05, 0.008, "sm_rock")
        rb("Doormat", -0.055, 0.055, -0.1085, -0.1, -0.085, -0.025, 0.002, "sm_mat")
        text_mesh("MatText", "GO AWAY", 0.02, lambda u, v, w: (-u, -0.1 + w, -0.055 + v), 0.0065, "sm_in", bold=0.05, res=2)
        sweep_tube("LampArm", [(0.125, 0.07, 0.03), (0.128, 0.085, -0.02), (0.128, 0.082, -0.045)], 0.0042, "sm_pipe", 8)
        revolve("PorchLamp", [(0.006, 0.0), (0.004, 0.018), (-0.004, 0.02), (-0.006, 0.013), (-0.032, 0.011), (-0.036, 0.0)], (0.128, 0.078, -0.045), "y", "sm_pipe", 16)
        tb("PorchGlass", (0.128, 0.07, -0.045), (0.128, 0.046, -0.045), 0.0125, "sm_glass", 14)
    for (a, y) in ((fr + 0.72, 0.28), (fr - 0.75, 0.3)):          # windows
        d1 = R(a, y)
        with sub((d1 * math.cos(a), y, d1 * math.sin(a)), yaw=-math.degrees(a) - 90):
            hoop("WindowFrame", [(0.04, 0.034), (-0.012, 0.034), (-0.012, 0.046), (0.04, 0.046)], (0, 0, 0), "z", "sm_wood", 26)
            tb("WindowPane", (0, 0, 0.04), (0, 0, -0.002), 0.035, "sm_glass", 24)
            rb("WindowBar", -0.0032, 0.0032, -0.035, 0.035, -0.0095, 0.0, 0.001, "sm_wood")
            rb("WindowBar", -0.035, 0.035, -0.0032, 0.0032, -0.0085, 0.0, 0.001, "sm_wood")
            rb("WindowBox", -0.045, 0.045, -0.066, -0.046, -0.034, 0.02, 0.003, "sm_red")
            for k in range(4):
                leaf3("BoxPlant", (-0.032 + 0.021 * k, -0.048, -0.016), 60 + 80 * k, 62, 0.034, 0.016, "leaf_lt", 0.7, 0.3, n=3, t=0.0025)
    # chimney
    sweep_tube("Chimney", smooth_path([(-0.14, 0.42, 0.12), (-0.14, 0.475, 0.12), (-0.125, 0.5, 0.115), (-0.075, 0.5, 0.1)], 4), 0.022, "sm_pipe", 16)
    hoop("ChimneyRim", [(0.0, 0.017), (0.0, 0.0285), (0.014, 0.0285), (0.014, 0.017)], (-0.075, 0.5, 0.1), "x", "sm_pipe", 22)
    tb("ChimneyHole", (-0.08, 0.5, 0.102), (-0.0685, 0.5, 0.0985), 0.018, "sm_in", 18)
    hoop("ChimneyFoot", [(0.0, 0.021), (0.0, 0.034), (0.012, 0.03), (0.012, 0.021)], (-0.14, yt(-0.14, 0.12) + 0.006, 0.12), "y", "sm_pipe", 22)
    for (a, y, r) in ((2.2, 0.2, 0.085), (2.42, 0.28, 0.07), (2.02, 0.31, 0.055), (2.3, 0.365, 0.042)):
        p = ((R(a, y) - 0.005) * math.cos(a), y, (R(a, y) - 0.005) * math.sin(a))
        revolve("Bracket", [(-0.012, 0.0), (-0.008, r * 0.85), (0.004, r), (0.018, r * 0.82), (0.03, r * 0.4), (0.034, 0.0)], p, "y", "sm_fun", 26, sharp=70)
        hoop("BracketRim", [(-0.0105, r * 0.9), (0.003, r * 1.02), (0.0145, r * 0.95), (0.003, r * 0.9)], p, "y", "sm_fun2", 26, sharp=70)
    # washing line from a twig to the bark
    limb3("LinePost", [(0.62, -0.012, -0.5), (0.625, 0.16, -0.5), (0.63, 0.27, -0.505)], 0.01, 0.007, 9, "sm_wood", sides=8)
    a0 = math.atan2(-0.2, 0.27)
    p0, p1 = Vector((R(a0, 0.25) * math.cos(a0), 0.262, R(a0, 0.25) * math.sin(a0))), Vector((0.629, 0.255, -0.505))
    ln = [p0.lerp(p1, q) - Vector((0, 0.03 * math.sin(math.pi * q), 0)) for q in [i / 12 for i in range(13)]]
    sweep_tube("Line", [tuple(p) for p in ln], 0.0022, "sm_wh", 6)
    for k, mk in ((3, "sm_red"), (6, "sm_wh"), (9, "sm_gl")):
        with sub(tuple(ln[k]), yaw=-math.degrees(math.atan2(p1.z - p0.z, p1.x - p0.x))):
            cloth("TinyWash", lambda v: -0.022 - 0.004 * v, lambda v: 0.022 + 0.004 * v, lambda x: 0.002, 0.055, 0.0, mk, k, nx=6, ny=5, amp=0.004, t=0.004)
    toadstools([(-0.47, -0.36, 0.1), (-0.54, -0.3, 0.07), (-0.43, -0.44, 0.055)], 11)
    for (x, z, k) in ((0.16, -0.62, 1), (0.1, -0.5, 2), (0.21, -0.75, 3)):      # garden path
        with sub((x, 0.004, z), yaw=k * 40):
            revolve("PathStone", [(-0.01, 0.0), (-0.008, 0.052), (0.006, 0.05), (0.01, 0.04), (0.011, 0.0)], (0, 0, 0), "y", "sm_rock", 16, deform=lambda p, i=0, k_=0: (p[0] * (1 + 0.12 * math.sin(i * 1.3)), p[1], p[2] * 0.8))
    for (x, z, h, k) in ((0.66, 0.22, 0.26, 1), (-0.2, 0.66, 0.24, 2), (-0.62, 0.1, 0.22, 3)):
        weeds((x, -0.004, z), 8, h, 7910 + k, r=0.045)
    col_parts([[(0.36 * math.cos(2 * math.pi * i / 8), y, 0.36 * math.sin(2 * math.pi * i / 8)) for y in (0.0, 0.44) for i in range(8)]])
