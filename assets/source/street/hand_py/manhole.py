# manhole: a cast cover dragged half off its frame, and a periscope up through the gap. Somebody down there
# is keeping an eye on things.
COLORS.update(roles({"mh_col": "stone_dk", "mh_fr": "steel_dk", "mh_ir": "gunmetal", "mh_dk": "black", "mh_hi": "steel_dk", "mh_per": "green_dk", "mh_glass": "glass_paint", "mh_br": "brass", "mh_eye": "paper", "mh_bar": "rust", "leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "mh_crk": "black"}))


def manhole():
    at()
    blot("Collar", (0, -0.004, 0), 0.545, 0.545, 3, "mh_col", 0.0165, 0.04, 80)
    for k, a in enumerate((0.5, 1.9, 3.3, 5.0)):
        crack3("Crack", [(0.46 * math.cos(a), 0.46 * math.sin(a)), (0.5 * math.cos(a + 0.06), 0.5 * math.sin(a + 0.06)), (0.55 * math.cos(a - 0.04), 0.55 * math.sin(a - 0.04))], 0.011, k, "mh_crk", h=0.0215, taper=1, step=0.025)
    hoop("Frame", [(-0.005, 0.39), (0.03, 0.39), (0.0315, 0.392), (0.0315, 0.408), (0.0415, 0.41), (0.043, 0.413), (0.043, 0.45), (0.038, 0.458), (0.018, 0.468), (-0.005, 0.47)], (0, 0, 0), "y", "mh_fr", 72)
    revolve("Shaft", [(-0.005, 0.0), (-0.005, 0.395), (0.0205, 0.395), (0.0205, 0.0)], (0, 0, 0), "y", "mh_dk", 60)
    with sub((0.215, 0.0435, 0.125), yaw=22):       # the cover
        revolve("Cover", [(0.0, 0.0), (0.0, 0.36), (0.004, 0.385), (0.028, 0.387), (0.033, 0.382), (0.033, 0.352), (0.0265, 0.349), (0.0265, 0.0)], (0, 0, 0), "y", "mh_ir", 72)
        for (r, w) in ((0.232, 0.008), (0.1, 0.0075)):
            hoop("CoverRing", [(0.022, r - w), (0.0335, r - w * 0.7), (0.0335, r + w * 0.7), (0.022, r + w)], (0, 0, 0), "y", "mh_hi", 64)
        for k in range(24):      # lugs between the rings
            a = 2 * math.pi * k / 24
            for (r, l, w) in ((0.125, 0.026, 0.009), (0.182, 0.028, 0.0135)):
                if r < 0.15 and k % 2:
                    continue
                with sub((r * math.cos(a), 0, r * math.sin(a)), yaw=-math.degrees(a)):
                    rb("CoverLug", -0.005, l, 0.022, 0.0335, -w, w, 0.0025, "mh_hi")
        rr = 0.29                # lettering round the rim, read from outside (far half) and from below (near half)
        text_mesh("CoverText", "POOPVILLE SEWER", 0.062, lambda u, v, w: ((rr + v) * math.cos(math.pi / 2 + u / rr), 0.0265 + w, (rr + v) * math.sin(math.pi / 2 + u / rr)), 0.0072, "mh_hi", bold=0.02, res=4)
        text_mesh("CoverText", "DO NOT SNIFF", 0.062, lambda u, v, w: ((rr - v) * math.cos(-math.pi / 2 - u / rr), 0.0265 + w, (rr - v) * math.sin(-math.pi / 2 - u / rr)), 0.0072, "mh_hi", bold=0.02, res=4)
        for s in (-1, 1):
            rb("PickHole", s * 0.366 - 0.011, s * 0.366 + 0.011, 0.028, 0.0395, -0.02, 0.02, 0.003, "mh_dk")
        tb("CoverHub", (0, 0.022, 0), (0, 0.0335, 0), 0.052, "mh_hi", 36)
        text_mesh("CoverNumber", "2", 0.066, lambda u, v, w: (-u, 0.0335 + w, v), 0.0065, "mh_dk", bold=0.04, res=4)
    with sub((-0.2, 0.0, -0.13), yaw=24):       # the periscope
        tb("Periscope", (0, 0.004, 0), (0, 0.25, 0), 0.034, "mh_per", 28)
        for y in (0.07, 0.17):
            hoop("PeriscopeBand", [(y - 0.011, 0.031), (y - 0.011, 0.0405), (y + 0.011, 0.0405), (y + 0.011, 0.031)], (0, 0, 0), "y", "mh_br", 28)
        sweep_tube("Periscope", smooth_path([(0, 0.24, 0.0), (0, 0.285, -0.004), (0, 0.306, -0.03), (0, 0.308, -0.06)], 5), 0.0345, "mh_per", 28)
        hoop("PeriscopeHood", [(0.02, 0.033), (-0.02, 0.0345), (-0.052, 0.045), (-0.055, 0.052), (0.0, 0.0445), (0.02, 0.041)], (0, 0.308, -0.055), "z", "mh_br", 30)
        revolve("PeriscopeGlass", [(0.0, 0.0), (0.0, 0.036), (-0.03, 0.036), (-0.04, 0.026), (-0.0445, 0.012), (-0.0455, 0.0)], (0, 0.308, -0.055), "z", "mh_eye", 28)
        revolve("PeriscopeIris", [(-0.036, 0.0), (-0.036, 0.02), (-0.0465, 0.0185), (-0.0525, 0.009), (-0.054, 0.0)], (0, 0.308, -0.055), "z", "mh_glass", 24)
        tb("PeriscopePupil", (0.0, 0.308, -0.1), (0.0, 0.308, -0.1155), 0.0085, "mh_dk", 16)
    with sub((-0.3, 0.0435, 0.5), yaw=34):        # the bar that did it
        sweep_tube("CrowBar", smooth_path([(-0.16, 0.0, 0.0), (-0.12, -0.027, 0.0), (0.1, -0.03, 0.0), (0.15, -0.024, 0.0), (0.175, 0.012, 0.0), (0.155, 0.034, 0.0)], 6), 0.0105, "mh_bar", 10, r1=0.007)
    for (x, z, h, k) in ((-0.48, 0.16, 0.18, 1), (0.1, -0.52, 0.2, 2), (-0.42, -0.34, 0.15, 3)):
        weeds((x, 0.0, z), 7, h, 6610 + k, r=0.03)
    grit3("Crumb", (0, 0.006, 0), 0.47, 0.56, 14, 3, ("mh_col", "mh_fr"), 0.009, 0.02)
